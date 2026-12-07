import csv, sys
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
import followup

def contacts():
    rows = followup.read_signins(Path(__file__).parent.parent / "examples" / "signins.csv")
    return followup.dedupe([followup.normalize(r) for r in rows])

def test_dedupe():
    assert len(contacts()) == 4

def test_consent_and_optout():
    rows = followup.build(contacts(), date(2026, 12, 7))
    names = {r["name"] for r in rows}
    assert names == {"Alex Example", "Jamie Sample"}

def test_plan_shape():
    rows = followup.build(contacts(), date(2026, 12, 7))
    alex = [r for r in rows if r["name"] == "Alex Example"]
    assert len(alex) == 12  # same day + day 2 + 10 weekly
    assert alex[0]["date"] == "2026-12-07"
    assert alex[1]["date"] == "2026-12-09"

def test_lint():
    assert followup.lint("Perfect for singles, no kids") == ["no kids", "perfect for singles"]
    assert followup.lint("Bright kitchen, large yard") == []

def test_outputs(tmp_path):
    cs = contacts(); rows = followup.build(cs, date(2026, 12, 7))
    followup.write_outputs(cs, rows, tmp_path)
    for name in ("crm-export.csv", "follow-up-plan.csv", "reminders.ics", "drafts.txt"):
        assert (tmp_path / name).exists()
    assert "BEGIN:VEVENT" in (tmp_path / "reminders.ics").read_text()
