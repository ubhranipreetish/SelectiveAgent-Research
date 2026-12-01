# Preliminary sealed study analysis

From the project root, use the local evaluator-side run to regenerate the aggregate analysis.

```sh
python3 -B analysis/scripts/sealed_summary.py > analysis/tables/sealed-summary.json
python3 -B analysis/scripts/sealed_figures.py
```

The summary checks the evaluator result against the previously recorded SHA-256. It contains policy-level counts, losses, supported completions, harms, denied attempts, coverage, clarification outcomes and failure reasons for each domain and regime. Cell rows report the same metrics for each condition. The confidence intervals use paired family resampling within a cell and independent resampling across the ID and shifted cohorts. Cost sensitivity holds each route fixed and rescales its realized outcome and question cost.

The locked fallback supplies one probability vector per branch and domain under the sparse-support protocol. The risk–coverage curves therefore reflect seeded ordering of tied scores. The deployment-point coverage of S is zero. The results describe the simulated pilot within shared templates. Treat the zero-width scheduling shift interval as an observed all-zero family contrast. It cannot quantify uncertainty from another model, fit sample or task generator.
