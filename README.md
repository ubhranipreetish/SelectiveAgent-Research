# SelectiveAgent: Investigating Autonomous Agent Reliability Under Evidence Shift

**Preetish Ubhrani** · Independent Undergraduate Research

Newton School of Technology, Rishihood University, India · December 2026

[Research website](https://ubhranipreetish.github.io/SelectiveAgent-Research/) · [Read the academic report](https://ubhranipreetish.github.io/SelectiveAgent-Research/research-report.html) · [PDF and release artifacts](https://github.com/ubhranipreetish/SelectiveAgent-Research/releases/tag/v1.4-latex-report) · [Research brief](report/research-brief.md)

## Research contributions

SelectiveAgent evaluates how a local tool-using model acts, clarifies, abstains, or repairs a proposal when public evidence is incomplete or conflicting. It combines paired synthetic scenarios, sandbox execution and a separate private evaluator to distinguish limits on task feasibility, proposal quality and selection.

![System architecture](analysis/figures/portfolio/architecture.svg)

- **Sealed evaluation.** 224 families and 448 cases across scheduling and task management. Sparse outcome support activated the prior fallback, which abstained on every case. [Sealed aggregate](analysis/tables/sealed-summary.json)
- **Oracle diagnosis.** On 128 shifted cases, frozen-proposal hindsight completed 1, full-menu hindsight completed 10, and retrospective public-proposer replay with B4 completed 8. [Diagnostic evidence](analysis/tables/phase-i-diagnosis.json)
- **Matched repair pilot.** Across 64 cases, specific defect feedback and count-aware retry produced identical paired decisions, outcomes and losses. Both increased supported completions. Mean loss rose in scheduling and fell in task management. [Anonymous paired results](analysis/tables/phase-iii-paired.tsv)

![Retrospective supported completion counts](analysis/figures/portfolio/oracle-opportunity.svg)

![Retry outcomes by method and domain](analysis/figures/portfolio/retry-outcomes.svg)

## Scope

The intended fitted-policy comparison remains unresolved. Results are descriptive for the tested local model and synthetic task distribution. Hindsight uses private evaluation information. The external benchmark phase ended at compatibility review before any AgentAbstain task execution. Full inference and private oracle replay require owner-side artifacts. [Claims ledger](report/appendices/integrated-claims.tsv) · [External feasibility review](docs/PHASE_IV_FEASIBILITY.md)

## Reproduce and cite

With Python 3.12, run this command from a clone or extracted release ZIP:

```sh
sh release/verify_portable.sh
```

The command runs 68 tests, checks Phase II and III receipts and regenerates the audited figures. The [reproduction guide](release/README.md) covers restricted replay and the [LaTeX build](report/paper/README.md). Cite the independent technical report using [CITATION.cff](CITATION.cff) or the [website BibTeX](https://ubhranipreetish.github.io/SelectiveAgent-Research/#reproduce).

Preetish Ubhrani directed the research and oversaw the project. AI assisted implementation, documentation and independent artifact review. Original software and associated documentation are [MIT licensed](LICENSE). [Third-party attributions](release/PUBLICATION.md)
