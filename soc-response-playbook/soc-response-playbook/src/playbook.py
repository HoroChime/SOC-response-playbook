#!/usr/bin/env python3
"""Apply the playbook to simulated incidents. Writes a plan only; performs no actions."""
import argparse
import csv
import sys
from pathlib import Path

from analyze_alerts import InputError, load, write_csv
from triage import triage

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ["incident_id", "priority", "asset", "window_start_utc", "alert_ids", "acknowledge_within",
          "escalate_to", "containment_to_consider", "evidence_needed_first", "approver", "rollback",
          "containment_status"]


def table(name, key):
    with (ROOT / "playbook" / name).open(newline="", encoding="utf-8") as handle:
        return {row[key]: row for row in csv.DictReader(handle)}


def plan(incidents):
    priorities = table("priority_rules.csv", "priority")
    options = table("containment_options.csv", "event")
    result = []
    for i in incidents:
        events = sorted({r["event"] for r in i["_items"] if r["event"] != "health_check"})
        if not events and any(r["severity"] == "high" for r in i["_items"]):
            events = ["health_check"]
        chosen = [options[e] for e in events]
        row = {f: i.get(f, "") for f in FIELDS}
        row.update({k: priorities[i["priority"]][k] for k in ("acknowledge_within", "escalate_to")})
        for field, source in [("containment_to_consider", "containment_option"),
                              ("evidence_needed_first", "evidence_needed_first"), ("rollback", "rollback")]:
            row[field] = " | ".join(o[source] for o in chosen) or "none"
        row["approver"] = chosen[0]["approver"] if chosen else "none"
        row["containment_status"] = "NOT EXECUTED - evidence and approval required" if chosen else "none"
        result.append(row)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, default=Path("output"))
    args = parser.parse_args()
    try:
        rows, rejected = load(args.input)
    except (InputError, UnicodeDecodeError, csv.Error) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    result = plan(triage(rows))
    args.out.mkdir(parents=True, exist_ok=True)
    write_csv(args.out / "incident_actions.csv", result, FIELDS)
    write_csv(args.out / "rejected_rows.csv", rejected, ["line", "alert_id", "reasons"])
    print(f"valid={len(rows)} rejected={len(rejected)} incidents={len(result)}")
    for item in rejected:
        print(f"REJECTED line {item['line']}: {item['reasons']}", file=sys.stderr)
    return 2 if rejected else 0


if __name__ == "__main__":
    sys.exit(main())
