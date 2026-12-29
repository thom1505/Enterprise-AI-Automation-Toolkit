# Bridgewell private project portal

A self-hosted intake and staff review service for Bridgewell. The public GitHub Pages site can link to it after deployment. The service stores submitted originals, extracted text and project records on its own private data volume. It does not send email or use an external AI service.

## Included

- Public project enquiry form with consent, reference number and up to three supporting documents.
- PDF, DOCX, XLSX, UTF-8 CSV and TXT text extraction. Scanned PDFs have no OCR. Encrypted files, macros and legacy DOC/XLS are unsupported. Spreadsheet values are read without executing formulas. Extraction is limited to 100 PDF pages and 100,000 characters per document.
- Private staff sign-in using a configured OpenID Connect provider. Only explicitly allowed subject IDs for the configured issuer can access records. All approved staff can view all project records.
- Search over organization names, descriptions and extracted text, authenticated downloads, audit events, deletion and a retention command.
- ClamAV scanning before acceptance, file size and signature checks, bounded parsing in a subprocess, upload rate and concurrency limits, CSRF checks, revocable staff sessions and security headers.

This is a single-instance implementation. It has automated tests, but has not undergone an independent security assessment or production deployment. Do not use real client data until the checks below are complete.

## Deployment requirements

Use a dedicated Linux host or equivalent managed infrastructure with Docker Compose, a DNS name, inbound ports 80 and 443, an OIDC provider and an encrypted disk. The Caddy proxy obtains HTTPS certificates for the configured host. The portal and ClamAV ports are not published. Size memory for ClamAV signatures and concurrent requests. The scanner needs outbound access to update signatures.

1. Set up a confidential OIDC web client at your identity provider. Register the exact callback URL `https://YOUR_HOST/auth/callback`. Configure the provider to require MFA for staff. Obtain each approved user's stable `sub` for this issuer from your identity administrator. Do not use email addresses as subject IDs.
2. Copy `.env.example` to `.env`. Set `PORTAL_HOST` to your domain without a scheme, and `PUBLIC_ORIGIN` to its matching HTTPS origin without a trailing slash. Set `OIDC_ISSUER` to the provider's HTTPS issuer, and fill in client ID, client secret and comma-separated staff subject IDs. Generate a fresh session secret, for example with `python3 -c 'import secrets; print(secrets.token_urlsafe(48))'`. Keep the .env file restricted and out of Git.
3. Provision a dedicated directory on an encrypted disk for the data. Set `PORTAL_DATA_PATH` in .env to its absolute path. Give UID 10001 ownership and mode 0700. Use a dedicated directory, never an existing shared directory. The secure Compose override mounts it at /data.
4. Start the service from this directory.

```sh
docker compose --env-file .env -f compose.yaml -f compose.secure.yaml up --build -d
docker compose --env-file .env -f compose.yaml -f compose.secure.yaml ps
```

ClamAV may take time to download signatures. Uploads fail closed while scanning is unavailable. Confirm scanner health and signature freshness before accepting submissions. Only use the base compose file alone for disposable testing because its named data volume does not ensure encryption.

## Acceptance checks before use

- Open the HTTPS origin. Submit a synthetic PDF or text file, save the reference, sign in as an allowed staff member, search for the text, and download the original.
- Confirm an unapproved identity is denied and an unsigned request cannot fetch a document. Check logout and removal from the subject allowlist.
- Verify TLS, private network exposure, storage encryption, backups and restore. Confirm a scanner outage rejects submissions. Have a qualified reviewer assess authentication, upload handling and infrastructure security.
- Decide and publish your privacy notice, retention periods, access responsibilities and incident response process. This form does not establish legal compliance. Restrict access to the host, secrets, volume and backups. Avoid sensitive personal data until these controls are approved.
- Configure external monitoring, rate limiting at the edge and request timeouts. The built-in limiter is in-memory and is intended for one app worker. Do not scale horizontally without replacing it and the SQLite storage design.
- Consider an isolated extraction service for higher-risk workloads. The current subprocess has CPU and memory limits on Linux and runs in the application container. Malware scanning cannot guarantee safety.

## Link the public site

After the portal is live, run the following from the Bridgewell repository root with the actual HTTPS origin. This updates the public engagement page and its generator template. Review and commit the two changes through your normal Git workflow.

```sh
python3 bridgewell-portal/link_site.py --repo . --portal-url https://YOUR_HOST
```

The link opens the hosted portal. Files never pass through GitHub Pages. No cross-origin browser access or public storage bucket is required.

## Operations

Each accepted project has an ID. Documents are stored under random IDs in the private volume, with extracted text in the private SQLite database. Staff sessions expire after 30 minutes. Logout revokes the local session. Remove a subject from the allowlist and restart the app to revoke that person's access. All staff share the same access level.

For retention, first review the count. Apply only after choosing an approved period and reviewing the consequences for backups.

```sh
docker compose -f compose.yaml -f compose.secure.yaml exec portal python -m portal.retention --days 90
docker compose -f compose.yaml -f compose.secure.yaml exec portal python -m portal.retention --days 90 --apply
```

Back up the database and files together with an encrypted, access-controlled snapshot. Stop the portal before taking a filesystem copy, or use a consistent snapshot procedure that accounts for SQLite WAL. Test restores. Deletion does not erase backups or guarantee physical erasure. A crash can leave orphan files in staging or projects; reconcile against the database during maintenance.

## Tests

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Tests exercise intake, extraction, access checks, download, deletion, CSRF, rate/size limits and the ClamAV streaming protocol using a local test server. Identity and malware verdicts are simulated in application tests. Real provider login, Docker networking, certificate issuance and live ClamAV signatures require deployment testing.

## Technical references

- Authlib Starlette integration https://docs.authlib.org/en/v1.7.0/oauth2/client/web/starlette.html
- ClamAV daemon protocol https://docs.clamav.net/manual/Usage/ClamdProtocol.html
