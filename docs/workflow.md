# Foundry workflow design

## Responsibilities

Call any plugin directly or ask Foundry to choose one skill. The diagram shows the available destinations and the calls those plugins can make. The dotted path applies to ticket drafting when Issue is available.

```mermaid
flowchart LR
    PRD["PRD · requirements and investment reviews"]
    Issue["Issue · drafts and readiness"]
    Bugfix["Bugfix · diagnosis and repair"]
    Feature["Feature · one local outcome"]
    Review["Review · quality and acceptance"]
    Foundry["Foundry · choose one destination"]
    Foundry --> PRD
    Foundry --> Issue
    Foundry --> Bugfix
    Foundry --> Feature
    Foundry --> Review
    Bugfix -.->|Draft request when available| Issue
    Bugfix -->|Independent fix review| Review
    Feature -->|Independent change review| Review
```

See the [README](../README.md) for installation and examples, and the [development guide](../AGENTS.md#package-structure) for packaging. The sections below describe the current workflows and the records each one owns.

## How Foundry routes a request

[`foundry:foundry-route`](../plugins/foundry/skills/foundry-route/SKILL.md) selects the narrowest public skill that covers the requested outcome. It makes one handoff. For example, `bugfix:bugfix-workflow` already coordinates diagnosis, implementation and independent review for one repair.

```mermaid
flowchart TD
    A[Read request and prior decisions] --> B{Is the goal clear?}
    B -->|No| C[Identify the choice and ask if permitted]
    C -->|Clarified| A
    B -->|Yes| D{Does one skill cover the work?}
    D -->|No| K[Identify unsupported or separate outcomes]
    D -->|Yes| E{Skill advice only?}
    E -->|Yes| F[Recommend the skill and stop]
    E -->|No| G{Can the registered entry handle it?}
    G -->|No| H[Explain what could not run]
    G -->|Yes| I[Run the selected skill with the original limits]
    I --> J[Return its result or question]
```

The [skill index](../plugins/foundry/references/routes.md) supports selection even when a plugin is absent. Execution depends on the host's registered entry and its current capabilities. See [index maintenance](../AGENTS.md#maintaining-both-marketplaces) and [routing cases](../tests/foundry/cases.md).

The selected plugin receives the original request, applicable sources and revisions, IDs, amendments, exclusions, prior decisions, output format and stopping point. [Authority and source limits](../SECURITY.md#authority-follows-the-task) apply throughout. The plugin owns its questions, approvals, evidence, follow-ups and any further handoffs. Foundry returns the result without adding an approval, checkpoint or delivery verdict.

If a request spans independent workflows, Foundry can run an explicitly requested first step that stands alone. It identifies the remaining owners and leaves combined delivery open. See [requests across plugins](../plugins/foundry/README.md#requests-across-plugins).

## How PRD works today

The [PRD guide](../plugins/prd/README.md#choose-a-review) lists the available reviews. `prd:prd-reviewer` sends the same document version and scope to `prd:prd-completeness-review` and `prd:prd-clarity-review`. When a fact about prior behavior could change a finding, the reviewer can request `prd:prd-review-evidence`. Only the clarity review uses that evidence. The combined report counts each independent issue once.

A standalone clarity review can use supplied evidence without starting an investigation. `prd:prd-ceo-review` separately assesses whether to invest and how much to commit. Its recommendation stays outside the combined issue count and leaves approval with the decision-maker.

## How Review works today

The workflow or a standalone specialist uses the requested target. When a new target is unclear, Review asks [which changes to inspect](../plugins/review/README.md#quick-start). A base branch comparison covers committed changes unless the user includes local edits. Assignments and follow-ups inherit the established target.

[`review:review-workflow`](../plugins/review/skills/review-workflow/SKILL.md) supports quality, acceptance or both. Quality checks [select specialists by risk](../plugins/review/skills/review-workflow/references/routing.md). Acceptance traces each obligation to its original source, approved amendments and evidence. Acceptance-only requests skip domain routing. A quality-only result leaves requirements acceptance unassessed.

The lead consolidates findings by cause. Three independent reviewers challenge eligible blockers. The [verdict](../plugins/review/README.md#read-the-results) separates findings from outstanding requirements. An approved deferral can remain in `contract_left` on a pass. Follow-ups validate the prior record, revisit the original obligations and check the corrections.

### Review ownership

| Mode | Who owns the record | What the caller receives |
| --- | --- | --- |
| [Standalone specialist](../plugins/review/references/specialist.md#choose-one-mode) with scripts | The specialist owns one check. | A report and matching receipt, such as `docs.md` and `docs.json`. |
| [Local scripted workflow](../plugins/review/skills/review-workflow/references/verdict.md#decide-and-publish) | Review creates its own scope. A frozen Feature assignment is an additional source for that scope. | Review seals and verifies `review.md` and `verdict.json`. |
| [Review round already frozen by a caller](../plugins/review/skills/review-workflow/references/re-review.md#caller-owned-rounds) | The caller supplies the scope, assignments and IDs and issues the final receipt. | Review returns evidence and a preview. Missing assignments go back to the caller. |
| [Inline review](../plugins/review/README.md#quick-start) for chat-only requests, excerpts or unavailable scripts | The reviewer describes the scope and limitations in the reply. | Findings and gaps in the conversation, without a seal or specialist receipt. |

## How Bugfix works today

[`bugfix:bugfix-workflow`](../plugins/bugfix/skills/bugfix-workflow/SKILL.md) gives diagnosis to [`bugfix:bugfix-investigate`](../plugins/bugfix/skills/bugfix-investigate/SKILL.md). The investigator recognizes drafting requests before inspecting a project. For diagnosis, a `rooted` result defines the repair boundary for `bugfix:bugfix-implement`. A refuted premise ends the investigation. An inconclusive result identifies the missing check or decision.

The [preflight](../plugins/bugfix/skills/bugfix-workflow/references/preflight.md) checks the baseline and available capabilities before editing and again before review. The fix reviewer uses `bugfix:bugfix-review` to replay the failure and check related paths before the [Review handoff](../plugins/bugfix/skills/bugfix-review/references/review-handoff.md). The fix reviewer can lead Review.

## Engineering issue preparation

[`issue:issue-triage`](../plugins/issue/skills/issue-triage/SKILL.md) explains feedback and impact. When comparing reports, it groups confirmed forwards and preserves independent observations. Similar symptoms alone cannot establish a shared cause or an affected user count.

[`issue:issue-create`](../plugins/issue/skills/issue-create/SKILL.md) drafts new issues and [revises selected drafts](../plugins/issue/README.md#revise-the-draft). The assignee's intended outcome determines the [report type](../plugins/issue/README.md#four-report-types). For a batch, the caller supplies each ticket's scope. Issue preserves shared constraints in every affected draft and keeps joint checks with the parent request.

[`issue:issue-review`](../plugins/issue/skills/issue-review/SKILL.md) assesses [readiness](../plugins/issue/README.md#readiness-for-the-next-step) for a particular revision and step. In a [combined request](../plugins/issue/README.md#triage-and-draft-several-issues), retain the sources, duplicate relationships and approved decisions from triage. Assess the requested drafts individually. A check before revision describes the original. Recheck a revised draft only when requested.

## How Feature works today

[`feature:feature-workflow`](../plugins/feature/skills/feature-workflow/SKILL.md) delivers one independently testable outcome. It orders technical steps within the assignment and returns unresolved cross-task dependencies to the caller. The [individual stages](../plugins/feature/README.md#choose-a-skill) also work on their own.

1. [`feature:feature-product`](../plugins/feature/skills/feature-product/SKILL.md) defines behavior in the task's `PRODUCT.md`. [`feature:feature-tech`](../plugins/feature/skills/feature-tech/SKILL.md) maps the requirements to code and checks in `TECH.md`. A specifications-only request ends here.
2. [`feature:feature-implement`](../plugins/feature/skills/feature-implement/SKILL.md) writes and tests authorized changes. When applicable, [`feature:feature-simplify`](../plugins/feature/skills/feature-simplify/SKILL.md) assesses simpler alternatives before the candidate is frozen.
3. [`feature:feature-verify`](../plugins/feature/skills/feature-verify/SKILL.md) exercises the actual behavior on the version sent to Review. For example, the verifier counts requests after one tap while Review checks the implementation against the original requirement.

### Feature records and recovery

Before editing, the coordinator records backup locations and absent paths in [the baseline record](../plugins/feature/skills/feature-workflow/references/checkpoint.md#start-or-resume). [The checkpoint](../plugins/feature/scripts/checkpoint.py) tracks the phase, authors and repair state in `state.json`. It stores paths and fingerprints for input documents. A missing or changed `baseline.md` appears in `changed_inputs`. The coordinator separately checks that the listed backups can be restored.

Freezing binds the cumulative change and verification dependencies to a candidate. The verifier writes a separate [runtime record](../plugins/feature/references/verification.md). Review creates `scope.json` and `changeset.json` under its own identifiers. [Feature's evidence reader](../plugins/feature/scripts/feature_evidence.py) matches both results against the assignment, content, authors, sources and obligations.

[Reopening evidence](../plugins/feature/skills/feature-workflow/references/checkpoint.md#collect-and-check-currency) for the same candidate creates a new `acceptance_id` and retains pending corrections. A changed candidate or dependency requires a new freeze. A technical replan preserves valid product decisions. A behavior change reopens the product specification and dependent technical plan.

## Delivery and recovery

Bugfix and Feature own their respective delivery decisions, open findings and repair budgets. Both request quality and acceptance through `review:review-workflow`. The [delivery evidence policy](../SECURITY.md#delivery-evidence) defines the conditions for a pass. When Review is unavailable, authorized standalone work can still proceed.

On resumption, recover the original scope, prior edits, authors, unresolved IDs, evidence and repair count. Keep earlier review directories intact. Starting a correction round consumes one attempt, even when several findings share a fix. Resume an interrupted round without charging it twice. Gathering proof alone remains possible at the limit. See [Bugfix follow-ups](../plugins/bugfix/skills/bugfix-workflow/references/rework.md) and [Feature corrections](../plugins/feature/README.md#corrections-and-resumption).

## Planned workflow

### Coordinating several outcomes

A future coordinator would identify independently useful outcomes, plan dependencies and keep a parent record when coordinating work. It could pass agreed scopes to Issue when the user wants tickets. Consider the [retry and recovery example](../tests/issue/cases.md#inputs) with the joint check in [T14](../tests/issue/cases.md#revisions-and-coverage).

| Owner | Result to establish | Prerequisite |
| --- | --- | --- |
| A · `bugfix:bugfix-workflow` | Retrying one timed-out text post produces one post. Two deliberate submissions of the same text still produce two. | Evidence of the failure and a confirmed cause before repair. |
| B · `feature:feature-workflow` | The author can return to a failed post and continue editing. | The approved recovery rules for this version. |
| Foundry | Retrying the restored draft produces exactly one post. | A and B together on the version being delivered, with independent evidence for the joint check. |

A and B can ship separately. Sharing an editor creates a reason to serialize writes in one worktree. Only the joint check depends on both results.

Foundry would keep the original sources and versioned assignments separate from changing progress notes. The private parent record would map each requirement to its owners and checks, preserve the starting state and link each result, outstanding decision and resume location. The [existing owners](#delivery-and-recovery) would retain their local decisions and repair counts.

After the last edit, Foundry would pause writes and ask each owner to confirm its evidence still applies. For example, B can change the working-tree comparison used to review A even when A's files are untouched. The owner would refresh stale evidence. Foundry would check the joint result against the original requirements on that same version and report any missing proof. On resumption it would recover the parent record, reconcile changes with each owner and continue from the remaining checks.
