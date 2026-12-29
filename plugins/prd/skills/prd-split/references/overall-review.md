# Overall review

## Reconstruct the product flow

Start after all child reviews have returned or explicitly failed. In a fresh pass, read the original version, amendments and permitted references before the split. Derive the expected outcomes and every consequential transition directly from those sources. Compare them with the drafts, then the inventory, matrix and joint checks. Keep this assessment separate from the child reports until the following checks are complete.

- Does the combination preserve the original goal, audience, exclusions, thresholds and success criteria? Repeat the [two-way check](coverage.md#check-meaning-in-both-directions) even if every recorded ID matches.
- For each joint check follow the trigger, each participant's input and output, final state and next permitted action. Trace applicable cancellations, retries, failures and recovery. Look for additional required interactions missing from the list. Compare meanings and priorities where rules apply together.
- Compare [shared designs and Figma nodes](designs.md#match-figma-nodes) across drafts. Check the exit state in one flow against the next entry, including version and variant. Flag missing transitions or conflicting interpretations. Identify unverified design states separately from the coverage count.
- Check shared materials and release-wide conditions against the [material rules](../../prd-completeness-review/references/material-checks.md). Trace explicit metrics across outcomes to documented data and a consistent definition. Apply [clarity criteria](../../prd-clarity-review/references/assessment.md#screen-each-candidate) to unresolved business results. Preserve the evidence and access boundaries of the [review contract](../../prd-reviewer/references/review-artifacts.md#evidence-on-demand).

For example, one section says to send every queued renewal reminder. Another says cancellation stops all reminders immediately. Both child flows can be clear in isolation. For a reminder queued before cancellation and due afterward, cite both rules, check for an exception and identify the decision if the conflict remains.

**Repair a faulty split first.** If the original settles a question that a draft lost, correct the draft and mappings. If the source itself is contradictory or silent on a necessary outcome, keep the decision open. Never count a split error as a product issue. For a change in boundaries, return to [the user](planning.md#confirm-or-revise) first. For a correction within scope, recheck coverage, repeat affected child reviews and dependent checks, then repeat this overall pass. Stop if further progress requires a source or product decision and report what remains assessable.

Check whether a user can reach the intended result across the agreed boundaries. Look for missing steps and conflicting rules. When [development notes](development.md) were requested, verify that each promised input has a source and local examples remain distinct from real integration checks.

## Reconcile the findings

Run the [child report check](coverage.md#run-the-checks) with `--children`. Open every child's summary and both supporting reports. Verify the scope key, original version, passages, applicable evidence and limits using [coordinator validation](../../prd-reviewer/references/review-artifacts.md#coordinator-validation). Investigate disagreements against the original. Return unsupported classifications to their reviewer. Preserve the actual child findings even when the same issue affects several outcomes.

Apply the [deduplication and prerequisite rules](../../prd-reviewer/references/review-artifacts.md#deduplication-and-numbering-across-reports) across validated child and overall findings. Trace each final issue to its source, child, report and local ID or the overall passage and joint scenario. Two children can both have a B1 for unrelated issues. A single shared decision raised in both reports counts once. Keep combinations that block a step visible even if no single item blocks it alone.

## Deliver the top-level report

Write `review-report.md` at the split root in the requested language. Lead with what can proceed, what is blocked and what could not be verified. Keep these conclusions distinct.

1. **Coverage.** State the number of faithfully preserved obligations out of the original inventory and any unexamined source scope. Link the agreed plan. Keep the inventory, matrix and joint checks in supporting information.
2. **Review execution.** Give completed child and joint counts separately. Explain the end-to-end result and any inconsistency or open decision affecting it. A blocker can be a valid finding of a completed review.
3. **Product findings.** Give deduplicated blockers and clarifications with the affected step, evidence, minimum resolution and next owner. Keep optional suggestions separate. Avoid claiming implementation, acceptance or release readiness from document review.

Record the overall key from `--children` in backticks when available. Include one supporting table with exactly three columns, using [the record format](coverage.md#record-the-mappings). Give every child and joint check its own row. Use `done`, `limited` or `incomplete` for review execution. Link each usable child summary and describe the actual result and source of each joint check.

```markdown
| ID | Status | Finding and evidence |
| --- | --- | --- |
| S1 | done | [Cancellation](S1/review-report.md) stops reminders immediately under §2. |
| S2 | done | [Reminder settings](S2/review-report.md) require sending every queued reminder under §3. |
| J1 | done | §§2–3 conflict for a reminder due after cancellation. Product must decide which rule applies. |
```

For missing, stale, invalid or limited reports and unverifiable branches, state the affected scope, the minimum needed to resume and only verified subtotals. Use unverified for unknown counts. Never replace missing reports with empty files or zero findings. With no valid assessment, withhold product conclusions. Run the [final check](coverage.md#run-the-checks) and resolve any differences before delivery. Keep review findings separate from the child PRDs.

For an explicit revision, preserve prior files and stable IDs. Recheck changed clauses, shared constraints, references and dependencies against the revised baseline. A changed scope key requires a current assessment of that scope. Reuse verified facts only where they still apply. Reconcile the overall result again after the affected reviews finish.
