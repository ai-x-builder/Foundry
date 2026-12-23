# Bugfix for Foundry

Start with a failing command, an issue or an unexpected result. Bugfix traces the cause and can implement a repair. For a verified fix it also calls Foundry Review and follows up on the findings.

## Install

### Claude Code

Register Foundry with `claude plugin marketplace add ai-x-builder/Foundry` or run `claude plugin marketplace add "$PWD"` from a local Foundry checkout. Run `claude plugin install bugfix@foundry` and add `claude plugin install review@foundry` for independent verification. Repository reviews need Python 3.9 or later and Git.

Start a new session and try `/bugfix:bugfix-investigate Why does the parser reject empty input?` Use `/` in place of the leading `$` in the skill names below.

### Codex

Use a Codex CLI with plugin support. For local repository reviews, have Python 3.9 or later and Git available. If Foundry is already registered, reuse it. Otherwise choose one source per profile.

- For the default branch, run `codex plugin marketplace add ai-x-builder/Foundry`.
- For unpublished changes, run `codex plugin marketplace add "$PWD"` from the Foundry repository root.

Install Bugfix for investigation and implementation. Include Review for independent review and the full workflow.

```sh
codex plugin add bugfix@foundry
codex plugin add review@foundry
codex plugin list -m foundry
```

Check that `bugfix@foundry` is installed and enabled at version `0.2.1`. For full verification, check that `review@foundry` exposes `$review:review-workflow` with independent acceptance. Review 0.2.2 includes the UX specialist for interface fixes. Start a new conversation in the project with the failure.

To upgrade, run `codex plugin marketplace upgrade foundry` for a GitHub source or update the registered local checkout. Repeat the install commands and start a new conversation. If you see an older version, check the source with `codex plugin marketplace list`.

## Choose where to start

Ask Bugfix to investigate an existing report when you need a diagnosis now. To prepare a ticket for someone else to investigate, ask for a draft. The investigation skill recognizes drafting requests before inspecting the project and can hand them to Issue when installed. Bugfix still works on its own.

Select **Bugfix** with `@` and describe the trigger, expected result and actual result. Include project-specific commands, constraints and required tests. For example, in a project with a CSV importer, try the following request.

```text
@Bugfix Importing a CSV with a blank quantity now raises an error. Blank quantities should use the default of 1. Keep explicit zeros unchanged. Reproduce this, fix it, add a regression test and get an independent review. Allow one repair round.
```

To select a stage explicitly, begin with its full skill name. The shorter, unqualified names may refer to personal skills.

| Explicit skill | Example request | Result |
| --- | --- | --- |
| [`$bugfix:bugfix-workflow`](skills/bugfix-workflow/SKILL.md) | Fix the blank quantity error and verify it independently. | Investigation, changes when justified, review and bounded repairs |
| [`$bugfix:bugfix-investigate`](skills/bugfix-investigate/SKILL.md) | Reproduce the error and explain its cause without editing. | Verdict, causal evidence, scope and verification plan |
| [`$bugfix:bugfix-implement`](skills/bugfix-implement/SKILL.md) | Apply the confirmed fix in the investigation above and verify both inputs. | Workspace changes, checks and outstanding questions |
| [`$bugfix:bugfix-review`](skills/bugfix-review/SKILL.md) | Independently check the fix against the original issue and both reports. | Review decision, evidence, corrections and missing checks |

## What Bugfix checks before editing

The [preflight](skills/bugfix-workflow/references/preflight.md) checks the starting state, available reviewers, Review capabilities and tools needed for the reported failure. Bugfix tells you early about any limits and checks again before review. You can investigate and implement a confirmed fix with Bugfix alone. If Review or a required reviewer is missing, you still get the local results and a description of what remains unverified.

For example, if a keyboard covers Retry after a failed save, Bugfix asks Review to include UX and check whether retrying saves the draft exactly once. A screenshot can show the overlap. Demonstrating recovery takes interaction evidence. Missing UX support has no effect on a parser fix with no UI impact.

## Interpret the result

- **Investigation.** A `rooted` result establishes a cause and repair boundary. A `refuted` result explains why this project needs no fix. An `inconclusive` result identifies the missing evidence or decision. Only a confirmed cause proceeds to implementation.
- **Review.** A reviewer independent of every repair replays the failure and checks related paths. On each [handoff to Review](skills/bugfix-review/references/review-handoff.md), Bugfix requests a quality review, the lead's own acceptance check and a separate assessment by another reviewer. The second assessor cannot be the lead, the Bugfix reviewer, an implementer or a domain specialist. A pass requires both assessments and complete evidence for the current fix. Any approved future work is reported separately.
- **Repairs.** The default limit is three [correction rounds](skills/bugfix-workflow/references/rework.md) after the first implementation and review. You can specify any nonnegative integer. Zero still allows the initial fix and review. Gathering evidence, reviewing the same version or reinvestigating the cause leaves the count unchanged. A pass on the last allowed round counts. Otherwise the workflow reports any blockers or remaining issues at the limit.

## Resume and protect existing work

Keep the original request, approved amendments and starting state, including existing staged, unstaged and untracked work. Preserve the investigation, implementation and review reports, previous review directories in place, implementer list and number of repairs used. On resumption, supply these along with the actual correction. The workflow checks prior issues under their original IDs and verifies the current candidate.

Reports follow the requested language and default to the conversation. Keep private copies of the starting state and local Review evidence outside the project. They can contain sensitive file contents, paths and issue excerpts. Bugfix leaves changes in the workspace unless you explicitly authorize a commit, push, pull request or merge.
