---
name: feature-workflow
description: "Deliver or resume one local feature from a request, PRD, issue or design. Coordinate PRODUCT, TECH, implementation, optional simplification, independent runtime verification, Foundry Review and bounded repairs. Use for end-to-end development or both specifications together."
---

# Deliver one feature locally

Own one feature assignment and a single development record. Follow the [shared handoff](../../references/handoff.md). Invoke the linked skills from this installation or follow their instructions if direct invocation is unavailable. Keep the original sources and decisions accessible to each participant. Use the user's language.

Skill links below use the Codex `$` prefix. In Claude Code, pass the full name without the prefix to the Skill tool and use `/` in prompts, for example `/feature:feature-product`.

## Establish the assignment

- Confirm the requested outcome, project guidance, stopping point, authorization and any supplied limits. If only one stage is requested, perform that stage and stop. For both specifications, stop after TECH. Leave investigation, splitting, routing, cross-task scheduling and overall acceptance to Foundry or the user.
- Recover the actual starting point and earlier decisions before continuing. Preserve recoverable copies of original staged, unstaged and untracked work and record absent paths before editing. Honor the active writer. If existing edits overlap and cannot be safely separated, leave them intact and name the conflict.
- For full delivery use the [checkpoint procedure](references/checkpoint.md). Check [Review availability and the handoff](references/review.md), independent participants, project tools and required devices early and again on resumption. Report limitations. Complete safe authorized work even when a missing check prevents delivery.
- Return `no_action` only with evidence that the starting state already met every obligation including requested proof, with no pending candidate. An existing implementation awaiting acceptance needs verification.

## Pass the two specification gates

1. Give [`$feature:feature-product`](../feature-product/SKILL.md) the original request, sources, decisions and applicable prior behavior. Check every assigned ID and exclusion against the originals. Keep the full list of blockers, relay just the active question when allowed and return each answer to the product stage for revision. Once ready, obtain any required approval for that exact PRODUCT revision before technical design.
2. Give [`$feature:feature-tech`](../feature-tech/SKILL.md) the same sources and the current product version. Check that every obligation maps to a bounded change and an executable check. Respect the technical approval and stop point before any edits.

Reuse valid specifications and decisions, including compact equivalents. Only the coordinator requests and records required approvals and advances the Feature checkpoint. Track readiness separately. Never infer approval from a clarification. Apply both gates for FastSpec-managed work and leave external state to its owner. Keep an explicit record of which TECH revision covers which PRODUCT.

## Develop and assess

1. Assign [`$feature:feature-implement`](../feature-implement/SKILL.md) a verifiable step at a time with both specifications, current boundaries and unresolved IDs. Register each actual writer, including yourself if applicable. Review each self-check before moving on. Recover completed work instead of manufacturing edits to an existing candidate.
2. Use [`$feature:feature-simplify`](../feature-simplify/SKILL.md) before freezing when requested, when previous concerns remain, or for new state, synchronization, duplicated logic, abstractions or dependencies. Otherwise record why it can be skipped. Obtain a separate read-only assessment. Record decisions and evidence. Only the implementer applies accepted changes. Retest and recheck affected suggestions. Send unresolved quality concerns to Review.
3. Freeze the cumulative candidate and its verification inputs. Stop target edits. Give the assignment to [`$feature:feature-verify`](../feature-verify/SKILL.md) and request **quality and acceptance** from `$review:review-workflow` through the [public handoff](references/review.md). Keep roles independent. Run in parallel or batches, isolating side effects. Each returns its own evidence. Withhold a pass if either is unavailable.

## Decide and deliver

Reconcile both results by original ID and actual version. A counterexample from either side remains open until disproved or corrected. Preserve mixed findings and evidence gaps together.

- Changed behavior or scope returns to PRODUCT and then TECH. A failed technical assumption alone returns to TECH with the counterexample. Recheck required approvals. Preserve trial changes, all authors, outstanding items and repair count.
- For missing evidence, send the gap back to its owner. Recheck the same version without charging a repair. When corrections are also due, make safe in-scope corrections within budget and gather proof on the revised candidate.
- Allow **three repair rounds** after initial implementation and assessment unless another nonnegative limit was supplied. Count once when starting actual corrections, even after replanning. Do not charge initial self-checks, pre-review simplification, evidence collection, repeated checks or resumption. Give the implementer all findings and retest conditions. Freeze and independently assess the new version. A pass on the last allowed round counts. Return `limit` only if another correction is needed.
- On a decision or blocker, preserve the phase and checkpoint. Report `needs_clarification`, `awaiting_approval` or `blocked` with the smallest recovery condition. Retry only with a new check, decision or correction.
- Report `passed` only when independent checks cover every obligation due, all required proof is present, findings are resolved, the user's work is preserved and the final version is still current. For scripted delivery require `phase=passed` and `delivery_current=true` from the final live check.

Return scope, changes, results and evidence by ID, simplification dispositions, review decision, repairs used and allowed, approved deferrals and owners, remaining risks and any resume location. Default to local delivery. Commit, push or publish only within explicit authorization.
