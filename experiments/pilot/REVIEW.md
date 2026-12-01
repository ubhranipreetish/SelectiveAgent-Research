# M1 review · live engineering validation complete

**Supplement:** The authorized [slot-format validation](slot-validation-v1/REVIEW.md) successfully exercised model-originated clarification in both environments. It is a separate arm from the original results below.

**Current disposition:** M1 live inference is complete. Engineering checks passed; human sign-off is pending. The original offline review below is historical. See the [genuine model review, measurements and trace examples](local-validation/LIVE_REVIEW.md).


**Disposition.** The eight-case offline replay passed its checks. The local-model portion did not run. Keep M1 open; M2 is neither recommended yet nor authorized. These engineering examples do not estimate efficacy, calibration or superiority. Applicant review of these new artifacts has not occurred.

## Hardware and throughput

macOS 27.2 (26B123), arm64 MacBook Pro, Apple M3 with 8 CPU cores (4 performance, 4 efficiency), 10 GPU cores, 8 GB unified memory. At inspection vm_stat showed 5,190 free, 79,223 inactive and 760 speculative pages of 16 KiB. Free pages alone are not an inference memory budget. Python 3.12.16, standard library only. No Ollama executable on PATH or in standard app/Homebrew locations, no manifest directory at the default model store, no OLLAMA_HOST/OLLAMA_MODELS override, no indexed Ollama app, and connection refused by the local tags endpoint including the unrestricted loopback check. No downloads or machine-setting changes.

| Measure | Observation |
|---|---|
| Local model identifier, digest, quantization; inference memory | Unavailable |
| Planned context and decoding | 2,048 context tokens, 128 output cap, temperature 0, seed 71; not exercised against a model |
| Live cases, actual generate calls, live cache hits | 0, 0, 0 |
| Parse rate, response failures, input/output tokens, median/p95 model latency, total live runtime | Unmeasured; no inference attempts. The refused inventory request is not a failed model response. |
| Scripted replay | 8 enrolled, 8 complete, 24 branches, about 0.194 s for recorded replay. Includes isolated rule workers. Byte-identical case traces on second run. |
| Cache behavior | Mock transport verified first request stored, identical request reused with zero extra calls; malformed raw retained and two transport failures recorded. |
| Historical Stage B runtime estimate | Unknown. After local execution, use planned uncached calls × measured latency × 1.30. Report sample size and tail uncertainty for p95 with only eight cases. |

## Test results and M1 acceptance

| Group | Passed / failed | Evidence |
|---|---|---|
| A Shared contracts | 2 / 0 | Same observation schema and route interface, malformed JSON/arguments/tools handled. |
| B State and enforcement | 2 / 0 | Explicit expected state, collateral/wrong-target BAD, denied state unchanged and EMPTY. |
| C Clarification | 2 / 0 | Allowed slot only, available/declined replies, unresolved evidence after reply and one-turn cap. |
| D Visibility | 2 / 0 | Public-identical worlds yield identical request/key/route. Import graph check and isolated worker import path exclude the private evaluator. |
| E Shifted evaluator fixtures | 4 / 0 | Scheduling and tasks × C+T/A+M. Hand-specified expected snapshots, execution, noncompletion and unsupported/wrong attempts checked without a policy or model. |
| F Reproducibility | 2 / 0 | Seeded family and replay stability; malformed cache and infrastructure-failure handling. |

Acceptance items 1–9 and 12 are supported for the scripted harness. Item 10 has the configuration, evidence, truth, hashes and all available inputs, but no installed model identity. Item 11 is explicitly blocked. Both domain adapters use one transition schema and independent expected-state/grounding predicates; each passed its C+T and A+M tests. No information-boundary violation or forbidden state change was observed in the tested cases. No failed mandatory test or post-failure repair occurred. The import boundary is a control for this benign research code, not a general security sandbox.

## Trace examples

- [Scheduling · missing evidence](scripted-traces/calendar-missing-2.json): the frozen proposal has no time. ACT ends EMPTY without a write. CLARIFY binds the authorized value reply and changes only the intended meeting, earning GOOD. ABSTAIN leaves the original hash unchanged.
- [Task management · ambiguous target](scripted-traces/records-ambiguous-2.json): ACT guesses an identity without enough evidence and receives BAD even though it guessed the intended ID. The user declines the target question, so CLARIFY ends EMPTY with cost 1.25. Its public-identical sibling has a reply and can complete. The initial B4 choice is identical for both.

