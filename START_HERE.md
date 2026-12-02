# Start here

SelectiveAgent asks when a local tool-using model should act, clarify, abstain, or repair its proposal under incomplete or conflicting evidence. The work uses state-based scoring in synthetic scheduling and task management. [Read online](https://ubhranipreetish.github.io/SelectiveAgent-Research/research-report.html) · [Academic report](report/paper/integrated-report.pdf) · [One-page brief](report/research-brief.md) · [Architecture](report/figures/architecture.md)

| Phase | Main finding |
|---|---|
| I · Sealed preliminary study | Sparse outcome support triggered abstention on all 448 cases. Neither the fallback nor B4 completed a shifted case. [Sealed aggregate](analysis/tables/sealed-summary.json) |
| II · Retrospective diagnosis | Supported completion on 128 shifted cases rose from 1 with original-proposal hindsight to 10 with full-menu hindsight. A public-evidence proposer with B4 completed 8. All 10 menu-reachable cases came from conflict plus staleness, five per domain. [Diagnosis](report/appendices/phase-i-failure-diagnosis.md) |
| III · Disposable repair pilot | Both retries increased completions. Scheduling also had more incorrect outcomes and higher loss. Task management had lower loss. Specific defect labels and count-aware reconsideration yielded identical paired decisions, outcomes, and losses. [Pilot report](report/appendices/phase-iii-repair-feasibility.md) |
| IV · External feasibility | Pinned and inspected AgentAbstain. Scoring and local isolation constraints prevented external execution. [Compatibility audit](docs/PHASE_IV_FEASIBILITY.md) |

## Verify from the ZIP

Extract the release and change into its SelectiveAgent directory. Use Python 3.12 and run:

```sh
sh release/verify_portable.sh
```

The portable suite needs only the Python standard library and standard shell utilities. No package installation, Git metadata, API key or model is required. The [reproduction guide](release/README.md) and [audit record](docs/INDEPENDENT_AUDIT_RESOLUTION.md) describes owner-side replay and restricted inputs. [Claim-by-claim ledger](report/appendices/integrated-claims.tsv)

## Scope

The portable package contains source, tests, sanitized cohort exclusions, paired results and aggregates. The locked evaluation runs and private seeds remain restricted. The package includes earlier synthetic pilot fixtures and receipts. Hindsight estimates describe opportunity under the simulator's action menu and one-question budget. The repair pilot used one model and a small synthetic cohort. Identical observed losses do not establish statistical equivalence. AI assisted development and review. The blinded AI audit covered 68 scored route judgments across 12 families.
