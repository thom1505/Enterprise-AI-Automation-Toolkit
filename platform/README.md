# P01 — Integrated Bridgewell public platform

[Public website](https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/) · [Development intelligence](https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/development-intelligence.html) · [Research directory](https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/research.html) · [Client engagement](https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/client-engagement.html) · [Governance](https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/governance.html)

## Scope and evidence snapshot

21 December 2026. P01 is an interface and evidence integration release, not a new empirical research study. It preserves all earlier dashboard URLs and research data. The existing directory moves from `docs/index.html` to `docs/research.html`; legacy root fragments are routed to the existing research or demonstrator page.

The integrated metadata snapshot imports R13 sources and document worklist, R14 diagnostic matrix, R13 frozen WDI internet-use observations and report screening, E01 macro and source registry, E02 historical fiscal source tables, E03 source and financing records, plus `supplemental_sources.json`, `alignment.json` and `opportunities.json`. The previously published input release is recorded as **83d11e4cb414c3f39864eca0fd899ba0f72ea149**.

- Country + exact URL deduplication preserves registry identifiers and historical check dates as provenance. Source links are discovery/publication references, not downloaded full texts, and publication rights vary. Registry check dates come from original records or new web research; not every earlier URL was rechecked in P01. Fragments are retained.
- Country diagnostics are the **frozen R13/R14 screening**; newly located links do not retroactively upgrade a country dimension. Missing survey indicators remain missing. Screened dimensions and document counts are coverage diagnostics only; do not rank countries on these counts.
- Regional internet comparison is 2024 WDI/ITU data as archived by R13/R14, an unweighted observed-country comparison. Other macro and report indicators are displayed separately with their period and source. No pooled fiscal, social or project indicators.
- Policy crosswalks are explicitly analyst-proposed interpretations, not a donor endorsement, eligibility decision, or funding recommendation. Read the original documents and verify current policy.
- Seven manually checked procurement notices are a dated CDB sample. Deadline dates are taken from the linked notices, not automatically updated. Exact deadline/time/eligibility/TOR remain publisher-controlled. Financing project approval amounts are not procurement opportunities or disbursements. No eligibility or ranking claims.
- The engagement interface supports a browser-local **registration draft** and lists optional selected document names/sizes. It does not read file contents, send them, save them, create an account or transmit a message. It has no backend, database, credentials or live AI. The local JSON/text exports include selected metadata only. Obtain approval for secure exchange through a separate process. No fictional headshots or client outcomes.
- Text profiles are based on the previously published public consulting profile. Approved photos will be added later. Prior experience is not presented as a Bridgewell contract.

## Build and checks

From repository root:

```sh
python platform/build.py
python platform/generate_pages.py
python platform/validate.py
python catalog/validate_catalog.py
node platform/test_ui.js
```

Optional browser acceptance on a local HTTP server (Python Playwright/Chromium required):

```sh
python -m pip install playwright
python -m playwright install chromium
python platform/browser_acceptance.py
```

A GitHub Actions workflow is supplied for reproducibility and automated tests. The public pages use only local CSS, JavaScript and JSON; no tracking pixels or external AI dependencies. The static validations check references, payload parity, page generation and routes. Browser checks test viewport overflow and representative interactions. They do not establish accessibility compliance, penetration-test success, source accuracy, legal compliance, production registration or independent scientific validation.

## Production roadmap

Secure identity and role-based authorization; private file storage; upload malware/type/size controls; retention and access policies; approved document extraction and search; scoped human-review and access logs; independent scientific review; monitored data updates; approved team photographs; client project tracking and review. These require stakeholder acceptance, appropriate hosting, and data protection/security assessment before handling confidential client information.

## Public founder profile

The user-approved public Jewel Ali biography is maintained in `profiles/jewel-ali.json`. The generator updates the dedicated website profile, homepage team card, public client demonstrator founder record and retrieval excerpts, and `profiles/Jewel_Ali_Public_Profile.md`. The historical accreditation is user-confirmed, not independently verified. No diplomatic ID details or private CV material are included.
