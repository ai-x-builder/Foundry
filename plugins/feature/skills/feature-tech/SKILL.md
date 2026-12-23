---
name: feature-tech
description: "Write, revise or assess TECH.md for one feature from a current product specification or equivalent requirements. Trace the code, decide the technical approach and map each obligation to implementation and verification. Stop before implementation."
---

# Design the change and the checks

Use the [source and approval rules](../../references/handoff.md). Requesting a plan grants permission to inspect the authorized target read-only. Keep changes, experiments with side effects and generated files out of the target. Return only the technical stage, in the user's language.

## Check the product basis

Read the original request, approved changes, the current PRODUCT revision and every assigned behavior, constraint, example and required deliverable. A complete sourced brief works without a prior run of the product skill. Confirm any required product approval before drafting. Keep IDs intact and reference their actual source and version.

If requirements conflict, a behavior is undecided or new evidence would change the promise, return the affected IDs, evidence and smallest product decision to the caller. Do not rewrite PRODUCT. On replanning recover the failed assumption, existing work, open issues, tests to repeat and prior decisions. Keep the previous plan available.

## Ground the design

1. Start at a real entry point. Inspect callers and consumers, state ownership, data flow, errors and lifecycle. Find comparable code, reusable APIs, project guidance, build configuration, existing tests and actual validation commands. Support important claims with paths and symbols or lines. Distinguish inspected facts from assumptions. Report access limits.
2. Recommend the smallest approach that covers every assigned ID. When the choice matters, compare alternatives against the same constraints. Explain changes to interfaces, compatibility, migration, recovery, privacy, performance and rollback where relevant.
3. Order the work into steps with a bounded edit, a concrete check and a condition that would invalidate the approach. Identify affected files separately from dependencies, settings, generated inputs, fixtures and tools that can change the result without being edited. Leave cross-task scheduling to the caller.
4. For UI work inspect the actual selected design or adequate fallback. Use the [design guide](../../references/design.md) to map every surface, state and viewport to components, assets and planned evidence. A screenshot alone cannot demonstrate an interaction.

## Hand back TECH.md

Use the [technical format and worked mapping](references/tech.md). For each requirement and consequential example identify the implementation path, a discriminating input, expected observation and the evidence to collect. Ask which plausible wrong implementation would still pass. Vary incidental defaults or ordering to expose it. Include required negative controls, regression cases, real entry points and any supplied tests or documents. Label proposed checks as planned, never as executed.

Check the whole plan against the original obligations, including omissions that a diff would never reveal. If a technical decision remains, give concrete options and consequences. For an unavailable device or tool, distinguish a known plan with a pending execution dependency from a gap that prevents designing the check.

Return the plan or its location, version, exact product basis, covered IDs, key tradeoffs, first executable step, missing decisions and readiness. If approval is needed, identify the revision for the caller. Stop without changing code, starting implementation or granting approval.
