# Issue plugin

## Overview

Issue turns feedback into engineering tickets and checks whether work can begin. You get a copyable Markdown draft in chat, with analysis and readiness findings kept separate. Live tickets and the project stay unchanged.

## Requirement

Start with an observation, a support report or an existing draft. Pasted text is enough. Issue works without a tracker connection or other Foundry plugins.

- For a new ticket, describe what the assignee should deliver.
- For a revision, identify the draft and the approved changes.
- For a readiness check, name the next step, such as diagnosis or planning.

## Feature

| Skill | Example request | Result |
| --- | --- | --- |
| [`$issue:issue-triage`](skills/issue-triage/SKILL.md) | Which reports describe the same export failure? Who is affected? | A comparison of the reports, evidence for each match and the observed impact. |
| [`$issue:issue-create`](skills/issue-create/SKILL.md) | Draft a bug report about the slower CSV export. | A new or revised ticket, with a separate change summary for revisions. |
| [`$issue:issue-review`](skills/issue-review/SKILL.md) | Can diagnosis start? Are the acceptance criteria clear? | An assessment for each step, including any missing evidence or decision. |

### Four report types

The same slowdown can lead to different tickets. [Choose the report type](references/issue-types.md) by what you want the assignee to deliver.

| Blank template | Example outcome |
| --- | --- |
| [Bug Report](references/templates/bug-report.md) | Restore export speed and add a regression test. |
| [Feature Request](references/templates/feature-request.md) | Let staff keep working while the export runs. |
| [Investigation Request](references/templates/investigation-request.md) | Identify which step accounts for the extra time. |
| [Review Request](references/templates/review-request.md) | Check whether a proposed optimization preserves the CSV format. |

## Workflow

### Draft and check an issue

```text
$issue:issue-create Draft a bug report and check whether diagnosis can start.
Exporting the same 10,000 orders on the same machine took 5 seconds before
the update and now takes 30. Both builds and the data are available.
Restore the previous speed and preserve the CSV format.
```

### Readiness for the next step

The draft records both measurements. Each [assessment](references/issue-contract.md#readiness-for-a-specific-step) applies to one draft and one step.

- `ready` — Diagnosis can start with the two builds and test data.
- `needs_clarification` — To finalize acceptance criteria, the team still needs to agree on a time limit.
- `blocked` — A comparison would be blocked if the earlier build were unavailable and had no substitute.

### Revise the draft

Once the team agrees, follow up with `$issue:issue-create Revise the CSV draft. Each of three consecutive exports must finish within 8 seconds. Keep the format requirement.`

Issue adds the approved limit, keeps the original measurements as evidence and preserves unrelated criteria and IDs. Ask for a new check to assess the revised draft.

### Triage and draft several issues

To compare reports and prepare [several drafts](references/issue-contract.md#combining-work-without-losing-requirements), specify each ticket's scope. For example, ask for one fix to restore export speed and a separate feature for background exports. Issue keeps shared constraints in both drafts and joint checks with the parent request.
