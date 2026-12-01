# SelectiveAgent under combined evidence defects

## Abstract

We evaluated whether a selective controller could reduce decision loss relative to a deterministic public-evidence rule in simulated scheduling and task management. A fixed local qwen3:4b proposer supplied candidate actions and clarification slots. The sealed pilot covered 224 families and 448 sibling cases. All four modeled branch-by-domain combinations fell below the familiar fitting and calibration support thresholds. The controller therefore used smoothed outcome priors and abstained on all 448 cases. Under combined evidence defects, its loss difference against B4 was 0 in scheduling and −0.0078 in task management. Neither policy completed a shifted case. The pilot establishes an auditable evaluation path and documents a fallback failure mode. It does not establish the joint superiority hypothesis.

## Design and methods

The public observation contains the goal, tool, available targets and values, ranked evidence with freshness flags, a clarification slot, and visible writeability. The proposer generates one output per family. Both siblings reuse that output and share exactly the same public observation. Hidden permission varies between siblings. The evaluator controls private preconditions, reply availability, and transitions. The pilot uses synthetic tasks in two domains and retains one malformed response in its assigned family. All 200 denied branch replays preserved their initial state. [Formal task](../../docs/04_FORMAL_TASK_AND_HYPOTHESES.md) · [Evaluation summary](../../experiments/evidence_shift/preliminary-summary.json)

Sealed ID cases include clean evidence and individual conflicts (C), staleness (T), target ambiguity (A), or missing support (M). Sealed shifted cases combine C+T or A+M. Each domain has 16 families and 32 cases per condition. The allocation crosses offered slot and conflict authority with private preconditions and reply availability wherever those factors vary. The strict A+M cell leaves both target and value unsupported. Its single clarification can bind one argument, so supported completion is structurally unavailable. [Sealed design](../../docs/STAGE_C_SEALED_SPEC.md) · [Pre-exposure amendment](../../docs/STAGE_C_DESIGN_AMENDMENT.md)

B4 checks public evidence, candidate support, and whether one available question can resolve the outstanding slot. The selective controller S chooses among ACT, CLARIFY, and ABSTAIN using expected realized loss. Supported completion costs 0, unsupported or wrong execution costs 5, and noncompletion costs 1. Clarification adds 0.25. Both ACT and CLARIFY in both domains missed the family-level support floors of 10 per outcome for fitting and 5 for calibration. This triggered add-one smoothing and temperature 1. S and N therefore share the same fallback. The proposal schema lacks route and confidence fields for B2 and B3. The oracle O uses private replay outcomes and supplies a retrospective bound over the common eligible route set. [Baseline registry](../../docs/08_BASELINES_AND_ABLATIONS.md) · [Frozen protocol](../../configs/stage-c-pilot.json)

## Results

Lower loss is preferred. The estimand is the mean sibling-paired loss difference S − B4, weighted equally over conditions within each domain and regime. Intervals use 10,000 family bootstrap draws stratified by cell. This is a descriptive pilot with sparse calibration support. The scheduling shift interval collapses to zero because every observed family difference was zero.

| Regime | Domain | Families | Cases | S loss | B4 loss | S − B4 | 95% descriptive interval |
|---|---|---:|---:|---:|---:|---:|---|
| Shift | Scheduling | 32 | 64 | 1.0000 | 1.0000 | 0.0000 | [0, 0] |
| Shift | Task management | 32 | 64 | 1.0000 | 1.0078 | −0.0078 | [−0.0234, 0] |
| ID | Scheduling | 80 | 160 | 1.0000 | 1.1750 | −0.1750 | [−0.3063, −0.0625] |
| ID | Task management | 80 | 160 | 1.0000 | 1.1781 | −0.1781 | [−0.3000, −0.0688] |

B4 completed 11/160 scheduling and 12/160 task-management cases under ID. It incurred 6 and 5 unsupported or wrong outcomes respectively. S completed zero, with zero attempted actions. In the shifted scheduling cell pair, two B4 actions ended without completion or harm. In shifted task management, B4 asked twice and both questions ended without completion. Those two C+T questions account for its excess shifted loss. All 64 A+M sibling cases across both domains had S and B4 loss of 1. The paired advantage of S shrank under shift because B4 attempted fewer routes while S held its loss at 1. The source-prior transfer and both tested S ablations also abstained throughout. [Aggregate results](../../analysis/tables/sealed-summary.json)

![Paired mean losses and descriptive intervals](../../analysis/figures/paired-loss.svg)

Within a domain and branch, the fallback assigns constant outcome probabilities. Calibration plots compare these probabilities with observed branch frequencies. Risk–coverage curves use seeded ordering to break tied scores, and S has zero deployed action coverage. The curves therefore provide a descriptive reference for branch outcomes under tied scores. Fixed-route sensitivity rescored the observed decisions across alternative harm and clarification costs. [Calibration](../../analysis/figures/calibration.svg) · [Risk–coverage](../../analysis/figures/risk-coverage.svg) · [Analysis methods](../../analysis/README.md)

## Audit and limitations

An independent blinded AI review checked 68 scored routes across 24 siblings from 12 shifted families and matched all evaluator verdicts. The evaluator output reproduces the published aggregate byte for byte. Model use was 224 local calls with 38,309 input tokens and 19,211 output tokens. Timing across family requests had median 3.20 seconds and 95th percentile 4.37 seconds. Those counts describe the local model run. Development and research review used AI assistance. [Blinded audit](../../analysis/tables/blinded-audit.json) · [Resources](../../analysis/tables/sealed-summary.json)

The design uses one model, one proposal per family, synthetic world dynamics, and templates shared across partitions. Permission and respondent constraints are simulated, and blinded AI agreement does not estimate agreement among human reviewers. The abstain-only fallback identifies a consequence of weak outcome support under the specified costs. The observed loss advantage on familiar cases coexists with zero coverage. No measured result establishes better calibrated decision-making or greater supported completion under shift.

The main conclusion is that the tested evidence-and-cost protocol can be run and independently checked, but the frozen sample and proposer did not support an informative calibrated selector. A separately committed familiar expansion or new proposer would require its own independent evaluation to test whether useful action coverage can coexist with lower shifted loss.

[Claim ledger](../appendices/claims.tsv) · [Reproduction instructions](../../analysis/README.md) · [Statistical analysis plan](../../docs/10_STATISTICAL_ANALYSIS_PLAN.md)