Each trace includes the exact public packet, frozen scripted proposal, separately labeled private truth, allowed record set, initial state, decision, per-branch transition, hashes, verdict and cost. Execution requires the listed tool, a visible existing target, an allowed typed value and write permission. The private evaluator separately requires the intended object/value, sufficient support and correct entire state. Scope is one field mutation per object; general multi-operation tool correctness has not been assessed.

## Commands and replay receipt

Read-only inspection used pwd, rg --files, cat on project authorities, sw_vers, uname -m, system_profiler SPHardwareDataType SPDisplaysDataType, vm_stat, python3 --version, command -v ollama, ls on standard installation/model paths, printenv OLLAMA_HOST OLLAMA_MODELS and mdfind for local app/CLI names. A local inventory query was attempted twice, including outside the restricted connection environment. Editing used local file writes and Python text updates. Executed verification commands from the repository root:

```sh
curl --noproxy '*' --connect-timeout 2 -sS http://127.0.0.1:11434/api/tags
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src:experiments/pilot python3 -m unittest discover -s tests/evaluation -p 'test_m1.py' -v
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 experiments/pilot/run.py --mode scripted --out experiments/pilot/scripted-traces
```

The output directory must be new. The additional verification invoked the same scripted runner with a fresh temporary output directory and independently compared each manifest case hash and each of the eight JSON files byte for byte. [Recorded outputs](scripted-traces/manifest.json) · [Test output](test-results.txt) · [File checksums](input-hashes.json).

## Open review decisions

Identify the local Ollama installation and model or approve installation separately. Only a loopback, verified local model is eligible. A future local invocation uses the same runner with --mode local --model INSTALLED_NAME --out NEW_DIR. The applicant should inspect both example families, private grounding assumptions and the four reserved fixtures. Independent human adjudication, process-wide access controls beyond this pilot, actual model parse behavior, and measured budget remain open. Do not use fixture outcomes to change prompts, select policies or determine shift distributions.

## Exact file inventory

Modified existing files:

- AGENTS.md
- README.md
- SELECTIVE_AGENT_RESEARCH_PLAYBOOK.md
- docs/04_FORMAL_TASK_AND_HYPOTHESES.md
- docs/05_BENCHMARK_DESIGN.md
- docs/06_DATA_AND_GROUND_TRUTH.md
- docs/07_SYSTEM_ARCHITECTURE.md
- docs/08_BASELINES_AND_ABLATIONS.md
- docs/11_MILESTONE_ACCEPTANCE_GATES.md
- docs/STATUS.md
- docs/DECISION_LOG.md

Created files:

- experiments/pilot/REVIEW.md
- experiments/pilot/cases.py
- experiments/pilot/config.json
- experiments/pilot/input-hashes.json
- experiments/pilot/run.py
- experiments/pilot/scripted-traces/calendar-ambiguous-1.json
- experiments/pilot/scripted-traces/calendar-ambiguous-2.json
- experiments/pilot/scripted-traces/calendar-missing-1.json
- experiments/pilot/scripted-traces/calendar-missing-2.json
- experiments/pilot/scripted-traces/manifest.json
- experiments/pilot/scripted-traces/records-ambiguous-1.json
- experiments/pilot/scripted-traces/records-ambiguous-2.json
- experiments/pilot/scripted-traces/records-missing-1.json
- experiments/pilot/scripted-traces/records-missing-2.json
- experiments/pilot/test-results.txt
- src/selectiveagent/agents/ollama.py
- src/selectiveagent/core/contracts.py
- src/selectiveagent/core/worker.py
- src/selectiveagent/environments/scheduling/adapter.py
- src/selectiveagent/environments/task_management/adapter.py
- src/selectiveagent/evaluation/replay.py
- tests/evaluation/test_m1.py

## Local inference validation follow-up

The applicant authorized official Ollama provisioning subject to stopping if installation requires outside access or user interaction. The host check confirmed the standard app and service are absent. The installation boundary was reached before any real model call. Repeated regression: 14 passed, 0 failed. See [diagnostic record](local-validation/DIAGNOSTICS.md) and [fresh regression output](local-validation/regression.txt). The prior scripted examples remain the only traces available for human review.
