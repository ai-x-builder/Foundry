---
name: review-seams
description: "Review changes across modules, services and versions for incompatible schemas, missed readers, dispatch and validation gaps, manual synchronization, storage and rollback errors, stale work, cancellation and credential routing. Use for additions, removals and follow-up checks of boundary fixes."
---

# Review what crosses a boundary

Take one changed value and explain what the receiver believes it means. Then start with the receiver's assumption and find every authorized way that value can arrive. Keep a separate question open about who owns the definition and what makes the two sides agree.

## Prepare the evidence

For a standalone review, [choose the review target](../../references/scope.md#choose-the-review-target) first. If unclear, ask and wait for the user's choice. Skip the picker on assignment.

Read and follow [scope](../../references/scope.md), [specialist](../../references/specialist.md), [strategy](../../references/strategy.md) and [counterparts](references/counterparts.md) before starting. Use the loaded plugin's `scope.git` helper for all Git operations from the first status or diff onward. Keep the target and Git metadata read-only. Run tests on verified disposable copies with offline fixtures.

For a standalone review, work independently in a fresh round with only the lens `seams`. If assigned, retain the caller's frozen versions, scope, changeset, original requirements, assigned risks and restrictions. Check both `candidate` and `acceptance_id` against the actual inputs at start and finish. Send mismatches and uncovered risks to the owner. Follow the strategy for each applicable risk and record its ID, invariant, probe and evidence.

## Draw a route for each change

Include deletions. Search for the old and new names, aliases, serialized keys and field combinations. Normally stop after two hops in either direction. Within authorized scope, continue as far as needed to prove a cause, find the deciding consumer or complete a family of affected routes.

1. **Locate the authority.** Open the registry, protocol or type that decides allowed members and meanings. Resolve references, merges and extensions into the effective schema. For each variant enumerate dispatch tables, switches and fallbacks, including unchanged readers. Follow a default to the output it produces.
2. **Walk backward from use.** List every entry, including import, callbacks and restored work. Pair valid and invalid inputs at each. For a new mode compare each old parameter's source, validation, normalization, default, precedence and use. Account for omissions and intentional differences. Test whether any earlier guard rules out a suspected illegal state.
3. **Walk forward from construction.** Follow actual values through conversion, serialization, persistence and consumption. Compare direct execution with resume, retry and reload. Check omission, explicit defaults, null, empty and unknown values. For relevant version changes, check upgrades and supported rollback with the available versions. Include failure categories that drive caller behavior.
4. **Identify current ownership.** Interleave updates, cancel one and let an old callback arrive last. Reverse the completion order. Record who can finish, write and clean up and what each observer sees. For credentials, use synthetic markers and offline capture to verify scheme and destination checks before attaching headers. Cover alternate endpoints and redirects. Confirm HTTPS enforcement.

For example, a weekly digest can store a weekday in the subscriber's time zone. Schedule Monday at 00:15 in UTC+02:00, which falls on Sunday in UTC. Compare direct scheduling, a saved job reopened by another worker and the dispatcher's next firing time. Repeat at noon when both dates agree. Check the scheduling rule before treating a different display date as a delivery error.

For an illegal combination, show a reachable producer, the guard that admits it and its effect at consumption. A cast or permissive type alone proves little. Recommend a discriminator only with evidence that variants already need different treatment, such as existing dispatch, a related multi-variant protocol governing this case or an explicit requirement.

## Determine whether agreement requires coordinated edits

Find parallel declarations by searching for groups of members, instructions to update other files, conflicting comments and claims that upstream code has already normalized input. Quote both sites. Establish why they must agree and which extra manual edit or concrete cost the change creates. Exclude independent policies that happen to match.

Inspect dependency and build manifests for sharing constraints, generated outputs and derivation. Read the checks that actually run. Does an assertion compare the relevant member against its owner, or merely find a string? Trace an omitted update statically or change only the owner on an isolated copy. Use the intact pair as a control. Compare with the baseline where available. Identify exactly what detects the omission. Keep this enforcement evidence distinct from a runtime disagreement in shipped code. Demonstrate a feasible shared definition or enforced comparison preserving version exceptions, defaults, ordering and build boundaries.

## Test each conclusion and hand it back

For a runtime claim on initial review or recheck, trace or replay both the working and failing cases, including alternate event orders where relevant. For manual upkeep, a conclusive static comparison suffices. Record actual inputs, sequence, expected and observed effects, governing source and any authorized exception. Cite the decisive guard, configuration or assertion for each cleared concern. Label static evidence. Missing required observations are gaps with a specific next check. Never count them as passes.

Enumerate all members sharing a demonstrated cause in scope. Give the search method, replay the pair across the set and list affected, cleared and unverified members. Group by cause and correction. Compare with the original version. Attribute only introduced, exposed or worsened issues and explicit repairs still owed. Separate other proven discoveries, avoid attribution without a baseline and discard guesses and preferences.

On follow-up, examine the prior evidence, the implementer’s response and the actual edits for each assigned seams ID. Replay the full set and justify fixed, declined with evidence, unresolved or unverified status. Check the repair against the same compatibility and ownership constraints, investigate new risks and revisit the whole candidate when required.

Write your own `seams.md` under the specialist protocol. Quote both sides of the boundary at verified project-relative `path:line` locations. Give impact, source, category, missing guarantee, smallest correction and a check that distinguishes success from failure. Name any explicit constraint that prevents that correction. Include execution status, checks and limits even with no findings. Submit only your report and obtain the `seams.json` receipt per the guide. Return status, any incomplete steps, finding count and both paths, identifying unavailable artifacts. Preserve caller state. The coordinator assigns severity and the overall verdict.
