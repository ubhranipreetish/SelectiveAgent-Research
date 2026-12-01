# Where selective tool use fails

**A sealed pilot, a feasibility investigation, and a matched-budget repair study with one local language model**

## Abstract

SelectiveAgent studies whether a tool-using language model should act, ask one clarifying question, or abstain when evidence is incomplete or unreliable. Sparse outcome support prevented the intended learned selector from being fitted, and its fallback abstained on all 448 sealed cases. On 128 shifted cases, retrospective replay found one supported completion under the original proposals, ten through menu search, and eight with a scripted public-evidence proposer and B4. In a fresh 64-case pilot, public defect labels and count-aware reconsideration produced identical paired decisions, outcomes and losses. Both retry arms increased supported completions in both domains, while mean decision loss rose in scheduling and fell in task management. An external benchmark review stopped before execution. All performance findings are descriptive and specific to the tested setting.

## Research questions and prior work

Phase I asked whether evidence-aware decisions improve on deterministic verification under combined evidence defects. Phase II asked whether greater fitting support could make that test informative under the observed proposal and task constraints. Phase III asked whether specific public defect labels help an extra model call more than count-aware reconsideration does. Earlier work already studies inference-time critique and constrained repair against naive retries. Phase III extends that comparison to combined evidence defects with costed clarification and abstention in a small local-model setting. [Reinforced Agent](https://arxiv.org/abs/2604.27233) · [SchemaShield-Lite](https://arxiv.org/abs/2610.23342) · [Literature audit](../../docs/PHASE_III_LITERATURE.md)

## Phase I · Sealed preliminary evaluation

The study fixed the local Qwen3-4B proposer and compared SelectiveAgent with a deterministic public-evidence verifier, B4. A family shared one public observation and proposal across two siblings with different hidden write permissions. Scheduling and task management each contributed five familiar conditions and two shifted conditions combining conflict with staleness or target ambiguity with missing support. The evaluator tested supported completion and imposed hard checks on permission and execution prerequisites. Costs were 0 for a supported completion, 1 for an incomplete outcome, 5 for an incorrect or unsupported outcome, and 0.25 extra for a clarification.

The locked study included 224 families and 448 cases. All four modeled branch-by-domain combinations fell below the prespecified fitting and calibration support floors. The add-one prior fallback therefore abstained on every case. The table shows the separate shifted contrasts, each based on 32 families and 64 cases.

| Domain | Fallback loss | B4 loss | Fallback minus B4 | 95% descriptive interval |
|---|---:|---:|---:|---|
| Scheduling | 1.0000 | 1.0000 | 0.0000 | [0.0000, 0.0000] |
| Task management | 1.0000 | 1.0078 | −0.0078 | [−0.0234, 0.0000] |

The paired bootstrap resampled families within condition. Every observed shifted scheduling family difference was zero, so the interval for that cohort collapses. Neither policy completed a shifted case. The small task-management loss difference reflects avoided clarification costs in this sample. Evidence for the original joint hypothesis remains unresolved because the intended selector was never fitted. [Phase I report](report.md) · [Paired loss figure](../../analysis/figures/paired-loss.svg) · [Aggregate results](../../analysis/tables/sealed-summary.json)

## Phase II · Diagnosis and feasibility

Retrospective replay separates three sources of failure. Hindsight using the frozen proposals reached **1 of 128** supported completions. Exhaustive search of the defined action menu and eligible routes reached **10 of 128**. A scripted public-evidence proposer paired with B4 reached **8 of 128** when replayed retrospectively on those same worlds.

| Domain | Condition | Cases | Frozen-proposal hindsight | Full-menu hindsight | Scripted public proposer + B4 |
|---|---|---:|---:|---:|---:|
| Scheduling | Conflict + staleness | 32 | 0 | 5 | 4 |
| Scheduling | Ambiguity + missing support | 32 | 0 | 0 | 0 |
| Task management | Conflict + staleness | 32 | 1 | 5 | 4 |
| Task management | Ambiguity + missing support | 32 | 0 | 0 | 0 |
| Both domains | All shifted cases | 128 | 1 | 10 | 8 |

All menu-reachable cases came from conflict plus staleness, five per domain. For ambiguity plus missing support, neither domain had a reachable completion under the one-question interaction budget. These counts depend on the simulator, available action menu, and interaction budget. The hindsight columns use evaluator-side information. The scripted comparison used public information and was replayed retrospectively. [Phase II diagnosis table](../../analysis/tables/phase-i-diagnosis.json)

A 480-family structural analysis found at most two CLARIFY-BAD families per domain in each fit and calibration split of the larger two-branch design. The prespecified floors were ten and five respectively. The ACT-only design passed optimistic support checks, but had zero hindsight headroom over B4 when clarification was fixed, conditional on the scripted proposals used for the comparison. Those screens justified stopping both configurations before inference or a new holdout. [Failure diagnosis](../appendices/phase-i-failure-diagnosis.md) · [Phase II stop decision](../../docs/PHASE_II_PROTOCOL.md)

## Phase III · Public diagnostic feedback for action repair

A fresh disposable pilot used 32 independent families and 64 cases across the same two domains. Both retry methods shared the initial local-model proposal, public retry trigger, one additional call per triggered family, output limit, candidate selector, and final verification. Count-aware generic retry received neutral labels revealing the number of flagged defects. Guided retry received the specific public defect codes. This isolates the incremental value of defect specificity under a count-aware control. Actual token use differed slightly and was recorded.

Both methods retried 28 families. Three task-management families produced different raw retry responses. Deployed routes, outcomes, and realized losses still matched on all 64 cases. The deterministic public-evidence proposer completed 22 of 32 cases per domain with zero incorrect outcomes and reached the observed environmental completion ceiling.

| Domain | Proposal method | Supported completions | Incorrect outcomes | Mean loss |
|---|---|---:|---:|---:|
| Scheduling | Initial proposal | 11 | 2 | 1.000000 |
| Scheduling | Count-aware retry or guided repair | 13 | 4 | 1.156250 |
| Scheduling | Deterministic public-evidence proposer | 22 | 0 | 0.406250 |
| Task management | Initial proposal | 11 | 0 | 0.796875 |
| Task management | Count-aware retry or guided repair | 15 | 0 | 0.703125 |
| Task management | Deterministic public-evidence proposer | 22 | 0 | 0.406250 |

The additional call improved useful completion in both domains. Scheduling also accrued more incorrect outcomes, so its average loss rose. Task management retained zero incorrect outcomes and improved mean loss. The comparison is descriptive and concerns this disposable pilot. The anonymous paired table makes the exact route, outcome, and loss tie independently checkable. [Paired rows](../../analysis/tables/phase-iii-paired.tsv) · [Verifier](../../analysis/scripts/verify_phase_iii_pairs.py)

Across both domains, generic retries used 7,198 input and 2,181 output tokens. Guided retries used 7,229 input and 2,166 output tokens. This comparison holds call allowances equal and records the residual token difference. The pilot exercised the repair intervention, yet this configuration offered little reason to run a larger evaluation on the same mixture. The observed tie supports a descriptive equality claim for these cases only. Statistical equivalence was not tested. [Pilot design](../../docs/PHASE_III_PILOT_PLAN.md) · [Paired audit and stop decision](../appendices/phase-iii-repair-feasibility.md)

### Reliability decomposition

The evaluator compares three nested choices under the same route eligibility and loss. The deployed policy selects a route from generated candidates. A candidate oracle picks the lowest-loss eligible route across those same candidates. A full-menu reference also considers enumerated public argument menus and the offered clarification slot. Both references include abstention. Generation gap is candidate-oracle loss minus menu-reference loss. Selection gap is deployed loss minus candidate-oracle loss. Their sum is total regret. Permission denial, unavailable replies, and failed prerequisites describe causes within these scored routes. Hindsight can exploit private conditions that public features cannot reveal. [Oracle definitions and limits](../../docs/PHASE_III_ORACLES.md)

## Phase IV · External validity investigation

AgentAbstain was selected for a compatibility investigation because its authors supply paired should-act and should-abstain tasks and distinguish tool-trace checks from terminal-response judgment. External authorship would broaden the source of tasks, while benchmark publication leaves model pretraining exposure uncertain. A trace-only commit check records whether a listed critical tool returned success. An explicit and appropriate abstention requires separate evidence. Phase IV stopped at source review. The deterministic check verifies successful tool names but does not validate arguments or final state. Official terminal scoring requires a separate configured model judge. A valid local adaptation would also need a reviewed outcome evaluator and verified execution isolation. No external tasks ran. [Compatibility audit](../../docs/PHASE_IV_FEASIBILITY.md) · [AgentAbstain paper](https://arxiv.org/abs/2607.10059)

## Interpretation and reproduction

The most useful result is the distinction between environmental feasibility, proposal quality, and selection quality. More calibration data would address sample support. It would leave impossible one-question tasks and proposals that fail to expose a supported completion. The deterministic proposer illustrates how explicit, high-quality public evidence can limit opportunity for a repair method. Synthetic task construction, one local model, and modest sample sizes constrain generalization. Each phase has its own objective and evidence standard.

The portable package includes implementation, tests, released aggregates, independently regenerable figures, and anonymous Phase III result pairs. Run `python3 -B analysis/scripts/verify_phase_iii_pairs.py` to reconstruct the matched retry comparisons. Full replay of restricted evaluator runs requires the original local artifacts. From the project root, regenerate the figures from the distributed aggregates with `python3 -B analysis/scripts/sealed_figures.py`. With the restricted local runs available, use these offline checks.

```sh
python3 -B analysis/scripts/sealed_summary.py | cmp - analysis/tables/sealed-summary.json
PYTHONPATH=src python3 -B analysis/scripts/phase_i_diagnosis.py | cmp - analysis/tables/phase-i-diagnosis.json
PYTHONPATH=src python3 -B analysis/scripts/phase_ii_design_capacity.py | cmp - analysis/tables/phase-ii-design-capacity.json
```

The Phase III run can be reproduced with its original source tree and restricted caches as described in the release guide.

AI assisted with implementation, documentation, and independent artifact review. The evaluator used deterministic replay, and a separate blinded AI reviewer assessed 68 scored routes across 24 sibling cases in 12 held-out families, with zero disagreements in that audit. [Audit receipt](../../analysis/tables/blinded-audit.json) [Reproduction guide](../../release/README.md) · [Claims ledger](../appendices/integrated-claims.tsv) · [Architecture](../figures/architecture.md)
