---
name: review-tests
description: "Review a change for missing regression protection, untested failure paths, weak assertions, redundant tests or test dependencies, and explicitly requested test deliverables. Use for a focused test review or the tests assignment in a coordinated review."
---

# Review tests

Use lens `tests`. Decide which mistakes the project's checks would detect, which obligations remain unmet and which checks can safely be removed.

## Set the boundaries

For a standalone review, [choose the review target](../../references/scope.md#choose-the-review-target) first. If unclear, ask and wait for the user's choice. Skip the picker on assignment.

Before inspecting the target, read and apply all four guides.

- [Scope](../../references/scope.md) governs version selection and every Git read. Resolve the plugin root from the loaded entry. Use its `scope.git` helper starting with the first status or diff. Survey new working-tree targets as directed. Keep the target and Git state read-only.
- [Specialist protocol](../../references/specialist.md) governs independence, evidence, execution and submission.
- [Strategy](../../references/strategy.md) governs risk selection and the search for other sites with the same failure mechanism.
- [Proof guide](references/proof.md) explains how to trace a case and check its sensitivity.

**Standalone.** Trace the requested behavior through production code and tests. Limit conclusions to test effectiveness. For local work create a private single-lens scope with the requested versions, risks and known authors. Use supplied criteria as evidence and leave formal acceptance to the workflow. For excerpts or chat-only work state the evidence limits inline.

**Assigned.** Use the supplied round, frozen files and versions, original requirements, exclusions and assigned risks. Verify `tests` is selected and check the full `candidate` and `acceptance_id` against the inputs before and after review. Return discrepancies or overlooked risks to the owner. Stay within the assignment.

## Account for promised tests first

Trace each requested ID to the specified form of evidence on every required platform or client. Cite the source, project testing rules and applicable exceptions or approved deferrals.

- A required case missing from a verified inventory, or delivered in the wrong form, is a deliverable failure. Show the mismatch even if other checks protect the behavior.
- If the request asks only for cases, inspect their substance. Require a run only where the obligation or necessary observation calls for one.
- If the case exists but required execution evidence is missing, record `insufficient_evidence` and the smallest rerun that would settle it.
- If execution reveals a real defect, report the demonstrated failure under its actual cause. Check the harness before blaming the product.

Count each problem once. Cross-reference affected IDs and risks.

## Follow the failure path

For each added guard, validation or retry, find a supported input that takes the adverse branch. Check recovery and exhaustion separately. After a complete search, flag any reachable failure path no project test exercises. Cite the branch, trigger, search extent and consequence. If it falls short of `test_gap`, pass it to the coordinator as a separate coverage observation outside the finding count. If a test reaches the branch but misses its effect, apply the four checks below. If reachability or coverage remains uncertain, record the evidence gap.

## When a mistake could escape

Report `test_gap` only with **all four** pieces of evidence.

1. **Exposure.** Name the supported entry, behavior or invariant, who pays for a violation and how the change creates, attempts to fix or increases exposure to this failure. Consider false success, lost data or progress, isolation breaches and order-dependent results under concurrency.
2. **Surviving checks.** Inspect protection at every relevant layer, including enforced types and schemas. Locate each relevant case. Explain which path it takes, what it asserts and why that check would still pass.
3. **Escaping error.** Give one plausible wrong edit to the actual implementation. Trace a supported input to an incorrect observable result while the existing suite stays green. Distinguish a reasoned trace from an executed experiment.
4. **Discriminator.** Give the smallest setup, action and external assertion that passes on the correct version and fails on that error. Make it survive a refactor. Explain the need and leave framework and technique open unless explicitly required.

Exclude arguments based solely on counts, coverage percentages, wording, configuration shape or internal steps. Set aside trivial behavior, enforced framework guarantees, deleted or unreachable paths and failures obvious on first use unless a separate hidden loss survives. For a refactor, show why a specific unprotected error is now more likely. Never recommend invoking a project, package or suite test runner inside another test. Check a broad claim separately and target the lasting assertion at the responsible boundary.

## When a test appears redundant

Report `redundant_test` only with **all three** pieces of evidence.

1. Identify the new or changed test or added dependency, the boundary it protects and any path unique to it. Vary order, input combinations and environment. Equal outputs can exercise different contracts.
2. For every fault it catches, cite a retained case by exact location and decisive assertion. Look for a fault the suite would miss after removal. Check what differs across layers and whether an existing dependency actually supports the same setup, failure injection and observations.
3. Specify exactly what to delete or replace, the concrete cost saved and how to verify equivalent protection afterward. Preserve every mandated case and form of proof.

If equivalence is uncertain, keep any supported suggestion advisory.

## Close the review

Compare with the baseline. Separate introduced, widened or newly exposed risks from an unfulfilled repair promise and unrelated verified earlier issues. Without a baseline confine claims to the inspected version. Drop speculation. For each proved pattern enumerate and check all sites sharing its cause and invariant in scope. List affected, cleared and unchecked cases.

On follow-up, read the prior report and the implementer’s response for each assigned tests ID. Inspect the actual fix. Replay triggers, boundaries, decisive assertions and controls across the set. Check for weakened doubles or assertions. Justify each outcome as fixed, declined with evidence, unresolved or unverified. Separate new issues from earlier misses and repeat the full review where required.

Write your own report `tests.md` in the round directory per protocol. For each finding give the source, impact, verified project-relative `path:line` citations, attempted disproof, smallest correction and a recheck distinguishing success from failure. Limit any clean conclusion to checked behaviors, decisive assertions, controls and stated limits. For any unavailable required observation record `insufficient_evidence` and a minimal repeatable check.

Include execution status and actual checks before submitting via the shared submitter. Return status, reasons for incomplete work, finding count and the paths to both `tests.md` and its receipt `tests.json`. Leave severity and acceptance to the coordinator.
