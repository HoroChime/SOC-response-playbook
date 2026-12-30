# SOC-response-playbook
A practice project showing how a SOC team could respond to security incidents.
**All data is made up, and nothing was tested on a real system.**

## What's inside
- [The playbook](playbook/response_playbook.md): who does what, how fast, and when to act
- [Actions per incident](output/incident_actions.csv): the playbook applied to 12 simulated incidents
- [Test results](evidence/validation-template.csv): 7 checks, all passed

## Priority levels
| Priority | Meaning | Acknowledge within |
|---|---|---|
| P1 | Most urgent | 15 minutes |
| P2 | High | 1 hour |
| P3 | Medium | 8 hours |
| P4 | Low | 24 hours |

## Key rule
An alert alone never justifies containment. It needs log evidence, two approvals and a way to undo the action.

## How to run it
You need Python 3.10 or later. No extra packages.

```bash
python3 src/playbook.py data/working/practice-data-working.csv
python3 tests/run_validation.py
```

## Limitations
- The data has no user, IP address or outcome details.
- Priority rules and response times are my own choices for this lab.
- The playbook was only walked through on paper.

**Author:** Horoiheoma Chimezie
