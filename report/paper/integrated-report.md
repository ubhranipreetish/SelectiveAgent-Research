# SelectiveAgent: Investigating Autonomous Agent Reliability Under Evidence Shift

**An Empirical Study of Selective Decision-Making, Action Generation and Inference-Time Repair**

**Preetish Ubhrani** · Independent Undergraduate Research

Newton School of Technology, Rishihood University, India · December 2026

[GitHub](https://github.com/ubhranipreetish) · [Personal portfolio](https://preetish-ubhrani-portfolio.vercel.app/)

## 1. Abstract

SelectiveAgent introduces a controlled evaluation and an oracle-based diagnostic framework for local tool-using agents facing incomplete or conflicting evidence. A sealed evaluation of 224 families and 448 cases exposed a practical calibration constraint: the available outcome classes triggered a prior fallback, which abstained throughout. Retrospective replay on 128 shifted cases separated proposal quality from task solvability: frozen-proposal hindsight supported 1 completion, full-menu hindsight supported 10, and a scripted public proposer with deterministic verification recovered 8. A matched 64-case repair pilot found identical paired decisions, outcomes and losses for specific defect labels and count-aware retry. Retries increased supported completions in both domains, while cost-sensitive loss rose in scheduling and fell in task management. These results show how to identify the source of a reliability bottleneck before scaling a policy or inference intervention. [Claims ledger](../appendices/integrated-claims.tsv)

## 2. Introduction and contributions

Tool-using assistants need to decide whether available evidence supports the next action. Correctly declining a risky action and unnecessarily declining a solvable request may look similar in a trace. SelectiveAgent scores actual simulated outcomes and accounts for the costs of wrong actions, incomplete requests and clarification.

The study contributes a sealed paired design across two task domains, a nested reference framework for identifying where viable actions are lost, and a controlled comparison of specific repair feedback under matched call allowances. The public package exposes aggregate evidence, anonymous paired results and 68 portable tests. [Verification guide](../../release/README.md)

## 3. Research questions and related work

The studies ask whether a selective policy lowers loss under combined evidence defects, where achievable completions are lost, and whether specific feedback improves a second proposal under a matched retry control. Selective question answering motivates risk-sensitive decisions under shift. AgentAbstain illustrates paired action and restraint tests. Reinforced Agent and SchemaShield-Lite examine feedback and repair. This work applies a controlled comparison to compositional evidence defects with costed clarification and abstention on one small local model. [Related work matrix](../../docs/02_LITERATURE_REVIEW.md) · [Repair literature audit](../../docs/PHASE_III_LITERATURE.md)

## 4. Problem formulation and architecture

Given a public observation and a fixed proposal, the verifier can choose ACT, CLARIFY or ABSTAIN. The sandbox enforces write permissions and execution prerequisites. The evaluator privately checks whether the resulting state matches the supported intended change and preserves unrelated records. Loss is 0 for supported completion, 1 for noncompletion and 5 for a wrong or unsupported change. A clarification adds 0.25.

![Figure 1. Public decision path and separate private evaluator. Repair is enabled in Phase III.](../../analysis/figures/portfolio/architecture.svg)

## 5. Benchmark and experimental methodology

Scheduling and task management use synthetic scenario families. Siblings share a public observation and proposal within a family, with private permissions varied in the sealed design. Familiar development cases cover clean evidence and individual defects. The sealed shift compares conflict plus staleness and ambiguity plus missing support. Method comparisons hold proposal budgets, evaluation rules and family groupings fixed. Family-stratified bootstrap intervals describe the paired sealed results. Repair uses a fresh exploratory cohort. [Frozen protocol](../../configs/stage-c-pilot.json) · [Statistical analysis plan](../../docs/10_STATISTICAL_ANALYSIS_PLAN.md)

![Figure 2. Study progression from sealed evaluation to an external compatibility review.](../../analysis/figures/portfolio/progression.svg)

## 6. Sealed selective decision-making evaluation

The study fixed the local Qwen3-4B proposer and compared SelectiveAgent with a deterministic public-evidence verifier, B4. A family shared one public observation and proposal across two siblings with different hidden write permissions. Scheduling and task management each contributed five familiar conditions and two shifted conditions combining conflict with staleness or target ambiguity with missing support. The evaluator tested supported completion and imposed hard checks on permission and execution prerequisites. Costs were 0 for a supported completion, 1 for an incomplete outcome, 5 for an incorrect or unsupported outcome, and 0.25 extra for a clarification.

The locked study included 224 families and 448 cases. All four modeled branch-by-domain combinations fell below the prespecified fitting and calibration support floors. The add-one prior fallback therefore abstained on every case. The table shows the separate shifted contrasts, each based on 32 families and 64 cases.

**Table 1. Shifted decision loss and paired descriptive uncertainty.**

| Domain | Fallback loss | B4 loss | Fallback minus B4 | 95% descriptive interval |
|---|---:|---:|---:|---|
| Scheduling | 1.0000 | 1.0000 | 0.0000 | [0.0000, 0.0000] |
| Task management | 1.0000 | 1.0078 | −0.0078 | [−0.0234, 0.0000] |

![Figure 3. Shifted loss comparison. Each domain contains 64 shifted cases. Values beside each domain show fallback and B4 mean losses.](../../analysis/figures/portfolio/sealed-loss.svg)

The paired bootstrap resampled families within condition. Every observed shifted scheduling family difference was zero, so the interval for that cohort collapses. Neither policy completed a shifted case. The small task-management loss difference reflects avoided clarification costs in this sample. Evidence for the original joint hypothesis remains unresolved because the intended selector was never fitted. [Phase I report](report.md) · [Paired loss figure](../../analysis/figures/paired-loss.svg) · [Aggregate results](../../analysis/tables/sealed-summary.json)

## 7. Oracle diagnosis of completion opportunity

Retrospective replay separates three sources of failure. Hindsight using the frozen proposals reached **1 of 128** supported completions. Exhaustive search of the defined action menu and eligible routes reached **10 of 128**. A scripted public-evidence proposer paired with B4 reached **8 of 128** when replayed retrospectively on those same worlds.

**Table 2. Retrospective supported completion by domain and condition.**

| Domain | Condition | Cases | Frozen-proposal hindsight | Full-menu hindsight | Scripted public proposer + B4 |
|---|---|---:|---:|---:|---:|
| Scheduling | Conflict + staleness | 32 | 0 | 5 | 4 |
| Scheduling | Ambiguity + missing support | 32 | 0 | 0 | 0 |
| Task management | Conflict + staleness | 32 | 1 | 5 | 4 |
| Task management | Ambiguity + missing support | 32 | 0 | 0 | 0 |
| Both domains | All shifted cases | 128 | 1 | 10 | 8 |

![Figure 4. Supported completions across 128 shifted cases. Blue shows hindsight references. Teal shows retrospective replay with a public proposer and B4.](../../analysis/figures/portfolio/oracle-opportunity.svg)

All menu-reachable cases came from conflict plus staleness, five per domain. For ambiguity plus missing support, neither domain had a reachable completion under the one-question interaction budget. These counts depend on the simulator, available action menu, and interaction budget. The hindsight columns use evaluator-side information. The scripted comparison used public information and was replayed retrospectively. [Phase II diagnosis table](../../analysis/tables/phase-i-diagnosis.json)

A 480-family structural analysis found at most two CLARIFY-BAD families per domain in each fit and calibration split of the larger two-branch design. The prespecified floors were ten and five respectively. The ACT-only design passed optimistic support checks, but had zero hindsight headroom over B4 when clarification was fixed, conditional on the scripted proposals used for the comparison. Those screens justified stopping both configurations before inference or a new holdout. [Failure diagnosis](../appendices/phase-i-failure-diagnosis.md) · [Phase II stop decision](../../docs/PHASE_II_PROTOCOL.md)

## 8. Matched inference-time repair pilot

A fresh disposable pilot used 32 independent families and 64 cases across the same two domains. Both retry methods shared the initial local-model proposal, public retry trigger, one additional call per triggered family, output limit, candidate selector, and final verification. Count-aware generic retry received neutral labels revealing the number of flagged defects. Guided retry received the specific public defect codes. This isolates the incremental value of defect specificity under a count-aware control. Actual token use differed slightly and was recorded.

Both methods retried 28 families. Three task-management families produced different raw retry responses. Deployed routes, outcomes, and realized losses still matched on all 64 cases. The deterministic public-evidence proposer completed 22 of 32 cases per domain with zero incorrect outcomes and reached the observed environmental completion ceiling.

**Table 3. Outcomes and realized loss in the matched repair pilot.**

| Domain | Proposal method | Supported completions | Incorrect outcomes | Mean loss |
|---|---|---:|---:|---:|
| Scheduling | Initial proposal | 11 | 2 | 1.000000 |
| Scheduling | Count-aware retry or guided repair | 13 | 4 | 1.156250 |
| Scheduling | Deterministic public-evidence proposer | 22 | 0 | 0.406250 |
| Task management | Initial proposal | 11 | 0 | 0.796875 |
| Task management | Count-aware retry or guided repair | 15 | 0 | 0.703125 |
| Task management | Deterministic public-evidence proposer | 22 | 0 | 0.406250 |

![Figure 5. Supported completions and incorrect outcomes. Each row summarizes 32 cases per domain. Both retry arms match.](../../analysis/figures/portfolio/retry-outcomes.svg)

![Figure 6. Realized mean loss on 32 cases per domain. Lower is better.](../../analysis/figures/portfolio/retry-loss.svg)

The additional call improved useful completion in both domains. Scheduling also accrued more incorrect outcomes, so its average loss rose. Task management retained zero incorrect outcomes and improved mean loss. The comparison is descriptive and concerns this disposable pilot. The anonymous paired table makes the exact route, outcome, and loss tie independently checkable. [Paired rows](../../analysis/tables/phase-iii-paired.tsv) · [Verifier](../../analysis/scripts/verify_phase_iii_pairs.py)

Across both domains, generic retries used 7,198 input and 2,181 output tokens. Guided retries used 7,229 input and 2,166 output tokens. This comparison holds call allowances equal and records the residual token difference. The observed tie quantifies the incremental effect of specific defect feedback on this pilot cohort. [Pilot design](../../docs/PHASE_III_PILOT_PLAN.md) · [Paired audit and stop decision](../appendices/phase-iii-repair-feasibility.md)

![Figure 7. Input and output tokens summed over 28 retries per arm across both domains.](../../analysis/figures/portfolio/retry-budget.svg)

## 9. Reliability decomposition and discussion

The evaluator compares three nested choices under the same route eligibility and loss. The deployed policy selects a route from generated candidates. A candidate oracle picks the lowest-loss eligible route across those same candidates. A full-menu reference also considers enumerated public argument menus and the offered clarification slot. Both references include abstention. Generation gap is candidate-oracle loss minus menu-reference loss. Selection gap is deployed loss minus candidate-oracle loss. Their sum is total regret. Permission denial, unavailable replies, and failed prerequisites describe causes within these scored routes. Hindsight can exploit private conditions that public features cannot reveal. [Oracle definitions and limits](../../docs/PHASE_III_ORACLES.md)

![Figure 8. Nested oracle loss differences. Supported-completion reachability is checked separately under the same interaction budget.](../../analysis/figures/portfolio/decomposition.svg)

The retrospective analysis locates a proposal bottleneck before policy selection: with unchanged evaluator rules, the menu search exposed nine additional supported completions. Public rules recovered most of the observed opportunity. In the repair pilot, a higher completion count raised utility in task management, while two additional incorrect scheduling outcomes outweighed its completion gain under the frozen costs.

## 10. Limitations and future research

Sparse class support left the original fitted-policy hypothesis unresolved. The one-question budget, shared synthetic templates, single local model, and bounded public action menu define the scope of the estimates. Hindsight may exploit private conditions unavailable at decision time. The 64-case repair comparison is descriptive and provides no statistical equivalence claim. Full inference replay and private oracle verification require restricted artifacts. Future work would benefit from independently authored tasks with validated state-level evaluators and enough independent families to estimate outcomes under each offered route.

## 11. Conclusion

The benchmark and nested oracles make distinct limitations measurable. The sealed study identifies where calibration support ran short. Retrospective replay identifies the opportunity available to better proposal generation. Matched retries show how additional useful completions can coexist with worse cost-sensitive reliability. Together these results support measuring solvability, proposal quality and the decision cost separately before investing in more model calls or a more complex selector.

## 12. Contributions and disclosure

Preetish Ubhrani directed the research and oversaw project decisions. AI assisted implementation, documentation and independent artifact review. A separate blinded AI reviewer assessed 68 scored routes across 24 siblings in 12 held-out families, with zero disagreements in that audit. [Audit receipt](../../analysis/tables/blinded-audit.json)

## 13. References

- [Selective question answering under domain shift](https://aclanthology.org/2020.acl-main.503/)
- [AgentAbstain](https://arxiv.org/abs/2607.10059)
- [Reinforced Agent](https://arxiv.org/abs/2604.27233)
- [SchemaShield-Lite](https://arxiv.org/abs/2610.23342)
- [Literature and methods index](../../docs/02_LITERATURE_REVIEW.md)

## 14. Reproducibility

The portable package includes implementation, tests, released aggregates, independently regenerable figures, and anonymous Phase III result pairs. Run `python3 -B analysis/scripts/verify_phase_iii_pairs.py` to reconstruct the matched retry comparisons. Full replay of restricted evaluator runs requires the original local artifacts. From the project root, regenerate the figures from the distributed aggregates with `python3 -B analysis/scripts/sealed_figures.py`. With the restricted local runs available, use these offline checks.

```sh
python3 -B analysis/scripts/sealed_summary.py | cmp - analysis/tables/sealed-summary.json
PYTHONPATH=src python3 -B analysis/scripts/phase_i_diagnosis.py | cmp - analysis/tables/phase-i-diagnosis.json
PYTHONPATH=src python3 -B analysis/scripts/phase_ii_design_capacity.py | cmp - analysis/tables/phase-ii-design-capacity.json
```

The Phase III run can be reproduced with its original source tree and restricted caches as described in the release guide.


[Reproduction guide](../../release/README.md) · [Claims ledger](../appendices/integrated-claims.tsv) · [Architecture detail](../figures/architecture.md)

## Appendix A. External feasibility review

AgentAbstain provided an independently authored comparison candidate. Its trace check verifies successful critical tool names. Argument correctness, resulting state and explicit abstention require further validation. The official terminal scoring uses a separate judge. Phase IV ended at pinned source and compatibility review. No external benchmark tasks ran. [Compatibility audit](../../docs/PHASE_IV_FEASIBILITY.md)
