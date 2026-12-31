#!/usr/bin/env python3
"""Run validation cases and write observed results to evidence/."""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = "data/working/practice-data-working.csv"


def read(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def run(source):
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "out"
        done = subprocess.run([sys.executable, "src/playbook.py", source, "--out", str(out)],
                              cwd=ROOT, capture_output=True, text=True)
        rows = read(out / "incident_actions.csv") if (out / "incident_actions.csv").exists() else []
        files = sorted(p.name for p in out.glob("*")) if out.exists() else []
    return done.returncode, (done.stdout + done.stderr).strip(), rows, files


def main():
    results = []

    def record(test_id, name, expected, passed, observed, detail):
        log = f"evidence/{test_id}.log"
        (ROOT / log).write_text(f"{detail}\nobserved: {observed}\n", encoding="utf-8")
        results.append({"test_id": test_id, "test_case": name, "expected": expected,
                        "observed": observed, "pass_fail": "PASS" if passed else "FAIL", "evidence": log})
        print(test_id, "PASS" if passed else "FAIL", name)

    code, text, actions, _ = run(WORK)
    record("T01", "Normal input", "exit 0; 24 valid, 0 rejected, 12 incidents",
           code == 0 and "valid=24 rejected=0 incidents=12" in text, f"exit {code}; {text}", WORK)
    for test_id, name, source, want_code, needles in [
        ("T02", "Missing or empty input", "tests/inputs/empty.csv", 1, ["input file is empty"]),
        ("T03", "Constraint violation", "tests/inputs/constraint_violation.csv", 2,
         ["rejected=2", "invalid severity: critical", "duplicate alert_id"]),
        ("T04", "Missing field value", "tests/inputs/missing_value.csv", 2, ["rejected=1", "missing asset"]),
    ]:
        c, t, _, files = run(source)
        record(test_id, name, f"exit {want_code}; " + "; ".join(needles),
               c == want_code and all(n in t for n in needles) and (c != 1 or not files),
               f"exit {c}; {' / '.join(t.splitlines())}; {len(files)} files", source)

    before = {r["incident_id"]: (r["priority"], r["alert_ids"])
              for r in read(ROOT / "data/preceding/task03_incident_queue.csv")}
    after = {r["incident_id"]: (r["priority"], r["alert_ids"]) for r in actions}
    same = sum(after.get(k) == v for k, v in before.items())
    record("T05", "Matches Task 03 queue", "12 of 12 incidents have the same priority and alerts",
           same == 12 and len(after) == 12, f"{same} of {len(before)} match", WORK)

    options = read(ROOT / "playbook/containment_options.csv")
    complete = sum(all(o.values()) for o in options)
    planned = [a for a in actions if a["containment_to_consider"] != "none"]
    held = sum(a["containment_status"].startswith("NOT EXECUTED") and a["approver"] != "none" for a in planned)
    record("T06", "Containment is gated", "3 complete options; every planned containment needs approval, none executed",
           complete == 3 and len(planned) > 0 and held == len(planned),
           f"{complete} complete options; {held} of {len(planned)} incidents gated and not executed",
           "playbook/containment_options.csv")

    doc = (ROOT / "playbook/response_playbook.md").read_text(encoding="utf-8")
    rules = read(ROOT / "playbook/priority_rules.csv")
    listed = sum(f"| {r['priority']} | {r['acknowledge_within']} |" in doc for r in rules)
    record("T07", "Playbook agrees with rule file", "4 of 4 priority time targets match",
           listed == 4, f"{listed} of {len(rules)} match", "playbook/response_playbook.md")

    with (ROOT / "evidence/validation-template.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(results[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    return 0 if all(r["pass_fail"] == "PASS" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
