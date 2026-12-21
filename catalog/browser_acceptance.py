"""Optional live browser regression check for Bridgewell's research and client pages.

Install: python -m pip install playwright
         python -m playwright install chromium
Run:     python catalog/browser_acceptance.py
Requires network access to the published GitHub Pages site. Uses fictional
local inputs only; no contact email, submission to a server or file uploads.
"""
from pathlib import Path
import argparse
import json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def run(base):
    data = json.loads((ROOT / "catalog/research_catalog.json").read_text(encoding="utf-8"))
    entries = data["entries"]
    active = sum(e["status"] != "archive" for e in entries)
    archives = len(entries) - active
    evidence = sum(e["discipline"] == "evidence" for e in entries)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for width, height in [(1440, 900), (390, 844), (320, 740)]:
            page = browser.new_page(viewport={"width": width, "height": height})
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(base + "research.html", wait_until="domcontentloaded")
            count = lambda: page.locator("article.card:visible").count()
            assert count() == active, (width, "default")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width, "horizontal overflow")
            page.get_by_role("button", name="Earlier releases").click()
            assert count() == archives
            page.get_by_role("button", name="All releases").click()
            assert count() == len(entries)
            page.locator("#discipline").select_option("evidence")
            assert count() == evidence
            page.locator("#search").fill("race")
            assert count() >= 1
            page.locator("#search").fill("no-matching-release-123")
            assert count() == 0 and page.locator("#empty").is_visible()
            page.locator("#search").fill("")
            page.locator("#discipline").select_option("all")
            page.get_by_role("button", name="Current & supporting").click()
            page.locator("article.card:visible summary").first.click()
            assert page.locator("article.card:visible details[open]").count() == 1
            page.goto(base + "research.html#scope", wait_until="domcontentloaded")
            page.wait_for_url("**/client-platform.html#scope")
            assert page.locator("#scope").is_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width, "client overflow")
            page.locator("#scope-example").click()
            page.locator("#scope-form button[type=submit]").click()
            assert page.locator("#scope-result").inner_text().strip()
            page.goto(base + "client-platform.html#portfolio", wait_until="domcontentloaded")
            assert page.locator("#portfolio").is_visible()
            assert page.locator("#published-research a.directory-link").is_visible()
            assert not errors, errors
            print(f"PASS at {width}px: directory, release filters, search, literature, hash routing, fictional brief, client portfolio")
            page.close()
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/")
    args = parser.parse_args()
    run(args.base_url.rstrip("/") + "/")
