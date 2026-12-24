# Bugfix for Foundry

Start with a failing command, an issue or a diagnosis. Bugfix checks whether this project needs a change and can implement a repair. For a verified fix it also calls Foundry Review and follows up on the findings.

## Install

In Codex and Claude Code, [register Foundry](../../README.md#1-register-the-marketplace) once. Run the [Antigravity](../../README.md#antigravity) commands from the Foundry repository root. For a verified repair starting from symptoms, install all three plugins.

| Capability | Codex | Claude Code | Antigravity |
| --- | --- | --- | --- |
| Assess and implement repairs | `codex plugin add bugfix@foundry` | `claude plugin install bugfix@foundry` | `agy plugin install ./plugins/bugfix` |
| Diagnose the cause | `codex plugin add investigate@foundry` | `claude plugin install investigate@foundry` | `agy plugin install ./plugins/investigate` |
| Verify the repair independently | `codex plugin add review@foundry` | `claude plugin install review@foundry` | `agy plugin install ./plugins/review` |

[Check your installation](../../README.md#3-check-your-installation) for `bugfix@foundry` version `0.3.0` (`bugfix` in Antigravity). For independent verification, check that Review exposes `review:review-workflow` with independent acceptance. Review 0.2.2 includes the UX specialist for interface fixes. Repository reviews need Python 3.9 or later and Git.

Start a new session after [installation or updates](../../README.md#updates-and-troubleshooting). In Claude Code, replace the leading `$` with `/` in the examples below. In Antigravity, use the skill name alone, such as `/bugfix-workflow`.

## Choose where to start

For a diagnosis alone, use `$investigate:investigate-cause` from [Investigate](../investigate/README.md). To decide whether this project needs a change, ask for an assessment only. Bugfix returns the decision and supporting evidence, then stops before implementation and review.

```text
$bugfix:bugfix-workflow The CSV importer rejects blank quantities.
Blanks should default to 1 and explicit zeros must stay zero.
Does this project need a fix? Give the scope and checks only.
```

To prepare a ticket for someone else to investigate, ask for a draft. Bugfix recognizes drafting requests before inspecting the project and can hand them to Issue when installed.

For a repair, select **Bugfix** with `@` in Codex or use the workflow directly. Describe the trigger, expected result and actual result. Include project-specific commands, constraints and required tests.

```text
@Bugfix Importing a CSV with a blank quantity now raises an error. Blank quantities should use the default of 1. Keep explicit zeros unchanged. Reproduce this, fix it, add a regression test and get an independent review. Allow one repair round.
```

In Codex and Claude Code, select a stage by its full skill name. The shorter, unqualified names may refer to personal skills.

| Explicit skill | Example request | Result |
| --- | --- | --- |
| [`$bugfix:bugfix-workflow`](skills/bugfix-workflow/SKILL.md) | Fix the blank quantity error and verify it independently. | Repair assessment, authorized changes when justified, review and bounded repairs |
| [`$bugfix:bugfix-implement`](skills/bugfix-implement/SKILL.md) | Apply the assessed repair above and verify both inputs. | Implementation approach, workspace changes, local checks and outstanding questions |
| [`$bugfix:bugfix-review`](skills/bugfix-review/SKILL.md) | Check the fix against the original issue, Bugfix assessment, causal evidence and implementation report. | Independent decision, corrections, missing checks and [materials for follow-up](#resume-and-protect-existing-work) |

## What Bugfix checks before editing

Supply any existing diagnosis with its sources and the version checked. The workflow reuses evidence that still applies. When the cause needs further investigation, it calls `$investigate:investigate-cause` directly. If the required skill is unavailable, Bugfix reports what is missing and leaves the repair blocked. You can resume with Investigate enabled or with a current diagnosis that closes the gap.

For a requested fix, the [preflight](skills/bugfix-workflow/references/preflight.md) checks the starting state, available reviewers, Review capabilities and execution tools. Bugfix checks again before review. If Review or a required reviewer is missing, you still get the authorized local results and a description of what remains unverified.

For example, if a keyboard covers Retry after a failed save, Bugfix asks Review to include UX and check whether retrying saves the draft exactly once. A screenshot can show the overlap. Demonstrating recovery takes interaction evidence. Missing UX support has no effect on a parser fix with no UI impact.

## Interpret the result

- **Repair assessment.** A Bugfix `rooted` result establishes a cause, a necessary local change and its scope. A `refuted` result explains why this project needs no fix. An `inconclusive` result identifies the missing evidence or decision. For example, Investigate can confirm an upstream outage while Bugfix rules out a local defect after verifying that the client handled the outage as required. Only an authorized repair with a `rooted` verdict proceeds to implementation.
- **Review.** A reviewer independent of every repair replays the failure and checks related paths. On each [handoff to Review](skills/bugfix-review/references/review-handoff.md), Bugfix requests a quality review, the lead's own acceptance check and a separate assessment by another reviewer. The second assessor cannot be the lead, the Bugfix reviewer, an implementer or a domain specialist. A pass requires both assessments and complete evidence for the current fix. Any approved future work is reported separately.
- **Repairs.** The default limit is three [correction rounds](skills/bugfix-workflow/references/rework.md) after the first implementation and review. You can specify any nonnegative integer. Zero still allows the initial fix and review. Gathering evidence, reviewing the same version or reinvestigating the cause leaves the count unchanged. A pass on the last allowed round counts. Otherwise the workflow reports any blockers or remaining issues at the limit.

## Resume and protect existing work

Keep the original request, approved amendments and starting state, including existing staged, unstaged and untracked work. Preserve the Bugfix assessment and its causal evidence, implementation and review reports, previous review directories in place, implementer list and number of repairs used. On resumption, supply these along with the actual correction. The workflow checks prior issues under their original IDs and verifies the current candidate.

Reports follow the requested language and default to the conversation. Keep private copies of the starting state and local Review evidence outside the project. They can contain sensitive file contents, paths and issue excerpts. Bugfix leaves changes in the workspace unless you explicitly authorize a commit, push, pull request or merge.
