"""Bounded text extraction. Run as a subprocess on untrusted files."""
import json
import re
import sys
import zipfile
from pathlib import Path
from defusedxml import ElementTree as ET
from pypdf import PdfReader

LIMIT = 100_000


def zip_contents(path, ext):
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        if len(entries) > 2000 or sum(e.file_size for e in entries) > 40 * 1024 * 1024:
            raise ValueError("Archive exceeds limits")
        if any(e.flag_bits & 1 or e.file_size > max(e.compress_size, 1) * 200 for e in entries):
            raise ValueError("Encrypted or excessively compressed archive")
        names = {e.filename for e in entries}
        if any("vbaproject" in n.lower() for n in names):
            raise ValueError("Macros are not supported")
        if ext == ".docx":
            root = ET.fromstring(archive.read("word/document.xml"))
            ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
            return "\n".join("".join(p.itertext()) for p in root.iter(ns + "p"))
        shared = []
        if "xl/sharedStrings.xml" in names:
            root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            shared = ["".join(n.itertext()) for n in root if n.tag.endswith("}si")]
        sheets = sorted(n for n in names if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n))
        if not sheets or len(sheets) > 100:
            raise ValueError("Invalid workbook")
        lines, size = [], 0
        for sheet in sheets:
            lines.append(sheet)
            size += len(sheet) + 1
            root = ET.fromstring(archive.read(sheet))
            for row in root.iter():
                if not row.tag.endswith("}row"):
                    continue
                values = []
                for cell in row:
                    if not cell.tag.endswith("}c"):
                        continue
                    value = "".join(n.text or "" for n in cell.iter() if n.tag.endswith("}v") or n.tag.endswith("}t"))
                    if cell.get("t") == "s" and value:
                        value = shared[int(value)]
                    values.append((cell.get("r") or "") + ": " + value)
                lines.append(" | ".join(values))
                size += len(lines[-1]) + 1
                if size > LIMIT or len(lines) > 20000:
                    return ("\n".join(lines) + " " * (LIMIT + 1))[:LIMIT + 1]
        return "\n".join(lines)


def extract(path, ext):
    if ext == ".pdf":
        with path.open("rb") as f:
            reader = PdfReader(f, strict=False)
            if reader.is_encrypted:
                raise ValueError("Encrypted PDFs are not supported")
            parts, size = [], 0
            for i, page in enumerate(reader.pages):
                if i >= 100:
                    return "\n".join(parts)[:LIMIT], True
                text = page.extract_text() or ""
                parts.append(text)
                size += len(text)
                if size > LIMIT:
                    break
            text = "\n".join(parts)
    elif ext in {".docx", ".xlsx"}:
        text = zip_contents(path, ext)
    else:
        text = path.read_bytes().decode("utf-8-sig", errors="strict")
        if "\x00" in text:
            raise ValueError("Binary text file")
    return text[:LIMIT], len(text) > LIMIT


if __name__ == "__main__":
    try:
        import resource
        resource.setrlimit(resource.RLIMIT_AS, (512 * 1024**2, 512 * 1024**2))
        resource.setrlimit(resource.RLIMIT_CPU, (15, 15))
    except ImportError:
        pass
    try:
        text, truncated = extract(Path(sys.argv[1]), sys.argv[2])
        print(json.dumps({"text": text, "truncated": truncated}))
    except Exception:
        sys.exit(2)
