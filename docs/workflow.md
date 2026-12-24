# Foundry workflow design

## Responsibilities

Each active plugin can be called directly. The diagram shows current requests between plugins. The dotted path applies to ticket drafting when Issue is available. The [planned coordinator](#planned-workflow) is still a scaffold.

```mermaid
flowchart LR
    PRD["PRD · requirements and investment reviews"]
    Issue["Issue · drafts and readiness"]
    Bugfix["Bugfix · diagnosis and repair"]
    Feature["Feature · one local outcome"]
    Review["Review · quality and acceptance"]
    Bugfix -.->|Draft request when available| Issue
    Bugfix -->|Independent fix review| Review
    Feature -->|Independent change review| Review
```

See the [README](../README.md) for installation and examples, and the [development guide](../AGENTS.md#package-structure) for packaging. The sections below describe the current workflows and the records each one owns.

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

[`issue:issue-create`](../plugins/issue/skills/issue-create/SKILL.md) uses the assignee's intended outcome to choose a [report type](../plugins/issue/README.md#four-report-types). [`issue:issue-refine`](../plugins/issue/skills/issue-refine/SKILL.md) applies updates to a selected revision. [`issue:issue-split`](../plugins/issue/skills/issue-split/SKILL.md) maps parent requirements to child checks and carries shared constraints into each affected child.

[`issue:issue-review`](../plugins/issue/skills/issue-review/SKILL.md) assesses [readiness](../plugins/issue/README.md#readiness-for-the-next-step) for a particular revision and step. In a [combined request](../plugins/issue/README.md#triage-and-split-feedback), retain the sources, duplicate relationships and approved decisions from triage. Assess the requested drafts individually. A check before revision describes the original. Recheck a revised draft only when requested.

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

The proposed Foundry coordinator would route tasks across plugins, schedule dependencies and check the combined outcome. The following diagram describes that proposal.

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

In this proposal, the coordinator would keep one progress and acceptance record for the overall task. Each plugin would return its evidence and outstanding work through its public interface. The coordinator would decide whether to continue, pause for a decision or deliver the combined result.
