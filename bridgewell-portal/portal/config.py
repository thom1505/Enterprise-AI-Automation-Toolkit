from dataclasses import dataclass
import os
from pathlib import Path
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Settings:
    origin: str
    secret: str
    issuer: str
    client_id: str
    client_secret: str
    staff_subjects: frozenset[str]
    data_dir: Path
    clam_host: str = "clamav"
    clam_port: int = 3310
    development: bool = False

    def validate(self):
        origin = urlsplit(self.origin)
        local = origin.hostname in {"localhost", "127.0.0.1", "::1"}
        if (origin.scheme != "https" and not (self.development and local and origin.scheme == "http")) or not origin.netloc:
            raise ValueError("PUBLIC_ORIGIN must be HTTPS (HTTP is allowed only for localhost in development).")
        if origin.path or origin.query or origin.fragment or origin.username:
            raise ValueError("PUBLIC_ORIGIN must contain only scheme and host, with no trailing slash.")
        issuer = urlsplit(self.issuer)
        if issuer.scheme != "https" or not issuer.netloc or issuer.query or issuer.fragment or issuer.username:
            raise ValueError("OIDC_ISSUER must be a trusted HTTPS issuer URL.")
        if len(self.secret) < 32 or not self.client_id or not self.client_secret or not self.staff_subjects:
            raise ValueError("A 32+ character session secret, OIDC credentials and staff subject allowlist are required.")
        return self

    @classmethod
    def from_env(cls):
        return cls(
            origin=os.environ["PUBLIC_ORIGIN"],
            secret=os.environ["SESSION_SECRET"],
            issuer=os.environ["OIDC_ISSUER"].rstrip("/"),
            client_id=os.environ["OIDC_CLIENT_ID"],
            client_secret=os.environ["OIDC_CLIENT_SECRET"],
            staff_subjects=frozenset(s.strip() for s in os.environ["STAFF_SUBJECTS"].split(",") if s.strip()),
            data_dir=Path(os.environ.get("DATA_DIR", "/data")),
            clam_host=os.environ.get("CLAM_HOST", "clamav"),
            clam_port=int(os.environ.get("CLAM_PORT", "3310")),
            development=os.environ.get("PORTAL_DEVELOPMENT") == "1",
        ).validate()
