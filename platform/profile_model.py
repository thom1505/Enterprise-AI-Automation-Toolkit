"""Canonical public founder profile and deterministic website/GitHub renderers."""
from pathlib import Path
import html,json,re
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/"platform"; DOC=ROOT/"docs"
PROFILE=P/"profiles/jewel-ali.json"
profile=json.loads(PROFILE.read_text(encoding="utf-8"))
esc=html.escape

def paras(items):
    return "".join(f"<p>{esc(item)}</p>" for item in items)

def replacements():
    p=profile
    return {
        "jewel_name":esc(p["name"]),
        "jewel_role":esc(p["role"]),
        "jewel_organisation":esc(p["organisation"]),
        "jewel_identity":esc(p["identity"]),
        "jewel_headline":esc(p["headline"]),
        "jewel_biography":paras(p["biography"]),
        "jewel_qualification":esc(p["qualification"]),
        "jewel_highlights":"".join(f'<div><strong>{esc(h["value"])}</strong><span>{esc(h["label"])}</span></div>' for h in p["highlights"]),
        "jewel_expertise":"".join(f'<article class="card"><h3>{esc(h["title"])}</h3><p>{esc(h["description"])}</p></article>' for h in p["expertise"]),
        "jewel_leadership":paras(p["leadership_statement"]),
        "jewel_note":esc(p["publication_note"]),
        "jewel_team_profile":f'<article class="card"><h3>{esc(p["name"])}</h3><p class="role">{esc(p["role"])}</p>'+paras(p["executive_profile"])+f'<p class="tiny">{esc(p["qualification"])}</p><a class="text-link" href="jewel-ali.html">View full professional profile</a></article>'
    }

def render_markdown():
    p=profile
    lines=[f'# {p["name"]}', '', f'**{p["role"]}, {p["organisation"]}**', '', p["identity"], '', '[Public website profile](https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/jewel-ali.html)', '', '## Executive profile', '', *[s+'\n' for s in p["executive_profile"]], '## Professional highlights', '', *[f'- **{h["value"]}** — {h["label"]}' for h in p["highlights"]], '', '## Professional biography', '', *[s+'\n' for s in p["biography"]], f'**Education:** {p["qualification"]}', '', '## Areas of expertise', '', *[f'- **{h["title"]}:** {h["description"]}' for h in p["expertise"]], '', '## Personal leadership statement', '', *['> '+s+'\n' for s in p["leadership_statement"]], '## Publication status', '', f'Updated {p["updated"]}. {p["publication_note"]}', '']
    (P/"profiles/Jewel_Ali_Public_Profile.md").write_text("\n".join(lines),encoding="utf-8")

def sync_client_platform():
    """Update only the founder record and corresponding profile-retrieval passages.
    Preserve existing template line endings, other team records and research corpus.
    """
    p=profile
    path=DOC/"client-platform.html"
    text=path.read_bytes().decode("utf-8")
    def load_const(name):
        matches=list(re.finditer(r"^const "+name+r"=(.*?);(?=\r?$)",text,re.M))
        assert len(matches)==1,name
        return matches[0],json.loads(matches[0].group(1))
    m,c=load_const("COMPANY"); _,corpus=load_const("profileCorpus")
    matches=[t for t in c["team"] if t["name"]==p["name"]]
    assert len(matches)==1
    matches[0].update(role=p["role"]+" | International development, strategic advisory & institutional transformation",experience=" ".join(p["executive_profile"]),qualification=p["qualification"],skills=[e["title"] for e in p["expertise"]],profile_url="jewel-ali.html",publication_note="Historical diplomatic accreditation, user-confirmed; supporting documentation not independently reviewed.")
    original="Global Consulting Profile"
    source="Jewel Ali public executive profile ("+p["updated"]+")"
    corpus=[r for r in corpus if not (r[0]==original and r[1]==6) and not r[0].startswith("Jewel Ali public executive profile (")]
    passages=[*p["executive_profile"],"Areas of expertise: "+" ".join(e["title"]+": "+e["description"] for e in p["expertise"]),p["biography"][1]+" "+p["publication_note"],p["qualification"]]
    corpus.extend([[source,i,s] for i,s in enumerate(passages,1)])
    for name,value in [("COMPANY",c),("profileCorpus",corpus)]:
        text,n=re.subn(r"^const "+name+r"=.*?;(?=\r?$)",lambda _:f"const {name}="+json.dumps(value,ensure_ascii=True)+";",text,flags=re.M)
        assert n==1,name
    path.write_bytes(text.encode("utf-8"))
