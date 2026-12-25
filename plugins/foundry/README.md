# Foundry plugin

## Overview

Foundry chooses a skill based on the result you want. Ask which skill to use for a recommendation, or describe a task to have Foundry run it. You can also call any of the other plugins directly.

## Requirement

- **Recommendation.** Describe your goal. Foundry can recommend a skill from its [index](references/routes.md) even when its plugin is absent.
- **Execution.** Enable the plugin that provides the skill. Include any source limits and where to stop. If the skill is unavailable, Foundry names the missing capability and gives you a request to reuse.

## Feature

| Skill | Example request | Result |
| --- | --- | --- |
| [`$foundry:foundry-route`](skills/foundry-route/SKILL.md) | Which skill can explain why one retry creates two posts? | A recommendation for `investigate:investigate-cause` and why it fits. The project stays untouched. |

## Workflow

```text
$foundry:foundry-route Draft a ticket asking someone to find out why
retrying a timed-out post shows two copies. Two deliberate submissions
of identical text should still show two posts.
```

Foundry sends this request to [Issue](../issue/README.md#feature). You get a copyable Investigation Request in chat. The assignee's investigation stays open and the live tracker stays unchanged.

The same report can lead to different work. Foundry passes the original request and constraints to the skill that covers the requested outcome.

| What you ask | Selected skill | What you get |
| --- | --- | --- |
| Why did the retry create two posts? | `investigate:investigate-cause` | A diagnosis with evidence or the missing check. |
| How does the app choose a retry key? | `investigate:investigate-tech` | An explanation of the mechanism and its limits. |
| How often do retries create duplicates? | `investigate:investigate-data` | A rate with its denominator and data limitations. |
| Revise the ticket with this new evidence. | `issue:issue-create` | A revised draft and a separate change summary. |
| Does this project need a fix? Stop before editing. | `bugfix:bugfix-workflow` | A repair decision, scope and checks. |
| Does the PRD define a deliberate repeat submission? | `prd:prd-clarity-review` | Ambiguities and the decisions needed to resolve them. |
| Build and verify draft recovery after a failed post. | `feature:feature-workflow` | Local changes, verification results and remaining gaps. |
| Check my changes against the retry requirements. | `review:review-workflow` | Findings and an assessment of each requirement. |

### Requests across plugins

Foundry makes one [handoff](../../docs/workflow.md#how-foundry-routes-a-request). For example, [Bugfix](../bugfix/README.md#workflow) can call [Investigate](../investigate/README.md#feature) for missing evidence and [Review](../review/README.md#workflow) to verify the repair.

If a request needs separate workflows, Foundry identifies the pending work. You can ask it to run a first step that stands on its own. Joint delivery remains open.
