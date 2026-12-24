# Handle corrections and follow-ups

Read the findings and evidence gaps alongside the verdict. Keep original criteria unchanged. Give each open blocker its own recheck entry with the original ID, source, category, counterexample and conditions for closure. Keep ordinary findings out of the protected acceptance list. Pass the full previous reports, including the implementer's objections.

| Situation | Next action | Repair cost |
| --- | --- | --- |
| Initial fix and first review | Implement only a confirmed cause, then review even with a limit of zero. | None |
| Missing proof only | Obtain new evidence, then review the same candidate with fresh independent assessments. With no accessible next check, report the blocker. | None |
| Invalid attribution or plan | Preserve trial edits and open IDs. Reinvestigate the cause or revisit only the invalid boundary. | No reset or charge for investigation |
| Actionable findings and gaps together | Obtain available proof. Start the safe corrections that are still justified within the limit. Carry unresolved gaps and decisions into review. | One per correction round, regardless of item count |
| Interrupted correction | Resume the existing round using the last report, actual edits, authors and count. Recover any missing evidence before starting another round. | Never charge twice |
| Reviewed candidate passes | Deliver the verified result, including on the final permitted attempt. | None |

Check the limit immediately before starting a new correction, even after replanning. If the count equals the limit, report **repair limit reached** with the remaining corrections. A missing test that was explicitly required is a correction. Running an existing test to supply its missing result is evidence gathering. If obtaining proof requires changing the candidate, classify the change and obtain a fresh review.

For example, with one repair allowed, two findings fixed together use the one attempt. If a device check is then outstanding, obtain it on that candidate and review again. A pass still counts. Another necessary correction would exceed the limit.

On every follow-up, provide the actual correction since the last review and the cumulative diff from the original starting point. Recheck the whole agreement and every open ID, including disputed items. Preserve earlier authors, findings, proof gaps and assessments across a new investigation or session. Never silently restart a broken history.

## Trial changes

Pause editing and preserve the trial diff. If the cause is in doubt, repeat the evidence handoff in [`bugfix:bugfix-workflow`](../SKILL.md#establish-the-cause) with the new findings. Supply an isolated copy of the actual starting state including user edits for comparison with the current candidate. A symptom disappearing on the candidate alone cannot establish the original cause. If only the approach failed, revisit the repair boundary.

Preserve approvals, original criteria, open findings and the repair count. Identify superseded conclusions and account for every trial change before proceeding or stopping. Undo only your own safely separable changes that have lost their justification. If missing baseline evidence affects attribution or edits cannot be separated safely, leave the work intact and report **blocked** with the specific differences. Include all retained fixes in the cumulative diff and review.
