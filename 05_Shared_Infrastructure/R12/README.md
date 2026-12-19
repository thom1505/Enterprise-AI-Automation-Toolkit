# R12 | Digital transformation, DPI and responsible AI assurance

Bridgewell's applied advisory and research toolkit, informed by three distinct course-study references supplied to Bridgewell and selected independently checked public sources. This is **Bridgewell's own evidence checklist and delivery method**, not an official UNDP/ITU assessment, certification, endorsement, legal determination or country readiness ranking. The four demonstration cases and all evidence declarations are fictional. Existing research results (R1–R11) remain unchanged.

## Why this release matters

A useful digital service is not necessarily digital public infrastructure (DPI), and a working model does not establish lawful, inclusive or sustainable delivery. R12 assesses institutional and technical readiness through five connected dimensions: infrastructure, governance, capacity, finance and trust. Explicit scope flags activate safeguards for digital identity, payment, secure data exchange, AI, agentic automation, personal information, consequential decisions and engineering field verification. A DPI flag indicates a **claimed shared foundational capability** requiring classification evidence, not a certification. A stand-alone service can use an external payment or identity capability without itself being DPI.

R12 includes:

- 28 controls with responsible roles, lifecycle stages, source crosswalk, expected evidence and remediation.
- An executable, standard-library Python assessment and replay tool; no networking, external actions or personal data collection.
- Four fictional programme cases covering NGO workflow design, service referral, shared utility/GIS data and emergency payment assistance.
- A public dashboard with case and dimension selection, evidence counts, unresolved blockers and action lists.
- Advisory delivery matrix, executive brief, source register, acceptance and monitoring templates.
- A sourced Trinidad and Tobago AI-readiness context note.

## Reproduce the published examples

From `05_Shared_Infrastructure/R12` (Python 3.10+; no packages required):

```powershell
python -m unittest -v test_assess.py
foreach ($Case in @("NGO","REFERRAL","UTILITY","PAYMENT")) {
    python assess.py verify --case "examples/$Case.json" --result "results/$Case.json"
    if ($LASTEXITCODE -ne 0) { throw "Replay failed: $Case" }
}
```

For a private assessment, create a directory outside the public repository. Copy `examples/scope_template.json` into that directory and replace each Boolean with a reviewed scope decision. Do not leave flags false simply to avoid evidence requirements. Discuss scope with the responsible institution and affected groups. Example PowerShell:

```powershell
$Run = Join-Path $HOME ("Documents\Bridgewell_Private_Assessment_" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $Run | Out-Null
Copy-Item examples/scope_template.json "$Run/scope.json"
# Review every flag in scope.json before continuing.
python assess.py init --id CASE01 --title "Private service assessment" --mode client_candidate --scope "$Run/scope.json" --out "$Run/case.json"
# Edit only assessment records: status, evidence_ref, reviewer_role, note.
# Do not put personal data, secrets, credentials or confidential records in a public Git repository.
python assess.py score --case "$Run/case.json" --out "$Run/result.json"
python assess.py verify --case "$Run/case.json" --result "$Run/result.json"
```

## Meaning of the output

Unknown is missing/unestablished evidence, not failure or zero readiness. Gap is a declared deficiency; documented and tested require a reference and reviewer role. Discovery/design controls require documented evidence; validation/handover controls require declared tested evidence. These are **Bridgewell design choices**, not externally calibrated thresholds. Counts are item counts, not equally weighted national maturity scores. An evidenced control can be false or ineffective: the engine only checks structure and declarations, not the evidence's truth. It cannot check identity, authority, law, site accessibility, security, clinical suitability, fiscal affordability, physical conditions or an actual third-party signature.

The result is BLOCKED_KNOWN_GAP if a blocking control has a known gap, EVIDENCE_INCOMPLETE if other blocking requirements are incomplete, otherwise HUMAN_REVIEW_REQUIRED. Optional ecosystem work remains visible. The engine never authorizes deployment, release or procurement. Invalid scope and missing/extra applicable records are rejected; known gaps and absent evidence are retained. No selected scope is independently authenticated. A reviewer must inspect scope selection, primary records, test methods, applicability and legal obligations, assess risk and recommend or reject a bounded pilot.

See [delivery method](DELIVERY_METHOD.md), [source register](SOURCE_REGISTER.md), [Trinidad and Tobago context](TRINIDAD_TOBAGO_CONTEXT.md), [acceptance and indicators](ACCEPTANCE_AND_MONITORING.md), and [brief template](EXECUTIVE_BRIEF.md).
