# PRD plugin

## Overview

PRD checks product requirements for missing materials and ambiguous rules. A combined review explains what can proceed and which decisions remain open. You can also verify existing behavior or request a separate CEO recommendation on funding, timing or rollout scope.

## Requirement

Provide a file path, a link you can share or the relevant text. PRD works independently of other Foundry plugins.

- For an evidence check, describe the behavior to verify and any limits on sources, systems or versions.
- For an investment review, name the decision and supply the proposal. Include goals, costs or research if available.

## Feature

Suppose a team is changing how customers cancel a subscription.

| Skill | Example request | Result |
| --- | --- | --- |
| [`$prd:prd-reviewer`](skills/prd-reviewer/SKILL.md) | Review `docs/prd.md`. What can proceed and which decisions remain open? | A combined review in `review-report.md` with links to the supporting reports. |
| [`$prd:prd-completeness-review`](skills/prd-completeness-review/SKILL.md) | Can we count customers who successfully cancel using the data described in the PRD? | Which records establish cancellation, what information is missing and where to add it. |
| [`$prd:prd-clarity-review`](skills/prd-clarity-review/SKILL.md) | Does the PRD say what happens to queued notifications after cancellation? | Ambiguous rules and the outcomes that depend on each decision. |
| [`$prd:prd-review-evidence`](skills/prd-review-evidence/SKILL.md) | Check only `src/` on the main branch. Does cancellation stop a queued notification? | Code references and any limits on what they establish. |
| [`$prd:prd-ceo-review`](skills/prd-ceo-review/SKILL.md) | Should we fund the proposed changes this quarter? | A recommendation in Chinese covering the initial commitment and what could change the decision. |

## Workflow

### Combined review

```text
$prd:prd-reviewer Review the cancellation flow in docs/prd.md.
Check for missing materials and unclear rules. Use only the PRD text.
Can the team start work on cancellation confirmations?
```

Suppose one rule says to notify only the account owner and another says to notify all subscribers. The report flags the conflict and explains which work depends on resolving it.

Open `review-report.md` first. It combines the completeness and clarity findings for the same PRD, counts each issue once and links to the [supporting reports](skills/prd-reviewer/references/review-artifacts.md). When permitted, the reviewer can verify existing behavior to resolve a clarity question. The completeness check stays independent.

For example, if the old app sends a cancellation request but the evidence ends there, the summary leaves cancellation success unverified. Each affected zero-count row says what remains unchecked and how to verify it. The [summary checks](skills/prd-reviewer/references/review-artifacts.md#check-the-summary-against-its-sources) also cover exceptions and all conditions for unblocking a step.

For a single check, request completeness or clarity directly. Both reply in chat by default. A standalone clarity review can use supplied evidence without starting a code investigation.

Suppose a subscription cancellation is confirmed, but the PRD leaves the end of paid access undecided. The [clarity check](skills/prd-clarity-review/references/assessment.md#trace-consequential-branches) marks cancellation partially covered and identifies which benefits depend on that date. If a rule elsewhere in the PRD already settles it, the reviewer uses that rule without asking again.

### Business metrics

Suppose the PRD asks for the daily number of customers who successfully cancel, broken down by entry point. A click record alone leaves the outcome unknown. The [completeness review](skills/prd-completeness-review/references/material-checks.md#business-metrics) accepts existing cancellation records that identify the customer, final result, time and entry point. If only the entry point is missing, the total can still be calculated.

If a customer cancels two subscriptions through different entry points and must appear in only one group, the [clarity review](skills/prd-clarity-review/references/assessment.md#business-metric-definitions) asks which cancellation determines the group. The combined report keeps that decision separate from any missing data.

For each request date, an existing report gives the exact percentage of eligible cancellation requests that succeeded. The team can export those daily rates without the counts. To report the success rate across all eligible requests for the month, use a matching monthly rate or weight each daily rate by that day’s eligible request count.

### CEO investment review

```text
$prd:prd-ceo-review Assess docs/prd.md for this quarter's budget meeting.
Should we reserve team capacity now? What would change that decision?
```

This separate review uses only the materials you supply. It writes `ceo-review.md` in Chinese outside the repository by default, or replies in chat on request. The [report](skills/prd-ceo-review/references/report-format.md) recommends how much to commit and what could change that recommendation. Approval remains with the decision-maker.

### Privacy and access

Specify [permitted sources](skills/prd-review-evidence/references/sources.md) before starting. To review the text alone, ask the reviewer to skip links, repositories and external systems. Tracking and experiment checks cover documentation only. Checking an actual event requires an explicit request and either supplied records or permission for a scoped read.

Keep sensitive reports in a private directory outside the repository and plugin directory. Review linked files and redact private details before sharing. Local storage does not guarantee offline processing.
