# Operator guide

## Choose a route

For manual review, use exactly one A workflow with B and keep Config.send_mode at GMAIL_DRAFT. Start with manual lead entry. The local route uses Ollama on the Mac through Docker Desktop’s host.docker.internal. NVIDIA is optional. Do not enable D unless you intend to send real messages automatically.

## Prepare Google Sheets

Convert Outreach CRM.xlsx to a **native Google Sheet** in a private folder. Keep its headings on row 1. The template is not redistributed. For a new sheet use the five tabs below. The other dashboard tabs in the original template are optional.

| Tab | Row 1, in order |
|---|---|
| Leads | lead_id, created_on, name, company, role, email, phone, linkedin, country, source, segment, priority, context, permission_basis, approved, suppressed, status, stage, subject, next_due_at, last_sent_at, draft_id, thread_id, message_id, reply_category, notes |
| Activity | timestamp_utc, lead_id, email, event, stage, detail |
| Suppression | email_or_domain, reason, added_on, added_by, notes |
| Sequence | stage, send_after_days, name, goal, instructions, max_words |
| Config | key, value, description |

Enter one Config key per row. Set send_mode to GMAIL_DRAFT, daily_cap to 1, language to English or your preferred language. Provide sender_name, sender_email, reply_to, product_name, product_pitch and model_id. For local generation set the model via the configuration script. Never put secrets here.

| stage | send_after_days | name | goal | instructions | max_words |
|---|---|---|---|---|---|
| 0 | 0 | Introduction | Explain the reason for writing | Ask one question | 110 |
| 1 | 3 | Reminder | Refer to the prior note | Be brief | 60 |
| 2 | 7 | Example | Offer one specific idea | Use supplied facts | 110 |
| 3 | 14 | Close | End the sequence | Say this is the last note | 70 |

Use numeric stages and ISO timestamps. Do not add totals or footers to the five input tabs. For a domain exclusion use @company.com.

## Connect accounts

1. For a new install run the README commands. For an existing instance apply the verified schema after backup and merge node changes into the existing IDs as described in the Master Prompt. The compose initialization runs only when the volume is first created.
2. Open n8n and create its local owner account. For the bundled stack choose a PostgreSQL credential using host postgres, port 5432, user and database outreach, and PG_PASSWORD from the local .env. Select it in all PostgreSQL nodes. Store .env securely with your backups.
3. In a dedicated Google Cloud project enable Sheets, Drive and Gmail APIs. Configure Google Auth Platform for your own account. For an external app in test mode add your Google account as a test user. Create a Web application OAuth client. Copy the redirect URL displayed by n8n into Authorized redirect URIs exactly. In n8n create Google Sheets OAuth2 and Gmail OAuth2 credentials, enter the client ID and secret locally, sign in and review the requested scopes. Assign credentials to each matching node. External Testing refresh tokens with these scopes expire after seven days. Reconnect each credential and verify a real read. For sustained operation follow the production and verification instructions in the Master Prompt.
4. Verify the sheet ID and tab selection in Read leads. Execute just this read node and inspect the headers. Check Read sequence, Read config and Read suppression. Then run L with a real project URL in Review input. The local HTTP call must return subject and body. L never creates a Gmail draft.
5. Optional services use separate Header Auth credentials. NVIDIA uses Authorization with Bearer followed by a space and the key. Places uses X-Goog-Api-Key with the key. Brevo uses api-key with the key. Check quotas first. Do not share access tokens or screenshots of secrets.

## One-contact check

Use a second mailbox you control. In Leads enter a new unique lead_id, name, email, company, a factual context, permission_basis Own test, approved YES, suppressed NO, status NEW and numeric stage 0. Leave the due date empty. Do not use a DEMO- identifier or example.com. Keep every other row unapproved for the check.

1. Run A manually twice. Confirm one Gmail draft, one DRAFT_CREATED event and DRAFT_READY. Read the text before sending it yourself.
2. Run B after sending. Confirm SENT, stage 1 and next_due_at three days after the first send.
3. Wait for another daily slot and the scheduled due date. In a disposable test only, the owner may move next_due_at into the past for that row after the cap resets. Run A and check the follow-up in the same conversation. Reply from the second inbox and run B. Check the draft is gone, the row is REPLIED and the address appears on Suppression.
4. With an available slot, run A once more to confirm suppression prevents any new draft. Publish only the selected pair after these checks. A runs at 09:00 in the configured workflow time zone and B every 30 minutes. Keep Docker, the host and Ollama running.

## Troubleshooting

- Empty result: check the daily cap, due time, stage, approval, permission, suppression and prior claims. Claim counts today’s events in the configured workflow time zone, including outstanding claims. Both A variants and D call the same volatile PostgreSQL function in db/schema.sql. It serializes claims with a transaction lock. Use one cap, time zone and database across writers. Run python3 scripts/test-cap.py from the package root to verify concurrency.
- A failure after Claim can leave a locked row. Check Gmail, Activity and outreach_events before intervening. Never clear a claim merely to retry a possible send.
- For a controlled offline regression use T with PostgreSQL. It uses test inputs and removes its own temporary records after success. T does not prove OAuth works.
- For Brevo, use only D and C with BREVO_AUTO, a verified sender and a reply_to mailbox watched by C. Check provider logs for bounces. Do not switch modes mid-sequence.
- Back up the PostgreSQL database, local encryption key and Google Sheet separately. The sample Compose file is loopback-only and is unsuitable for direct internet exposure.
