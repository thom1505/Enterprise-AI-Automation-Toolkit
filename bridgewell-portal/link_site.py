"""Add a link to the hosted private portal to both static site sources."""
import argparse
from html import escape
from pathlib import Path
import re
from urllib.parse import urlsplit

START = "<!-- bridgewell-private-portal:start -->"
END = "<!-- bridgewell-private-portal:end -->"
ANCHOR = '<section class="section compact">'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True, help="Bridgewell repository root")
    parser.add_argument("--portal-url", required=True, help="Hosted HTTPS portal origin")
    args = parser.parse_args()
    url = urlsplit(args.portal_url)
    if url.scheme != "https" or not url.hostname or url.username or url.password or url.query or url.fragment or url.path not in ("", "/"):
        parser.error("Provide an HTTPS origin without credentials, path, query or fragment.")
    target = escape(args.portal_url.rstrip("/") + "/", quote=True)
    block = (START + '<div class="wrap"><div class="note"><strong>Secure project submission</strong>'
             '<p>Submit documents to Bridgewell through the private portal.</p>'
             '<a class="btn" href="' + target + '" rel="noreferrer">Open secure portal</a>'
             '</div></div>' + END)
    changes = []
    for rel in ("platform/templates/engagement.html", "docs/client-engagement.html"):
        path = args.repo / rel
        original = path.read_text(encoding="utf-8")
        if START in original and END in original:
            updated = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda m: block, original, count=1, flags=re.S)
        elif ANCHOR in original:
            updated = original.replace(ANCHOR, ANCHOR + block, 1)
        else:
            raise SystemExit("Expected section missing in " + str(path))
        changes.append((path, updated))
    for path, updated in changes:
        path.write_text(updated, encoding="utf-8")
        print("Updated " + str(path))


if __name__ == "__main__":
    main()
