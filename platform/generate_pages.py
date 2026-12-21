"""Render consistent static user-facing pages from component content, no dependencies."""
from pathlib import Path
import html,json
from profile_model import replacements,render_markdown,sync_client_platform
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/"platform"; DOC=ROOT/"docs"
data=json.loads((DOC/"assets/intelligence.json").read_text())
summary=data["summary"]
repo="https://github.com/thom1505/Enterprise-AI-Automation-Toolkit"
nav=[("index.html","Home"),("index.html#services","Services"),("development-intelligence.html","Intelligence"),("research.html","Research"),("index.html#team","Team"),("governance.html","Governance"),("client-engagement.html","Start a project")]
def shell(page,title,description,body,script=""):
    links="".join(f'<a href="{href}"'+(' aria-current="page"' if href==page else '')+(' class="btn small"' if href=="client-engagement.html" else '')+f'>{label}</a>' for href,label in nav)
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{html.escape(description,quote=True)}"><title>{html.escape(title)} | Bridgewell Advisory</title><link rel="stylesheet" href="assets/bridgewell.css"><script src="assets/bridgewell.js" defer></script>{script}</head><body>
<a class="skip" href="#main">Skip to main content</a>
<header class="topbar"><div class="wrap header-inner"><a class="brand" href="index.html"><img src="assets/bridgewell-logo.png" width="51" height="51" alt=""><span><span class="brand-name">BRIDGEWELL ADVISORY</span><span class="brand-sub">From insight to impact</span></span></a><button class="nav-toggle" aria-controls="main-nav" aria-expanded="false" type="button">Menu</button><nav class="main-nav" id="main-nav" aria-label="Main navigation">{links}</nav></div></header>
<main id="main">{body}</main>
<footer class="footer"><div class="wrap"><div class="foot-grid"><div><h3>Bridgewell Advisory Ltd</h3><p>Caribbean development intelligence, engineering, data science and strategic advisory services.</p><a href="mailto:bridgewelladvisory@gmail.com">bridgewelladvisory@gmail.com</a></div><div><h3>Explore</h3><ul><li><a href="development-intelligence.html">Development intelligence</a></li><li><a href="research.html">Research &amp; publications</a></li><li><a href="client-engagement.html">Project scoping</a></li></ul></div><div><h3>Integrity &amp; transparency</h3><ul><li><a href="governance.html">Evidence and governance</a></li><li><a href="{repo}">GitHub repository</a></li><li><a href="client-platform.html">Technical demonstrator</a></li></ul></div></div><p class="fine">© 2026 Bridgewell Advisory Ltd · Independent consultancy and research · No donor affiliation or certification implied.</p></div></footer>
</body></html>'''
def render(name,title,desc,f,script=""):
    body=(P/"templates"/f).read_text(encoding="utf-8")
    for k,v in summary.items():body=body.replace("{{"+k+"}}",str(v))
    for k,v in replacements().items():body=body.replace("{{"+k+"}}",v)
    assert "{{jewel_" not in body
    (DOC/name).write_text(shell(name,title,desc,body,script),encoding="utf-8")
render("index.html","Development intelligence & consultancy","Caribbean development intelligence, engineering and strategic advisory. Explore official sources, country diagnostics and research.", "home.html")
render("development-intelligence.html","Development intelligence","Search the source register, compare Caribbean evidence, examine donor policy and procurement notices.","intelligence.html",'<script src="assets/intelligence.js" defer></script>')
render("client-engagement.html","Scope a project","Prepare a local project brief, select file references, and contact Bridgewell to discuss secure engagement.","engagement.html",'<script src="assets/engagement.js" defer></script>')
render("governance.html","Quality assurance & governance","Bridgewell's public evidence standards, validation controls and review status.","governance.html")

render("jewel-ali.html","Jewel Ali — Founder & Lead Consultant","Jewel Ali’s public executive biography, areas of expertise, professional highlights and leadership statement.","jewel-ali.html")
render_markdown()
sync_client_platform()
