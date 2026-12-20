# Contributing

Start from a branch, edit the portable files in workflows/ and run `npm test`. A local n8n export may contain your spreadsheet ID, credential references, pinned lead data and webhook IDs. Remove those before opening a pull request.

Describe the changed CRM fields and the expected effect on existing leads. For changes to scheduling, include the first send time, latest send time and expected next date. Exercise T against an isolated test database. For live checks use your own inbox, leave schedules unpublished and never use production contacts as fixtures.

Keep the MIT attribution and update both setup guides when configuration changes.
