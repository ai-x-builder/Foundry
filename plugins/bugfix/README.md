# Bugfix plugin

## Overview

Bugfix checks whether a failure requires a change in your project. Ask for an assessment to get the decision, scope and checks before editing. Ask for a fix to implement the repair, verify it independently and address review findings.

## Requirement

Start with a failing command, an issue or a diagnosis. Describe the trigger, expected behavior and actual result. Include any constraints, project commands and required tests.

- **Diagnosis.** Share any existing diagnosis and its evidence. Bugfix needs [Investigate](../investigate/README.md#feature) when the cause is still uncertain.
- **Independent verification.** Use [Review](../review/README.md#requirement) for independent acceptance, including its UX specialist for interface fixes. Repository reviews require Python 3.9 or later and Git.

## Feature

| Skill | Example request | Result |
| --- | --- | --- |
| [`$bugfix:bugfix-workflow`](skills/bugfix-workflow/SKILL.md) | Fix the CSV import error for blank quantities and verify the repair. | A repair decision, any justified changes, review findings and remaining work. |
| [`$bugfix:bugfix-implement`](skills/bugfix-implement/SKILL.md) | Apply the assessed repair and test both blank quantities and explicit zeros. | The approach, local changes, check results and open questions. |
| [`$bugfix:bugfix-review`](skills/bugfix-review/SKILL.md) | Check the fix against the original issue, Bugfix assessment, causal evidence and implementation report. | An independent decision, corrections, missing checks and [materials for follow-up](#resume-and-protect-existing-work). |

For a diagnosis alone, use `$investigate:investigate-cause`. To ask someone else to investigate, draft a ticket with [Issue](../issue/README.md#feature).

## Workflow

### Assess the repair

```text
$bugfix:bugfix-workflow The CSV importer rejects blank quantities.
Blanks should default to 1 and explicit zeros must stay zero.
Does this project need a fix? Give the scope and checks only.
```

Bugfix checks the cause against what the project should do. If it needs more evidence and Investigate is unavailable, it reports the gap and stops before editing.

| Verdict | Meaning |
| --- | --- |
| `rooted` | The cause is established and this project needs a change. The assessment defines the repair boundary and checks. |
| `refuted` | The project needs no fix. For example, the client handled a confirmed upstream outage as required. |
| `inconclusive` | Evidence or a decision is missing. The assessment identifies the next check or question. |

An assessment-only request stops here, even with a `rooted` verdict.

### Implement and verify a fix

```text
$bugfix:bugfix-workflow Make blank CSV quantities default to 1.
Keep explicit zeros unchanged. Reproduce the failure, fix it, add a
regression test and get an independent review. Allow one repair round.
```

1. Bugfix [checks the project and available tools](skills/bugfix-workflow/references/preflight.md). Only a requested fix with a current `rooted` assessment proceeds to implementation.
2. The implementer makes the change and tests both blank quantities and explicit zeros.
3. An independent reviewer replays the failure and asks [Review](skills/bugfix-review/references/review-handoff.md) to check quality and acceptance, including a second independent assessment.

The report covers the cause, local changes, tests, review findings and any missing evidence. You can change the default limit of three [correction rounds](skills/bugfix-workflow/references/rework.md). Zero still allows the initial fix and review.

### Resume and protect existing work

Keep the original request, starting state, assessment, evidence and prior reports. When resuming, include any corrections and the number of rounds used. Bugfix rechecks open findings against the current change.

Keep sensitive evidence outside the project. Changes stay local unless you authorize a commit, push, pull request or merge.
