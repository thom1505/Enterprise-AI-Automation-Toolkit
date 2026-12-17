# Enterprise AI Automation Toolkit

## v0.1 — Knowledge retrieval and human-review baseline

An independent research prototype exploring auditable institutional knowledge and workflow automation. It uses lexical passage retrieval, source identifiers and content hashes, a local SQLite review queue, and event logging. It does not use an LLM, implement semantic retrieval, or deploy agents. No external network calls or API keys are needed. The demonstration policies are entirely fictional, not those of ITU, WASA or any other real organization.

### Run (Python 3.11+, standard library only)

```powershell
py -3.11 -m unittest discover -s tests -v
py -3.11 assistant.py ask "What procurement approvals and quotations are required?"
py -3.11 assistant.py review 1 approve
py -3.11 assistant.py audit
```

Use the actual draft ID printed by `ask` when reviewing. Check the excerpts before approving. Approval records a local status only; no purchase, message or external action is triggered. Low lexical relevance can produce misleading results; absence of matches is not proof of absence of policy.

### Architecture

Document paragraphs -> lexical ranking -> cited excerpts -> pending review -> local decision event.

### Limitations and next steps

Single-user local prototype, no authentication, access enforcement, tamper-resistant logs, production deployment, formal evaluation or generative AI. The SQLite database contains query and evidence text; keep it private. Do not ingest real confidential documents. Next: retrieval evaluation with labeled questions, optional LLM grounded synthesis with refusal/abstention checks and prompt-injection tests, structured agent tool calls, authenticated role-based review and deployment controls. No claim of enterprise production experience is made.

Licensing: no open-source license has been selected yet. Choose a suitable license before inviting reuse or contributions.
