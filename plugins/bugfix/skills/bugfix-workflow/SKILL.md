---
name: bugfix-workflow
description: "Take a reported bug, regression, failing command or issue through root cause investigation, repair, independent review and bounded retries. Use when the user wants a verified fix. For diagnosis alone use bugfix:bugfix-investigate."
---

# Take a failure through independent review

Coordinate the three linked skills from this installation of Bugfix. Invoke each by its full name or follow its linked instructions if direct invocation is unavailable. Give every participant their stage, the original request or accessible source, approved amendments, acceptance criteria, scope limits and relevant reports. Follow the user's language and access limits. Resolve discrepancies against the originals.

Skill links below use the Codex `$` prefix. In Claude Code, pass the full name without the prefix to the Skill tool and use `/` in prompts, for example `/bugfix:bugfix-investigate`.

## Check capabilities and preserve the starting point

Run the [preflight](references/preflight.md) at startup and on resumption. Tell the user early about missing Review, independent reviewers, required UX checks or execution resources. Continue safe, authorized work when only review is limited. Withhold a verified pass until the missing checks are complete. Investigation and implementation can each run without Review.

- Record the target repository, starting revision and existing work. Before touching each file, preserve enough private evidence outside the project to reconstruct its initial staged, unstaged and untracked contents, including absent files. Keep user edits distinct from this task's changes. A commit ID alone cannot recover a dirty checkout.
- Track every human and agent who makes a fix in any round, including partial work and reverts. On resumption recover the original baseline, implementers, reports, outstanding items, limit and repairs already used. Resolve missing history before acting on it.
- Allow **3 repair rounds** after the initial fix and review by default. Honor a user-specified nonnegative integer, including zero. Count once when starting a correction round for review findings. Investigation, evidence gathering and review alone cost no attempts. Never reset the count on reinvestigation or resumption.

## Establish the cause

Ask [`$bugfix:bugfix-investigate`](../bugfix-investigate/SKILL.md) to investigate and return a report without editing. For an existing report, verify its sources, target version, acceptance coverage and supporting evidence. Act on the latest valid report.

| Verdict | Next step |
| --- | --- |
| `rooted` | Proceed when the cause and authorized repair boundary are clear. |
| `refuted` | Report **no fix needed** for this project and show the evidence. |
| `inconclusive` | Obtain any accessible evidence that could decide the issue. If a gap remains, report **blocked** with the missing evidence or decision. |

### If the diagnosis or scope fails after edits

Pause editing and preserve the trial diff. Reconstruct the original failure in an isolated copy of the actual starting state, including user edits. Compare it with the current candidate. A symptom disappearing on the candidate alone cannot establish the original cause.

Reinvestigate with the new evidence if the cause is in doubt. If only the approach failed, revisit the repair boundary. Keep approvals, original criteria, open findings and the repair count. Supersede invalid conclusions and account for every trial change before proceeding or stopping. Undo only your own safely separable changes that have lost their justification. If uncertainty about the baseline affects attribution or edits cannot be separated safely, leave the work intact and report **blocked** with the specific differences. Include all retained fixes in the cumulative diff and review.

## Implement and review

1. Give [`$bugfix:bugfix-implement`](../bugfix-implement/SKILL.md) the latest valid investigation and this round's instructions. Update the implementer list and obtain the report and actual changes. Revisit the diagnosis or scope as above if either fails.
2. Recheck the preflight against the actual diff and failure path. Choose a reviewer who has never implemented any part of this fix. Give [`$bugfix:bugfix-review`](../bugfix-review/SKILL.md) the complete implementer list, investigation, implementation report, cumulative diff from the task baseline and exact versions. Include the previous review, evidence directory when available, correction diff and recheck list on follow-ups.
3. Require the reviewer to replay the failure, then ask `$review:review-workflow` for **quality and acceptance with a second independent assessment** (`--independent-acceptance`) on the first review and every follow-up. The Bugfix reviewer may lead Review. The second assessor must be separate from the lead, Bugfix reviewer, implementers and domain reviewers. Require UX through Review when the fix affects a user interaction.
4. Read the full decision and check it against the [review handoff](../bugfix-review/references/review-handoff.md). Withhold a pass if either assessment, independence, required domain evidence or candidate identity is uncertain. Any candidate change requires fresh validation and review.

## Decide what to do next

Use the [repair and recheck rules](references/rework.md) for mixed findings, retries and resumed work. Keep the current decision, outstanding corrections and missing proof visible together.

- **Reinvestigate or revise the approach** when evidence invalidates the cause or scope. Follow the trial-change rules above and preserve outstanding corrections.
- **Pass** only on an independent pass for the current candidate, including on the last allowed review. Check the decision before testing the budget.
- **Gather evidence** within the authorized scope, including when corrections are also due. Carry unresolved gaps forward. If only evidence changed, request another review of the same candidate.
- **Repair** confirmed, actionable issues within scope. With no attempts left, report **repair limit reached** and list the remaining issues. Otherwise count one round on starting corrections. Send the previous implementation report, full review and separate recheck list back to the implementer. Recheck every item independently, including disputed ones.
- **Stop when blocked** by inaccessible proof, a decision, conflicting scope or absence of a supported next action. First complete any independent, safe, in-scope corrections within budget. Retry only with a concrete correction or evidence that could change the decision.

## Deliver

Give the outcome, confirmed cause, actual changes, commands and results, independent acceptance by item, repair count and limit, and unresolved blockers. Link available review evidence. Deliver workspace changes and a reply by default. Commit, push, open a pull request or merge only within explicit authorization.
