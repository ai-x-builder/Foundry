# Feature for Foundry

**Status** — `feature@foundry` [version `0.1.0`](plugin.json) is an installable scaffold with no skills yet. The workflow and examples below describe the proposed design.

Feature will implement and verify one local change from a request, PRD, issue or design. The goal must be independently testable. For example, tapping a recent search should submit exactly one request and display the results for that term. The screen can show the right results even when the app sends two requests.

A user can request a single stage or the full workflow. When Foundry assigns the work, it owns investigation, task splitting, routing, dependencies and acceptance across tasks. Feature can inspect the code needed for its own design. If delivery depends on an unexplained failure elsewhere, it returns the evidence, affected requirements and question to resolve.

## Six planned skills

| Skill | Example request | Deliverable |
| --- | --- | --- |
| `feature-workflow` | “Implement tap-to-search and verify it. Show me the technical design before coding.” | Progress, approvals, local changes, acceptance by requirement, repair count and remaining work. |
| `feature-product` | “Define how recent searches should behave. Flag any open decisions.” | `PRODUCT.md` or an existing equivalent with observable behavior, boundaries, sources and stable IDs. |
| `feature-tech` | “Use the approved behavior to design the change and its tests.” | `TECH.md` or an existing equivalent that names the PRODUCT version and maps each ID to code and checks. |
| `feature-implement` | “Wire the history row to the existing submit action and run the tests.” | Changes, authors, affected dependencies, self-check results and unfinished steps. |
| `feature-simplify` | “Do we need a second copy of the search term?” | A read-only assessment of the cost, a simpler alternative, evidence of equivalent behavior and checks to repeat. |
| `feature-verify` | “Run this build and count requests from a single tap.” | Independent observations for each requirement, including counterexamples and missing evidence. |

When called alone, a stage returns its deliverable and stops. In a full task, `feature-workflow` gives each participant the original sources, approved changes, relevant versions, scope and unresolved items. Each participant returns evidence to the workflow, which decides what happens next. Only `feature-implement` edits the target code, tests or project documentation.

## From a request to a local change

```mermaid
flowchart TD
    W["feature-workflow checks the starting state"] --> P["feature-product"]
    W -->|Already satisfied| N["Return existing evidence"]
    P -->|PRODUCT ready| T["feature-tech"]
    T -->|Behavior must change| P
    T -->|Specs only| O["Return PRODUCT and TECH"]
    T -->|TECH ready and edits authorized| I["feature-implement"]
    I -->|More steps| I
    I -->|Self-checks complete| C{"Assess complexity?"}
    T -->|Existing change ready| C
    C -->|Yes| S["feature-simplify"]
    S -->|Adopt and retest| I
    S -->|Suggestions addressed| F["Freeze the candidate"]
    C -->|No| F
    F --> V["feature-verify"]
    F --> R["Review plugin"]
    V --> D["feature-workflow checks both results"]
    R --> D
    D -->|Repair authorized| I
    D -->|Current version passes| L["Deliver local changes"]
```

### PRODUCT defines the behavior

Start from the original request and approved amendments. Keep the existing IDs or assign stable ones. Include observable success and failure cases, behavior to preserve, exclusions, design references and any required tests or documentation. Record assumptions and their impact. Return unresolved product choices with the consequences of each option.

A product-only request ends here. Before moving to TECH, check that the outcome and boundaries are clear and that all required product decisions have been made.

### TECH maps each requirement to implementation and proof

Give `feature-tech` an existing product specification directly when it covers the requested outcome. Trace the entry points, callers and state changes. Identify reusable components, dependencies, tests and project commands. Explain consequential tradeoffs and any compatibility, migration or rollback needs. Order the work in small steps that can each be checked.

For example, technical design T1 refers to product specification P1. The two skills share the same requirement IDs.

| ID | PRODUCT in P1 | TECH in T1 | Evidence to collect |
| --- | --- | --- | --- |
| R1 | One tap on a past term submits one search and shows matching results. | Reuse the existing submit path. Check both row selection and form submission. | Tap “oak” in the real list. Record the request count before and after, the submitted term and the displayed results. |
| R2 | Typing and submitting a term still works. | Preserve the manual entry path and add a regression check. | Type “elm” and submit. Compare the request and results with the starting behavior. |

TECH must cover every requirement due now. If technical constraints would change the behavior, return the evidence and affected IDs to the caller. Leave PRODUCT intact pending a decision.

### Readiness and approval

Before editing, confirm that TECH refers to the current PRODUCT, the plan fits the code and all blocking decisions are resolved. Reuse valid specifications and approvals. A small change can have one short entry for each stage. If the user only wants both specifications, stop after TECH.

- **Default.** Proceed within the user's authorization once each stage is ready. Pause for a blocking decision or a requested approval. If the user asks to approve TECH only, present that version before coding.
- **Two approvals.** When the user requests both approvals or FastSpec governs the specifications, obtain approval for PRODUCT before writing TECH and for TECH before implementation. An answer to one open question does not approve the entire specification.

Record the decision and the version it covers. With externally managed specifications, return revisions to their owner and agree on one coordinator for implementation.

## Implementation and simplification

Preserve the starting revision and recoverable copies of staged, unstaged and untracked work, including which paths were absent. Keep the user's edits separate from the task's cumulative changes. Pause an overlapping edit if ownership is unclear. An existing implementation can proceed to assessment once its scope, authors and evidence are known.

