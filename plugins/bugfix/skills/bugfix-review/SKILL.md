---
name: bugfix-review
description: "Independently review a bug fix or follow-up repair against the original failure, investigation and actual changes. Replay the failure and related paths, then use Foundry Review to decide what still needs repair or evidence."
---

# Independently verify a fix

Read the original request, approvals, latest valid Bugfix assessment and causal evidence, implementation report, cumulative diff from the task baseline and exact candidate. On follow-up, also read the prior findings, dispositions and actual corrections. Verify the full implementer list across all rounds. If you participated in a fix, return the assignment for independent review. If independence cannot be established, disclose the gap and withhold a pass.

Keep the target read-only and preserve user edits. Use isolated copies or disposable test resources for probes with side effects. Respect the user's access limits and requested language. Run the [review preflight](../bugfix-workflow/references/preflight.md#check-the-review-path) even when invoked directly. Recheck it before dispatch against the actual target.

## First verify the diagnosis

- Reconstruct the causal chain through the real entry point. Identify where the fix interrupts it and test whether the same state or another entry point can still trigger the failure. Check the underlying behavior when a patch changes only presentation, a default or one caller.
- Replay the original failure and a minimal regression check on the candidate. Compare with the actual starting state, including user edits, under equivalent conditions when needed. Check what the inputs, calls and assertions exercise. Runtime requirements need runtime evidence. For CI evidence, verify the revision, command and coverage.
- Keep original acceptance IDs, tests, documentation and compatibility promises. Protect elimination of the cause, the original reproduction and necessary related paths as acceptance items. Reuse matching IDs and assign stable IDs only where missing. Identify missing originals or unsupported attribution. Give the counterevidence if the diagnosis fails.

## Request shared review

Use the [review handoff](references/review-handoff.md) on every round. Invoke the public `review:review-workflow` skill for **quality and acceptance with a second independent assessment** (`--independent-acceptance`). If the host lists skills without a direct invocation tool, follow that registered entry. If unavailable, report the checks you completed, identify the missing capability of `review@foundry` and withhold a pass. Never substitute a similarly named personal skill or assume an installation path.

1. Send the [review inputs](references/review-handoff.md#before-review-freezes-the-scope) with the exact target, approvals and your independent observations. Separate earlier user edits from the repair. A diff against HEAD alone can misrepresent a dirty starting point. Disclose any missing comparison.
2. Ask Review to route by risk, including the failure path, regression coverage and UX for affected user interactions. Keep ordinary findings separate from acceptance. Ask for `unmet` coverage on confirmed failures of the cause, reproduction or other requirements and `unverified` on missing proof. Neither can be voted away.
3. The Bugfix reviewer may lead Review. The lead checks every criterion. A separate assessor checks them all independently of the lead, Bugfix reviewer, implementers and domain specialists. Give the assessor the originals and candidate without sharing other reviewers' preliminary conclusions. Require fresh assessments on every follow-up.
4. Have Review seal and verify its local round. Preserve any upstream frozen assignment and return missing roles or mismatches to its owner. For follow-ups pass the prior evidence directory, full review, unresolved IDs and correction diff. Recheck every old blocker and dispute with fresh evidence.

For conversation-only material or unavailable scripts, perform equivalent independent checks with Review inline. Disclose missing checks, votes and limits on version verification. Never claim a seal for an inline review. Withhold a pass if the evidence cannot establish both assessments on the current candidate.

## Return the decision

Apply the [pass criteria](references/review-handoff.md#verify-the-decision) to the actual candidate and original scope. Quality-only, acceptance-only and preview results cannot certify a fix. A missing independent assessment or omitted required UX check remains a gap even if the narrower review passed. Report approved deferrals and their owners separately.

| Review verdict | Return to Bugfix |
| --- | --- |
| `passed` | Pass only with independent, complete evidence for the original basis, cause, reproduction, related paths, every obligation due and every prior issue. Otherwise identify the missing proof. |
| `needs_fix` | Request repair. Supply each ID, location, triggering input, expected and actual behavior, evidence, smallest correction and retest. |
| `needs_replan` | Distinguish an invalid approach from an invalid diagnosis. Give the evidence for revising the boundary or reinvestigating. |
| `needs_evidence` | Identify each missing observation and the smallest way to obtain it. |
| `blocked` | Name the blocking decision, permission or prerequisite and what would unblock the review. |

For every verdict, report actionable corrections alongside evidence gaps and pending decisions. Return the report and available evidence only. [`bugfix:bugfix-workflow`](../bugfix-workflow/SKILL.md) owns reinvestigation, repairs, the budget and delivery.

When invoked directly, include the original request, amendments and approvals, the Bugfix assessment, the causal evidence and the implementation report, or give a location for each. Identify any missing material so the next reviewer can recover the repair boundary and checks for the same candidate.
