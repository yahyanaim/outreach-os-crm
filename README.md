<div align="center">

# outreach-os-crm

**Review-first outreach for n8n and Google Sheets**

Find leads → Review permission → Draft in Gmail → Track replies → Stop on response

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![n8n](https://img.shields.io/badge/n8n-2.x-ea4b71)](workflows)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791)](db/schema.sql)
[![Ollama](https://img.shields.io/badge/Ollama-local-222222)](#cost-and-credentials)

[Quick start](#quick-start) · [OpenStreetMap](#openstreetmap-in-morocco) · [Credentials](#cost-and-credentials) · [Google Sheets](#google-sheets-schema)

</div>

---

## Why this version?

A founder wants to follow up after a demo. A teammate needs to see what happened. The customer may already have replied. A shared sheet records permission, a PostgreSQL claim protects each stage, and the owner reviews the text in Gmail before sending.

This adaptation of [hitb1099/outreach-os](https://github.com/hitb1099/outreach-os/tree/00dfad3b9ed23f4fd651444cf3a14e7d4c93ef64) keeps the original Google Places scoring rules and changes the email and reply flows to match the Outreach CRM. The original MIT license is included. No personal CRM, tokens or live execution exports are bundled.

## Real use cases

- **Demo requests** — use the specific question from the demo as context. Review the answer before sending it.
- **Small service teams** — record the last contact and next due date in the shared sheet. Stop reminders after a reply.
- **Agency prospect review** — collect candidates with 0. A person verifies the address and permission before approving a draft.

## The full pipeline

```mermaid
flowchart LR
  O[Local OpenStreetMap Morocco] --> R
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
| [0 · OpenStreetMap](osm/0-places.json) | Manual, Morocco | Local search, website checks, NVIDIA fit for email matches and review-only rows for phone contacts |
| [0 · Google Places](workflows/0-places.json) | Manual, alternative | Places search, website checks, NVIDIA fit and unapproved CRM rows |
| [A local](workflows/A-local-gmail-drafts.json) | 09:00 | Writes Gmail drafts using Ollama on the host |
| [A NVIDIA](workflows/A-nvidia-gmail-drafts.json) | Alternative to A local | Uses the model selected in Config |
| [B](workflows/B-gmail-monitor.json) | Every 30 minutes | Detects sends and replies, clears pending drafts and records suppression |
| [C](workflows/C-brevo-monitor.json) | Brevo only | Looks for responses in the reply mailbox |
| [D](workflows/D-brevo-auto.json) | Explicit opt-in only | Sends real mail via Brevo without a review step |
| [L](workflows/L-local-writing-check.json) | Manual | Calls the real local model without email or Sheets access |
| [T](workflows/T-offline-check.json) | Manual | Tests scoring and reply logic with fixtures and a real PostgreSQL database |

## Quick start

Run these commands from the repository root. Start Docker Desktop and check for existing installations before running these commands. Use Python 3.9+ with zoneinfo, Node 18+ with npm, Docker Desktop and a private native copy of the workbook. macOS is the tested host.

For a **new** installation, set the IANA time zone and available loopback port before setup. Paste the private Google Sheet URL at the prompt. Setup writes private local files. Import only from the generated build directory after preparing the owner account.

```sh
chmod 644 db/schema.sql
export OUTREACH_TZ=UTC OUTREACH_PORT=5682
printf 'Private Sheet URL: '
read -r SHEET_URL
npm start -- list
npm start -- setup "$SHEET_URL" --model qwen3:8b --discovery osm
npm test
docker compose config --quiet
docker compose up -d
```

This example selects Morocco discovery. For Google Places, use `--discovery places` (the CLI default). Repeat your selection whenever you regenerate the imports. Both options write `build/0-places.json`. Import only one version of workflow 0, or skip it for manual entry.

For a **repair**, first back up the database, encryption key, workflows and Google Sheet. Install the updated SQL before replacing any Claim node. Preserve IDs and avoid duplicate schedules. Never copy a fresh .env over an existing installation.

## OpenStreetMap in Morocco

Search a local [Geofabrik Morocco extract](https://download.geofabrik.de/africa/morocco.html) in PostgreSQL without a Maps key or Maps billing. The search covers roughly 10 km around a city centre. Coverage varies and results can cross municipal boundaries. Google ratings and review counts are unavailable.

After the fresh setup above, wait for PostgreSQL to become healthy. Run the following from the repository root on macOS. The download and extraction need internet access, disk space and a compatible Python wheel for osmium. The loader replaces the two local lookup tables in `outreach_osm` on each refresh. Back them up first on an existing installation.

```sh
(
set -eu
export STACK_DIR="$PWD"
OSM_DIR="$(mktemp -d)"
export OSM_DIR
cd "$OSM_DIR"
python3 -m venv env
env/bin/python -m pip install --only-binary=:all: osmium==4.4.0
base=https://download.geofabrik.de/africa/morocco/morocco-latest.osm.pbf
curl -fLsS --retry 2 "$base" -o ma.pbf
curl -fLsS --retry 2 "$base.md5" -o ma.md5
test "$(md5 -q ma.pbf)" = "$(awk 'NR==1{print $1}' ma.md5)"
env/bin/python "$STACK_DIR/osm/extract.py"
sh "$STACK_DIR/osm/load.sh"
cd "$STACK_DIR"
docker compose exec -T postgres psql -X -U outreach -d outreach -c 'SELECT count(*) FROM outreach_osm.poi'
)
```

1. Check that workflow 0 contains **Search OpenStreetMap**. Bind the PostgreSQL nodes to the same database, Sheets to the private CRM and **Ask NVIDIA** to the NVIDIA credential. Discovery uses NVIDIA for email matches even when Ollama writes drafts.
2. Keep the workflow unpublished. Run it manually with **Business** set to `dentist`, **City** to `Casablanca` and **Limit** to `3`. This writes real CRM rows. Use a disposable sheet and database for testing.
3. Check **Leads** for source `OpenStreetMap`, status `NEW` and `approved=NO`. Previously claimed locations are skipped. A phone-only result stays in review. Verify the address and permission before drafting any email.

Refresh manually by repeating the extract and load step. Keep the attribution in CRM notes. Data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), licensed under ODbL. Check share-alike obligations before redistributing derived data.

## Cost and credentials

Manual entry, local generation and Gmail drafts avoid a paid search or AI subscription. Google OAuth is required for live access. Places may require billing. NVIDIA and Brevo have separate quotas. Keep 0, C and D off for the local draft route.

## Google Sheets schema

Use a private Google Sheets copy of the CRM workbook supplied separately on Google Drive. Preserve the tab names and column headers. Fill in Config before approving a lead. Existing Outreach CRM users can keep their workbook.

## Contributing

See [Contributing](CONTRIBUTING.md). Run `node scripts/check.mjs` to check all workflow graphs and syntax. Test changes in a disposable CRM. Never commit build files, mailbox data or credentials.

## License

[MIT](LICENSE) · Original outreach-os © 2026 hitb1099
