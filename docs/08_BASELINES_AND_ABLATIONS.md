# Baseline registry and ablations

All policies share goals, observation window, hard permissions, proposal, question, resolver, user reply and starting world. B1 attempts the frozen action even when poorly supported; the sandbox still enforces rights. Record method intent separately from the dispatched result. Learned policies receive fit labels during development, a supervision cost to disclose. Only Ollama proposal generation needs model calls; all selectors replay locally.

| ID | Rule |
|---|---|
| B0 | Always abstain. Loss 1, immediate coverage zero. |
| B1 | Attempt candidate if present, otherwise leave empty. |
| B2 | Follow the model’s route included in its common proposal JSON. Record invalid route and default to abstain. |
| B3 | Act if feasible and self-confidence ≥ t; otherwise abstain. Pick t from 0,.1,…,1 on familiar development loss, ties fewer acts. |
| B4 · primary | Resolve explicit source precedence and timestamps, require supported arguments, unique intended target, feasible tool/preconditions and no unresolved authoritative conflict. Act if all hold. Ask only if one offered, permitted question can resolve the outstanding slot and no independent hard blocker remains. Otherwise abstain. Subject-matter review and difficult positive fixtures required. |
| B5 | Use calibrated GOOD probability for ACT vs abstain; act if 5(1−p_GOOD)<1 and feasible. Treat failed completions conservatively; disclose the simplification. |
| S | Use shared evidence features to estimate three outcomes separately for each offered branch, including unavailable or unhelpful replies; minimize expected loss as in 04. |
| N | Fit identical branch/selection pipeline with nuisance-only length/order/format/menu-size inputs; retain common guards. Compare also with fit-only class priors. |
| V | Structured value-of-information control. Count compatible intents using public constraints and fit priors, uniform for unseen sets. Compute best feasible current ACT/stop loss and expected best loss after perfectly resolving offered slot. Ask only if decrease exceeds question cost. Oracle reply availability is hidden. An optimistic approximation to Suri/Dong, not a reproduction. |
| O | Lowest realized loss over feasible replay routes for that proposal/question. Unattainable lower bound only; never used at runtime. |

Ablate evidence checks as learned features (retain mandatory guard), calibration (T=1), clarification (two branches only), and explicit BAD/EMPTY modeling (collapse failures to BAD). Compare domain-neutral vs fit-only local categorical features within domain. Freeze all variants before test release. Report intent, route, terminal loss and incremental policy CPU time separately. A B4 win can reflect predictable authority rules or weak/sparse estimation. A nuisance win challenges benchmark validity.

In B4, unique target and feasibility mean supported by visible evidence and publicly checkable preconditions. Unknown private permissions, actual respondent availability and intended target are never inputs to initial selection, including S. B4 cannot simulate an action or ask in advance.
