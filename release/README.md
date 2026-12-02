# Preliminary research package

The private repository contains the [report](../report/paper/report.md), source, synthetic development fixtures, tests, [frozen protocol](../configs/stage-c-pilot.json), [implementation and seed commitments](../configs/stage-c-release.json), and [aggregate analysis](../analysis/README.md). The aggregate includes the evaluator output hash and findings by domain and study condition. The [blind audit receipt](../analysis/tables/blinded-audit.json) records the independent AI review without exposing individual judgments.

## Reproduce the portable figures

From the project root, use Python 3.12 with its standard library. The [sealed summary](../analysis/tables/sealed-summary.json) is the input. The plot script regenerates the tracked SVG files deterministically.

```sh
python3 -B analysis/scripts/sealed_figures.py
shasum -a 256 -c release/figures.sha256
```

View the [paired loss](../analysis/figures/paired-loss.svg), [calibration](../analysis/figures/calibration.svg), and [risk–coverage](../analysis/figures/risk-coverage.svg) figures directly.

## Verify against the restricted evaluator run

The project owner can recompute the summary from the existing files under `runs/stage-c-pilot/`. Keep the original files in place. The check validates the raw result hash against the recorded M4 aggregate and validates the proposal checksum against the request digest before calculating statistics.

```sh
python3 -B analysis/scripts/sealed_summary.py | cmp - analysis/tables/sealed-summary.json
```

The original run, raw evaluator judgments, blinded packets, and root seed are restricted local artifacts. A fresh clone supports fixture testing, aggregate inspection and figure reproduction. Full sealed verification requires access to the original run. The pinned local model and prompt are recorded in the release inputs for provenance.

## Distribution

This package is prepared for the existing private repository. Public distribution requires owner approval, a version-history audit for sensitive material, and a decision on licensing.

## Integrated portfolio

The [integrated report](../report/paper/integrated-report.md) distinguishes the sealed preliminary study, the retrospective diagnosis, the disposable repair pilot, and the external compatibility review. See the [academic PDF](../report/paper/integrated-report.pdf), [research brief](../report/research-brief.md), [architecture](../report/figures/architecture.md), and [claims ledger](../report/appendices/integrated-claims.tsv). The integrated report lists the offline checks for each completed experiment. The external review used pinned upstream sources and produced no benchmark rollouts.

A sanitized release candidate can be archived from the audited commit with `git archive --format=zip --prefix=SelectiveAgent/ HEAD`. The historical reports, synthetic fixtures, public aggregate evidence and reproduction tools are included. Restricted evaluator runs, local credentials, private seeds and application drafts remain outside the archive. Public distribution and licensing remain owner decisions.

## ZIP recipient verification

Extract the ZIP, change into the SelectiveAgent directory, and run `sh release/verify_portable.sh`. This uses Python 3.12 and standard shell utilities. No Python packages are needed for the verification. Figure hashes are checked before and after regeneration. The portability check includes the historical exclusion-based Phase II cohort and Phase III paired evidence. See [Start here](../START_HERE.md) for the evidence map.

The historical exclusion manifest carries hashes of normalized public signatures and identifiers for equality checks. These hashes do not guarantee anonymity against guessing. It omits private seeds, actual prompts and evaluator verdicts. When the locked Phase I result is available, the owner path recomputes the manifest and verifies it. The anonymized Phase III table reconstructs paired outcomes and oracle loss gaps. It gives supported-completion reachability for each oracle because the run did not store the oracle-selected terminal label.

For owner-side Phase III replay on the original lock, extract source commit `2033aec` into a temporary directory. In that extraction, supply the original restricted `runs/stage-c-pilot/results.json` at its corresponding path. From the extraction run `PYTHONPATH=src python3 -B -m selectiveagent.experiments.repair_live offline /path/to/original/phase-iii-pilot`. The current source tree differs from the historical lock. Run the portable verifier to check the released claims on the current tree.

AgentAbstain source and dataset were inspected by reference, and their upstream licenses are recorded in the [feasibility audit](../docs/PHASE_IV_FEASIBILITY.md). Neither is bundled. Public distribution and licensing for SelectiveAgent remain owner decisions.

## Presentation build

The presentation release adds a browser-readable report and eight figures derived from the published aggregates or the documented experimental design. From the repository root, use Python 3.12 and ReportLab 4.4.9 for the figure command and Tectonic 0.17.0 for the PDF.

```sh
python3 -B report/paper/portfolio_figures.py
sh report/paper/build.sh
python3 -B site/build.py
```

The HTML build uses the standard library. GitHub Pages serves the root with no Jekyll build. [Research website](https://ubhranipreetish.github.io/SelectiveAgent-Research/)

See the [LaTeX build guide](../report/paper/README.md) for source layout and the pinned bundle.
