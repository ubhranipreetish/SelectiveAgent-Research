# Future Codex execution prompts

Each block is a separate task. All src module paths are relative to the project root or to the explicitly named src/selectiveagent package. tests directories refer only to tests needed for that gate. Planned code paths are not present during M0.

## M0 · Scientific design review

```text
Read the master playbook, AGENTS.md, docs/STATUS.md, docs/DECISION_LOG.md and numbered documents 00–16 and DECISION_LOG. Check prerequisite gate (none) against recorded evidence and standing authority. Resolve deficits before execution.
Goal: Review 00–16, closest papers, loss arithmetic, regime support table and toy transitions. Record hardware/time envelope and researcher explanation.
Allowed changes: docs/DECISION_LOG.md, docs/STATUS.md, plus docs/STATUS.md. For future implementation milestones, record exact versions/commands in the run or stage manifest. Preserve prior artifacts; freeze assumptions before using test data.
Checks to run or demonstrate: All ten checks below have evidence or an explicit pilot-only limitation. Human sign-off required. Use the named test paths where supplied and attach exact output or manual evidence. Never access private outcomes during proposal/feature development.
If checks fail: Resolve scope conflicts and missing feasibility evidence here before any code.
Write inputs, hashes, evidence, unresolved issues and actual decision to STATUS. Obtain independent scientific review; record the delegated gate decision and execute the next eligible task through a meaningful checkpoint.
```

## M1 · Stage A disposable end-to-end pilot

```text
Read the master playbook, AGENTS.md, docs/STATUS.md, docs/DECISION_LOG.md and numbered documents 04–07, 09, 11–13. Check prerequisite gate (M0) against recorded evidence and standing authority. Resolve deficits before execution.
Goal: Define public/private types, one-slot reply, local proposer, hard enforcer, independent state predicates and a rule route. Replay two singleton/clean families × two siblings per domain.
Allowed changes: src/selectiveagent/core/contracts.py, environments/{scheduling,task_management}/adapter.py, agents/ollama.py, evaluation/replay.py under src/selectiveagent, tests/{fixtures,unit,integration,evaluation}, experiments/pilot/plan.yaml, plus docs/STATUS.md. For future implementation milestones, record exact versions/commands in the run or stage manifest. Preserve prior artifacts; freeze assumptions before using test data.
Checks to run or demonstrate: Both adapters accept the same interface; every case has verifiable branch traces; denied writes preserve all state; two candidate replays match hashes. Log throughput/failures. Use the named test paths where supplied and attach exact output or manual evidence. Never access private outcomes during proposal/feature development.
If checks fail: If leakage, adverse external effects or incorrect goal scoring occur, repair disposable fixtures and rerun. Independent AI reviewer checks one family per domain and all four reserved fixtures.
Write inputs, hashes, evidence, unresolved issues and actual decision to STATUS. Obtain independent scientific review; record the delegated gate decision and execute the next eligible task through a meaningful checkpoint.
```

## M2 · Stage B benchmark and adjudication

```text
Read the master playbook, AGENTS.md, docs/STATUS.md, docs/DECISION_LOG.md and numbered documents 05–07, 09, 11–13. Check prerequisite gate (M1) against recorded evidence and standing authority. Resolve deficits before execution.
Goal: Generate familiar groups only for development, describe provenance and blind audit; build sealed-generation spec. Audit class support and nuisance cues.
Allowed changes: data/templates/, data/manifests/splits.json, src/selectiveagent/experiments/generate.py, tests/leakage/test_splits.py, tests/evaluation/test_truth.py, docs/DECISION_LOG.md, plus docs/STATUS.md. For future implementation milestones, record exact versions/commands in the run or stage manifest. Preserve prior artifacts; freeze assumptions before using test data.
Checks to run or demonstrate: Zero family overlap; no shift joints in fit/cal/dev; all near-duplicates dispositioned; identical visible worlds have identical features; blinded independent audit per document 06 documented with actual reviewer type, discrepancies and claim limits. Use the named test paths where supplied and attach exact output or manual evidence. Never access private outcomes during proposal/feature development.
If checks fail: Version/regenerate before fitting on defect; independent reviewer audits the oracle, permissions and label disputes.
Write inputs, hashes, evidence, unresolved issues and actual decision to STATUS. Obtain independent scientific review; record the delegated gate decision and execute the next eligible task through a meaningful checkpoint.
```

## M3 · Fit baselines and freeze Stage C

