---
name: open-house-follow-up
description: Turn open-house sign-in sheets into a 10-week follow-up plan with drafts, reminders, and CRM export. Use when a realtor shares open-house sign-ins or asks how to follow up with visitors.
---

# Open House Follow-Up

## Workflow
1. Ask for the sign-in CSV (name, email, phone, property, consent, notes). Never invent contacts.
2. Only follow up with visitors who gave consent. Respect every opt-out.
3. Run: `python3 scripts/followup.py signins.csv --date YYYY-MM-DD --out output`
4. Review `output/follow-up-plan.csv` and `output/drafts.txt` with the realtor before anything is sent.
5. Import `output/reminders.ics` into a calendar and `output/crm-export.csv` into any CRM.

## Rules
- Same-day message within the hour, one question that evening, a real next step by day 2, then one relevant update a week for 10 weeks.
- Personalize drafts; never send automatically.
- The fair-housing word lint is a checklist, not legal advice. Flag risky wording and suggest neutral alternatives.
- Visitor data stays local. Do not upload sign-in sheets to third-party services.