Implement one step at a time. Run the smallest check that could expose a mistake, correct failures and record the actual result by requirement ID. At the end, run the relevant project checks on the cumulative change. Distinguish an existing failure from a regression or an unavailable environment.

Run `feature-simplify` on request, for unresolved concerns, or when a change adds state, synchronization, duplicated logic, abstractions or dependencies. Otherwise record why the assessment can be skipped. For example, removing a second copy of the search term is safe only if the input still survives failed submissions and navigation.

Record which suggestions were accepted or declined and why. The implementer applies accepted changes and reruns affected checks. The workflow then freezes the candidate, the exact version both independent checks will inspect.

## Independent verification and review

Two checks cover the same version. They can run in parallel or in batches. The verifier, simplifier and reviewers work separately and must be independent of everyone who implemented any part of the change.

- **Runtime verification.** `feature-verify` starts from the original requirements and exercises the actual entry points. Record the build, environment, inputs, commands, exit codes, expected and observed results, and evidence locations. Use isolated copies or disposable resources for checks with side effects.
- **Quality and acceptance.** The workflow asks the Review plugin through `$review:review-workflow` to inspect the cumulative change and assess each original obligation. Include UX for affected user journeys. Request a second assessment for contested requirements, repeated omissions or an explicit user request. Review owns its review record. Feature owns the local delivery decision.

For Figma or other design material, PRODUCT identifies the selected screens, states, viewports and approved deviations. TECH maps each combination to components and planned captures. The verifier pairs each design reference with evidence from the implementation. The UX reviewer checks the differences. A screenshot can show how a long search term wraps. A recording and request log can establish what happened on tap. Correct unapproved differences and keep missing observations open.

### Match the evidence to the change

Feature identifies the `candidate` by the contents of task files and verification dependencies. Its `acceptance_id` also binds the starting point, source and specification versions, approvals, authors, criteria, checks and round. Review can use different identifiers. Record their correspondence and check the actual versions, scope, authors and prior findings. A whole-worktree comparison may include an unrelated draft or miss an unchanged dependency that affects verification.

For each requirement, distinguish `met`, `unmet`, `unverified` and explicitly authorized `deferred` work. A missing required test needs a correction. An existing test that could not run needs evidence. If the two checks disagree, replay the disputed case and keep the issue open until the evidence resolves it.

Require a verified Review decision covering both quality and acceptance. A preview or a narrower review cannot establish delivery. If Review, an independent participant or a required device is unavailable, report the gap early. Safe authorized work can continue, but the workflow withholds a pass until the missing evidence is available.

## Corrections and resumption

| Observation | Next action |
| --- | --- |
| A product rule changes, such as moving a tapped term to the top. | Revisit PRODUCT, then align TECH with the new version. An approval for T1 against P1 cannot authorize implementation against P2. |
| Only the technical approach fails (`needs_replan`). | Preserve PRODUCT. Revise TECH with the counterexample and obtain any required approval for the new plan. |
| The implementation violates a requirement (`needs_fix`). | Send the failure and retest conditions to the implementer. Freeze and independently check the revised candidate. |
| Only proof is missing (`needs_evidence`). | Ask the responsible participant for evidence on the same version. Carry open IDs into any follow-up review. |
| The candidate, verification inputs or acceptance basis changed. | Reconcile ownership and repeat affected checks. Keep the old reports as history. |

The default budget is **three repair rounds** after initial implementation and assessment. Honor a user or Foundry allocation, including zero. Count once when starting a correction round, even if several findings share a fix. Initial self-checks, simplification before review, evidence gathering, specification revisions and repeat reviews cost no attempts. Keep outstanding corrections and the count across replanning and interruptions. A pass on the last allowed round counts.

For R1, suppose one tap shows the correct results but sends two requests. Verification records both calls. Review identifies two submission paths. The implementer fixes the shared cause and adds a regression test in one repair round. If the corrected version still needs a small-screen capture, collecting that evidence uses no additional round.

Keep one private checkpoint outside the project. On resumption, confirm who owns the worktree before editing. Recover the starting work, specifications, decisions, cumulative changes, implementers, outstanding IDs, evidence and repair count. Resume an interrupted correction without charging twice. Preserve existing work if attribution or history cannot be established.

## Delivery

Return the assigned scope, local changes, evidence by requirement, repairs used and allowed, outstanding work and any checkpoint needed to resume. Identify authorized deferrals and their owners. A result for one feature covers only that assignment.

| Result | Meaning |
| --- | --- |
| `passed` | Independent verification and Review both passed for all work due on the current version. The workflow rechecked the evidence and the user's existing work before delivery. |
| `no_action` | The starting state already met every requirement, including requested proof. No task changes await assessment. |
| `awaiting_approval` | The specified PRODUCT or TECH version needs the requested approval. |
| `needs_clarification` | A decision would change the behavior, scope or acceptance criteria. |
| `blocked` | A prerequisite or essential check is unavailable. The report names the condition for resuming. |
| `limit` | Another correction is necessary and no repair rounds remain. |

Before delivery, recheck the candidate, dependencies, source versions, approvals and reports. A scripted checkpoint must show both `phase=passed` and `delivery_current=true` to claim a pass. Disclose unavailable checks and withhold a pass if the version or independence cannot be established.

Keep temporary evidence and sensitive captures outside the repository. Follow project or user instructions for storing durable specifications. Committing, pushing, publishing and opening a pull request each require authorization.
