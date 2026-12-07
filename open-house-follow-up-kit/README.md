# Open House Follow-Up Kit

Turn an open-house sign-in sheet into a 10-week follow-up plan — offline, with no API key, no server, and no dependencies. Visitor data never leaves your machine.

Most open houses do not fail on the day. Buyers search for weeks, and the sale goes to the agent who follows up. This kit makes that follow-up systematic.

## What it does
- Reads a sign-in CSV and removes duplicates
- Respects consent and opt-out flags (no consent, no follow-up)
- Builds a 10-week plan: same-day message, day-2 next step, then one update a week
- Writes ready-to-edit draft messages
- Flags fair-housing risky wording (a checklist only, not legal advice)
- Exports calendar reminders (.ics) and a CRM-ready CSV

## Setup
Requires Python 3.9+. Nothing to install.

```bash
git clone https://github.com/tahamedulcs50/open-house-follow-up-kit.git
cd open-house-follow-up-kit
python3 scripts/followup.py examples/signins.csv --date 2026-12-07 --out output
```

## Input format
CSV with columns: `name,email,phone,property,consent,notes`
Consent values: `yes` to follow up, `no` for opt-out. Blank consent is treated as no permission.

## Example output
```
4 contacts, 24 follow-ups planned, 0 lint flags -> output/
```
Output folder contains `follow-up-plan.csv`, `drafts.txt`, `reminders.ics`, and `crm-export.csv`.

## Use as an agent skill
Copy this folder into your agent skills directory (for example `.claude/skills/open-house-follow-up/`) and ask your agent to process a sign-in sheet. See SKILL.md.

## Tests
```bash
python3 -m pytest tests/ -q
```

## Privacy
Everything runs locally. Sign-in data contains personal information — keep it on your own machine and follow your local privacy and anti-spam laws.

## License
MIT. See LICENSE.
