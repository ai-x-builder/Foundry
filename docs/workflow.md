# Foundry workflow design

The [PRD plugin](../plugins/prd/README.md) supports combined reviews, completeness checks, clarity reviews, evidence gathering, and independent investment reviews. The [Review plugin](../plugins/review/README.md) reviews local changes and verifies fixes. The [Bugfix plugin](../plugins/bugfix/README.md) investigates failures and implements repairs, then uses Review for independent verification. The [Issue plugin](../plugins/issue/README.md) triages feedback, prepares engineering issues and checks readiness. The [Feature plugin](../plugins/feature/README.md) specifies, implements and verifies one local outcome. The Foundry coordinator is still a scaffold.

## Responsibilities

- **Clients** — The named skills below use the Codex `$` prefix. In Claude Code use `/` with the same name, such as `/review:review-workflow`. Both clients use the same instructions and evidence requirements.
- **Marketplace** — Registers each plugin's name, source, and installation policy. Plugins can be installed, upgraded, and rolled back independently.
- **Plugin** — Each plugin has a distinct role. In the proposed workflow, Foundry coordinates work across PRD, Review, Bugfix, Feature, and Issue.
- **Skill** — A skill is an action you can invoke within a plugin. Skills and their reference files ship with the plugin.

## How PRD works today

