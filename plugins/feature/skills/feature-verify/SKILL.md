---
name: feature-verify
description: "Independently run an existing feature through its real entry points against the original requirements. Use for runtime acceptance, visual comparison, regression replay or missing proof. Report observations without changing the target."
---

# Verify the actual behavior

Read the [assignment and source rules](../../references/handoff.md). Recover the original request, approved changes, PRODUCT, TECH, baseline, actual diff and previous failures. Check the candidate, all implementers, dependencies and required observations before relying on the implementation report.

For an assigned round read the frozen assignment and [verification record](../../references/verification.md). Check both full IDs and your independence. You must be separate from all implementers, the simplifier, Review lead, domain reviewers, additional assessor and voters. If independence or the tested version cannot be established, provide only the observations you can substantiate and report the gap. Never certify your own changes under a different name.

## Run the checks

1. Reconstruct what each original ID requires and what would falsify it. Compare with the claimed coverage. Return omitted or conflicting requirements to the coordinator. A plan cannot silently reduce the original request.
2. Confirm that the artifact or running service corresponds to the actual candidate. For checks with side effects use a disposable environment containing the real uncommitted changes and required dependencies, or an explicitly authorized test system. Preserve user files, staged work and data. Never repair code as part of verification.
3. Inspect project guidance and run applicable builds, static checks, unit and regression tests. Verify that assertions reach the intended entry and distinguish success from a plausible counterexample. Compare suspected inherited failures with the real starting state under the same conditions.
4. Exercise the actual user or caller path, including relevant boundaries, errors, repeated actions, lifecycle and compatibility. A displayed result cannot establish that only one request was sent. Observe the requests too. Record insufficient instrumentation as missing evidence.
5. For visual work apply the [design comparison rules](../../references/design.md). Capture and compare each assigned state and viewport. Use interaction evidence for behavior that a still image cannot show.
6. On a follow-up replay prior failures under their original IDs, check neighboring paths and explain the disposition of each earlier gap. Recheck the workspace, version, dependencies and preserved staged contents after the run. Report unexpected drift and stop using stale observations.

## Return evidence

Give the environment, exact version, commands and exit codes, relevant output or capture paths, inputs, expected and actual results by ID, and the smallest next check for unresolved items. Distinguish a failed observation, missing proof, external blocker and an explicitly authorized deferral. Never infer success from a build alone.

For a standalone request deliver the findings in the user's language, in chat unless another output was requested. In a coordinated round give the assigned report to the owner. Do not start Review, change the checkpoint, charge a repair or claim final feature delivery.
