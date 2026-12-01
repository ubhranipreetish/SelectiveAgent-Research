# System architecture and repository map

```mermaid
flowchart LR
  W[Private world builder] --> O[Public observation]
  O --> M[Local Ollama proposal]
  O --> V[Evidence verifier]
  M --> V
  V --> P[Shared selective policy]
  P --> R[Sandbox dispatch / one reply]
  W --> R
  R --> E[Independent private evaluator]
  E --> T[Locked outcome traces]
  T --> Z[Grouped analysis and report]
```

| Planned module under src/selectiveagent | Contract and dependencies |
|---|---|
| core | Goal(text, constraints), Observation(goal, public state, evidence), ToolSpec(name, typed args, rights). Common schema validation only. |
| environments/scheduling | Render meeting evidence, bind timezone/target reply, execute from a copied calendar, return Transition(before, after, attempted, blocked). |
| environments/task_management | Render records and prerequisites, bind one slot, execute from copied records. Same transition interface. |
| agents | Loopback Ollama only, pinned digest. Observation → Proposal(action, args, evidence refs, slot request, self-confidence, suggested route). One serialized response shared by all selectors. |
| evidence | EvidenceRef(source, entity, relation, timestamp, authority); public checks → Features(support, freshness, conflict, required fields, visible permissions, feasible alternatives, slot relevance, confidence and missingness). |
| calibration | Fit-only transforms and branch classifiers; held-out calibration → versioned parameters mapping features to GOOD/BAD/EMPTY probabilities. |
| policies | Features, candidate, allowed routes and fixed costs → Decision(route, predicted loss, reason). Same policy code for both adapters, with no raw domain identifiers. |
| evaluation | Private goal/state plus Transition → Verdict(terminal outcome, unauthorized attempt, unsupported or collateral flags). Never imported by policy. |
| experiments | Run split-specific orchestration, immutable request caches and isolated counterfactual replay. One adapter-specific resolver and enforcer is shared across all policies for that adapter. |
| utils | Hashing, seeded ordering, atomic writes, timing, structured logs; no task-specific scoring. |

Root README and playbook are entry points; AGENTS governs future execution. docs owns decisions; references owns citation metadata and reading notes. configs stores future versioned parameters. data/templates contains generator text; public contains observations; private contains world truth; manifests records group membership and checksums. tests/fixtures holds authored cases, unit covers formulas, integration covers end-to-end contracts, leakage guards information boundaries and evaluation checks private predicates. experiments/{pilot,in_distribution,evidence_shift,ablations} contains future run definitions. analysis/scripts consumes locked traces to produce figures and tables. report/paper, figures and appendices contain reader-facing material. runs holds local immutable outputs; release holds human-approved reproducibility bundles. Source dependencies proceed from core to adapters/verifier to policy; private scoring runs separately after proposals lock. Invalid model output is recorded and uses feasible fallback, usually EMPTY; transient transport may retry once, then pause/resume under identical key. Report all failures.

Decision code accepts public Observation and Proposal only. Build each request from an explicit allowlist. The Ollama service receives only the serialized public request. Test the public module import graph for dependencies on private sim/evaluation code; also test serialization and private-world substitution.
