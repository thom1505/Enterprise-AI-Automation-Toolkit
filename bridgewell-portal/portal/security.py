from collections import OrderedDict
import socket
import struct
import time

from starlette.responses import JSONResponse

MAX_FILE = 8 * 1024 * 1024
MAX_BODY = 26 * 1024 * 1024
ALLOWED = {".pdf", ".docx", ".xlsx", ".csv", ".txt"}


def scan_file(path, settings):
    """Fail closed unless clamd returns exactly a clean result."""
    with socket.create_connection((settings.clam_host, settings.clam_port), timeout=15) as conn:
        conn.settimeout(60)
        conn.sendall(b"zINSTREAM\0")
        with path.open("rb") as source:
            while chunk := source.read(64 * 1024):
                conn.sendall(struct.pack("!I", len(chunk)) + chunk)
        conn.sendall(struct.pack("!I", 0))
        reply = bytearray()
        while b"\0" not in reply and len(reply) < 4096:
            chunk = conn.recv(1024)
            if not chunk:
                break
            reply.extend(chunk)
    if b"\0" not in reply or bytes(reply).split(b"\0", 1)[0].strip() != b"stream: OK":
        raise ValueError("A document failed the malware scan.")


class IntakeGuard:
    """Single-process rate, concurrency and body limits, before multipart parsing."""
    def __init__(self, app, origin):
        self.app, self.origin = app, origin
        self.attempts = OrderedDict()
        self.active = 0

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "POST":
            return await self.app(scope, receive, send)
        intake = scope["path"] == "/api/intake"
        staff_write = scope["path"].startswith("/staff/")
        if not intake and not staff_write:
            return await self.app(scope, receive, send)

        async def reject(status, message):
            await JSONResponse({"detail": message}, status_code=status)(scope, receive, send)

        headers = dict(scope["headers"])
        if headers.get(b"origin", b"").decode("latin1") != self.origin:
            return await reject(403, "Invalid request origin.")
        try:
            length = int(headers.get(b"content-length", b"0"))
        except ValueError:
            return await reject(400, "Invalid request length.")
        limit = MAX_BODY if intake else 4096
        if length < 0 or length > limit:
            return await reject(413, "Submission is too large.")
        if intake:
            ip = (scope.get("client") or ("unknown", 0))[0]
            now = time.monotonic()
            hits = [t for t in self.attempts.pop(ip, []) if now - t < 900]
            if len(hits) >= 12:
                self.attempts[ip] = hits
                return await reject(429, "Too many attempts. Try again later.")
            hits.append(now)
            self.attempts[ip] = hits
            if len(self.attempts) > 4096:
                self.attempts.popitem(last=False)
        if self.active >= 4:
            return await reject(503, "Portal is busy. Try again shortly.")
        self.active += 1
        try:
            body = bytearray()
            while True:
                message = await receive()
                if message["type"] == "http.disconnect":
                    return
                body.extend(message.get("body", b""))
                if len(body) > limit:
                    return await reject(413, "Submission is too large.")
                if not message.get("more_body", False):
                    break
            sent = False

            async def replay():
                nonlocal sent
                if not sent:
                    sent = True
                    return {"type": "http.request", "body": bytes(body), "more_body": False}
                return await receive()

            await self.app(scope, replay, send)
        finally:
            self.active -= 1
