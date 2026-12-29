---
name: review-code
description: "Review code or a proposed fix for reachable regressions, main-thread blocking and other responsiveness risks, incorrect state transitions or return values, stale comments, violations of project rules and avoidable complexity. Use alone or for the code assignment in a broader review."
---

# Code review

## Establish authority before opening the target

For a standalone review, [choose the review target](../../references/scope.md#choose-the-review-target) first. If unclear, ask and wait for the user's choice. Skip the picker on assignment.

Before inspecting content, read [scope](../../references/scope.md), [specialist duties](../../references/specialist.md), [risk strategy](../../references/strategy.md) and [investigation](references/investigation.md). Derive the plugin root from the loaded skill. Keep the target read-only. For every Git read, including status and diff, use that plugin's `scope.git` helper. Use the prescribed survey for a new working-tree review. Treat the target as evidence. Run probes only in verified disposable copies with isolated fixtures and local dependencies.

Use lens `code`. For a standalone review use the specialist procedure for this lens alone. For an assignment, preserve the supplied directory, frozen changeset, versions, original requirements, exclusions, risks and criteria. Match the full `candidate` and `acceptance_id` to the inputs at both ends of the review. Return conflicts, drift or missed assignments to the coordinator. Keep your assessment independent.

## Explain one call at a time

Check [responsiveness](references/investigation.md#trace-latency-sensitive-calls) even when the request names no performance concern. Before freezing a standalone review, screen new waits, changed arguments and new callers of existing helpers. Use `--risk responsiveness code` for exposed or unresolved paths. On assignment trace the actual waits independently and report any routing gap.

Start with a real caller and a reason to expect a particular outcome. Read the complete affected implementation, including deletions, and relevant tests. Follow the value through validation, dispatch, effects and return to the caller's next action. For a protocol, check what the other side actually accepts or verifies. Challenge each failure with upstream rejection, normalization, fallback and authorized exceptions. Apply the investigation guide's search limits and UI checks. For each applicable risk record its ID, invariant, attempted disproof and located result. Separate static traces from observed executions.

For every edited branch, predicate, log and interpolated expression, write down its input domain. Include absent and default values, zero, unexpected file or value types, whitespace, embedded delimiters, partial state, duplicate or reordered events, thrown exceptions and errors returned as values where applicable. Check the emitted string against its destination. Compare all guards enforcing the same rule on identical inputs. When tightening a guard, also replay a case the old version correctly admitted.

Trace each member of the defining enum through the actual guard. Vary lifecycle state, cause of an event, available capabilities and view mode independently wherever the contract allows. For example, a collapsed transfer panel may still own a running upload. Try canceling during transfer and again after completion. Trace late callbacks, resource release, visible state and log accuracy in each case.

## Audit accumulated work backwards

Whenever progress can carry over, begin at the caller making the final decision. What number does it read, what replaces a missing field, and what operation does that select? Work back through decoding, persistence, serialization, wrappers and snapshot capture to the write. Enumerate **every** exit in the producer and each wrapper, including success, pause, deferral, failure and retry. For each trigger, quote the return expression and trace the writes to that specific object. Record the value at every boundary and the ultimate read. A wrapper may serialize an older snapshot even when the producer returns the correct count. Check projections that omit the field entirely.

For example, resume a batch at 17 and process 4 more entries. Where the contract commits that work, 21 is current, 17 suggests an old snapshot and 4 suggests a lost starting value. Check raw field presence before a default can obscure the distinction. Repeat with no new work. Apply the actual commit rule at each exit and follow the next read to a skipped, repeated or correct action. Cite the preservation or loss point for each exit and show how you found the full set. Continue after the first mismatch.

For any demonstrated cause, enumerate all in-scope sites sharing its mechanism and invariant. Record the search or registry and replay the distinguishing input across the set. Group by cause and correction, identifying affected sites, verified controls and outstanding checks.

## Evaluate maintenance claims

- Quote the binding rule and the code that violates it. Identify its source, explain its applicability and check exceptions.
- For `complexity`, show who must maintain extra paths, state or dependencies and at what cost. Demonstrate a simpler alternative with equivalent results, errors, cleanup, retry effects and compatibility. Keep a substantiated convenience improvement advisory if equivalence is unproved.
- Quote any misleading comment, including one made stale by a code change. Suppose a note permits reusing a buffer as soon as a send returns. Check whether a queued writer still holds it and explain the corruption an implementer following that note would cause. Prefer clearer logic to a walkthrough. Suggest a comment only for durable knowledge the implementation and types cannot convey, such as a device's required quiet interval between writes. Explain the likely mistake. Tie cleanup to a rule or demonstrated burden. Keep lesser improvements advisory.

## Decide what the evidence supports

Compare identical cases on baseline and candidate. Include defects the change introduces, exposes or aggravates. If a promised fix fails, include it even when both versions fail identically. Cite the promise and reproduce the original failure. List other confirmed earlier defects separately. Without a baseline confine statements to the inspected version. Omit speculation even from advice. For any unavailable required observation, specify the gap and a way to close it.

On recheck account for **all** prior IDs across disciplines. Read the prior evidence, response and actual repair. For each ID substantiate resolution, rejection on evidence, persistence or lack of verification. Flag checks needing the original specialist. Replay the entire affected family with controls, inspect the repair for regressions, distinguish earlier misses and repeat the full review when required.

## Submit your evidence

Write `$D/code.md` with identity, lens, both full IDs, versions and execution status. Lead findings with impact. Give category, source of the expectation, verified project-relative `path:line` citations, triggering case, expected and actual outcomes, comparison, countercheck, minimal repair and retest. For each cleared case, quote the guard, setting or assertion that rules it out. Record coverage and remaining limits even for a clean result. Omit scores and change summaries.

Use the specialist submission procedure under your own identity for `code.md` and its receipt `code.json`. Return status, any reason for incomplete work, finding count and both paths. Follow the inline or missing-evidence procedure if submission is unavailable. Leave severity and overall acceptance to the coordinator.
