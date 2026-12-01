# Phase III repair feasibility decision

The disposable pilot compared generic reconsideration and public evidence feedback with the same initial proposal, verifier, trigger and one additional call per triggered family. The generic prompt used neutral labels that exposed the number of flagged defects. This comparison measures the incremental contribution of defect-specific information under that control.

| Domain | Triggered families | Different raw retry responses | Different deployed losses | Generic retry input/output tokens | Guided repair input/output tokens |
|---|---:|---:|---:|---:|---:|
| Scheduling | 12 | 0 | 0 of 32 | 3,351 / 1,077 | 3,362 / 1,077 |
| Task management | 16 | 3 | 0 of 32 | 3,847 / 1,104 | 3,867 / 1,089 |

Paired loss was identical on every sibling. Aggregate retry latency was 48.47 versus 50.68 seconds in scheduling and 47.18 versus 46.70 seconds in task management. These are descriptive timings from one local run. Both arms received 28 retry requests overall. The deterministic public-evidence proposer completed all 22 environmentally feasible cases per domain and made zero incorrect or unsupported changes. It scored 0.40625 mean loss in each domain. Generic and guided retry both scored 1.15625 in scheduling and 0.703125 in task management.

The pilot exercised the intervention and passed the prespecified opportunity count. Those opportunities existed relative to the initial LLM proposal. The deterministic comparator already exhausted the observed completion ceiling, while changing the retry feedback produced no difference in realized loss. A fresh evaluation on this mixture would add little evidence about when diagnostic feedback is useful. Close Phase III as a bounded exploratory pilot. The zero observed contrast does not establish equivalence across models or tasks. No fresh evaluation or Phase IV was launched.

Verify the [anonymous paired rows](../../analysis/tables/phase-iii-paired.tsv) with `python3 -B analysis/scripts/verify_phase_iii_pairs.py`. See the [reproduction guide](../../release/README.md) for owner-side historical replay. [Locked aggregate and hashes](../../analysis/tables/phase-iii-pilot.json) · [Pilot design](../../docs/PHASE_III_PILOT_PLAN.md)
