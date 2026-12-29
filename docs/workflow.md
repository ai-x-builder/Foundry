# Foundry workflow design

## Responsibilities

Call any plugin directly. Foundry can plan from existing evidence or coordinate work from an open question through delivery. Dotted paths show optional handoffs when the destination is available.

```mermaid
flowchart LR
    PRD["PRD · requirements and investment reviews"]
    Issue["Issue · drafts and readiness"]
    Investigate["Investigate · causes, systems and data"]
    Bugfix["Bugfix · repair assessment and fixes"]
    Feature["Feature · one local outcome"]
    Review["Review · quality and acceptance"]
    Foundry["Foundry · investigate, plan and coordinate delivery"]
    Plan["Foundry Plan · outcomes, owners and checks"]
    Foundry --> Plan
    Foundry --> PRD
    Foundry -.->|Requested drafts| Issue
    Foundry -.->|Missing evidence| Investigate
    Foundry --> Bugfix
    Foundry --> Feature
    Foundry --> Review
    Investigate -.->|Ticket draft| Issue
    Bugfix -.->|Ticket draft| Issue
    Bugfix -->|When the cause needs investigation| Investigate
    Bugfix -->|Independent fix review| Review
    Feature -->|Independent change review| Review
```

See the [README](../README.md) for installation and examples, and the [development guide](../AGENTS.md#package-structure) for packaging. The sections below describe the current workflows and the records each one owns.

## How Foundry coordinates work

[`foundry:foundry-workflow`](../plugins/foundry/skills/foundry-workflow/SKILL.md) first checks the goal, sources, constraints and where the user wants to stop. A request to resume starts from the saved assignment. For the design behind these decisions see [From an observation to a delivery decision](foundry-planning.md).

### Establish the evidence

When the user wants an investigation, reuse current findings and send unresolved questions to [Investigate](#how-investigate-answers-a-question). Select the skills the question needs. A measurement can establish the size of a slowdown, a technical trace can explain the loading sequence and a causal comparison can identify the source of the delay. Independent questions can run together.

Foundry summarizes the findings with their sources, versions, conditions and gaps. Keep conflicting observations visible. If the request ends with the report, stop there. A request for a ticket asking someone else to investigate goes straight to [Issue](#engineering-issue-preparation).

### Plan the outcomes

[`foundry:foundry-plan`](../plugins/foundry/skills/foundry-plan/SKILL.md) works from the supplied request and evidence. It checks any proposed method against the goal and distinguishes a requirement from a suggestion. If the user requires a cache change but rendering alone exceeds the time limit, identify the conflict and leave the change open. If evidence is missing, name the smallest useful check. If all obligations already hold, explain the evidence for leaving the project unchanged.

The plan maps each original requirement to a task or joint check. It names the owner, expected result, prerequisites, exclusions, observable checks and unresolved decisions. Restoring promised behavior belongs to Bugfix. A new behavior belongs to Feature. A diagnosis, repair and regression test for one defect belong together. A planning request ends in chat without dispatch or a checkpoint.

Consider the [retry and recovery example](../tests/issue/cases.md#inputs) with the joint check in [T14](../tests/issue/cases.md#revisions-and-coverage).

| Owner | Result to establish | Prerequisite |
| --- | --- | --- |
| A · `bugfix:bugfix-workflow` | Retrying one timed-out text post produces one post. Two deliberate submissions of the same text still produce two. | Evidence of the failure and a confirmed cause before repair. |
| B · `feature:feature-workflow` | The author can return to a failed post and continue editing. | The recovery rules for this version. |
| J1 · Foundry | Retrying the restored draft produces exactly one post. | A and B together on the final version, with independent evidence for J1. |

A and B share an editor but neither needs the other's result. Only J1 depends on both. If the user wants tickets, Issue can draft the agreed scopes together. J1 stays with the parent request. Drafting ends there unless the user also authorized further work.

### Run and resume

One outcome goes directly to its specialist, which owns delivery and resumption. For several authorized tasks, Foundry creates a private [parent checkpoint](../plugins/foundry/references/checkpoint.md) in `RUN/state.json` outside the project after planning. It preserves investigation reports separately from original requests. Each task owner retains its own records, decisions and [repair count](#delivery-and-recovery).

Foundry starts one eligible task at a time through a compatible registered skill. Each handoff includes the applicable sources and revisions, IDs, amendments, exclusions, prior decisions and [authority limits](../SECURITY.md#authority-follows-the-task). A missing capability or decision blocks the affected task and its dependents. Other independent work can proceed within the user's instructions.

On resumption, Foundry uses the compact checkpoint view and compares the saved assignments with the actual workspace and the owners' records. Each handoff identifies its original sources, prerequisite results and applicable joint checks. The coordinator inspects the underlying evidence and expands the history on a discrepancy. If A stopped during a correction, Bugfix resumes that round with the original findings and repair count.

The owner schedules its own stages, including independent verification and Review for fixes and features. [`foundry:foundry-workflow`](../plugins/foundry/skills/foundry-workflow/SKILL.md#schedule-and-wait) keeps existing participants assigned across timeouts. A completion notice prompts an evidence check. It cannot certify a result.

### Respond to new findings

Return missing proof to the verifier and implementation failures to the owner. If evidence invalidates a cause, investigate the disputed link. If it changes the division of work, revisit the plan. Keep technical decisions within one assignment with its owner.

Before revising a running plan, stop writes and account for every outstanding verifier. [Replanning](../plugins/foundry/references/records.md#revise-a-plan) preserves prior records, started task IDs, original obligations and joint checks. Check that the owner can still review every retained change. Keep previously assigned Feature requirements in the existing record, sharing them with another owner when necessary. Reassess changed assignments and their dependents. Carry unrelated results forward and obtain fresh final evidence. A scope expansion needs a user decision.

### Check the final version

After the last edit, Foundry pauses writes and records the cumulative files and verification dependencies. Each owner confirms its evidence still applies. B can change the working-tree comparison used to review A even if A's files are untouched. In that case Bugfix requests a fresh review of A.

The parent reserves read-only slots on this frozen version. For example, with two slots, A and B can start together. Once either returns verified evidence, J1 can occupy the available slot. A failed or blocked check stops new launches. The coordinator waits for outstanding participants to finish or stop before resuming edits. See [batch recovery](../plugins/foundry/references/records.md#recovery).

The [replay procedure](../plugins/foundry/references/replay.md) checks native decisions and binds each owner's observation to the frozen version. Foundry obtains an independent check of J1 on that same version. The coordinator can collect all reports in one update. A failure goes back to the responsible owner. After further edits, Foundry checks the new version again.

### Report the outcome

Foundry reconciles the current evidence with the original goal. For a performance target, compare the same measure under equivalent conditions and state which environments the observation covers. Report the final version, relevant findings, changes, review decisions, evidence by ID, outstanding work, next owners and where to resume. See the [delivery evidence policy](../SECURITY.md#delivery-evidence) and [workflow cases](../tests/foundry/cases.md).

## How PRD works today

The [PRD guide](../plugins/prd/README.md#feature) lists the available reviews. `prd:prd-reviewer` sends the same document version and scope to `prd:prd-completeness-review` and `prd:prd-clarity-review`. When a fact about prior behavior could change a finding, the reviewer can request `prd:prd-review-evidence`. Only the clarity review uses that evidence. The combined report counts each independent issue once.

[`prd:prd-split`](../plugins/prd/skills/prd-split/SKILL.md) groups the original requirements by complete business capability. It keeps a single capability together. When several capabilities warrant separate PRDs, the skill proposes their boundaries in `decomposition.md` and waits for the user to confirm or revise them. It reuses confirmed boundaries while the scope stays the same.

Each agreed capability gets a standalone PRD with its full flow, exceptions, exclusions and acceptance examples. [Available designs and Figma nodes](../plugins/prd/skills/prd-split/references/designs.md#match-figma-nodes) follow the features and states they illustrate across those PRDs. A requested development handoff stays inside that PRD even when implementation requires several tasks. Confirming the boundaries does not authorize implementation. Checks spanning capabilities stay with the parent.

The coordinator checks coverage against the original. A split-only request ends with the drafts and this check. By default, `prd:prd-reviewer` reviews each draft against the same source version. The [overall review](../plugins/prd/README.md#split-and-review-a-complex-prd) checks the combined flows and reconciles findings across drafts.

A standalone clarity review can use supplied evidence without starting an investigation. `prd:prd-ceo-review` separately assesses whether to invest and how much to commit. Its recommendation stays outside the combined issue count and leaves approval with the decision-maker.

## How Review works today

The workflow or a standalone specialist uses the requested target. When a new target is unclear, Review asks [which changes to inspect](../plugins/review/README.md#quick-start). A base branch comparison covers committed changes unless the user includes local edits. Assignments and follow-ups inherit the established target.

[`review:review-workflow`](../plugins/review/skills/review-workflow/SKILL.md) supports quality, acceptance or both. Quality checks [select specialists by risk](../plugins/review/skills/review-workflow/references/routing.md). Acceptance traces each obligation to its original source, approved amendments and evidence. Acceptance-only requests skip domain routing. A quality-only result leaves requirements acceptance unassessed.

For [responsiveness](../plugins/review/README.md#check-responsiveness), the code reviewer traces whether a latency-sensitive caller waits. The lead checks the evidence for each path and keeps unresolved execution context visible as a gap.

The lead consolidates findings by cause. Three independent reviewers challenge eligible blockers. The [verdict](../plugins/review/README.md#read-the-results) separates findings from outstanding requirements. An approved deferral can remain in `contract_left` on a pass. Follow-ups validate the prior record, revisit the original obligations and check the corrections.

### Review ownership

| Mode | Who owns the record | What the caller receives |
| --- | --- | --- |
| [Standalone specialist](../plugins/review/references/specialist.md#choose-one-mode) with scripts | The specialist owns one check. | A report and matching receipt, such as `docs.md` and `docs.json`. |
| [Local scripted workflow](../plugins/review/skills/review-workflow/references/verdict.md#decide-and-publish) | Review creates its own scope. A frozen Feature assignment is an additional source for that scope. | Review seals and verifies `review.md` and `verdict.json`. |
| [Review round already frozen by a caller](../plugins/review/skills/review-workflow/references/re-review.md#caller-owned-rounds) | The caller supplies the scope, assignments and IDs and issues the final receipt. | Review returns evidence and a preview. Missing assignments go back to the caller. |
| [Inline review](../plugins/review/README.md#quick-start) for chat-only requests, excerpts or unavailable scripts | The reviewer describes the scope and limitations in the reply. | Findings and gaps in the conversation, without a seal or specialist receipt. |

## How Investigate answers a question

Choose an investigation by the conclusion you need. For a dashboard that shows fewer successful retries, [`investigate:investigate-data`](../plugins/investigate/skills/investigate-data/SKILL.md) measures the change, [`investigate:investigate-tech`](../plugins/investigate/skills/investigate-tech/SKILL.md) traces the counting rule and [`investigate:investigate-cause`](../plugins/investigate/skills/investigate-cause/SKILL.md) tests why performance changed. Each can use the relevant code, logs and measurements within the [source limits](../plugins/investigate/references/evidence.md). A request to draft a ticket for someone else ends with Issue preparation.

Each skill returns [findings and evidence](../plugins/investigate/references/report.md) in chat unless asked to save them. Only the causal investigation gives a verdict on a causal claim. For example, a provider outage can be `confirmed`. A `refuted` hypothesis about the retry policy can still leave the cause `inconclusive`. The caller retains any decision about changing the project.

## How Bugfix works today

[`bugfix:bugfix-workflow`](../plugins/bugfix/skills/bugfix-workflow/SKILL.md) owns the local repair decision. It checks existing evidence against the original requirements and target version. When a causal question remains, the workflow calls `investigate:investigate-cause` directly with the unresolved question, baseline, prior evidence and access limits. If the required investigation cannot run, Bugfix reports the missing capability and evidence and stops before repair.

Bugfix compares the findings with the project's obligations. For example, if the client handled a confirmed outage exactly as required, Bugfix can return `refuted` for the local defect. Insufficient evidence or an unresolved scope decision gives `inconclusive`. A `rooted` assessment identifies the necessary local change, its boundary and checks. A request for assessment alone ends here, before implementation or review.

For a requested fix, the [preflight](../plugins/bugfix/skills/bugfix-workflow/references/preflight.md) checks the baseline and available capabilities before editing and again before review. With a `rooted` assessment and authorization, `bugfix:bugfix-implement` chooses the approach within that boundary, makes the change and runs local checks. The independent fix reviewer uses `bugfix:bugfix-review` to replay the failure and check related paths before the [Review handoff](../plugins/bugfix/skills/bugfix-review/references/review-handoff.md). The fix reviewer can lead Review.

When called directly, [`bugfix:bugfix-review`](../plugins/bugfix/skills/bugfix-review/SKILL.md#return-the-decision) returns the materials or their locations so the next reviewer can check the repair against the same evidence and scope.

## Engineering issue preparation

[`issue:issue-triage`](../plugins/issue/skills/issue-triage/SKILL.md) explains feedback and impact. When comparing reports, it groups confirmed forwards and preserves independent observations. Similar symptoms alone cannot establish a shared cause or an affected user count.

[`issue:issue-create`](../plugins/issue/skills/issue-create/SKILL.md) drafts new issues and [revises selected drafts](../plugins/issue/README.md#revise-the-draft). The assignee's intended outcome determines the [report type](../plugins/issue/README.md#four-report-types). For a batch, the caller supplies each ticket's scope. Issue preserves shared constraints in every affected draft and keeps joint checks with the parent request.

[`issue:issue-review`](../plugins/issue/skills/issue-review/SKILL.md) assesses [readiness](../plugins/issue/README.md#readiness-for-the-next-step) for a particular revision and step. In a [combined request](../plugins/issue/README.md#triage-and-draft-several-issues), retain the sources, duplicate relationships and approved decisions from triage. Assess the requested drafts individually. A check before revision describes the original. Recheck a revised draft only when requested.

## How Feature works today

[`feature:feature-workflow`](../plugins/feature/skills/feature-workflow/SKILL.md) delivers one independently testable outcome. It orders technical steps within the assignment and returns unresolved cross-task dependencies to the caller. The [individual stages](../plugins/feature/README.md#feature) also work on their own.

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
