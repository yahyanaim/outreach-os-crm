# What changed from Outreach OS

| Upstream file | Here | Behavior |
|---|---|---|
| 01 lead search | 0 | Adds the search form and maps modern Places fields into the upstream scoring code. Stores unapproved candidates in the CRM. |
| 02 email automation | A local or A NVIDIA | Replaces the banner pipeline with structured plain-text drafts, a permission gate and a PostgreSQL claim. |
| 03 reply tracker | B | Checks Gmail threads every 30 minutes. A handles later stages on days 3, 7 and 14 with a two-day minimum after a late send. |
| Optional delivery | D and C | Separates Brevo automatic delivery from the default draft route. |
| Diagnostics | L and T | L calls Ollama. T uses sample provider responses and checks PostgreSQL. Neither proves access to Google. |

## Where data goes

Google Cloud identifies the application and manages API access. The editor and database run in Docker. A local passes the prompt and selected lead facts to Ollama on the Mac. A NVIDIA sends those facts to NVIDIA instead. Google stores the sheet and mailbox. Keep OAuth secrets in the n8n credential store. Never upload them here.

## Example

A customer asks how to share callbacks. Add their request as context, approve the row and run A. Review the resulting draft in Gmail. Once you send it, B records the date and schedules the reminder. A reply before the next stage stops the sequence.

The repository contains portable workflows and blank input templates. It does not contain personal spreadsheets, local execution logs, database backups or account credentials. The original implementation is linked from the README.