When you mention `@PRD`, Codex uses the request and conversation to choose a skill within PRD. For example, `@PRD Identify ambiguous requirements.` asks for a clarity review. You can also select it directly with `$prd:clarity-review`. The [PRD guide](../plugins/prd/README.md#choose-a-review) covers both ways to request each review.

The combined reviewer (`$prd:reviewer`) gives `$prd:completeness-review` and `$prd:clarity-review` the same PRD version and scope. When an unresolved question about existing behavior could change a finding, the reviewer can ask `$prd:review-evidence` to check permitted sources. Only the clarity review uses the resulting evidence. The combined report counts each independent issue once. A standalone clarity review can use supplied evidence but never starts an investigation.

`$prd:ceo-review` assesses whether a proposal merits investment now and how much to commit. It runs separately using only the supplied materials. Its recommendation stays outside the combined review's issue counts and does not grant approval to start work.

## How Review works today

Use `@Review` for local implementation reviews. At the start of a new review, the workflow or standalone specialist uses your stated target. If the target is unclear, it asks [which changes to inspect](../plugins/review/README.md#quick-start) before choosing checks. A base branch comparison covers committed changes unless you explicitly include local edits. Assigned reviewers and follow-ups reuse the established target.

The [review workflow](../plugins/review/skills/review-workflow/SKILL.md) (`$review:review-workflow`) handles change quality, requirements acceptance and follow-ups. It reads the original request and authorized amendments, identifies the promised outcome, acceptance criteria, invariants and implementation constraints, and freezes the scope and candidate. A quality review without original criteria makes no claim about acceptance.

For a change review, the workflow [selects specialists by risk](../plugins/review/skills/review-workflow/references/routing.md). They inspect the same versions and criteria independently. The [six specialists](../plugins/review/README.md#choose-a-review) can also run on their own. For example, `$review:review-tests` checks which regressions the tests can detect. For user interface changes, `$review:review-ux` checks whether users can complete the affected task and recover from interruptions.

For an acceptance-only review, the workflow checks the obligations directly and skips specialist routing. In either mode with requirements, you can request an independent second assessment. The workflow still traces each obligation to the evidence, checks any approved deferrals and reconciles disagreements before issuing a decision.

The workflow records execution outcomes, checks [high-risk changes](../plugins/review/references/strategy.md) and groups sites affected by the same cause. Three independent reviewers challenge eligible blockers. Unmet acceptance criteria and missing evidence cannot be voted away. A locally owned review seals its summary and verdict outside the project. A follow-up validates that history, reads the original requirements again and rechecks outstanding items using fresh evidence.

The [verdict](../plugins/review/README.md#read-the-results) records structured findings and outstanding requirements separately. An approved deferral may leave an item in `contract_left` even when the current scope passes. For a quality-only review, `contract_requested` is false and no acceptance claim follows from an empty list.

When a caller already owns a frozen review, the reviewers use that assignment and return their evidence. The caller retains the final receipt, delivery decision and any repair budget. The [shared protocol](../plugins/review/references/specialist.md) describes this handoff.

## How Bugfix works today

The [Bugfix workflow](../plugins/bugfix/skills/bugfix-workflow/SKILL.md) (`$bugfix:bugfix-workflow`) preserves the user's starting state, criteria and repair budget. It assigns diagnosis to `$bugfix:bugfix-investigate`. Only a confirmed cause with a clear scope (`rooted`) proceeds to `$bugfix:bugfix-implement`. A refuted premise ends the task with evidence. An inconclusive investigation identifies the missing check or decision.

The [preflight](../plugins/bugfix/skills/bugfix-workflow/references/preflight.md) checks the baseline, Review and execution capabilities before editing and again before dispatch. Missing Review limits verification while investigation and authorized implementation can proceed. UX is required when the failure or change affects a user journey.

A reviewer who took no part in any repair uses `$bugfix:bugfix-review` to replay the failure and check related paths. The [handoff](../plugins/bugfix/skills/bugfix-review/references/review-handoff.md) gives `$review:review-workflow` the original sources, protected criteria, baseline, cumulative changes, current candidate, prior evidence and all implementers. Bugfix requests quality and acceptance with a separate second assessment on every round. Review retains its normal defaults for other callers. The Bugfix reviewer can lead Review. A distinct assessor checks the same obligations independently of the lead and specialists.

Review owns its local review record unless an upstream caller supplied a frozen assignment. Missing roles in a frozen assignment go back to its owner. A preview cannot certify delivery. An inline review needs equivalent independent evidence and discloses which checks could not run. Missing required observations prevent a pass.

Bugfix owns the repair count and delivery decision. It sends open findings back for correction and recheck under their existing IDs. Reinvestigation preserves the count. Evidence gathering alone costs no attempts. A changed candidate requires fresh verification.

## Engineering issue preparation

[`$issue:issue-triage`](../plugins/issue/skills/issue-triage/SKILL.md) explains feedback and assesses impact. When asked to compare reports, it records the comparison scope, groups confirmed forwards and preserves independent observations. Similar symptoms alone cannot establish a shared cause or an affected user count.

[`$issue:issue-create`](../plugins/issue/skills/issue-create/SKILL.md) uses the assignee's intended outcome to choose a [report type](../plugins/issue/README.md#four-report-types). A Bug Report describes behavior to restore. A Feature Request defines a new or changed capability. An Investigation Request asks for evidence to answer a question. A Review Request names the work to assess and the criteria to use.

[`$issue:issue-refine`](../plugins/issue/skills/issue-refine/SKILL.md) works from a selected draft and the user's updates. New evidence can clarify what happened. Approved decisions can change scope or acceptance. The revision preserves unaffected requirements and IDs, with the reasons for changes and any unresolved decisions outside the draft.

[`$issue:issue-split`](../plugins/issue/skills/issue-split/SKILL.md) can start from raw material or triage results. It checks the original scope, drafts each independently verifiable outcome once and maps the parent requirements to child checks. Each affected child inherits the shared constraints. Checks spanning multiple outcomes stay with the parent.

[`$issue:issue-review`](../plugins/issue/skills/issue-review/SKILL.md) checks an issue, including a draft just created or revised. Its [readiness assessment](../plugins/issue/README.md#readiness-for-the-next-step) applies to a particular revision and step. For example, it can identify a missing target revision in a Review Request without inspecting any code.

Each skill works independently. For a [combined request](../plugins/issue/README.md#triage-and-split-feedback), pass the original sources, duplicate relationships and approved decisions from triage to splitting. If the user asks for readiness, review the resulting drafts individually. A check before revision describes the original. Recheck the revised text only when requested. Keep assessments and coverage tables outside the copyable drafts. Publication and execution require separate instructions.

## How Feature works today

Feature covers one independently testable outcome. A user can request it directly with the original sources, acceptance IDs, shared constraints and prerequisite results. Issue can draft child issues. Feature orders the technical steps within its assignment and returns unresolved cross-task dependencies to the caller.

Of the [six skills](../plugins/feature/README.md#choose-a-skill), [feature-workflow](../plugins/feature/skills/feature-workflow/SKILL.md) coordinates the other five. It calls [feature-product](../plugins/feature/skills/feature-product/SKILL.md) to define observable behavior in `PRODUCT.md`, then [feature-tech](../plugins/feature/skills/feature-tech/SKILL.md) to map each requirement to code and checks in `TECH.md`. A request limited to both specifications ends here. For authorized development, [feature-implement](../plugins/feature/skills/feature-implement/SKILL.md) writes and tests the changes. An optional [feature-simplify](../plugins/feature/skills/feature-simplify/SKILL.md) assessment precedes the independent checks.

For the same version, [feature-verify](../plugins/feature/skills/feature-verify/SKILL.md) exercises the actual behavior and [Review](../plugins/review/README.md) checks quality and acceptance against the original requirements. Feature owns local repairs and returns the result, evidence, outstanding work and repair count. The [checkpoint procedure](../plugins/feature/skills/feature-workflow/references/checkpoint.md) binds the two sets of evidence without sharing internal plugin code.

## Planned workflow

The diagram and collaboration principles below describe a proposed Foundry coordinator for tasks that span plugins. Foundry will coordinate investigation, split and route work, schedule dependencies and check the combined result. Today's PRD, Review, Bugfix, Feature and Issue plugins run without that coordinator.

```mermaid
flowchart TD
    A[Receive a request or resume a task] --> B[Clarify the goal and acceptance criteria]
    B --> C{Foundry checks progress}
    C -->|Goal met| Z[Deliver results and conclusions]
    C -->|Pause needed| W[Record progress and conditions for resuming]
    W -->|Resume| A
    C -->|Ready to proceed| D{Route by goal}
    D -->|Product rules and documentation| P[PRD]
    D -->|Review changes| R[Review]
    D -->|Investigate and fix bugs| X[Bugfix]
    D -->|Specify or deliver one feature| F[Feature]
    D -->|Prepare issues or check readiness| I[Issue]
    P --> J[Return results, evidence, and open items]
    R --> J
    X --> J
    F --> J
    I --> J
    J --> C
```

## Collaboration principles

1. Use a specialized plugin directly for a standalone task. When a task spans several stages, Foundry chooses the next step based on the deliverable the user requested.
2. Keep a single record of progress and acceptance for each task. Specialized plugins return their findings. Foundry tracks the remaining work and decides when to stop.
3. Use public entry points and shared deliverables to coordinate across plugins. Avoid reading another plugin's internal files or relying on a specific installation path.
4. Work toward the outcome the user requested and stop there. For a review, deliver the report. For a fix, also verify the changes and the results of retesting. If a required capability is unavailable, explain what remains unfinished.
