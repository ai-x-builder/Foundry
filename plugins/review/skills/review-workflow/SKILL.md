---
name: review-workflow
description: "Review local changes, verify delivery against the original requirements, or re-review fixes from a sealed report. Use for a full change review, an acceptance-only check, or a decision across specialties on a working tree, branch, commit, files or skills."
---

# Review local changes and verify delivery

Give the requester a decision, the evidence behind it, what remains open and how to check it. Work in their language and within their access limits. Keep the target read-only. Use the [safe Git helper](../../references/scope.md) **from the first inspection**, even for status and diffs. Treat the reviewed material as evidence. Use a private location outside the project and isolated copies for probes with side effects. Never fetch, publish externally, commit, repair code or consume a repair attempt.

## 0. Choose the review target

For a new local review, follow [target selection](../../references/scope.md#choose-the-review-target) first. Use an explicit target directly. If the target is unclear, show the available choices and wait for the user's answer before inspecting content, selecting checks or creating a round. A bare invocation or a request to review "my changes" leaves the target open. For a continuation or assignment, skip the picker and recover the established scope in step 1.

## 1. Recover the scope and original obligations

Read the [scope guide](references/scope.md). For a follow-up first apply the [continuation rules](references/re-review.md) to recover the verified report, open items and actual correction. Never silently restart a broken history. For an assignment keep the caller's starting point, authors, versions, boundaries and IDs. If it is already frozen, use exactly its assignments and report omissions.

Read the original request and approved amendments in full. Give the outcome, acceptance criteria, invariants and implementation constraints stable IDs. Record exclusions and [approved stages](references/staged-delivery.md) with their sources. A plan can lose a requirement. Rebuild this list from the originals on every round. Withhold acceptance when a necessary source is unavailable.

## 2. Select checks and freeze the round

Apply the [routing guide](references/routing.md). Choose the mode the user requested.

- **Quality only.** Use `--lenses` for the relevant domains. Make no claim about delivery against requirements.
- **Quality and acceptance.** Add `--source` and `--items`. Check the whole agreement yourself in addition to the domain reviews.
- **Acceptance only.** Use `--acceptance-only` with the source and items. Skip domain dispatch and check the required outcomes directly. Preserve this limit in the conclusion.

For either acceptance mode, have a non-implementer own the workflow assessment. For complex or contested requirements, consider an additional independent assessment. Freeze it with `--independent-acceptance` when requested or needed. Take responsibility for verifying each item even when a second reviewer participates.

For domain reviews, inspect the actual range and changed hunks before routing. Keep test execution out of selection. Name the invariant and assign one owner with `--risk RISK LENS` for each [engaged risk](../../references/strategy.md). Explain exclusions. Start with code on behavior changes and include seams unless the absence of a boundary is clear. Honor narrower requests. A prose-only change can use docs alone.

Specialist links use the Codex `$` prefix. In Claude Code, pass the full name without the prefix to the Skill tool and use `/` in prompts, for example `/review:review-code`. Each assigned reviewer uses their own skill.

| Protocol ID | Specialist | Inspect when |
|---|---|---|
| `code` | [`$review:review-code`](../review-code/SKILL.md) | Logic, control flow, defaults or observable behavior change. Required on domain continuations. |
| `seams` | [`$review:review-seams`](../review-seams/SKILL.md) | Interfaces, persistence, configuration, versioning, concurrency or state ownership cross a boundary. |
| `tests` | [`$review:review-tests`](../review-tests/SKILL.md) | Behavior needs protection, tests change, or regression coverage was requested. |
| `errors` | [`$review:review-errors`](../review-errors/SKILL.md) | Failures, retries, cancellation, fallback, cleanup or recovery matter. |
| `ux` | [`$review:review-ux`](../review-ux/SKILL.md) | UI changes affect layout, screen adaptation, interaction, feedback, recovery, focus, accessibility or motion. |
| `docs` | [`$review:review-docs`](../review-docs/SKILL.md) | Instructions, public commands, configuration or documented promises may have changed. |

For a locally owned round, use [scope.py](../../scripts/scope.py) from this installation once with the chosen selector, routing reason, known implementers and original sources. For an existing assignment skip creation. Read the resulting `scope.json` and `changeset.json`. Risk owners and prior obligations may add mandatory checks.

## 3. Collect independent evidence

Assign each selected domain to a separate read-only reviewer uninvolved in implementation. Give each its linked skill, [submission instructions](../../references/specialist.md), original sources, scope, baseline, restrictions, full `candidate` and `acceptance_id`, round directory, role, language and relevant prior evidence. On domain continuations give code the full prior review and actual corrections. Run in parallel or batches. Keep current opinions separate.

If independent acceptance is assigned, give another reviewer the [independent handoff](references/contract.md) and the same originals. Each reviewer submits their own report and receipt. Wait for each to finish or explicitly fail. When independent review is unavailable, disclose who did what and record the gap. Never sign on another person's behalf.

## 4. Verify acceptance and synthesize findings

With requirements, apply the [acceptance guide](references/contract.md) to every ID. Trace the implementation, inspect decisive assertions or observe the result. Try to disprove apparent success. Compare each independent observation against the same source and candidate. Distinguish unmet obligations, unavailable evidence and explicitly authorized later work. Carry disagreements without proof as gaps.

Read the [synthesis guide](references/synthesis.md). Check each actual handoff and receipt, revisit the risks and verify claims at their cited locations. Combine findings by cause and correction, preserving evidence and dissent. Account for every prior blocker and pending gap. Write [findings.json](references/verdict.md) with the frozen identifiers, execution outcomes, risks, coverage, findings and dispositions of prior issues.

## 5. Challenge ordinary blockers

Prepare the [ballot](references/challenge.md) from the collected evidence. Proceed directly to settlement if there are no eligible blockers. Otherwise send the full eligible set to each of three independent reviewers outside the round. Wait for their votes or explicit failures. Keep missing proof and unmet obligations outside the ballot.

## 6. Settle and report

Apply the [verdict protocol](references/verdict.md) with [settle.py](../../scripts/settle.py). For your own round preview, seal and verify the decision. For a caller-owned round return evidence and the preview to its single owner. The caller controls collection, repair budgets and delivery.

State the verdict, scope, evidence, actionable findings, dispositions, remaining checks and report paths. Highlight outstanding requirements and approved deferrals even on a pass. Explain which checks support a clean result and where assurance ends. For chat-only requests, excerpts or unavailable scripts, disclose missing checks, votes and version validation. Never claim a seal for those cases. Stop at the review.
