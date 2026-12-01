# M1-S01 · Clarification-slot validation

**Interface check passed on the disposable pilot.** The original profile accepted arbitrary question strings. This arm constrained the existing question field to the two public slot names, `target` and `value`, or null. Both names were permitted in every request. All six fresh model responses parsed and chose the particular slot offered in their observation. Two public-identical siblings reused cached proposals. Neither wrong-slot nor null responses were observed.

| Measure | Original pilot | Slot-constrained arm |
|---|---:|---:|
| Enrolled cases / fresh generations | 8 / 6 | 8 / 6 |
| Cases with replayable CLARIFY | 0 | 8 |
| Cases where B4 selected CLARIFY | 0 | 4 |
| Supported completions after B4 selected CLARIFY | Undefined | 3 of 4 |

Of the four selected clarifications, one supplied a missing meeting time and one supplied a missing task assignee. The ambiguous task twins used the same model proposal: the available target reply completed the task, while a declined reply left state unchanged. For all eight possible clarification branches (including unselected alternatives), replay produced five GOOD and three EMPTY. B4 also chose two immediate actions and two abstentions.

**Remaining failure:** In the ambiguous scheduling family, the model proposed 11:01 UTC outside the listed values. A target reply could identify the meeting but could not repair the proposed time. B4 abstained. This distinguishes a usable question field from a sound candidate action. [Scheduling trace](model-traces/calendar-ambiguous-1.json) · [Successful task clarification](model-traces/records-ambiguous-1.json) · [Declined sibling](model-traces/records-ambiguous-2.json)

All eight frozen case traces matched on network-disabled replay. Replaying those questions with permissions removed left all eight initial worlds unchanged: five reached a denied write, one had an invalid action and two replies were unavailable. All 14 regression tests passed. The original pilot’s 27 recorded checksums matched. The same seed, model digest, public inputs, prompt, B4 and evaluator were used; the original arm remains immutable. The schema change involves fresh generation of the entire proposal and can change other fields. This small reused pilot establishes technical feasibility only.

[Pre-run plan](PLAN.md) · [Profile](live-profile.json) · [Manifest](model-traces/manifest.json) · [Per-case checks](checks.json) · [Replay receipt](offline-replay.json) · [Regression output](regression.txt)

Execution from the project root used the existing experiments/pilot/run.py with --mode local, --model qwen3:4b, the live-profile.json in this directory and a new model-traces destination. The check.py script verifies the original arm, prompt equality, frozen replay, conditional outcomes and denied writes. Its receipts are created exclusively. Retain this directory when performing later independent validation. Human M1 acceptance remains pending.
