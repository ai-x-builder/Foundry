# Acceptance across delivery stages

A stage can narrow today's delivery only where the user or an authorized owner explicitly approved the split. Read the original wording alongside the latest applicable approval. Preserve everything that approval leaves unchanged.

## Reconstruct the schedule in both directions

Start with each original obligation and find its ID and every stage responsible for it. Then work back from each frozen ID, stage assignment and exclusion to the text that authorizes it. Check the overall goal separately. Explain whether the parts work together for the user without counting the same obligation twice or inventing a goal ID.

Consider the [library pickup example](contract.md). The authorized schedule puts desk printing in stage 1, kiosk printing in stage 2 and text alerts in stage 3. The reviewer is checking stage 2.

| Original obligation | Evidence due in stage 2 |
| --- | --- |
| R1 requires the right branch on desk and kiosk slips. | Check both routes. The desk promise still holds after stage 1. |
| R2 prohibits card numbers on slips. No date was assigned. | Check it now on both routes. Silence about timing leaves the obligation in force. |
| R3 requires directory lookup for slips and alerts. | Identify every owner and stage for the desk, kiosk and alert obligations. Check both print paths now and retain the future lookup in the same row's evidence and the handoff. |
| R10 requires text alerts only in stage 3. | Check that the whole ID qualifies for deferral and that stage 2 preserves a viable path to alerts. |

For a shared ID, judge all current, earlier and unscheduled parts together. Keep the later parts visible even when that row is `met`. Check each assigned stage number against the stage under review. Only an obligation assigned entirely to later stages can be `deferred`. Apply this to the overall goal independently of its component parts.

## Verify each postponement

Find the approving decision, its location, the future stage and its accountable owner. Match the exact ID to the local `--defer` selection or the caller's schema 3 `deferred` array. Permission for `R10` grants nothing for `R1`. Both the real authorization and its frozen record are necessary. A roadmap entry, a note in the documentation or missing credentials cannot grant permission.

If the records disagree, cite the approval or its absence in `gaps` and assess whatever is due now. A missing flag alone leaves the disputed allocation `unverified`. If a currently binding promise demonstrably fails, mark it `unmet` even when someone proposed postponing it.

Even for a fully postponed ID, mark it `unmet` if you can show that the current change prevents delivery, increases the difficulty or forces the future owner to undo work. Identify the affected owner and cite the concrete obstacle. Suppose the kiosk prints the right name but discards the only branch key available for the later directory lookup. Mark R3 `unmet` for that obstacle now, even if R10 is properly deferred. Use `correct` for a local repair, `replan` for a design that cannot support the agreed stages and `ask` for a decision only the owner can make. State the specific change or question.

## Return errors in the assignment

A missing or narrowed clause, an ID without a source, or conflicting allocations require a corrected [scope](scope.md), even if the feature appears to work. Put each discrepancy in `gaps` and in any required independent report. Quote the governing passage with its location, related IDs, consequence, judgment supported so far and smallest remaining check. Keep the frozen assignment intact. Do not add IDs or coverage rows. Return the discrepancies to the owner for a fresh assignment. Leave the assessment incomplete while scope remains unresolved.

## Decide what the available evidence proves

Read the requested verb carefully. If the user requires a regression test and inspection confirms it is absent, the deliverable is `unmet`. A temporary probe may explain the bug but cannot supply that test. If the request only calls for delivering the test, inspect its inputs, route and assertions to judge delivery. If a run is also required and an existing test cannot be run, retain the inspection evidence and mark the run `unverified`.

For a check requiring an external system, describe a safe verification procedure and expected observations for the caller. Stay offline and make no external writes. Without sufficient supplied evidence, leave the item `unverified` unless it qualifies for deferral.

Report execution separately for each assigned assessment.

- `completed` means the assessor finished the authorized work. A review limited to inspecting supplied evidence can finish with an `unverified` item. A demonstrated failure can also result from a completed review.
- `insufficient_evidence` covers an unavailable environment for a required run or unresolved scope that prevents a full check.
- `not_run` means the assessment never started.
- `failed` means the assessment ran into an error or interruption that prevented completion.

Give a concrete `reason` for each incomplete outcome and preserve partial observations. Omit `reason` for a completed assessment.

## Hand off unfinished work

Under schema 3, incomplete workflow acceptance or an incomplete required independent assessment causes [settlement](verdict.md) to retain otherwise `met` rows as `unverified` in `contract_left`. An incomplete assigned `contract` review has the same effect in schema 2. Preserve the original observations in `coverage`.

Even on a pass, name each authorized deferral, its approval, stage and owner. Carry every open question, missing check and future obligation into the next round, including later portions of shared IDs. The caller owns future execution.
