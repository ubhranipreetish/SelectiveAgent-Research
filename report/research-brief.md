# SelectiveAgent · Research brief

**Preetish Ubhrani** · Independent Undergraduate Research

Newton School of Technology, Rishihood University, India · December 2026

[Research website](https://ubhranipreetish.github.io/SelectiveAgent-Research/) · [Browser-readable report](https://ubhranipreetish.github.io/SelectiveAgent-Research/research-report.html)

SelectiveAgent asks when a tool-using language model should act, clarify, or abstain as evidence becomes unreliable. The project uses one local Qwen3-4B model, synthetic scheduling and task management, deterministic replay, and evaluator-side checks for permissions and supported state changes.

**Phase I · Preliminary evaluation.** On 224 sealed families and 448 cases, too few independent families supported all modeled outcomes. The fallback abstained on every case. Under combined evidence defects, it tied B4 in scheduling and had 0.0078 lower mean loss in task management. The descriptive interval included zero. Neither policy completed a shifted case.

**Phase II · Root-cause diagnosis.** With frozen model proposals, even hindsight could complete only 1 of 128 shifted cases. Searching valid routes and proposals raised the observed ceiling to 10. A public-evidence proposer with B4 recovered 8 of those 10 in retrospective replay. All ten menu-reachable cases had conflict plus staleness, five per domain. The ambiguity-plus-missing-support cases offered zero reachable completions under the simulator’s one-question budget. Two follow-up designs failed either clarification class support or the prespecified opportunity screen for improvement over B4.

**Phase III · Repair pilot.** On 32 new families and 64 cases, count-aware reconsideration and specific public defect labels used the same initial proposal and retry allowance. Deployed decisions, outcomes and losses matched on every paired case. Both retry arms increased scheduling completions from 11 to 13 and incorrect outcomes from 2 to 4, raising mean loss from 1.0000 to 1.15625. Task-management completions rose from 11 to 15 with zero incorrect outcomes, lowering mean loss from 0.796875 to 0.703125. The deterministic proposer completed all 22 observed feasible cases in each domain with zero incorrect executions. These are descriptive findings from the tested local configuration. [Anonymous paired evidence](../analysis/tables/phase-iii-paired.tsv)

**Phase IV · External benchmark investigation.** The AgentAbstain source review identified outcome-scoring and isolation gaps for a local-only adaptation. No external tasks ran. [Compatibility audit](../docs/PHASE_IV_FEASIBILITY.md)

The main contribution is a controlled evaluation and oracle diagnosis that identifies where achievable actions are lost. The public package includes 68 portable tests, anonymous paired outcomes and regenerable figures. The study does not establish a learned-policy advantage or external generalization. AI assisted implementation and review. A separate blinded AI reviewer assessed 68 scored routes across 12 held-out families. [Audit receipt](../analysis/tables/blinded-audit.json) [Integrated report](paper/integrated-report.md) · [Reproduction guide](../release/README.md)
