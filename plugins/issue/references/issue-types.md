# Choosing an issue report

Ask what would count as completing the work described by the issue. The current action can be drafting, comparing, revising, splitting or checking that issue. The action alone does not determine its type.

Follow the [shared contract](issue-contract.md). Choose a report type to read its guide, readiness check and worked example. Copy the matching Markdown template for the final draft. The examples use fictional inputs. Their numbers and constraints apply only to those examples.

| Report type and guide | What the assignee should deliver | Example request about a slow CSV export | Blank template |
| --- | --- | --- | --- |
| [Bug Report](reports/bug-report.md) | Restore expected or previously working behavior. | Restore the speed users had before the upgrade. | [Template](templates/bug-report.md) |
| [Feature Request](reports/feature-request.md) | Provide a new capability or intentionally change existing behavior. | Let users continue working while an export runs. | [Template](templates/feature-request.md) |
| [Investigation Request](reports/investigation-request.md) | Answer a question or compare explanations using evidence. | Determine which stage accounts for the extra time. Stop after diagnosis. | [Template](templates/investigation-request.md) |
| [Review Request](reports/review-request.md) | Evaluate an identified artifact against a stated concern or criteria. | Assess the proposed optimization for performance and CSV compatibility. | [Template](templates/review-request.md) |

## Common decision points

- **Restore or improve.** “Make it faster” could mean restoring a baseline or setting a new target. If the distinction affects scope and the material leaves it open, summarize the observation and ask which outcome is intended. A measurement alone sets no performance budget.
- **Fix or investigate.** “Find the cause, fix it and add a regression test” usually has one outcome, a verified repair. Missing logs or an unknown cause do not turn a Bug Report into an Investigation Request. Choose investigation when the answer itself is the requested deliverable.
- **Investigate or review.** “Why did exports slow down?” asks for an explanation. “Does this patch address the slowdown?” asks for a judgment about a specific change. A request to check whether the issue itself is sufficiently clear calls for a [readiness assessment](issue-contract.md#readiness-for-a-specific-step).
- **Explicit type or ambiguous intent.** Honor the user's chosen type when it fits. If the named type and intended result conflict, explain the mismatch. For vague feedback, distinguish restoration, improvement and investigation. Keep the choice open and ask which outcome to keep only when follow-up is allowed.
- **One outcome or several.** Ask whether each result would still be useful and independently verifiable if the others were deferred. Restoring speed and adding background export may warrant separate drafts. Choose a type for each. If the user wants one draft, keep the primary outcome in scope and list related work separately.
