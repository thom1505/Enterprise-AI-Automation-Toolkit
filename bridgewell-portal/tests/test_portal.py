from io import BytesIO
from pathlib import Path
import sqlite3
import zipfile

import pytest
from fastapi.testclient import TestClient

from portal.app import create_app, SERVICES
from portal.config import Settings
from portal.store import database

ORIGIN = "https://portal.example.test"
ISSUER = "https://identity.example.test"


class FakeIdentity:
    def __init__(self, subject):
        self.subject = subject

    async def authorize_access_token(self, request):
        return {"id_token": "test-only", "userinfo": {"iss": ISSUER, "sub": self.subject}}


@pytest.fixture
def client(settings):
    app = create_app(settings, scanner=lambda path, config: None)
    app.state.oauth.staff = FakeIdentity("staff-1")
    with TestClient(app, base_url=ORIGIN) as c:
        yield c


def submit(client, name="notes.txt", content=b"Project evidence", **overrides):
    fields = {"organization": "Example <script>", "email": "contact@example.test",
              "service": SERVICES[0], "description": "Proposal planning", "consent": "yes"}
    fields.update(overrides)
    return client.post("/api/intake", headers={"Origin": ORIGIN}, data=fields,
                       files=[("documents", (name, content, "application/octet-stream"))])


def sign_in(client):
    assert client.get("/auth/callback", follow_redirects=False).status_code == 303


def test_submission_staff_access_and_delete(client, settings):
    response = submit(client)
    assert response.status_code == 201, response.text
    pid = response.json()["reference"]
    assert client.get("/staff/projects/" + pid).status_code == 401
    sign_in(client)
    page = client.get("/staff", params={"q": "evidence"})
    assert page.status_code == 200
    assert "Example &lt;script&gt;" in page.text
    detail = client.get("/staff/projects/" + pid)
    assert "Project evidence" in detail.text
    with database(settings.data_dir) as db:
        docid = db.execute("SELECT id FROM documents").fetchone()[0]
    downloaded = client.get("/staff/documents/" + docid)
    assert downloaded.content == b"Project evidence"
    assert downloaded.headers["content-type"] == "application/octet-stream"
    assert "attachment" in downloaded.headers["content-disposition"]
    assert client.post("/staff/projects/" + pid + "/delete",
                       data={"csrf": "bad", "confirm": "delete"}, headers={"Origin": ORIGIN}).status_code == 403
    import re
    csrf = re.search(r'name="csrf" value="([^"]+)"', detail.text).group(1)
    assert client.post("/staff/projects/" + pid + "/delete", data={"csrf": csrf, "confirm": "delete"},
                       headers={"Origin": ORIGIN}, follow_redirects=False).status_code == 303
    assert client.get("/staff/documents/" + docid).status_code == 404
    assert not (settings.data_dir / "projects" / pid).exists()


def test_origin_format_and_auth(client):
    assert client.post("/api/intake", data={}).status_code == 403
    assert submit(client, "wrong.pdf", b"not a PDF").status_code == 422
    assert submit(client, "evil.exe", b"MZ").status_code == 422
    assert submit(client, consent="no").status_code == 422
    client.app.state.oauth.staff = FakeIdentity("outsider")
    assert client.get("/auth/callback").status_code == 403
    assert "Staff sign-in" in client.get("/staff").text


def test_scanner_failure_closed(settings):
    def unavailable(path, config):
        raise ConnectionRefusedError()
    with TestClient(create_app(settings, scanner=unavailable), base_url=ORIGIN) as client:
        assert submit(client).status_code == 503
    with database(settings.data_dir) as db:
        assert db.execute("SELECT count(*) FROM projects").fetchone()[0] == 0
    assert not list((settings.data_dir / "staging").iterdir())


def test_malware_rejected(settings):
    def infected(path, config):
        raise ValueError("infected")
    with TestClient(create_app(settings, scanner=infected), base_url=ORIGIN) as client:
        assert submit(client).status_code == 422


def test_docx_extraction_and_filename_traversal(client):
    buf = BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("word/document.xml", '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Word content</w:t></w:r></w:p></w:body></w:document>')
    r = submit(client, "../../report.docx", buf.getvalue())
    assert r.status_code == 201, r.text
    sign_in(client)
    page = client.get("/staff/projects/" + r.json()["reference"])
    assert "Word content" in page.text
    assert "report.docx" in page.text
    assert "../../" not in page.text


def test_xlsx_and_zip_bomb_guard(client):
    buf = BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("xl/worksheets/sheet1.xml", '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row><c r="A1" t="inlineStr"><is><t>Budget</t></is></c></row></sheetData></worksheet>')
    r = submit(client, "budget.xlsx", buf.getvalue())
    assert r.status_code == 201, r.text
    sign_in(client)
    assert "Budget" in client.get("/staff/projects/" + r.json()["reference"]).text
    bomb = BytesIO()
    with zipfile.ZipFile(bomb, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("word/document.xml", "x" * 2_000_000)
    assert submit(client, "bad.docx", bomb.getvalue()).status_code == 422


def test_size_and_rate_limit(client):
    assert submit(client, content=b"x" * (8 * 1024 * 1024 + 1)).status_code == 422
    for _ in range(11):
        assert submit(client, consent="no").status_code == 422
    assert submit(client).status_code == 429


def test_body_limit(client):
    r = client.post("/api/intake", headers={"Origin": ORIGIN, "Content-Length": str(27 * 1024 * 1024)}, content=b"x")
    assert r.status_code == 413


def test_staff_logout_csrf(client):
    sign_in(client)
    page = client.get("/staff")
    import re
    csrf = re.search(r'name="csrf" value="([^"]+)"', page.text).group(1)
    assert client.post("/staff/logout", data={"csrf": csrf}, headers={"Origin": "https://evil.test"}).status_code == 403
    assert client.post("/staff/logout", data={"csrf": csrf}, headers={"Origin": ORIGIN}, follow_redirects=False).status_code == 303
    assert client.get("/staff/projects/00000000-0000-0000-0000-000000000000").status_code == 401


def test_pdf_extraction(client):
    from pypdf import PdfWriter
    from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject
    writer = PdfWriter()
    page = writer.add_blank_page(width=612, height=792)
    font = DictionaryObject({NameObject("/Type"): NameObject("/Font"),
                             NameObject("/Subtype"): NameObject("/Type1"),
                             NameObject("/BaseFont"): NameObject("/Helvetica")})
    page[NameObject("/Resources")] = DictionaryObject({
        NameObject("/Font"): DictionaryObject({NameObject("/F1"): writer._add_object(font)})
    })
    stream = DecodedStreamObject()
    stream.set_data(b"BT /F1 12 Tf 72 720 Td (PDF evidence) Tj ET")
    page[NameObject("/Contents")] = writer._add_object(stream)
    buf = BytesIO()
    writer.write(buf)
    result = submit(client, "evidence.pdf", buf.getvalue())
    assert result.status_code == 201, result.text
    sign_in(client)
    assert "PDF evidence" in client.get("/staff/projects/" + result.json()["reference"]).text
