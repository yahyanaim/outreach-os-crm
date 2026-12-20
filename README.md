<div align="center">

# outreach-os-crm

**Review-first outreach for n8n and Google Sheets**

Find leads → Review permission → Draft in Gmail → Track replies → Stop on response

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![n8n](https://img.shields.io/badge/n8n-2.x-ea4b71)](workflows)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791)](db/schema.sql)
[![Ollama](https://img.shields.io/badge/Ollama-local-222222)](docs/setup-guide.md)

[Quick start](#quick-start) · [Setup guide](docs/setup-guide.md) · [دليل الاستخدام](docs/guide-ar.md)

</div>

---

## Why this version?

A founder wants to follow up after a demo. A teammate needs to see what happened. The customer may already have replied. A shared sheet records permission, a PostgreSQL claim protects each stage, and the owner reviews the text in Gmail before sending.

This adaptation of [hitb1099/outreach-os](https://github.com/hitb1099/outreach-os/tree/00dfad3b9ed23f4fd651444cf3a14e7d4c93ef64) keeps its scoring rules and changes the email and reply flows to match the Outreach CRM. The original MIT license is included. No personal CRM, tokens or live execution exports are bundled.

## Real use cases

- **Demo requests** — use the specific question from the demo as context. Review the answer before sending it.
- **Small service teams** — record the last contact and next due date in the shared sheet. Stop reminders after a reply.
- **Agency prospect review** — collect candidates with 0. A person verifies the address and permission before approving a draft.

## The full pipeline

```mermaid
flowchart LR
  P[Optional Google Places] --> R[Unapproved rows]
  R --> S[Google Sheets]
  M[Manual entry] --> S
  S --> G{Approved and due?}
  G -->|Yes| DB[(PostgreSQL claim)]
  DB --> L[Ollama or NVIDIA]
  L --> D[Gmail draft]
  D --> H[Human sends]
  H --> B[Thread monitor]
  B -->|Reply| X[Suppress and stop]
  B -->|Sent| S
```

## Included workflows

| File | Run it when | What it does |
|---|---|---|
| [0](workflows/0-places.json) | Optional discovery | Places search, website checks, NVIDIA fit and unapproved CRM rows |
| [A local](workflows/A-local-gmail-drafts.json) | 09:00 | Writes Gmail drafts using Ollama on the host |
| [A NVIDIA](workflows/A-nvidia-gmail-drafts.json) | Alternative to A local | Uses the model selected in Config |
| [B](workflows/B-gmail-monitor.json) | Every 30 minutes | Detects sends and replies, clears pending drafts and records suppression |
| [C](workflows/C-brevo-monitor.json) | Brevo only | Looks for responses in the reply mailbox |
| [D](workflows/D-brevo-auto.json) | Explicit opt-in only | Sends real mail via Brevo without a review step |
| [L](workflows/L-local-writing-check.json) | Manual | Calls the real local model without email or Sheets access |
| [T](workflows/T-offline-check.json) | Manual | Tests scoring and reply logic with fixtures and a real PostgreSQL database |

## Quick start

Extract the AIHubtools archive. Use the [Master Prompt](Outreach-OS-Master-Prompt.md) with the distributed Drive materials. No private repository, npm install or GitHub login is required. Work in the extracted folder. Start Docker Desktop and check for existing installations before running these commands. Use Python 3.9+ with zoneinfo, Node 18+ with npm, Docker Desktop and a private native copy of the workbook. macOS is the tested host.

For a **new** installation, set the IANA time zone and available loopback port before setup. Paste the private Google Sheet URL at the prompt. Setup writes private local files. Import only from the generated build directory after preparing the owner account.

```sh
chmod 644 db/schema.sql
export OUTREACH_TZ=UTC OUTREACH_PORT=5682
printf 'Private Sheet URL: '
read -r SHEET_URL
npm start -- list
npm start -- setup "$SHEET_URL" --model qwen3:8b
npm test
docker compose config --quiet
docker compose up -d
```

For a **repair**, first back up the database, encryption key, workflows and Google Sheet. Follow the repair section of the Master Prompt. Install the updated SQL before replacing any Claim node. Preserve IDs and avoid duplicate schedules. Never copy a fresh .env over an existing installation.

## Cost and credentials

Manual entry, local generation and Gmail drafts avoid a paid search or AI subscription. Google OAuth is required for live access. Places may require billing. NVIDIA and Brevo have separate quotas. Keep 0, C and D off for the local draft route.

## Google Sheets schema

Prefer the complete CRM workbook from Drive. Only if unavailable, import the five [CSV templates](crm/) into separate tabs for the operational subset. Match tab names to file names without the extension. Keep the header row. Fill in Config before approving a lead. Existing Outreach CRM users can keep their workbook.

## Documentation

- [What changed from the three original workflows](docs/changes.md)
- [Google Places setup and scoring](docs/google-places-setup.md)
- [Setup, credentials and a one-contact trial](docs/setup-guide.md)
- [Arabic instructions](docs/guide-ar.md)
- [Contributing](CONTRIBUTING.md)

## Contributing

Run `node scripts/check.mjs` to check all workflow graphs and syntax. Test changes in a disposable CRM. Never commit build files, mailbox data or credentials.

## License

[MIT](LICENSE) · Original outreach-os © 2026 hitb1099
