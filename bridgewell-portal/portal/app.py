import hashlib
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
import uuid

from authlib.integrations.starlette_client import OAuth
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from jinja2 import Environment, FileSystemLoader, select_autoescape
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile
from starlette.middleware.sessions import SessionMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .config import Settings
from .security import ALLOWED, MAX_FILE, IntakeGuard, scan_file
from .store import audit, database, initialize, timestamp

HERE = Path(__file__).resolve().parent
templates = Environment(loader=FileSystemLoader(HERE / "templates"), autoescape=select_autoescape(["html"]))
SERVICES = (
    "Development strategy & partnerships", "Engineering & climate resilience",
    "Data, digital transformation & AI", "Economic & commercial intelligence",
    "Inclusive development & gender", "Research communication & reporting",
)


class InvalidDocument(Exception):
    pass


class ScannerUnavailable(Exception):
    pass


def extract_file(path, ext):
    try:
        result = subprocess.run(
            [sys.executable, "-m", "portal.extractor", str(path), ext],
            capture_output=True, text=True, timeout=25, check=False,
        )
        if result.returncode != 0:
            raise InvalidDocument("A document could not be read. Check for encryption or corruption.")
        import json
        data = json.loads(result.stdout)
        return data["text"], bool(data["truncated"])
    except (subprocess.TimeoutExpired, ValueError, KeyError) as exc:
        raise InvalidDocument("A document could not be read within the processing limits.") from exc


def validate_signature(path, ext):
    with path.open("rb") as f:
        head = f.read(16)
    if ext == ".pdf" and not head.startswith(b"%PDF-"):
        raise InvalidDocument("A PDF has an invalid file signature.")
    if ext in {".docx", ".xlsx"} and not head.startswith(b"PK\x03\x04"):
        raise InvalidDocument("An Office document has an invalid file signature.")
    if ext in {".txt", ".csv"} and (b"\x00" in head or head.startswith((b"%PDF-", b"PK\x03\x04", b"MZ"))):
        raise InvalidDocument("A text file has an invalid signature.")


def receive_project(settings, fields, uploads, scanner, extractor):
    project_id = str(uuid.uuid4())
    stage = Path(tempfile.mkdtemp(prefix="intake-", dir=settings.data_dir / "staging"))
    destination = settings.data_dir / "projects" / project_id
    moved = False
    docs = []
    try:
        for upload in uploads:
            name = (upload.filename or "").replace("\\", "/").split("/")[-1]
            if not name or len(name) > 180 or any(ord(c) < 32 or ord(c) == 127 for c in name):
                raise InvalidDocument("Invalid document name.")
            ext = Path(name).suffix.lower()
            if ext not in ALLOWED:
                raise InvalidDocument("Unsupported document format.")
            doc_id = str(uuid.uuid4())
            path = stage / doc_id
            size, digest = 0, hashlib.sha256()
            upload.file.seek(0)
            with path.open("xb") as out:
                while chunk := upload.file.read(64 * 1024):
                    size += len(chunk)
                    if size > MAX_FILE:
                        raise InvalidDocument("Each document must be 8 MB or smaller.")
                    out.write(chunk)
                    digest.update(chunk)
            if size == 0:
                raise InvalidDocument("Empty documents are not supported.")
            validate_signature(path, ext)
            try:
                scanner(path, settings)
            except ValueError as exc:
                raise InvalidDocument("A document failed the malware scan.") from exc
            except OSError as exc:
                raise ScannerUnavailable() from exc
            text, truncated = extractor(path, ext)
            docs.append((doc_id, project_id, name, size, digest.hexdigest(), text, int(truncated)))
        stage.rename(destination)
        moved = True
        with database(settings.data_dir) as db:
            db.execute("INSERT INTO projects VALUES (?,?,?,?,?,?)", (
                project_id, timestamp(), fields["organization"], fields["email"],
                fields["service"], fields["description"],
            ))
            db.executemany("INSERT INTO documents VALUES (?,?,?,?,?,?,?)", docs)
            audit(db, "public", "submit", project_id)
        return project_id
    except Exception:
        shutil.rmtree(destination if moved else stage, ignore_errors=True)
        raise


