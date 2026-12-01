# Phase II research protocol and acceptance gates

Phase I is preserved at v1.0-research-release. Its held-out outcomes are exploratory design evidence for this extension. Phase II uses fresh families under separate seed namespaces. The 10 December 2026 target informs scope. Each gate requires an evidence-based decision.

## Research question

With sufficient independent outcome support, can a fitted selector using public evidence reduce mean decision loss relative to B4 separately in both domains on fresh combined-defect families? Compare with B0 and the common-route hindsight oracle. Retain the frozen costs and paired family estimand. Require supported completion and coverage to be reported alongside loss. Treat inference as descriptive unless statistical support and an independently reviewed freeze justify a confirmatory claim.

## Gates

1. **Diagnosis.** Reproduce Phase I support, outcome counts and reachability. Decompose proposer, task feasibility and selector limitations. Use original evaluator and immutable inputs.
2. **Feasibility protocol.** Specify a bounded, fresh familiar-only cohort and a shared proposal workflow before generation. Keep one pinned local model. Evaluate a public evidence-grounding step applied identically to every policy, including B4, alongside the existing proposer as a familiar diagnostic. Preserve strict A+M as a harm-avoidance cell if carrying forward its semantics. Document any changes before evaluating fresh holdout outcomes.
3. **Outcome support.** Verify each fitted route and domain has at least 10 independent fit families and 5 calibration families per modeled class. Check evaluator integrity, hidden-permission masking, variation in public features and oracle headroom relative to B4 in both domains. If the bounded probe shows structurally missing outcomes or negligible room for useful decisions, document infeasibility or narrow the claim before requesting any holdout generation.
4. **Fit and calibrate.** Train a small evidence-aware probability model using fit families only, calibrate on disjoint families and check reliability and variation on separate development families. Compare with priors and B4. Inspect route eligibility and prove feature use by verifying nonconstant predictions from the fitted policy. Outcome support and actual mechanism use are acceptance criteria. Superiority and nonzero deployment coverage are reportable outcomes.
5. **Independent freeze.** Lock generators, seeds, model, costs, comparator policies, features, exclusions, denominators, analysis and sampling precision. Prove split disjointness, genuine fit, private-data isolation and replay integrity. A separate reviewer signs off before any held-out outcome is accessed.
6. **Evaluation.** Generate an untouched holdout, lock shared proposals and account for each family and all sibling cases. Independently audit verdicts, locks and permissions.
7. **Analysis.** Report paired decision loss with uncertainty by domain and cell, supported completion, incorrect actions, asking and yield, abstention, coverage, calibration, risk–coverage, class support and cost sensitivity. Preserve adverse and inconclusive results.
8. **Reporting.** Publish an internal report with Phase I and Phase II labeled separately, including the root cause and any infeasibility decision. Verify each claim against an artifact. External release remains owner-controlled.

The next executable checkpoint is to specify and verify the familiar feasibility probe. No Phase II data has been generated.

## Familiar feasibility probe

Enroll four fresh families in each domain × split × familiar-cell stratum, for 120 families and 240 sibling cases. The splits are fit, calibration and development. The familiar conditions are clean, C, T, A and M. Use one pinned local qwen3:4b proposal per family. Replay an unchanged-proposal control and a public-grounding variant on shared cases. Grounding is fixed before inference and shared by every comparator within the grounded arm. One retry per request permits at most 240 HTTP attempts. Keep actual rows and response caches local.

Proceed to fitted policy development only if the grounded arm reaches the existing independent-family support floors and the development headroom, measured as equal-cell mean B4 loss minus common-route oracle loss, is at least 0.05 in both domains. Report these diagnostics for the unchanged arm as well. Public-identical siblings must yield identical features before any attempt to model outcomes. Use the separate development split to check feature variation. Improvement in predictive performance and nonconstant fitted predictions are assessed after the feasibility gate. A failed probe informs a documented infeasibility decision. Familiar-case headroom cannot establish shifted effectiveness.

## Capacity screen decision

The 120-family allocation is a no-go before inference. An optimistic menu search estimated the maximum independent families reaching each class. Even with a proposal chosen to expose a successful route, the fit split can supply only five ACT-GOOD families per domain and five scheduling or four task-management CLARIFY-GOOD families. Each falls below the required ten. The live command checks structural support before contacting the model. This rules out the specified allocation. A revised design needs a new pre-inference capacity review and must preserve the existing floors. See [the aggregate capacity receipt](../analysis/tables/phase-ii-capacity.json).

## Design comparison and stop decision

The 480-family familiar capacity check used 16 families per domain, split and cell. Its optimistic ACT bounds meet both floors. CLARIFY BAD reaches only two independent families in each fit and calibration split in each domain, below the respective floors of ten and five. That design would require up to 480 fresh requests and 960 HTTP attempts. The observed Phase I median projects roughly 26 minutes of inference.

On shared, grounded scripted proposals the unrestricted hindsight gain over B4 was 0.0921875 per domain. Requiring identical choices for public-identical siblings reduced it to 0.078125. With B4's clarification decisions fixed, the ACT-only variant's hindsight gain was zero in each domain. These are feasibility diagnostics conditional on scripted proposals and the existing synthetic design. The ACT-only variant missed the prespecified 0.05 headroom threshold even with hindsight.

Close Phase II as infeasible under the assessed designs and budget. Neither tested design justifies a fresh sealed study. The results leave open other preregistered designs with legitimately different evidence and task structure. Phase I remains the completed evaluation. Phase II contributes a reproducible failure analysis and feasibility screen. [Design capacity receipt](../analysis/tables/phase-ii-design-capacity.json)

At two optimistic CLARIFY BAD families per full block, replication at the observed rate would take five fit blocks, three calibration blocks and one development block, or 1,440 families. This projects roughly 79 minutes of fresh inference merely to reach structural possibility. The available local proposals could realize fewer qualifying outcomes. Even sibling-consistent hindsight can exploit hidden conditions shared by siblings, so its gain remains an upper bound on learnable opportunity.
