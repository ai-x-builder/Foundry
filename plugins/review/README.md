# Review for Foundry

Review local changes, check delivery against the original requirements, run one focused check or verify a fix against a previous report. Review keeps the target read-only and stores evidence outside the project. It runs independently of the other Foundry plugins.

## Installation

### Claude Code

Register Foundry with `claude plugin marketplace add ai-x-builder/Foundry` or run `claude plugin marketplace add "$PWD"` from a local Foundry checkout. Run `claude plugin install review@foundry`, then start a new session and try `/review:review-workflow Check my uncommitted changes.` Use `/` in place of the leading `$` in the skill names below. Repository reviews need Python 3.9 or later and Git.

### Codex

Use a Codex CLI with plugin support, Python 3.9 or later, and Git for repository reviews. If you already registered Foundry, skip registration and follow the [upgrade steps](#upgrading) to refresh it.

Register one marketplace source per profile.

- **GitHub** — Run `codex plugin marketplace add ai-x-builder/Foundry` to use the default branch.
- **Local checkout** — To try unpublished changes, run `codex plugin marketplace add "$PWD"` from the Foundry repository root.

Install Review and check the result.

```sh
codex plugin add review@foundry
codex plugin list -m foundry
```

Check that `review@foundry` is installed and enabled at version `0.2.2`. Start a new conversation in the project you want to review.

### Antigravity

From the Foundry repository root, run `agy plugin install ./plugins/review`. Start a new [Antigravity](../../README.md#antigravity) session in your project and try `/review-workflow Check my uncommitted changes.` Repository reviews need Python 3.9 or later and Git.

## Upgrading

In Claude Code, refresh the marketplace with `claude plugin marketplace update foundry` or update your local checkout. Run `claude plugin update review@foundry` and restart Claude Code. The numbered steps below apply to Codex.

Version `0.2.2` adds the UX specialist to the review workflow and as a standalone check. Version `0.2.1` introduced the [target picker](#quick-start) for reviews without a clear target. Version `0.2.0` introduced the workflow and the first five specialists. Version `0.1.0` was a placeholder.

1. For GitHub, run `codex plugin marketplace upgrade foundry`. For a local source, update the registered checkout.
2. Run `codex plugin add review@foundry` again, then check `codex plugin list -m foundry`. If you still see an older version, run `codex plugin marketplace list` to check the source. GitHub installs use the default branch, so unpublished changes require a local checkout.
3. Start a new Codex conversation to load the updated skills.

**Earlier local previews.** Follow the same steps even if your preview had a higher version number. Update any saved prompts that use retired skills.

- Replace `review-combined` with `$review:review-workflow`.
- For `review-contract`, use `$review:review-workflow` and request [acceptance only](#check-delivery-against-requirements).

## Quick start

Type `@` and select **Review**. Try `@Review Check for regressions.` If the target is unclear, the workflow or standalone specialist asks which changes to review and waits for your choice.

- **Uncommitted changes** appear when there are local edits to review. This covers staged changes, unstaged changes and non-ignored untracked files against `HEAD`.
- **Compare with a base branch** to review the diff from the merge base to `HEAD`. Suggestions prioritize the default branch when known and recent local or remote-tracking branches. Review uses local Git data without fetching. Ask to include uncommitted changes if you want those checked too.
- **Specify another target** by naming a different base branch, a commit, files or a directory. In a repository with no commits, name the files you want reviewed.

Give a clear target in the request to skip the question. Assigned specialists use the workflow's selection. A [follow-up review](#verify-a-fix) recovers the target from the previous report.

- `@Review Check my uncommitted changes for regressions.`
- `@Review Compare this branch against origin/main.`
- `@Review Compare this branch against origin/main and include my uncommitted changes.`

To review a different branch, name both branches. For a requirements check, provide the original criteria too.

```text
$review:review-workflow Review local branch topic from its merge base with main. Exclude working edits. Check R1 and R2 in requirements.md.
```

Explicit [file and directory reviews](references/scope.md#target-selectors) inspect current contents. A named directory can include files ignored by Git. Name individual files to keep sensitive material out of scope.

For pasted excerpts, chat-only requests or environments where the scripts cannot run, Review reports its findings and limits inline. These checks produce no sealed verdict or specialist receipt.

## Choose a review

With `@Review`, Codex uses the request and context to choose a skill. To choose it yourself, start with the full name in the first column and add your request. Replace the sample targets with your own.

| Explicit skill | Example request | Main output |
| --- | --- | --- |
| [`$review:review-workflow`](skills/review-workflow/SKILL.md) | Review this branch against main and prioritize the fixes. | `review.md`, `verdict.json` |
| [`$review:review-code`](skills/review-code/SKILL.md) | Do all retry exits preserve the progress the caller sees? | `code.md` |
| [`$review:review-seams`](skills/review-seams/SKILL.md) | Do direct imports and restored jobs validate the same fields? | `seams.md` |
| [`$review:review-tests`](skills/review-tests/SKILL.md) | Which assertions catch duplicate writes after a retry? | `tests.md` |
| [`$review:review-errors`](skills/review-errors/SKILL.md) | Can one failed upload interrupt unrelated uploads or look successful? | `errors.md` |
| [`$review:review-ux`](skills/review-ux/SKILL.md) | Compare this branch with main. Can VoiceOver users find Retry and finish a failed save without losing input? | `ux.md` |
| [`$review:review-docs`](skills/review-docs/SKILL.md) | Check the CLI upgrade instructions and generated configuration reference. | `docs.md` |

A **standalone specialist** can start directly. It records a one-lens scope, writes its own Markdown observations and binds the exact bytes to a matching JSON receipt. For example, `$review:review-tests` produces `tests.md` and `tests.json`. Its conclusion covers only the requested check. For a sealed decision, use the workflow and specify any limits on the review.

The **review workflow** [selects specialists by risk](skills/review-workflow/references/routing.md). Independent reviewers receive the same candidate and scope. The workflow [checks their evidence](skills/review-workflow/references/synthesis.md), combines related issues and asks [three independent reviewers](skills/review-workflow/references/challenge.md) to challenge ordinary blockers when present. Unmet acceptance obligations and missing evidence remain outside the vote.

## Check delivery against requirements

Supply the original request, approved amendments and any authorized [staged delivery](skills/review-workflow/references/staged-delivery.md). The workflow [defines the scope](skills/review-workflow/references/scope.md) from those sources and [checks each obligation](skills/review-workflow/references/contract.md) against the actual implementation, test assertions or observed behavior. A plan can omit a requirement, even when every planned task is complete.

- **Quality review.** With no acceptance criteria, the workflow checks change quality only. If you requested acceptance but the original criteria are unavailable, it identifies the missing source and withholds an acceptance conclusion.
- **Quality and acceptance.** Include the original criteria in a change review. The workflow uses the specialist reports as evidence and verifies each requirement itself.
- **Acceptance only.** Request this mode to check just the promised outcome, criteria, constraints, invariants and required proof. It skips domain reviews. A pass covers only those obligations.

```text
$review:review-workflow Run an acceptance-only review against docs/requirements.md. Give the evidence for each item and identify what remains unverified.
```

The reviewer responsible for acceptance must be independent of implementation. For a complex delivery, you can also request an **independent second assessment** in either mode with requirements. The workflow checks the evidence again and resolves disagreements or reports the gap. A missing assigned assessment prevents a pass.

```text
$review:review-workflow Review this change against docs/requirements.md. Assign a second independent reviewer to check all requirements, including the approved deferrals.
```

For scripted use, supply `--source` and `--items` together when [creating a scope](references/scope.md). Use `--lenses` for domain checks or `--acceptance-only` for requirements alone. Add `--independent-acceptance` to request the second assessment. Its internal submission uses `--submit contract`, `contract.md` and `contract.json`. The workflow's own assessment goes in `findings.json` under `acceptance_outcome` and `coverage`.

## Domain checks

The [review strategy](references/strategy.md) covers compatibility, concurrency, isolation, data loss, integrations, lifecycle and parsing. For example, when a restore path drops a saved setting, reviewers check the other readers that rely on the same rule. They list the failures, passing controls and unchecked cases together. Any unchecked cases remain evidence gaps, even if the original finding is demoted.

Each specialist separates proven defects from checks it could not perform. For example, a retry that drops a required progress field can reset the count at the caller. A missing device needed to verify a user interaction leaves an evidence gap. A hypothetical future caller supplies no evidence of a current defect. A clean report identifies the actual cases checked and any limits.

Each specialist points to a guide in its own directory. It can use that guide and the plugin's shared resources without invoking the other specialists.

| Specialist guide | Example decision |
|---|---|
| [Code tracing and replay](skills/review-code/references/investigation.md) | Does the original failure still reproduce despite a promised fix? |
| [Interface counterparts](skills/review-seams/references/counterparts.md) | Does a test compare the client list with its authoritative registry or with a second copy? |
| [Test evidence and controls](skills/review-tests/references/proof.md) | Is a required test absent, unable to run, or correctly detecting a bug? |
| [Failure probes](skills/review-errors/references/failure-probes.md) | Does a correctly reported error reveal private data to another audience? |
| [UX interaction checks](skills/review-ux/references/interaction-checks.md) | Can users reach the final field and submit after rotating the screen with the keyboard open? |
| [Documentation distribution](skills/review-docs/references/distribution.md) | Is an incorrect default in the source, the generated file or only the shipped copy? |

The UX specialist checks page layout, screen adaptation, interactions, state feedback, recovery, keyboard and focus, accessibility and motion as they apply to the changed task. Foldable reviews cover the layout in each supported posture independently. Hinge occlusion and continuity between displays are outside that scope. The specialist distinguishes code traces from observed behavior. A screenshot can show clipping, but checking whether the user can scroll to a hidden button requires interaction evidence.

## Read the results

Open `review.md` and keep `verdict.json` and the evidence directory together. The reply and specialist reports follow the requested language. The generated summary retains the original workflow's Chinese section labels and stable decision codes.

| Decision | Meaning |
| --- | --- |
| `blocked` | A decision, authorization or unavailable prerequisite is needed. |
| `needs_replan` | Evidence contradicts the current approach. |
| `needs_fix` | A confirmed problem has a concrete correction. |
| `needs_evidence` | A required check, source or observation is missing. |
| `passed` | No blockers or evidence gaps remain within the reviewed scope. |

A verified report can contain a failing decision. Verification checks the integrity and currency of the evidence. A quality-only review makes no claim about requirements acceptance.

Use these fields in `verdict.json` to interpret the decision.

| Field | What to check |
|---|---|
| `acceptance_only`, `independent_acceptance` | Whether this conclusion is limited to acceptance and whether a separate assessment was required. |
| `acceptance_outcome` | When requirements apply, whether the workflow finished the assessment. A completed assessment can still identify unmet requirements. |
| `lens_outcomes` | Which assigned reviews completed, failed, never ran or lacked sufficient evidence. A recorded incomplete check prevents a pass even if a report exists. |
| `risk_coverage` | Who checked each assigned risk, which invariant they tested, what they tried and what they observed. An unverified risk carries into the next round. |
| `findings` | Claims, categories, project-relative locations, impact, evidence, related sites and final dispositions. Requirement failures are recorded separately in `open` and `contract_left`. |
| `contract_left` | Outstanding, unverified and deferred requirements. A review may pass with an approved deferral. Check its owner and authorization before treating the whole request as complete. |

The `coverage` rows in `findings.json` use `met`, `unmet`, `unverified` and `deferred`. For example, a missing mandatory test is `unmet`. If the test is present but its required result is unavailable, that result is `unverified`. A deferral needs explicit authorization and a future owner.

New scopes use [review schema 3](skills/review-workflow/references/verdict.md#compatibility). Keep earlier evidence in its original format. An older review can continue only if the workflow can verify the history and identify the original target.

## Verify a fix

Keep the original round in place, including its sources and any earlier rounds. Supply the previous sealed directory, `review.md` or `verdict.json`, the same target and the actual corrections.

```text
$review:review-workflow Re-review the fixes using the previous sealed report at /path/to/round-1/review.md. Replay every open issue and check for new regressions.
```

The workflow [verifies the evidence chain](skills/review-workflow/references/re-review.md) and opens a new directory. It reads the original requirements again and reassesses each obligation, including previously satisfied items. Changed requirements or baselines may require a full recheck. If a prior report cannot be validated, the review explains the gap. A standalone specialist report can inform a new review but cannot serve as a sealed round.

For an acceptance-only follow-up, request that mode again. You can broaden it to a change review. A change review must retain its required domain checks on follow-up. If the prior round required an independent assessment, including an earlier `contract` assignment, the next round requires fresh independent evidence.

The workflow automatically brings back `ux` if its review was incomplete or if it contributed evidence to a still-open finding in any round since that finding was opened. The `sources` field records those contributions. A `category` of `ux` alone does not assign a reviewer. For example, if only `code` reported an inaccessible button, request UX explicitly with `--lenses code ux` to have both specialists recheck it.

For earlier local previews, check the original target and assignments.

- If a range based on `HEAD` lacks a recorded branch or a short Git reference lacks its namespace, start a full review with explicit references and carry forward the unresolved issues.
- Preserve sealed UX evidence. If an earlier version recorded a UX check as a separate gap, include `ux` and explicitly close that gap with fresh proof.
- When a risk previously owned by `contract` needs another check, assign a domain specialist with `--risk RISK LENS`.

## Shared evidence and privacy

- [Scope](references/scope.md) records the target, sources and versions in `scope.json` and `changeset.json`. The candidate identifies the reviewed content. The acceptance ID also binds the round, authors, routing and basis.
- [Specialist submission](references/specialist.md) uses the same [scripts](scripts/) across all seven skills. New rounds use version 3 specialist receipts and version 4 ballots. No separate skill installation is required.
- [Settlement](skills/review-workflow/references/verdict.md) covers findings, challenge votes, publication and validation. If another workflow supplies a frozen assignment, it retains ownership of that round and the delivery decision.
- Reviews do not fetch remote history, modify the target, post comments or apply repairs. Use authorized disposable copies for tests and side effects. Treat reports as private because they may contain paths, quotations and internal identifiers.
- A missing Git object, required conversion filter or hidden working change can prevent a reliable comparison. Leave the original checkout untouched. For sparse checkouts with omitted paths, Git must support `sparse-checkout check-rules`. Use a suitable isolated copy when necessary.
