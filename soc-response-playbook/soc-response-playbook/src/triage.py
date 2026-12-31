#!/usr/bin/env python3
"""Prioritise simulated incidents (asset + 6 h UTC window). Standard library only."""
import argparse
import csv
import sys
from pathlib import Path

from analyze_alerts import InputError, group, load, write_csv

HOURS = 6
NEXT_CHECK = {
    "login_failed": "check authentication logs: which account, how many attempts, any later success",
    "policy_denied": "check policy logs: which rule, what action was attempted, by whom",
    "health_check": "confirm what the health check reported and why it has this severity",
}


def assess(items):
    """Return priority, the rule that set it, evidence strength and uncertainties."""
    events = [r for r in items if r["event"] != "health_check"]
    high_events = [r for r in events if r["severity"] == "high"]
    high_checks = [r for r in items if r["event"] == "health_check" and r["severity"] == "high"]
    if high_events and len(events) >= 2:
        priority, rule = "P1", "high-severity security event plus at least one other security event"
    elif high_events:
        priority, rule = "P2", "one high-severity security event"
    elif len(events) >= 2:
        priority, rule = "P2", "two or more security events, none high"
    elif events:
        priority, rule = "P3", "one security event, not high"
    elif high_checks:
        priority, rule = "P3", "high severity on a health check only"
    else:
        priority, rule = "P4", "health checks only, none high"
    sources = {r["source"] for r in events}
    strength = "Moderate" if len(events) >= 2 and len(sources) >= 2 else "Weak"
    doubts = ["No user, IP or outcome fields, so cause and impact cannot be determined."]
    if len(items) == 1:
        doubts.append("Rests on a single alert.")
    if high_checks:
        ids = ", ".join(r["alert_id"] for r in high_checks)
        doubts.append(f"{ids}: a health check labelled high; the severity may be wrong.")
    if len(events) >= 2:
        doubts.append("Events share an asset and window; nothing shows they are related.")
    return priority, rule, strength, doubts, len(high_events), len(events)


def triage(rows):
    by_id = {r["alert_id"]: r for r in rows}
    incidents = []
    for g in group(rows, HOURS):
        items = [by_id[i] for i in g["alert_ids"].split()]
        priority, rule, strength, doubts, high, events = assess(items)
        incidents.append({"priority": priority, "asset": g["asset"],
                          "window_start_utc": g["window_start_utc"], "rule": rule,
                          "evidence_strength": strength, "alert_ids": g["alert_ids"],
                          "_items": items, "_doubts": doubts, "_rank": (priority, -high, -events)})
    incidents.sort(key=lambda i: (i["_rank"], i["window_start_utc"], i["asset"]))
    for number, incident in enumerate(incidents, 1):
        incident["incident_id"] = f"INC-{number:02d}"
    return incidents


def notes(rows, rejected, incidents):
    count = {p: sum(i["priority"] == p for i in incidents) for p in ("P1", "P2", "P3", "P4")}
    lines = ["# Triage notes (synthetic data, simulated incidents)", "",
             f"Valid alerts: {len(rows)}. Rejected rows: {len(rejected)}. Incidents: {len(incidents)}.",
             "Priority counts: " + ", ".join(f"{k}={v}" for k, v in count.items()) + ".", "",
             "An incident here is a grouping for review (one asset, one 6 h UTC window). "
             "None is a confirmed compromise."]
    if rejected:
        lines += ["", "**Warning:** rows were rejected, so priorities may be incomplete. See rejected_rows.csv."]
    lines += ["", "## Queue", "", "| ID | Priority | Asset | Window start (UTC) | Evidence |", "|---|---|---|---|---|"]
    lines += [f"| {i['incident_id']} | {i['priority']} | {i['asset']} | {i['window_start_utc']} | {i['evidence_strength']} |"
              for i in incidents]
    for i in incidents:
        if i["priority"] == "P4":
            continue
        events = {r["event"] for r in i["_items"] if r["event"] != "health_check"} or {"health_check"}
        lines += ["", f"## {i['incident_id']} ({i['priority']}): {i['asset']}, {i['window_start_utc']}", "",
                  f"**Why:** {i['rule']}.", f"**Status:** open, unconfirmed. **Evidence strength:** {i['evidence_strength']}.",
                  "", "**Evidence:**"]
        lines += [f"- {r['alert_id']} {r['timestamp']} {r['event']}, {r['severity']}, {r['source']}" for r in i["_items"]]
        lines += ["", "**Uncertainty:**"] + [f"- {d}" for d in i["_doubts"]]
        lines += ["", "**Next checks (not performed):**"] + [f"- {NEXT_CHECK[e].capitalize()}." for e in sorted(events)]
    return "\n".join(lines) + "\n"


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
    incidents = triage(rows)
    args.out.mkdir(parents=True, exist_ok=True)
    fields = ["incident_id", "priority", "asset", "window_start_utc", "rule", "evidence_strength", "alert_ids"]
    write_csv(args.out / "incident_queue.csv", [{f: i[f] for f in fields} for i in incidents], fields)
    write_csv(args.out / "rejected_rows.csv", rejected, ["line", "alert_id", "reasons"])
    (args.out / "triage_notes.md").write_text(notes(rows, rejected, incidents), encoding="utf-8")
    counts = " ".join(f"{p}={sum(i['priority'] == p for i in incidents)}" for p in ("P1", "P2", "P3", "P4"))
    print(f"valid={len(rows)} rejected={len(rejected)} incidents={len(incidents)} {counts}")
    for item in rejected:
        print(f"REJECTED line {item['line']}: {item['reasons']}", file=sys.stderr)
    return 2 if rejected else 0


if __name__ == "__main__":
    sys.exit(main())
