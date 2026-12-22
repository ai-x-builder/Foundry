---
name: review-errors
description: "Review how failures reach callers, users and operators. Use for swallowed exceptions, false success, fallback and probe behavior, batch isolation, async rejection, cancellation, retries, partial writes, recovery, cleanup and sensitive diagnostics. Recheck fixes against the original failure."
---

# Review the decisions people and programs make after a failure

Start with the action somebody needs to take. Can a user safely resubmit? Should a worker acknowledge a job? Which operator can repair a failed delivery? Follow the evidence all the way to that decision.

## Set up the review

For a standalone review, [choose the review target](../../references/scope.md#choose-the-review-target) first. If unclear, ask and wait for the user's choice. Skip the picker on assignment.

Read and apply all four guides before inspecting the target.

- Follow [scope](../../references/scope.md) for every Git operation, including the first status or diff. Use the loaded plugin's `scope.git` helper. Keep the checkout and Git state read-only. Run tests only in verified, disposable copies with isolated local data.
- Follow [specialist](../../references/specialist.md) for independence, IDs and submission. For a standalone review, select only the lens `errors` in a fresh round. On assignment, use the supplied round, frozen versions, scope, changeset, original requirements, risk assignments and restrictions. Verify `candidate` and `acceptance_id` against the inputs before and after review. Return discrepancies to the owner.
- Apply [strategy](../../references/strategy.md) to the risks the change actually presents. Record each risk ID, invariant, challenge and result. Report missed assignments to the owner.
- Use [failure probes](references/failure-probes.md) to construct paired cases for each relevant promise, on initial review and after repairs.

## Map the promise before injecting a fault

Find the source that defines success. Classify each step separately. A required upload may decide job completion. An optional thumbnail can fail within a documented allowance. A capability probe can select an alternative on a specific unsupported response. An internal retry may restore the entire guarantee before anyone sees a failure.

For each affected operation, identify all exits and what each audience receives. Include return values, typed errors, queued work, persisted progress, exit codes, notices and operator alerts. Find the actual caller branch that acts on each. Check whether a fallback preserves the required result and whether the relevant audience can reach any alternate signal in time. Respect intentional cancellation, equivalent recovery, valid propagation and adequate reporting higher up. Do not demand a second log or dictate exception style.

## Establish the cause and consequence

**Incorrect completion.** Supply the triggering input and first failed step. Cite the expression or handler that masks, downgrades or drops the failure. Show what the final consumer does as a result, including what any other channel tells that consumer. Identify who must act and the smallest existing route that can convey the necessary information. An empty catch alone establishes none of this.

**Work stopped outside its intended boundary.** Locate the item, request or task that owns the fault. Prove which independent work it prevented or invalidated and why that work could proceed. Identify the exact point where the failure escaped and where isolation belongs. Compare with a shared prerequisite whose failure legitimately stops the group. Observe background completions as well as the foreground return.

**Inconsistent recovery.** Establish the promised unit of atomicity or resumability. Trace interruptions on either side of each side effect through durable state, compensation, restart and retry. Include leftover files, locks, emitted events and the ownership of late results. Show which work is lost, repeated or incorrectly reported. Check what reaches the caller if recovery itself fails.

**Disclosure.** Assess confidentiality separately from error delivery. Cite the rule, protected source, transformations, output and audience with access. Verify redaction at every reachable exit using synthetic markers. Preserve the error category and useful safe context in the proposed correction. Keep real secrets out of evidence.

For every proven mechanism, use the responsible registry or a reproducible search to enumerate all sites under the same promise in scope. Replay the distinguishing pair at each. Group by cause and fix, recording affected, cleared and unchecked members with locations.

## Assemble evidence and replay it

For each relevant failure mode on both the initial pass and replay, document the adverse case alongside a successful control. Record inputs, steps, expected outcomes, what actually reached the consumer and the handler, configuration or assertion that explains each result. Mark static traces explicitly. Compare the original version under the same conditions. Attribute only newly introduced, amplified or exposed problems and failures the change expressly promised to repair. Separate other confirmed discoveries. Without a baseline, describe current behavior without assigning origin. Omit speculation and preferences.

For each assigned errors ID, read the original evidence, the implementer’s explanation and the actual edits. Repeat the original pair across the whole affected set. Explain a verified fix, an evidence-backed decline, an unresolved failure or an unverified outcome. Check both directions of the repair. Does surfacing an item failure now stop its neighbors? Does allowing them to finish hide the failure? Look for new risks throughout the repair and repeat the full review when required.

Write your own `errors.md` per the specialist guide. Lead each finding with impact. Give its source, category, checked project-relative `path:line` citations, minimal correction and a check that distinguishes a fix from the defect. Even with zero findings, list checks, decisive counterevidence and limits. Record missing required proof as a gap, what would resolve it and the actual execution status. Never count an unverified check as passing.

Submit only your report for the `errors` lens and obtain `errors.json` as directed. Return status, any reason for incomplete work, finding count and both paths. Disclose unavailable artifacts. Leave severity and the overall verdict to the coordinator and preserve caller state.
