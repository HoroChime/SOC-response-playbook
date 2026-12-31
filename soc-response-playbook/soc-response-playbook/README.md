# SOC Response Playbook (Simulated, Task 04)

Defensive containment and escalation playbook for simulated incidents. **All data is synthetic. No live testing was done.**

**Start here:** [response playbook](playbook/response_playbook.md)

## Run
Python 3.10+, standard library only (tested on 3.13).

```bash
python3 src/playbook.py data/working/practice-data-working.csv   # writes output/
python3 tests/run_validation.py                                  # writes evidence/
```
Exit codes: `0` success, `1` unusable file, `2` finished with rejected rows. The script only writes a plan.

## Workflow
1. `data/practice-data.csv`: supplied original, unchanged.
2. `data/working/`: identical working copy used as input.
3. `src/`: validate, group and prioritise (Tasks 02 and 03 code).
4. `playbook/`: playbook and the two rule tables it uses.
5. [output/incident_actions.csv](output/incident_actions.csv): playbook applied to 12 incidents.

## Validation
[validation-template.csv](evidence/validation-template.csv) and logs in `evidence/`. 7 cases: normal, empty input,
constraint violation, missing value, match with Task 03, containment gating, rule consistency.

![Validation run output](evidence/validation-run.png)

## Inputs
Fields: `alert_id` (text), `timestamp` (ISO 8601, UTC), `asset`, `event`, `severity`, `source`.
See [data-dictionary.csv](data/data-dictionary.csv). `tests/inputs/` holds synthetic examples made for validation.

## Assumptions and limitations
- Time targets, roles, priority rules and containment conditions are my own lab choices.
- No user, IP or outcome data, so no incident can be confirmed from this dataset.
- The INC-01 walkthrough is on paper. The playbook has not been exercised by a team.
- Tests check the script and file consistency, not whether the response would work.

**Author:** Horoiheoma Chimezie
