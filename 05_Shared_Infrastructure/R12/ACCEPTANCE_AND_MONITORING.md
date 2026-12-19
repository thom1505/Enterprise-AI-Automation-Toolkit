# Acceptance tests and monitoring specifications

Non-exhaustive proposed test plan. Customize the scope, thresholds, methods, sample size, date, population, risk tolerance, applicable law and responsible reviewer *before* a real test. Use synthetic or appropriately protected data; do not publish confidential evidence. No measured client outcomes are claimed.

| Capability | Test evidence and acceptance condition | Indicator (explicit denominator) |
|---|---|---|
| Inclusive service | Representative users attempt complete service on low-bandwidth/mobile/assisted channels, including accessibility needs; failures investigated | Successful completions / initiated eligible attempts; report missing and excluded attempts |
| Identity | Failed verification offers secure assisted alternative and correction, not automatic loss of service; authentication is separate from authorisation | Failed verifications resolved / failed verifications with follow-up |
| Payment | Synthetic failed/duplicate settlement transactions reconcile to ledger; exception route available | Resolved failures / recorded failed transactions; duplicates and unresolved cases |
| Exchange | Second authorized client uses documented interface, least necessary fields, provenance and logging; simulate offline source and invalid record | Successfully reconciled exchanges / authorized attempted exchanges |
| Privacy and security | Approved data purpose and minimum fields; role segregation, access revocation and simulated incident escalation confirmed | Unauthorized-access tests blocked / attempted authorized test scenarios; incident remediation time |
| Meaningful review | Human reviewer has time, authority, information and alternate action; user may challenge and correct | Resolved appeals / appeals received within stated cohort; report pending and excluded |
| AI and automation | Independent held-out test, simple comparator, grounded verification and disparity where permitted; prompt injection, disallowed actions, premature release and sensitive-data tests | Error and abstention with denominators; unauthorized actions blocked / attempted test cases; no client harm assumed absent data |
| Recovery/exit | Restore a test environment from documentation; export/reimport representative records; revoke vendor or operator privileges; recovery against agreed objectives | Completed recovery drills / scheduled drills; restoration time, lost-data interval |
| Engineering/GIS | Source coordinate and time provenance, field/survey checks and model limits reviewed by qualified professional | Verified records / sampled records; validation discrepancies; no design approval if field evidence absent |
| Sustainable scale | Confirm cost, recurrent funding, ownership, training, independent evaluation and monitoring before expansion | Cost per successful service transaction; maintenance/training commitments funded / required cost; unmet milestones |

For each indicator record unit, baseline, target and justification, scheduled and observed denominator, missingness, period, affected groups, collection method, accountable owner and review frequency. Do not infer disability, geographic, gender or other subgroup equity from national averages. A missing denominator makes a rate unavailable. Do not treat the count of completed checklist items as an impact measure.

## Procurement acceptance requirements

Specify interface and data schema documentation, portability and re-import, licence and intellectual property responsibilities, key and administrative control, incident notification, independent testing/audit access, service levels and continuity, knowledge transfer, change control, export formats, exit assistance and ongoing costs. Validate the contract language with legal/procurement specialists. Demonstrate requirements with an independently restored test environment and a representative integration; do not assume open-source code or standards alone eliminate dependency.
