# Foundry plugin

Describe the result you want once. [`$foundry:foundry-route`](skills/foundry-route/SKILL.md) chooses a skill from Issue, PRD, Bugfix, Feature or Review and runs it within your instructions. Ask **which skill to use** for a recommendation alone.

## Install

[Register the marketplace](../../README.md#1-register-the-marketplace) once. The marketplace and this optional plugin are both named Foundry. Installing `foundry@foundry` gives you the router and its [skill index](references/routes.md). Install the plugins you want it to run separately.

| Client | Install the router | Add Issue for the example below |
| --- | --- | --- |
| Codex | `codex plugin add foundry@foundry` | `codex plugin add issue@foundry` |
| Claude Code | `claude plugin install foundry@foundry` | `claude plugin install issue@foundry` |

Check for `foundry@foundry` version `0.2.0` using `codex plugin list -m foundry` or `claude plugin list --json`. Version 0.1.0 was a placeholder. After [installing or updating](../../README.md#updates-and-troubleshooting), start a new session.

## Try a task

In Codex, select **Foundry** with `@` or use the full command. In Claude Code, use `/foundry:foundry-route` in place of `$foundry:foundry-route`.

```text
$foundry:foundry-route Draft a ticket asking someone to find out why
retrying a timed-out post shows two copies. Ask for evidence.
Two deliberate submissions of identical text should still show two posts.
```

With Issue installed, you get a copyable Investigation Request in chat. The assignee's investigation stays open. Foundry leaves the project and live tracker untouched.

## Same report, different results

| What you ask Foundry | Selected skill | Where it stops |
| --- | --- | --- |
| “Which skill would explain the duplicate?” | `bugfix:bugfix-investigate` | Give the skill name and why it fits. Leave the project untouched. |
| “Find out why retrying produced two copies. Don't fix it.” | `bugfix:bugfix-investigate` | Return the diagnosis and evidence, or the missing check. |
| “Revise the ticket with the new evidence. Show only the changes.” | `issue:issue-create` | Return the differences against the selected version. |
| “Can someone start investigating from this draft?” | `issue:issue-review` | Assess that draft for diagnosis. Leave the draft and project unchanged. |
| “Fix the duplicate and verify it. Two deliberate submissions must still produce two posts.” | `bugfix:bugfix-workflow` | Return the repair outcome, independent checks and outstanding work. |

After a recommendation, “Go ahead, just find the cause” uses the report already in the conversation. With Bugfix available, the investigation starts immediately. You can also ask for the diagnosis directly.

## Choosing the right scope

Suppose a PRD describes how authors recover a failed post.

| Request | First skill | Expected result |
| --- | --- | --- |
| “Review the PRD for missing material and unclear rules.” | `prd:prd-reviewer` | A combined requirements review. |
| “Only check whether the cleanup rule is ambiguous.” | `prd:prd-clarity-review` | A focused judgment based on the supplied material. |
| “Is recovery worth funding this quarter?” | `prd:prd-ceo-review` | An investment recommendation. Approval stays with the decision-maker. |
| “Write the behavior for restoring a draft.” | `feature:feature-product` | A product specification and open decisions. |
| “Write both specifications and stop before coding.” | `feature:feature-workflow` | PRODUCT and TECH, subject to any requested approvals. |
| “Build and verify draft recovery locally.” | `feature:feature-workflow` | The local feature result, evidence and remaining gaps. |
| “Check my uncommitted changes against the PRD. Acceptance only.” | `review:review-workflow` | Acceptance by requirement on the requested changes. |
| “Only check whether the new tests catch a lost draft.” | `review:review-tests` | Findings about the tests alone. |

All destination skills remain available directly. See [Issue](../issue/README.md#choose-a-skill), [PRD](../prd/README.md#choose-a-review), [Bugfix](../bugfix/README.md#choose-where-to-start), [Feature](../feature/README.md#choose-a-skill) and [Review](../review/README.md#choose-a-review).

## When a task cannot start immediately

- **Unclear outcome.** For “Take a look at this bug report,” Foundry can ask whether you want feedback on the ticket or an investigation. If you rule out questions, it states the unresolved choice and stops.
- **Clear task, missing detail.** For “Review my changes,” Review asks which changes to inspect using its own target choices. Foundry adds no confirmation step.
- **Missing or outdated plugin.** Foundry names the unavailable skill, what remains undone and a request you can reuse. For example, revising a ticket through `issue:issue-create` requires [Issue 0.3.0 or later](../issue/README.md#upgrading-from-02x). Check the enabled plugins and update the affected packages. Foundry never installs a dependency for you.
- **Missing independent verification.** Bugfix can still diagnose a failure. For verified delivery, [install Review](../../README.md#2-install-the-plugins-you-need) alongside Bugfix or Feature. The selected workflow reports which checks are incomplete.
- **No matching skill.** “Publish this ticket” leaves the tracker untouched. Issue prepares drafts and cannot publish them.

## Requests across plugins

“Write one ticket for the retry fix and another for draft recovery” fits `issue:issue-create`. “Deliver both together and verify that retrying a restored draft publishes once” needs separate owners and a joint check. Foundry identifies the pending work and can run an explicitly requested first step that stands alone. Task scheduling and joint acceptance are [planned](../../docs/workflow.md#planned-workflow).
