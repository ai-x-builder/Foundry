# Foundry plugin

## Overview

Foundry turns a request with several outcomes into a plan, runs one task at a time and checks how the results work together. You can stop at the plan or resume an interrupted run. For a single fix, feature or review, use the [corresponding plugin](../../README.md#try-a-plugin) directly.

## Requirement

- **Plan only.** Describe the outcomes, constraints and any checks that span tasks. Foundry can work from your message alone.
- **Run or resume local work.** Use Python 3.9 or later and enable the plugins needed for the work. Foundry keeps a private checkpoint outside the project. Keep its path when switching sessions.
- **Verified delivery.** Provide the tools and independent participants needed to verify each task and the combined behavior. For the local example below, enable [Bugfix](../bugfix/README.md), [Feature](../feature/README.md), [Investigate](../investigate/README.md) for diagnosis and [Review](../review/README.md) for independent checks.

## Feature

| Skill | Example request | Result |
| --- | --- | --- |
| [`$foundry:foundry-workflow`](skills/foundry-workflow/SKILL.md) | Plan only. Fix duplicate posts on retry and let authors recover failed drafts. Check that retrying a recovered draft creates one post. | A plan in chat with two tasks, their owners and a joint check. No tasks start and no checkpoint is created. |

## Workflow

### Run several tasks

```text
$foundry:foundry-workflow Implement and verify both changes locally for text posts.
A. After a timeout, retrying once publishes two posts. Fix it so only one appears.
Deliberately submitting the same text twice should still publish two.
B. Let the author leave the editor after a failed post and return to edit it
during the same session. Clear the draft on success.
J1. Verify that retrying the recovered draft also publishes just one post.
```

Bugfix coordinates the repair for A. Feature handles B. Either change is useful on its own, so B can proceed if A is waiting for a decision. Foundry waits for both before checking J1 on the final version. The result identifies which checks passed, any missing evidence and where to resume.

### Resume a run

Replace the example directory with the one Foundry returned.

```text
$foundry:foundry-workflow Resume the run in /private/path/to/run.
The test device is available again. Continue the remaining checks.
```

Foundry checks the saved progress against the project and each task's records. The coordinator gets the current assignment, blockers and links to the original evidence. If B changed the version reviewed for A, Bugfix refreshes its evidence before combined delivery. Valid work carries forward.

### Verify the result together

After the last edit, the owners recheck their sealed reviews on the final version. A separate verifier tests the interaction between A and B. With three available reviewers, all three checks can run together. With two, the next check starts as a slot opens. A timeout keeps the existing assignment. Foundry collects the observations and flags missing, failed or outdated evidence. See [final checks](references/replay.md).

See [how Foundry coordinates work](../../docs/workflow.md#how-foundry-coordinates-work) for task ownership and the [checkpoint guide](references/checkpoint.md) for the saved records.
