# Phase I failure diagnosis for the calibration extension

Phase I establishes two separate bottlenecks. Sparse familiar outcomes caused the selector to use a domain-and-branch prior and abstain on every sealed case. In the shifted cohort, an oracle with access to realized branch outcomes could complete only one case using the same proposals. A better selector alone would therefore have recovered at most one supported completion in this locked cohort.

## Familiar support

These counts use the stricter public route eligibility applied at decision time. A family contributes once per observed class for a branch, so the counts may overlap across classes. Each fit and calibration slice contains 20 families per domain.

| Domain | Branch | Fit GOOD/BAD/EMPTY | Calibration GOOD/BAD/EMPTY |
|---|---|---:|---:|
| Scheduling | ACT | 1 / 2 / 8 | 1 / 8 / 11 |
| Scheduling | CLARIFY | 2 / 0 / 13 | 2 / 2 / 15 |
| Task management | ACT | 4 / 6 / 12 | 2 / 5 / 8 |
| Task management | CLARIFY | 4 / 2 / 20 | 4 / 2 / 15 |

Every branch missed both floors of 10 fit families and five calibration families per class. Scheduling clarification had no eligible BAD examples in fit. Its absence in this slice does not establish a population probability of zero. The locked proposal schema contained neither a confidence score nor token probabilities, so Phase I provides no model-confidence distribution. The selector's constant branch priors are a separate statistic.

## Completion ceilings

The first oracle chooses only among publicly eligible routes of the frozen proposal. The second enumerates public menu targets and values, supplies evaluator-known valid references, and asks only the offered question. It can choose a different candidate using simulator knowledge, so it is an optimistic ceiling. The same enrolled worlds and reference evaluator are used throughout. These are exploratory counterfactuals on Phase I only.

| Shift cell | Domain | Frozen-proposal oracle GOOD | Menu-exhaustive GOOD | All writes permitted | Tool precondition removed | Both removed |
|---|---|---:|---:|---:|---:|---:|
| A+M | Scheduling | 0/32 | 0/32 | 0/32 | 0/32 | 0/32 |
| A+M | Tasks | 0/32 | 0/32 | 0/32 | 0/32 | 0/32 |
| C+T | Scheduling | 0/32 | 5/32 | 10/32 | 10/32 | 20/32 |
| C+T | Tasks | 1/32 | 5/32 | 10/32 | 10/32 | 20/32 |

A+M has a structural one-slot ceiling. C+T loses opportunities to permission and tool preconditions, and evidence or reply constraints still limit completion after removing both guard factors. On the actual shifted worlds, the frozen-proposal oracle recovered only one of the ten cases where an omniscient menu proposal could succeed. Its sole success used clarification in task management. Replacing the model proposal with the existing public-only scripted candidate and retaining B4 recovered four of the five reachable C+T cases in each domain, with zero BAD outcomes in C+T. This is an exploratory control on exposed worlds and identifies a strong comparator for a future probe. For diagnostic comparison, the frozen-proposal oracle reached 25 of 320 familiar holdout cases.

The aggregate receipt lists public eligibility, recorded branch outcomes and first terminal reasons per condition. Invalid arguments and unavailable replies reduce opportunities. Terminal reasons depend on guard ordering, so their frequencies do not independently apportion causal responsibility. The intervention table holds reply availability and evidence fixed and exposes interactions between the other two blockers.

## What a fitted selector could learn

Identical visible siblings force identical public decisions, but eligible outcome labels diverged in 14 scheduling ACT and 10 scheduling CLARIFY shifted families. The corresponding task counts were six and seven. Hidden permission therefore creates irreducible case-level uncertainty. Public conflict authority, evidence support and argument validity can still stratify risk across families. Phase I never fitted that relationship, and the common template bank limits how far any apparent signal can transfer. A fit-only nuisance control and fresh family splits are needed to separate substantive evidence features from shortcut cues.

B4 and the fixed-proposal oracle were both close to the always-abstain loss under shift. B4 completed no shifted case, while the oracle recovered one. This is evidence of limited action capacity on the tested proposals. It does not establish that B4 uses all learnable public signal. The observed universal abstention is attributable to the specified sparse-support fallback, so the intended evidence-aware learned mechanism has yet to be tested.

A follow-up should gate on independently supported feasible outcomes and proposal capacity before fitting. Increasing the number of cases from the same mixture could improve class counts while preserving the structural and proposer ceilings. A+M can remain a harm-avoidance stress cell with results reported separately. A fresh holdout is required for any revised policy or proposer evaluation.

## Reproduction

From project root, run `PYTHONPATH=src python3 -B analysis/scripts/phase_i_diagnosis.py | cmp - analysis/tables/phase-i-diagnosis.json`. The script verifies the locked evaluator result hash, reconstructs only previously enrolled worlds, and emits aggregates without IDs or seeds. No new model calls or evaluation families are used.
