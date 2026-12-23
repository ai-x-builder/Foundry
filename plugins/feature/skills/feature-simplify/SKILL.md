---
name: feature-simplify
description: "Independently assess a feature change for redundant state, duplicated decisions, unnecessary abstractions or dependencies. Use for read-only simplification advice before final verification, or to recheck a proposed simplification."
---

# Assess the cost of the current implementation

Keep the code and Git state read-only. Follow the [shared handoff](../../references/handoff.md). Establish the target version, scope and behavior to preserve. Read the original obligations and available baseline, diff, self-checks and earlier decisions.

- For a standalone consultation, assess the supplied change. Explain which comparisons the available material supports. Missing author history or self-checks limit the conclusions but need not prevent useful advice.
- For an assigned workflow assessment, check the complete candidate and actual authors. The assessor must be independent of all implementers, verification and Review participants. Report missing scope or uncertain independence to the coordinator before accepting the assignment.

## Look for a smaller equivalent change

1. Trace each new path, wrapper, state copy, synchronization point, option and dependency to a requirement or a demonstrated constraint. Search existing helpers and callers. Check whether a reused primitive really has the same boundaries and error behavior.
2. Identify the specific cost. Examples include a second location that must track the first, a fallback no caller can reach, or a test fixture duplicating a real setup without protecting another outcome.
3. Try to disprove the alternative. Compare success, empty and error behavior, cancellation, ordering, concurrent updates, lifecycle, saved data, accessibility and supported versions as applicable. Preserve explicitly required artifacts. Use a safe isolated probe if helpful. Never remove a guard or test solely because the result would be shorter.
4. For a follow-up, recheck prior IDs and the changed area, expanding if the structure or contract changed. Do not reopen a declined suggestion without new evidence.

## Return the assessment

Identify the assessed version and reviewer. For each supported suggestion give a stable ID such as `S1`, location, actual cost, smaller alternative, preservation evidence, remaining uncertainty and how to recheck it. Explain when no change is justified. Separate unproven ideas from findings. Report a functional defect using its requirement and counterexample for independent recheck.

Only the implementer applies an accepted change. Send unresolved quality concerns to the coordinator for Review. Do not edit the candidate, decide delivery, close a requirement on your own or start another stage.
