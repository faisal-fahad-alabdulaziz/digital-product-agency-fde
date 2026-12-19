# Intake: reading the user's work from any source

Accept whatever the user has: uploaded Excel/CSV exports, a typed description, pasted WhatsApp/email text, emails and files in connected Outlook/SharePoint/Drive, tasks in ClickUp/Jira/Asana, screenshots, SOPs, previous reports.

1. **List the sources actually read** (file name, sheet, date range, mailbox folder, task list). Read-only. If a connector is not available, ask for an export or paste instead.
2. **Map the work** with `ops/templates/ops-diagnosis.md` section A: actor → trigger → input → rule → decision → handoff → exception → output. Note start/end times, handover points, and where work queues or is repeated.
3. **Expected vs actual:** what should happen per SOP or target, and what the data/description shows.
4. **Separate process problems from measurement problems:** a KPI can look bad because of a definition change, a missing denominator, a filter, a wrong period, or duplicate rows. Check the measurement first.
5. **Validate every data file** with `calculators/validate.py` before computing anything; state rows, period, distinct days, accepted/review/rejected.
6. **Personal data:** keep employee IDs; do not paste names into outputs unless the user needs them for a private coaching note.
7. **Ask at most two questions**, only ones that change the answer; continue with what is available meanwhile.
