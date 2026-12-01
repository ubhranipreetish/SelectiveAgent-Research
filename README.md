# SelectiveAgent

[Download the public release](https://github.com/ubhranipreetish/SelectiveAgent-Research/releases/tag/v1.2-publication) · [MIT license](LICENSE)

SelectiveAgent studies when local tool-using models should act, clarify, abstain, or repair a proposal under incomplete or conflicting evidence. The studies use synthetic scheduling and task management with state-based evaluation.

## Research at a glance

| Phase | Result |
|---|---|
| I · Sealed pilot | 224 families and 448 cases. Sparse support triggered universal abstention. The learned-policy hypothesis remains unresolved. |
| II · Diagnosis | Retrospective replay found 1/128 supported completions with frozen-proposal hindsight, 10/128 with menu hindsight, and 8/128 with a public-evidence proposer and B4. All ten menu opportunities were conflict-plus-staleness cases. |
| III · Repair pilot | Public defect labels and count-aware reconsideration produced the same paired routes, outcomes, and losses on 64 cases. Both increased completions. Scheduling loss rose and task-management loss fell. |
| IV · External validity review | Inspected AgentAbstain releases and scoring. Closed before task execution because local outcome scoring and isolated execution remained unverified. |

- [Start here](START_HERE.md) for the full evidence map and exact ZIP verification steps
- [Integrated technical report](report/paper/integrated-report.md) and [academic PDF](report/paper/integrated-report.pdf)
- [Research brief](report/research-brief.md), [architecture](report/figures/architecture.md), and [claims ledger](report/appendices/integrated-claims.tsv)
- [Original Phase I report](report/paper/report.md), [figures](analysis/README.md), and [reproduction guide](release/README.md)

AI assisted implementation, writing and review. A separate blinded AI reviewer assessed 68 scored routes across 12 held-out families. [Audit receipt](analysis/tables/blinded-audit.json)

## Verify the package

From the extracted release or repository root, run the portable checks with Python 3.12 and its standard library. They run the four test suites, verify regenerated figures against the distributed checksums, and reconstruct the anonymous Phase III paired results.

```sh
sh release/verify_portable.sh
```

Recomputing the sealed aggregate requires the original restricted evaluator run. The reproduction guide documents which checks work from an extracted ZIP or clone and which require those local artifacts. [Reproduction guide](release/README.md)
