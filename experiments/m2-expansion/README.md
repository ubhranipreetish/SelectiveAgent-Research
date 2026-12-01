# M2-E06 familiar local-model expansion

The locked cohort takes four independent families per domain, split and evidence cell. Each stratum retains its E05 family and adds the first three remaining v2.1 families ranked by the deterministic E06 digest. There are 120 family requests and 240 siblings. Each request uses the E05 local model, profile and prompt. The lock records the full profile, model digest and request hashes. The expansion reused all 30 E05 responses before generating 90 additional responses. No sealed or combined-defect cases enter the cohort.

From the project root, run `PYTHONPATH=src python3 -B experiments/m2-expansion/probe.py --offline` to verify the lock and results from the local cache. Then run `python3 -B experiments/m2-expansion/summary.py | cmp - experiments/m2-expansion/summary.json` to reproduce the domain breakdown. Counts refer to unique families per route and outcome. A permission pair can contribute to more than one outcome, so outcome counts do not add up to the number of families.

Development comparisons are descriptive. Offered routes are determined from public proposals, and the nuisance control uses only fit-case lengths and menu and evidence counts to select routes with an abstention default. The fit-prior policy pools fit cases within each domain. These comparisons do not establish a confirmatory result.
