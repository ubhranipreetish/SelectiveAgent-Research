# Design revision history

Earlier design: paired action/question proposals, controlled document QA and workflow, and a primary test of learned vs rule loss on new families. Current design retains shared proposals, one-question replay, independent ground truth, group splits, calibration diagnostics, transfer, and explicit negative-result reporting.

| Revision | Reason |
|---|---|
| Replace QA/workflow with scheduling and task records | Both now require verifiable state transitions under common action semantics. |
| Primary test restricted to withheld C+T and A+M combinations | Directly measures relative reliability under an identified change in joint evidence support. |
| Replace fixed 900-case expectation with A/B/C sizing | Precision, support and runtime must be measured before committing. |
| Use a common 0/5/1 loss and .25 question cost | Makes action tradeoffs inspectable, with earlier variable-severity idea deferred to sensitivity. |
| Add CASEL, deterministic pre-action checks and nuisance control | Raises the novelty bar and exposes synthetic shortcuts. |
| Seven signed M0–M6 gates and numbered documents | Prevents duplicated specifications and premature implementation. Retained original file names as links to their new owners. |

## Skeptical review and five corrections

1. **Overlap.** CASEL is the closest policy. Claim a controlled robustness test and cite it; comparing two local adapters alone adds little.
2. **Synthetic realism.** The shift is genuine by generator construction but may have unrealistic prevalence. Balance cells, expose resolutions and publish generator limitations. A rule can reasonably win on explicit authority and permissions. Learned scores are useful only where public evidence predicts residual uncertainty and replies have variable value.
3. **Oracle and cue leakage.** Design separation does not prove isolation. Require private-world swaps, nuisance-only controls, near-match audits and independently authored state predicates before interpreting any gain.
4. **Precision and calibration.** Family count and rare branch outcomes are unknown. Gate inference on effective support, runtime and variance. Low ECE is neither safety certification nor a guarantee on a new shift.
5. **Scope.** Two accurate evaluators and independent adjudication are prerequisites. Prioritize the two-domain pilot and reproducible report before adding models, longer trajectories or external validity studies.

Reliability is measured through terminal goal satisfaction, harm, coverage, useful questions and loss. Always stopping is an explicit control. The directional intersection–union test applies only when both domain designs pass the statistical gate. Report separate effects and a negative or inconclusive outcome. No benchmark has yet run.

| Planning assessment | /10 | Main weakness |
|---|---:|---|
| Scientific originality | 5 | Prior gating and shift studies already exist. |
| Question clarity | 9 | Two specified withheld cells restrict the scope. |
| Experimental validity | 7 | Correctness depends on independently implemented predicates. |
| Statistical rigour | 8 | Family-level estimand is explicit; precision unknown. |
| Benchmark quality | 6 | Authentic ambiguity and nuisance robustness remain untested. |
| Reproducibility | 7 | Manifests are specified; clean replay is pending. |
| Feasibility | 6 | Hardware throughput and audit time are unmeasured. |
