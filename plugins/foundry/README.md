# Foundry plugin

## Overview

Use **Foundry Plan** to decide what to do with the evidence you have. Use **Foundry Workflow** to investigate an open question, carry out authorized work or resume an interrupted run. If you already know you need one fix, feature or review, you can use the [corresponding plugin](../../README.md#try-a-plugin) directly.

## Requirement

- **Plan only.** Describe the goal, existing behavior and constraints. Include any evidence and say whether a proposed method is required. Foundry can plan from your message alone.
- **Investigate or draft.** Enable [Investigate](../investigate/README.md) to gather missing evidence and specify the permitted sources. Enable [Issue](../issue/README.md) if you want ticket drafts.
- **Run or resume.** Enable the owners and provide the tools and independent participants needed for verification. The two-task example below uses [Bugfix](../bugfix/README.md), [Feature](../feature/README.md), Investigate for diagnosis and [Review](../review/README.md). Use Python 3.9 or later for checkpoints and Git for repository reviews. Keep the private checkpoint path when switching sessions.

## Feature

| Skill | Example request | Result |
| --- | --- | --- |
| [`$foundry:foundry-plan`](skills/foundry-plan/SKILL.md) | Our app currently needs a connection to open a conversation. Plan offline reading of saved messages. Keep sending online only. | One feature with checks for offline reading and online sending. The plan ends in chat without starting work or creating a checkpoint. |
| [`$foundry:foundry-workflow`](skills/foundry-workflow/SKILL.md) | Use the local traces to investigate slow conversation opening. Assess whether a cache would help. Stop at the plan. | The relevant findings, evidence gaps and a recommended next step. No implementation starts. |

## Workflow

### Start from a symptom

```text
$foundry:foundry-workflow Conversations open slowly. Use the traces in
traces/ and the local code to check why. The goal is first usable content
within 500 ms on the supplied device and fixture. Only caching changes are
authorized. If the evidence supports that approach, implement and verify it
locally. Otherwise report the conflict and stop before editing.
```

Foundry compares the evidence with the goal. A broken cache lookup can lead to a repair. A missing capability can lead to a feature. If layout alone already takes 600 ms, Foundry explains why the required method falls short. For a successful change, expect comparable before and after measurements and the conditions they cover.

To get tickets instead, ask for a plan and drafts only. Issue uses the agreed task boundaries and leaves live tickets unchanged.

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

If new findings change the plan, give the same run path, the evidence and the decision that changed. Foundry keeps unrelated results, revisits affected tasks and checks the final version again. For example, if a repair needs further investigation, the repair owner still answers for the code already written. See [how to revise a plan](references/records.md#revise-a-plan).

### Verify the result together

After the last edit, the owners recheck their sealed reviews on the final version. A separate verifier tests the interaction between A and B. With three available reviewers, all three checks can run together. With two, the next check starts as a slot opens. A timeout keeps the existing assignment. Foundry collects the observations and flags missing, failed or outdated evidence. See [final checks](references/replay.md).

See [how Foundry coordinates work](../../docs/workflow.md#how-foundry-coordinates-work) for task ownership and the [checkpoint guide](references/checkpoint.md) for the saved records.
