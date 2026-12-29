# Review plugin

## Overview

Review checks local changes for regressions, assesses delivery against requirements and verifies fixes. Use the workflow for a decision backed by evidence, or ask one of six specialists a focused question.

Review leaves your project unchanged. It stores reports outside the project and stops after reporting its findings. Keep the reports private because they can contain file paths and excerpts.

## Requirement

Review works independently of other Foundry plugins. Repository reviews require **Python 3.9 or later** and **Git**.

- **New review.** Name the changes to inspect and any access limits. If the target is unclear, Review [asks you to choose](#quick-start).
- **Acceptance.** Supply the original requirements, approved changes and any [authorized deferrals](skills/review-workflow/references/staged-delivery.md).
- **Follow-up.** Keep earlier reports and evidence in place. Provide the [previous sealed report](skills/review-workflow/references/re-review.md) and describe the fixes.

## Feature

In Codex, use `@Review` or choose a skill directly. Each specialist reports only on the requested check.

| Skill | Example request | Result |
| --- | --- | --- |
| [`$review:review-workflow`](skills/review-workflow/SKILL.md) | Review this branch against main and prioritize the fixes. | A decision, evidence and open issues in `review.md` and `verdict.json`. |
| [`$review:review-code`](skills/review-code/SKILL.md) | Can the new thumbnail call block scrolling in these uncommitted changes? | The call chain, effective options and evidence for or against a wait in `code.md`. |
| [`$review:review-seams`](skills/review-seams/SKILL.md) | Do new and resumed uploads validate the same fields? | Interface and compatibility findings in `seams.md`. |
| [`$review:review-tests`](skills/review-tests/SKILL.md) | Which assertions catch duplicate writes after a retry? | Regression coverage and gaps in `tests.md`. |
| [`$review:review-errors`](skills/review-errors/SKILL.md) | Can one failed upload interrupt unrelated uploads? | Failure and recovery paths in `errors.md`. |
| [`$review:review-ux`](skills/review-ux/SKILL.md) | Can VoiceOver users find Retry and finish an upload? | Interaction and accessibility findings in `ux.md`. |
| [`$review:review-docs`](skills/review-docs/SKILL.md) | Do the CLI examples use the current retry limit? | Documentation discrepancies in `docs.md`. |

## Workflow

### Quick start

```text
$review:review-workflow Compare this branch against main. Check that retrying a failed upload creates only one copy, as required by R1 in requirements.md.
```

If the target is unclear, Review waits for you to [choose the changes to inspect](references/scope.md#choose-the-review-target). A branch comparison covers committed changes by default. Ask to include uncommitted edits if needed. A named directory can include ignored files, so name individual files to exclude sensitive material.

For pasted excerpts, chat-only requests or unavailable scripts, Review reports findings and limitations in chat without a sealed decision or specialist receipt.

### Choose the checks

- **Quality only.** The workflow [selects specialists by risk](skills/review-workflow/references/routing.md) to look for defects. This is the default for a change review.
- **Quality and acceptance.** Include the original criteria as in the example. The lead also [checks each requirement](skills/review-workflow/references/contract.md) against the implementation, tests or observed behavior.
- **Acceptance only.** Ask for this mode to check the promised outcomes and constraints without specialist reviews.

The acceptance reviewer must be independent of implementation. You can ask for a second independent assessment. Missing criteria or an incomplete assigned assessment prevent acceptance.

### Check responsiveness

The workflow and standalone code review [screen for waits](references/responsiveness.md) even when the request doesn't mention performance. A one-line change can move an old synchronous helper onto the main thread. The code reviewer checks who waits, how often and what happens on the slow path. The workflow records [confirmed and ruled-out paths](skills/review-workflow/references/verdict.md#responsiveness-evidence) and flags missing evidence. Static analysis alone cannot establish an observed freeze or crash.

### Read the results

Open `review.md` for findings, evidence and next checks. The [decision](skills/review-workflow/references/verdict.md#decide-and-publish) applies only to the reviewed scope.

| Decision | Meaning |
| --- | --- |
| `blocked` | A decision, authorization or prerequisite is missing. |
| `needs_replan` | Evidence contradicts the current approach. |
| `needs_fix` | A confirmed problem has a concrete correction. |
| `needs_evidence` | A required check, source or observation is missing. |
| `passed` | No blockers or evidence gaps remain in scope. Check for approved deferrals before treating the whole request as complete. |

To verify a fix, ask the workflow to revisit the previous report. It rechecks the original requirements, replays open issues and looks for new regressions. A standalone specialist report can inform a new review but cannot serve as a sealed round.
