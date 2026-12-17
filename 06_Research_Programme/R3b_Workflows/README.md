# R3b — Supervised workflow orchestration (deterministic pilot)

Independent Bridgewell research, not commissioned or endorsed by ITU. Four fictional structured consultancy briefs map to the existing DELIVERY_MATRIX.md (A1–A5, B1–B4, C1–C4, D1–D3). The workflow generates proposed outputs, owners, acceptance criteria, sequential dependencies and risks. It does not extract unstructured TORs or execute the proposed consulting activities. The sequential dependencies are illustrative planning assumptions.

## Run

Python 3.11+ standard library only. From this directory:

```
python -m unittest -v test_workflow.py
python workflow.py demo --out /path/to/new/private/run
```

Manual local interaction (use a new private database path; replace HASH with the value shown by `show`):

```
python workflow.py create --db local.sqlite --brief demo_brief.json
python workflow.py show --db local.sqlite --job AI-01
python workflow.py review --db local.sqlite --job AI-01 --actor DEMO_REVIEWER --decision APPROVED --hash HASH
python workflow.py release --db local.sqlite --job AI-01
python workflow.py verify --db local.sqlite
```

Keep SQLite files outside the public repository. Only use synthetic information. Reviewer names are caller-supplied, not authenticated identities. Approval binds the draft hash; replayed release returns the existing payload without another state change. Rejected drafts cannot be released. Unknown requirements are rejected. Audit hashes detect tested inconsistencies but do not secure against an owner rewriting the database. No external tool execution, email, network calls or LLM planning. The browser page is a separate in-memory simulation, not a connection to SQLite. No production/security certification.

## Scientific evaluation

The pilot assesses functional control behaviour, not workflow productivity or user experience. Four scripted scenarios include 16 proposed requirements, four blocked premature releases, three local releases, one rejection and 11 committed audit events. The 14 regression tests assess deterministic requirements coverage, approval, rejection, self-review check, stale hashes, idempotency, invalid inputs, and integrity checks. This is not independent human validation. R3a factual review and LLM-driven planning remain separate work. Future work: paired task-level comparison with manual preparation, independent review of deliverable completeness, role-based authentication, adversarial tests and client-specific acceptance. Do not use real participant data without appropriate permissions and ethics assessment.
