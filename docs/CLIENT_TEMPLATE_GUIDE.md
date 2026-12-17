# Bridgewell Advisory — client portal template demonstrator

## Purpose
Use Bridgewell Advisory as a reference implementation of a company-facing digital portal. The public site (`docs/index.html`) is a self-contained, responsive HTML/CSS/JavaScript demonstrator and requires no API key or external service. The existing Python research dashboard remains separate and unchanged.

## Implemented in the public version
- Company profile, three consulting service areas, four first-engagement options, and three specialist profiles.
- Assignment scoping form and local JSON brief download; contact opens a mail client without sending form data.
- Configurable company preview and JSON export of selected modules.
- Two separate knowledge bases: adapted public profile excerpts with page references, and fictional institutional policies with paragraph references.
- Lexical retrieval, draft approval/rejection, in-memory UTC audit events and downloadable audit JSON.
- Technical research portfolio and existing fixed v0.2 Python benchmark metrics.

## Adapting for another client
The HTML contains a structured `COMPANY` object for the public profile, services, team and portfolio; `profileCorpus` for approved public knowledge excerpts; and `modules` for the configuration preview. Replace these with authorized client data, revise branding and all hard-coded Bridgewell contacts, descriptions, links and benchmark/research evidence before any reuse. The preview/export is a proposed specification, not a full automated rebranding or deployment tool. No open-source license has yet been selected; agree rights before distributing derivative client solutions.

## Governance
Use fictional inputs in the public demo. No server database, authentication or production integrations are provided. Browser session records reset on refresh; they are not tamper-resistant. No claims of generative AI, autonomous agents, measured client productivity or production security. The profile text is adapted from Bridgewell Advisory Global Consulting Profile, 26 October 2026, pp. 2–9. The three technical research links are publicly documented; prior professional work is attributed to its author/employer and is not presented as a Bridgewell client contract.

## Proposed client delivery process
1. Scope the decision, audience, workflow and evidence; agree success metrics.
2. Confirm data rights, retention, consent, information-security controls and integration needs.
3. Configure approved company information and process templates; develop authorized backend services and role-based access.
4. Test task completion, accessibility, security, retrieval accuracy, human review and integration boundaries.
5. Agree hosting, maintenance, training, cost and acceptance before deployment.
