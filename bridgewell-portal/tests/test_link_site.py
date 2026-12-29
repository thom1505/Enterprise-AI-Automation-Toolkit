import subprocess
import sys
from pathlib import Path


def test_link_site_is_idempotent(tmp_path):
    root = Path(__file__).resolve().parents[1]
    for rel in ("platform/templates/engagement.html", "docs/client-engagement.html"):
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text('<section class="section compact">Example</section>', encoding="utf-8")
    cmd = [sys.executable, str(root / "link_site.py"), "--repo", str(tmp_path),
           "--portal-url", "https://portal.example.test"]
    subprocess.run(cmd, check=True)
    subprocess.run(cmd, check=True)
    page = (tmp_path / "docs/client-engagement.html").read_text()
    assert page.count("bridgewell-private-portal:start") == 1
    assert 'href="https://portal.example.test/"' in page
    bad = subprocess.run(cmd[:-1] + ["http://insecure.example.test"], capture_output=True)
    assert bad.returncode != 0