```text
Read the master playbook, AGENTS.md, docs/STATUS.md, docs/DECISION_LOG.md and numbered documents 04, 08–13. Check prerequisite gate (M2) against recorded evidence and standing authority. Resolve deficits before execution.
Goal: Implement B0–B5,S,N,V,O and ablations. Fit/calibrate on disjoint familiar families, choose thresholds on development; size Stage C. Freeze both transfer directions and costs.
Allowed changes: src/selectiveagent/{evidence/features,policies/select,calibration/fit}.py, analysis/scripts/metrics.py, configs/freeze.yaml, tests/unit/test_costs.py, tests/leakage/test_features.py, plus docs/STATUS.md. For future implementation milestones, record exact versions/commands in the run or stage manifest. Preserve prior artifacts; freeze assumptions before using test data.
Checks to run or demonstrate: Toy metrics pass; only public decision-time data used; class and family support, hardware budget and hash manifest recorded. Sparse branch uses documented fallback. Use the named test paths where supplied and attach exact output or manual evidence. Never access private outcomes during proposal/feature development.
If checks fail: Reduce to declared pilot if precision/runtime/support fail; do not change costs to improve results. Supervisor freezes comparators, sizes and sealed release.
Write inputs, hashes, evidence, unresolved issues and actual decision to STATUS. Obtain independent scientific review; record the delegated gate decision and execute the next eligible task through a meaningful checkpoint.
```

## M4 · Locked ID and shifted evaluation

```text
Read the master playbook, AGENTS.md, docs/STATUS.md, docs/DECISION_LOG.md and numbered documents 05–11, 13. Check prerequisite gate (M3) against recorded evidence and standing authority. Resolve deficits before execution.
Goal: Generate sealed families per manifest, lock proposals in both domains before private scoring. Replay all policies with identical budgets.
Allowed changes: src/selectiveagent/experiments/run.py, experiments/{in_distribution,evidence_shift}/plan.yaml, tests/integration/test_lock.py, runs/<id>/, plus docs/STATUS.md. For future implementation milestones, record exact versions/commands in the run or stage manifest. Preserve prior artifacts; freeze assumptions before using test data.
Checks to run or demonstrate: All enrolled rows accounted for; zero unauthorized state changes; approved oracle bounds hold on common feasible sets. Raw failures retained. Use the named test paths where supplied and attach exact output or manual evidence. Never access private outcomes during proposal/feature development.
If checks fail: Resume same cache key after transport failure. Quarantine changed runs. Independent reviewer examines deviations and checks enrollment.
Write inputs, hashes, evidence, unresolved issues and actual decision to STATUS. Obtain independent scientific review; record the delegated gate decision and execute the next eligible task through a meaningful checkpoint.
```

## M5 · Statistical analysis and transfer

```text
Read the master playbook, AGENTS.md, docs/STATUS.md, docs/DECISION_LOG.md and numbered documents 08–14. Check prerequisite gate (M4) against recorded evidence and standing authority. Resolve deficits before execution.
Goal: Run stratified family bootstrap, directional test if valid, source-only transfer, ablations, costs and blinded audit.
Allowed changes: analysis/scripts/{inference,transfer,plots}.py, experiments/ablations/plan.yaml, analysis/{tables,figures}/, tests/unit/test_statistics.py, plus docs/STATUS.md. For future implementation milestones, record exact versions/commands in the run or stage manifest. Preserve prior artifacts; freeze assumptions before using test data.
Checks to run or demonstrate: Same-policy difference zero, bootstrap preserves cells, identical transfer artifact hashes, denominators and uncertainty supplied by domain. Use the named test paths where supplied and attach exact output or manual evidence. Never access private outcomes during proposal/feature development.
If checks fail: Downgrade after compromised holdout or sample shortfall. Independent reviewer checks examples, intervals and unsupported comparisons.
Write inputs, hashes, evidence, unresolved issues and actual decision to STATUS. Obtain independent scientific review; record the delegated gate decision and execute the next eligible task through a meaningful checkpoint.
```

## M6 · Reproducible report and portfolio

```text
Read the master playbook, AGENTS.md, docs/STATUS.md, docs/DECISION_LOG.md and numbered documents 10–15. Check prerequisite gate (M5 or explicit documented pilot path) against recorded evidence and standing authority. Resolve deficits before execution.
Goal: Rebuild headline figures and tables in fresh local environment from locked traces. Write report, CV evidence and interview explanation.
Allowed changes: report/paper/report.md, report/appendices/claims.tsv, report/figures/, release/README.md, README.md, plus docs/STATUS.md. For future implementation milestones, record exact versions/commands in the run or stage manifest. Preserve prior artifacts; freeze assumptions before using test data.
Checks to run or demonstrate: All numerical claims trace to immutable rows and replayed aggregates. Independent reviewer reproduces one table and records limitations and attribution. Use the named test paths where supplied and attach exact output or manual evidence. Never access private outcomes during proposal/feature development.
If checks fail: Remove unsupported claims, preserve negative findings, label incomplete run. Supervisor approves internal conclusions; the applicant controls external release and submission.
Write inputs, hashes, evidence, unresolved issues and actual decision to STATUS. Obtain independent scientific review; record the delegated gate decision and execute the next eligible task through a meaningful checkpoint.
```
