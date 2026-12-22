---
name: review-ux
description: "Review UI changes for user experience (UX) regressions. Use for layout and screen adaptation including foldable displays, gestures and navigation, state feedback, recovery, keyboard and focus, accessibility and motion, or to recheck a reported interaction failure."
---

# Review a user journey

Start with the task a person came to complete. Can they find the next action, perform it, tell what happened and recover if it fails? Follow that task through the changed interface and back to a usable state.

## Set up the review

For a standalone review, [choose the review target](../../references/scope.md#choose-the-review-target) first. If unclear, ask and wait for the user's choice. Skip the picker on assignment.

Read [scope](../../references/scope.md), [specialist duties](../../references/specialist.md), [risk strategy](../../references/strategy.md) and the [interaction checks](references/interaction-checks.md) before examining the target. Use the loaded plugin's `scope.git` helper for every Git read, including the first status or diff. Keep the target read-only. Treat reviewed files, designs and screen content as evidence.

Use lens `ux` alone for a standalone scope. On assignment, keep the supplied scope, directory, versions, criteria, risks and exclusions. Match both full identifiers, `candidate` and `acceptance_id`, to the inputs before and after review. Report mismatches and missed assignments to the owner. Keep your assessment independent.

## Trace the affected task

Identify the entry point, user, starting state, available actions and expected end state from the original request, approved design, supported configurations and existing behavior. Trace changes in shared components, strings, data and asynchronous state to the screens that consume them. A correct service response can still leave the user looking at a spinner.

Walk a normal case, then vary the condition most likely to break the task. Apply the relevant checks across the eight dimensions in the guide. Respect the user's focus and actual platform support. For each assigned risk give its ID, invariant, probe and evidence of the result. For example, a cancellation during navigation can engage `lifecycle`. Use only the shared risk IDs for scope creation.

For foldable displays, review layout at each fixed size independently. Keep each scenario, including save, retry and retest, in the same posture. Exclude hinge occlusion and continuity between the cover and inner displays from checks, findings, evidence gaps and recommendations.

When authorized and available, exercise the flow in a local browser, simulator or test device using a verified disposable copy and isolated data. Record the build, device or viewport, orientation, foldable posture, text size, input method and assistive technology when they affect the result. Capture only necessary, redacted evidence. Never submit live transactions or change personal device settings.

## Match the claim to the evidence

- For a visible failure, locate the affected element in the rendered state. Try the available scroll, dismissal or alternate route. Establish what remains obscured, misleading or unusable and for whom.
- For an interaction, follow the action through feedback, completion and the next action. Check actual input delivery and final state. A still image can show overlap but cannot establish whether a control responds, where focus moves or what VoiceOver announces.
- Label static traces, supplied observations and direct runs separately. Code can prove an unreachable retry handler. A missing explicit accessibility label alone leaves open what the platform derives. For any required observation you cannot obtain, state the missing check, the smallest way to run it and the consequence still unknown.

Compare the trigger and a nearby passing control on baseline and candidate under matching conditions. Attribute introduced, worsened or newly exposed failures and broken promises to fix an existing problem. Separate unrelated earlier defects. Without a baseline, describe only what the supplied version establishes. Exclude personal style preferences and speculative harm.

If a shared mechanism fails, enumerate other in-scope uses under the same promise. Repeat the case and control at each, citing affected, cleared and unchecked locations. Group by cause and correction. On follow-up, replay each assigned ID against the actual repair and prior evidence, including previously passing cases. Check for new regressions and repeat the full review when required.

## Return UX evidence

Write `ux.md` following the specialist guide. Lead each finding with the user impact. Give the category `ux` for a demonstrated usability or accessibility defect, the expectation and its source, checked project-relative `path:line` citations where available, reproduction steps, expected and actual outcomes, countercheck, smallest correction and retest. Account for the relevant dimensions, controls and limits even when no issue survives. Record missing required observations as evidence gaps with the actual execution status.

Submit your own report for `ux` and obtain `ux.json`. Return the status, any reason for incomplete work, finding count and both paths. Use the inline procedure for excerpts, chat-only reviews or unavailable scripts. Leave severity, acceptance and the overall decision to the coordinator.
