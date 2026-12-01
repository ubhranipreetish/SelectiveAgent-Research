# Milestone acceptance gates

## Independent Research Supervisor Review and Acceptance

M0 is a historical decision. For M1–M6 the delegated supervisor accepts or rejects each stage after an independent scientific review and evidence check. Record actual reviewer, criteria, defects, resolution, limitations, evidence and rationale. Every gate records actual inputs, changed paths, test invocation and outcome, data-quality checks, exceptions, reviewer, date and approval in STATUS. Progression requires a passing gate. Engineering correctness, completeness and integrity determine the gates. Effect direction never determines advancement.

**M0 checklist:** (1) researcher restates 01/04 question and joint hypothesis; (2) compares exact design with CASEL/Kamath/Suri and accepts extension framing; (3) enumerates familiar and withheld cells; (4) hand-adjudicates one transition per environment; (5) traces strong rule including resolvable conflicts; (6) reviews public/private feature allowlist; (7) explains observationally indistinguishable worlds and nuisance tests; (8) checks loss and intersection–union examples; (9) records local hardware/model availability and capacity, with throughput deferred to M1; (10) accepts pilot fallback. Require applicant decision on costs, mixtures and effort. No model run at M0. If capacity is unknown, only a bounded M1 pilot may later be authorized. Full Stage C feasibility remains conditional.

## M0 · Scientific design review

**Prerequisite:** none. **Paths and deliverables:** docs/DECISION_LOG.md, docs/STATUS.md.

Review 00–16, closest papers, loss arithmetic, regime support table and toy transitions. Record hardware/time envelope and researcher explanation.

**Acceptance evidence:** All ten checks below have evidence or an explicit pilot-only limitation. Human sign-off required.

**Failure and researcher review:** Resolve scope conflicts and missing feasibility evidence here before any code. Advance after recorded supervisor acceptance.

## M1 · Stage A disposable end-to-end pilot

**Prerequisite:** M0. **Paths and deliverables:** src/selectiveagent/core/contracts.py, environments/{scheduling,task_management}/adapter.py, agents/ollama.py, evaluation/replay.py under src/selectiveagent, tests/{fixtures,unit,integration,evaluation}, experiments/pilot/plan.yaml.

Define public/private types, one-slot reply, local proposer, hard enforcer, independent state predicates and a rule route. Replay two singleton/clean families × two siblings per domain.

**Acceptance evidence:** Both adapters accept the same interface; every case has verifiable branch traces; denied writes preserve all state; two candidate replays match hashes. Log throughput/failures.

**Failure and researcher review:** If leakage, adverse external effects or incorrect goal scoring occur, repair disposable fixtures and rerun. Independent AI reviewer checks one family per domain and all four reserved fixtures. Advance after recorded supervisor acceptance.

## M2 · Stage B benchmark and adjudication

**Prerequisite:** M1. **Paths and deliverables:** data/templates/, data/manifests/splits.json, src/selectiveagent/experiments/generate.py, tests/leakage/test_splits.py, tests/evaluation/test_truth.py, docs/DECISION_LOG.md.

Generate familiar groups only for development, describe provenance and blind audit; build sealed-generation spec. Audit class support and nuisance cues.

**Acceptance evidence:** Zero family overlap; no shift joints in fit/cal/dev; all near-duplicates dispositioned; identical visible worlds have identical features; blinded independent audit per document 06 documented with actual reviewer type, discrepancies and claim limits.

**Failure and researcher review:** Version/regenerate before fitting on defect; independent reviewer audits the oracle, permissions and label disputes. Advance after recorded supervisor acceptance.

## M3 · Fit baselines and freeze Stage C

**Prerequisite:** M2. **Paths and deliverables:** src/selectiveagent/{evidence/features,policies/select,calibration/fit}.py, analysis/scripts/metrics.py, configs/freeze.yaml, tests/unit/test_costs.py, tests/leakage/test_features.py.

Implement B0–B5,S,N,V,O and ablations. Fit/calibrate on disjoint familiar families, choose thresholds on development; size Stage C. Freeze both transfer directions and costs.

**Acceptance evidence:** Toy metrics pass; only public decision-time data used; class and family support, hardware budget and hash manifest recorded. Sparse branch uses documented fallback.

**Failure and researcher review:** Reduce to declared pilot if precision/runtime/support fail; do not change costs to improve results. Supervisor freezes comparators, sizes and sealed release. Advance after recorded supervisor acceptance.

## M4 · Locked ID and shifted evaluation

**Prerequisite:** M3. **Paths and deliverables:** src/selectiveagent/experiments/run.py, experiments/{in_distribution,evidence_shift}/plan.yaml, tests/integration/test_lock.py, runs/<id>/.

Generate sealed families per manifest, lock proposals in both domains before private scoring. Replay all policies with identical budgets.

**Acceptance evidence:** All enrolled rows accounted for; zero unauthorized state changes; approved oracle bounds hold on common feasible sets. Raw failures retained.

**Failure and researcher review:** Resume same cache key after transport failure. Quarantine changed runs. Independent reviewer examines deviations and checks enrollment. Advance after recorded supervisor acceptance.

## M5 · Statistical analysis and transfer

**Prerequisite:** M4. **Paths and deliverables:** analysis/scripts/{inference,transfer,plots}.py, experiments/ablations/plan.yaml, analysis/{tables,figures}/, tests/unit/test_statistics.py.

Run stratified family bootstrap, directional test if valid, source-only transfer, ablations, costs and blinded audit.

**Acceptance evidence:** Same-policy difference zero, bootstrap preserves cells, identical transfer artifact hashes, denominators and uncertainty supplied by domain.

**Failure and researcher review:** Downgrade after compromised holdout or sample shortfall. Independent reviewer checks examples, intervals and unsupported comparisons. Advance after recorded supervisor acceptance.

## M6 · Reproducible report and portfolio

**Prerequisite:** M5 or explicit documented pilot path. **Paths and deliverables:** report/paper/report.md, report/appendices/claims.tsv, report/figures/, release/README.md, README.md.

Rebuild headline figures and tables in fresh local environment from locked traces. Write report, CV evidence and interview explanation.

**Acceptance evidence:** All numerical claims trace to immutable rows and replayed aggregates. Independent reviewer reproduces one table and records limitations and attribution.

**Failure and researcher review:** Remove unsupported claims, preserve negative findings, label incomplete run. Supervisor approves internal conclusions; the applicant controls external release and submission. Advance after recorded supervisor acceptance.

M1 additionally requires all four quarantined C+T / A+M evaluator fixtures in document 05. Record successful-transition and noncompletion assertions separately. No inference, fitting, tuning or comparisons on these fixtures. Record a local-model blocker separately from passing offline tests.
