# M2-E05 familiar local-model probe

One preregistered v2.1 family per domain, split and evidence cell, 30 families with two permission siblings each. One locked local Ollama request per family. The profile and request fingerprints were saved before inference. The proposal and observation are reused unchanged across siblings. ACT eligibility means a parsed proposal exists, even when the attempted action fails validation; CLARIFY requires a non-null question that names the offered slot.

The nuisance control uses lengths and counts for goal, target menu, value menu and evidence. It selects by fit-only mean loss within the matching feature bucket, falling back to the fit mean when the bucket is unseen. A route missing from a fit case receives the abstention cost for that case. Ties favor abstaining. The public rule is the deployed deterministic verifier. Costs and directional comparisons on this small sample are descriptive.

Verify from project root with `PYTHONPATH=src python3 -B experiments/m2-probe/probe.py --offline`. The verifier requires all cached responses and checks that the regenerated lock and results match exactly. No held-out evidence cells or sealed data are used.