def create_app(settings=None, scanner=scan_file, extractor=extract_file):
    settings = (settings or Settings.from_env()).validate()
    os.umask(0o077)
    initialize(settings.data_dir)
    app = FastAPI(title="Bridgewell private portal", docs_url=None, redoc_url=None, openapi_url=None)
    app.state.settings = settings
    oauth = OAuth()
    oauth.register(
        name="staff", client_id=settings.client_id, client_secret=settings.client_secret,
        server_metadata_url=settings.issuer + "/.well-known/openid-configuration",
        client_kwargs={"scope": "openid profile", "code_challenge_method": "S256"},
    )
    app.state.oauth = oauth
    app.add_middleware(SessionMiddleware, secret_key=settings.secret,
                       session_cookie="bridgewell_staff" if settings.development else "__Host-bridgewell_staff", max_age=1800,
                       same_site="lax", https_only=not settings.development)
    from urllib.parse import urlsplit
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=[urlsplit(settings.origin).hostname])
    app.add_middleware(IntakeGuard, origin=settings.origin)
    app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")

    @app.middleware("http")
    async def headers(request, call_next):
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "img-src 'self'; object-src 'none'; base-uri 'none'; "
            "frame-ancestors 'none'; form-action 'self'"
        )
        if not settings.development:
            response.headers["Strict-Transport-Security"] = "max-age=31536000"
        return response

    def render(name, **context):
        return HTMLResponse(templates.get_template(name).render(**context))

    def staff(request):
        token = request.session.get("staff_token")
        if not isinstance(token, str) or request.session.get("iss") != settings.issuer:
            return None
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        with database(settings.data_dir) as db:
            row = db.execute("SELECT subject FROM staff_sessions WHERE token_hash=? AND expires>?",
                             (token_hash, int(time.time()))).fetchone()
        return row["subject"] if row and row["subject"] in settings.staff_subjects else None

    def require_staff(request):
        subject = staff(request)
        if not subject:
            raise HTTPException(401, "Staff sign-in required.")
        return subject

    def csrf(request):
        return request.session.setdefault("csrf", secrets.token_urlsafe(32))

    def check_csrf(request, token):
        expected = request.session.get("csrf", "")
        if (request.headers.get("origin") != settings.origin or not expected
                or not secrets.compare_digest(expected.encode(), str(token).encode())):
            raise HTTPException(403, "Invalid request.")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/", response_class=HTMLResponse)
    def intake_page():
        return render("intake.html", services=SERVICES)

    @app.post("/api/intake")
    async def submit(request: Request):
        if not request.headers.get("content-type", "").lower().startswith("multipart/form-data"):
            raise HTTPException(415, "Use multipart form data.")
        async with request.form(max_files=3, max_fields=8, max_part_size=8192) as form:
            def field(name, maximum):
                values = form.getlist(name)
                if len(values) != 1 or not isinstance(values[0], str):
                    raise HTTPException(422, "Invalid form fields.")
                value = values[0].strip()
                if not value or len(value) > maximum or "\x00" in value:
                    raise HTTPException(422, "Invalid form fields.")
                return value

            fields = {k: field(k, n) for k, n in (
                ("organization", 120), ("email", 254), ("service", 100), ("description", 4000)
            )}
            if fields["service"] not in SERVICES or "@" not in fields["email"] or field("consent", 10) != "yes":
                raise HTTPException(422, "Check the service, email and consent.")
            uploads = [f for f in form.getlist("documents") if not (isinstance(f, UploadFile) and not f.filename and f.size == 0)]
            if any(not isinstance(f, UploadFile) for f in uploads):
                raise HTTPException(422, "Invalid document field.")
            try:
                project_id = await run_in_threadpool(receive_project, settings, fields, uploads, scanner, extractor)
            except InvalidDocument as exc:
                raise HTTPException(422, str(exc)) from exc
            except ScannerUnavailable as exc:
                raise HTTPException(503, "Document scanning is unavailable. Nothing was submitted.") from exc
        return JSONResponse({"reference": project_id}, status_code=201)

    @app.get("/auth/login")
    async def login(request: Request):
        return await oauth.staff.authorize_redirect(request, settings.origin + "/auth/callback")

    @app.get("/auth/callback")
    async def callback(request: Request):
        try:
            token = await oauth.staff.authorize_access_token(request)
            info = token.get("userinfo")
            if not token.get("id_token") or not info or info.get("iss") != settings.issuer:
                raise ValueError("Invalid identity")
            subject = info.get("sub")
            if not isinstance(subject, str) or subject not in settings.staff_subjects:
                raise ValueError("Staff access denied")
        except Exception:
            request.session.clear()
            raise HTTPException(403, "Staff sign-in was unsuccessful.")
        request.session.clear()
        token = secrets.token_urlsafe(32)
        request.session.update({"staff_token": token, "iss": settings.issuer, "csrf": secrets.token_urlsafe(32)})
        with database(settings.data_dir) as db:
            db.execute("DELETE FROM staff_sessions WHERE expires<=?", (int(time.time()),))
            db.execute("INSERT INTO staff_sessions VALUES (?,?,?)",
                       (hashlib.sha256(token.encode()).hexdigest(), subject, int(time.time()) + 1800))
            audit(db, subject, "login")
        return RedirectResponse("/staff", status_code=303)

    @app.get("/staff", response_class=HTMLResponse)
    def staff_home(request: Request, q: str = ""):
        subject = staff(request)
        if not subject:
            return render("login.html")
        if len(q) > 100:
            raise HTTPException(422, "Search is too long.")
        with database(settings.data_dir) as db:
            if q:
                pattern = "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
                rows = db.execute("""
                  SELECT p.* FROM projects p WHERE p.organization LIKE ? ESCAPE '\\'
                    OR p.description LIKE ? ESCAPE '\\' OR EXISTS (
                      SELECT 1 FROM documents d WHERE d.project_id=p.id AND d.extracted_text LIKE ? ESCAPE '\\')
                  ORDER BY p.created_at DESC LIMIT 200
                """, (pattern, pattern, pattern)).fetchall()
            else:
                rows = db.execute("SELECT * FROM projects ORDER BY created_at DESC LIMIT 200").fetchall()
            audit(db, subject, "list")
        return render("staff.html", projects=rows, q=q, csrf=csrf(request))

    @app.get("/staff/projects/{project_id}", response_class=HTMLResponse)
    def project_detail(project_id: uuid.UUID, request: Request):
        subject = require_staff(request)
        pid = str(project_id)
        with database(settings.data_dir) as db:
            project = db.execute("SELECT * FROM projects WHERE id=?", (pid,)).fetchone()
            if not project:
                raise HTTPException(404, "Project not found.")
            docs = db.execute("SELECT * FROM documents WHERE project_id=? ORDER BY name", (pid,)).fetchall()
            audit(db, subject, "view", pid)
        return render("project.html", project=project, documents=docs, csrf=csrf(request))

    @app.get("/staff/documents/{document_id}")
    def download(document_id: uuid.UUID, request: Request):
        subject = require_staff(request)
        with database(settings.data_dir) as db:
            doc = db.execute("SELECT * FROM documents WHERE id=?", (str(document_id),)).fetchone()
            if not doc:
                raise HTTPException(404, "Document not found.")
            path = settings.data_dir / "projects" / doc["project_id"] / doc["id"]
            if not path.is_file():
                raise HTTPException(404, "Document unavailable.")
            audit(db, subject, "download", doc["project_id"])
        return FileResponse(path, filename=doc["name"], media_type="application/octet-stream")

    @app.post("/staff/logout")
    async def logout(request: Request):
        subject = require_staff(request)
        async with request.form(max_files=0, max_fields=2, max_part_size=1024) as form:
            check_csrf(request, form.get("csrf", ""))
        with database(settings.data_dir) as db:
            token_hash = hashlib.sha256(request.session["staff_token"].encode()).hexdigest()
            db.execute("DELETE FROM staff_sessions WHERE token_hash=?", (token_hash,))
            audit(db, subject, "logout")
        request.session.clear()
        return RedirectResponse("/staff", status_code=303)

    @app.post("/staff/projects/{project_id}/delete")
    async def delete_project(project_id: uuid.UUID, request: Request):
        subject = require_staff(request)
        async with request.form(max_files=0, max_fields=2, max_part_size=1024) as form:
            check_csrf(request, form.get("csrf", ""))
            if form.get("confirm") != "delete":
                raise HTTPException(422, "Deletion confirmation required.")
        pid = str(project_id)
        with database(settings.data_dir) as db:
            if not db.execute("SELECT 1 FROM projects WHERE id=?", (pid,)).fetchone():
                raise HTTPException(404, "Project not found.")
            db.execute("DELETE FROM projects WHERE id=?", (pid,))
            audit(db, subject, "delete", pid)
        try:
            shutil.rmtree(settings.data_dir / "projects" / pid)
        except FileNotFoundError:
            pass
        except OSError:
            with database(settings.data_dir) as db:
                audit(db, subject, "file_cleanup_failed", pid)
            raise HTTPException(500, "Record removed, but file cleanup requires administrator attention.")
        return RedirectResponse("/staff", status_code=303)

    return app
