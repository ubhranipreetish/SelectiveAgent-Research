# Independent audit resolution

The supplied audit found 61 of 66 passing tests in the original ZIP. Its five failures attempted to obtain historical exclusion fingerprints from a restricted Phase I run. The corrective release preserves the original Phase I–IV commits and outcomes.

| Finding | Status and verification |
|---|---|
| Five failing portable tests | Resolved. The sanitized exclusion manifest reproduces Phase II enrollment. Both historical capacity receipts match byte for byte. The owner path checks the manifest against the locked run when available. The original matched-retry integration assertions remain active. |
| Clean extraction and runnable reader commands | Resolved. Python 3.12.16, `sh release/verify_portable.sh`, 19 evaluation, 14 leakage, 23 unit and 12 integration tests passed. No package installation was required. Full local sealed-run replay remains restricted. |
| Phase III tie could not be reconstructed | Resolved for published deployed routes, outcomes and losses. The anonymous table covers 32 families, 64 cases and four arms. The verifier reproduces the published table, retry counts, oracle losses, reachability and regret gaps. Exact oracle-selected outcome labels were absent from the source and are not claimed. |
| Phase II result prominence | Resolved. The report gives the domain and defect breakdown for the retrospective 1/10/8 result. |
| Retry trade-off and control description | Resolved. Report and brief describe simultaneous changes in completion, incorrect outcomes and loss. The comparator receives defect count without specific labels. No equivalence inference. |
| Reproduction, review and interpretation claims | Resolved. Portable evidence is distinguished from owner replay. The blinded audit is explicitly AI review of 68 scored routes across 12 families. Oracles describe conditional hindsight. |
| Reader navigation and PDF | Resolved. START_HERE, evidence paths in the PDF, and archive-relative links. Rendered PDF inspected. |
| Fellowship materials | Resolved in the local application draft. Kept outside the sanitized research archive. |
| Independent checks and release boundary | Resolved for the audited private package. Independent AI review extracted and ran the release checks. Upstream licenses are cited, with no third-party benchmark payload distributed. Public licensing remains an owner decision. |

The clean-room run used a fresh ZIP extraction without Git metadata or run inputs. A macOS sandbox denied network access and reads from the original checkout. Portable verification included fixture suites, both Phase II receipts, the paired Phase III summary, and three SHA-256 figure checks before and after regeneration. Owner-side execution of the same command additionally checked the exclusion manifest against the restricted source. The distribution checksum is supplied alongside the final ZIP.
