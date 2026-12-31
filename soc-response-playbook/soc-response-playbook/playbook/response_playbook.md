# Defensive Response Playbook (simulated SOC lab)

Scope: alerts for LAB-01 to LAB-03. **Synthetic data. Nothing in this playbook has been run or tested on a live system.**
Time targets and rules are lab assumptions, not an organisation's policy or an industry standard.

## Roles
| Role | Does | May approve containment |
|---|---|---|
| L1 analyst | Triage, record evidence, escalate | No |
| L2 analyst | Investigate, recommend containment | No |
| Incident lead | Owns the incident, decides escalation and closure | Yes, with the system owner |
| System owner | Confirms business impact and rollback | Yes, with the incident lead |

## Priority and escalation
See [priority_rules.csv](priority_rules.csv). The clock starts when the alert reaches the analyst.

| Priority | Acknowledge within | Escalate to | Update every |
|---|---|---|---|
| P1 | 15 minutes | Incident lead and system owner | 1 hour |
| P2 | 1 hour | L2 analyst | 4 hours |
| P3 | 8 hours | L1 queue (L2 if checks find more) | End of shift |
| P4 | 24 hours | No escalation | Daily |

Also escalate one level if the acknowledgement time is missed, a second asset shows related activity, or evidence of a successful unauthorised login appears.

## Steps
1. **Acknowledge.** Record the incident ID, analyst and UTC time.
2. **Verify.** Confirm the alert IDs, timestamps, asset and events against the source data.
3. **Preserve.** Copy the relevant logs, record a SHA-256 hash of each copy, and do not edit originals.
4. **Investigate.** Authentication: account, source, attempt count, any success. Policy: rule, action, account. Health check: what it reported and why it has that severity.
5. **Decide.** Record the finding as *confirmed*, *not confirmed* or *false positive*, with reasons.
6. **Contain** only if the evidence condition below is met and approval is recorded.
7. **Recover.** Apply the rollback, confirm the service works, monitor for recurrence.
8. **Close.** Incident lead closes. Record cause (or "unknown"), actions, gaps and lessons.

## Containment options
An alert alone never justifies containment.

| Event | Evidence needed first | Option | Rollback |
|---|---|---|---|
| login_failed | Unrecognised source, or success after repeated failures | Lock the account and end sessions | Verify user, reset credential, unlock |
| policy_denied | Repeated or deliberate attempts at a restricted action | Restrict access to the targeted resource | Restore previous permissions |
| health_check | Host evidence of compromise or failure | Isolate the host | Reconnect after checks and owner agreement |

Before any action: record the approvers, the current state, the expected impact and the rollback.

## Escalation message
```
[PRIORITY] [INCIDENT ID] [ASSET] - SIMULATED
Seen (UTC):
Alert IDs:
Known:
Unknown:
Done so far:
Decision needed, from whom, by when:
```

## Paper walkthrough: INC-01 (not executed)
- **Facts:** LAB-02, 2026-01-01 18:00 to 00:00 UTC: one health check (ALERT-0012), two policy denials (0013, 0015), one high-severity failed login (0016).
- **Priority:** P1, so acknowledge within 15 minutes and notify the incident lead and system owner.
- **Unknown:** account, source address, whether any login succeeded, whether the events are related.
- **Action:** preserve and check authentication and policy logs.
- **Containment:** none yet. The evidence condition is not met.
