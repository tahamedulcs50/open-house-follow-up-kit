#!/usr/bin/env python3
"""Open House Follow-Up Kit: turn a sign-in CSV into a 10-week follow-up plan.

Zero dependencies. Runs offline; visitor data never leaves your machine.
"""
import argparse, csv, re, sys
from datetime import date, timedelta
from pathlib import Path

# Fair-housing word lint: a simple checklist of phrases that can signal
# discriminatory preference. This is NOT legal advice.
LINT_WORDS = ["no kids", "no children", "adults only", "perfect for singles",
    "perfect for couples", "christian", "muslim", "jewish", "white neighborhood",
    "safe neighborhood", "good schools for your kids", "no wheelchairs",
    "able-bodied", "young professionals only", "empty nesters only"]

TEMPLATES = {
 "same_day": "Hi {first}, thanks for visiting {property} today. What did you think of the home?",
 "day2": "Hi {first}, following up on {property}. Would a private second viewing help you decide?",
 "weekly": "Hi {first}, a quick update on {property} and similar homes nearby. Want me to send details?",
}

def lint(text):
    low = text.lower()
    return [w for w in LINT_WORDS if w in low]

def read_signins(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def normalize(row):
    get = lambda *keys: next((str(row.get(k) or "").strip() for k in keys if row.get(k)), "")
    consent_raw = get("consent", "opt_in", "permission").lower()
    return {
        "name": get("name", "full_name"),
        "email": get("email").lower(),
        "phone": re.sub(r"[^0-9+]", "", get("phone")),
        "property": get("property", "address", "listing") or "the open house",
        "notes": get("notes", "note"),
        "consent": consent_raw in ("yes", "y", "true", "1", "opted in"),
        "opt_out": consent_raw in ("no", "n", "false", "0", "opted out", "unsubscribe"),
    }

def dedupe(contacts):
    seen, out = set(), []
    for c in contacts:
        key = c["email"] or c["phone"] or c["name"].lower()
        if key and key not in seen:
            seen.add(key); out.append(c)
    return out

def plan_dates(start):
    dates = [("same_day", start), ("day2", start + timedelta(days=2))]
    dates += [("weekly", start + timedelta(weeks=w)) for w in range(1, 11)]
    return dates

def build(contacts, start):
    rows = []
    for c in contacts:
        if c["opt_out"] or not c["consent"]:
            continue
        first = (c["name"].split() or ["there"])[0]
        for step, when in plan_dates(start):
            msg = TEMPLATES[step].format(first=first, property=c["property"])
            rows.append({**c, "step": step, "date": when.isoformat(),
                         "message": msg, "lint_flags": ";".join(lint(msg + " " + c["notes"]))})
    return rows

def write_outputs(contacts, rows, outdir):
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    with open(outdir / "crm-export.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["name","email","phone","property","consent","opt_out","notes"])
        w.writeheader()
        for c in contacts: w.writerow({k: c[k] for k in w.fieldnames})
    with open(outdir / "follow-up-plan.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["date","step","name","email","phone","property","message","lint_flags"])
        w.writeheader()
        for r in rows: w.writerow({k: r[k] for k in w.fieldnames})
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//open-house-follow-up-kit//EN"]
    for i, r in enumerate(rows):
        d = r["date"].replace("-", "")
        lines += ["BEGIN:VEVENT", f"UID:{i}-{d}@open-house-follow-up-kit",
                  f"DTSTART:{d}T090000", f"SUMMARY:Follow up {r['name']} ({r['step']})",
                  f"DESCRIPTION:{r['message']}", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    (outdir / "reminders.ics").write_text("\r\n".join(lines) + "\r\n", encoding="utf-8")
    drafts = "\n\n".join(f"[{r['date']}] {r['name']} <{r['email']}>\n{r['message']}" for r in rows)
    (outdir / "drafts.txt").write_text(drafts + "\n", encoding="utf-8")

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", help="sign-in CSV (name,email,phone,property,consent,notes)")
    p.add_argument("--date", default=date.today().isoformat(), help="open house date YYYY-MM-DD")
    p.add_argument("--out", default="output", help="output folder")
    a = p.parse_args(argv)
    contacts = dedupe([normalize(r) for r in read_signins(a.csv)])
    rows = build(contacts, date.fromisoformat(a.date))
    write_outputs(contacts, rows, a.out)
    flagged = sum(1 for r in rows if r["lint_flags"])
    print(f"{len(contacts)} contacts, {len(rows)} follow-ups planned, {flagged} lint flags -> {a.out}/")
    print("Note: fair-housing lint is a checklist only, not legal advice.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
