# Establish the review scope

Make the target and obligations precise before deciding whether anything passed. Use the [local snapshot and safe Git instructions](../../../references/scope.md) from the first inspection. Keep the target read-only. Stay within the access, version and disclosure limits the requester supplied.

## Identify the assignment

- **New local review.** Identify the exact comparison, what question the user wants answered and who implemented the change. Default to current staged, unstaged and untracked edits. If the request names a branch range or commit, recover those versions and read the code there. A branch description can identify the intended outcome while naming an obsolete head. Use the authorized local revisions and disclose any uncertainty about their correspondence to a remote change. Never fetch, infer a pull request from the branch or claim to have reviewed an inaccessible revision.
- **Continuation.** Start with the [sealed history](re-review.md). Recover the earlier target, prior findings, dispositions and the actual correction. The previous round establishes what was already reviewed. Read the original obligations afresh even if the fixes are small. Distinguish the correction, unrelated incoming changes and the complete result that must satisfy those obligations.
- **Caller-owned review.** Use the caller's frozen assignment, changeset, scope boundaries, identities, sources, prior evidence and authorizations. A comparison provided by the caller may cover only part of the checkout. Keep its exact limits. Report omissions or contradictions to the owner. If the only input is a diff, state what it supports, return evidence and withhold a seal. Leave state transitions, repair decisions and publication to the caller.

## Recover the original agreement

Read the original request and approved amendments in full. Follow a brief, defect investigation, supplied change description or plan back to the originating issue or document when available through permitted local sources. Read the actual acceptance items even when a summary counts or paraphrases them. Use the applicable project rules to judge claims that depend on those rules. Never expand access to recover a missing source.

Read for meaning across the entire source, including examples and exceptions. Keyword searches, scripts and heading matches cannot establish the obligations. Keep the original wording and location of each item where authorized. Separate the following in your working list.

1. **Required outcome.** What must the user or caller be able to accomplish? Give this an explicit assessment even if there is no checklist.
2. **Acceptance criteria.** How will the requester recognize success? Include required error behavior, tests, documentation, measurements and the form of proof.
3. **Invariants.** Which existing behaviors and properties must hold across all affected paths?
4. **Implementation constraints.** Which choices did the requester or an applicable rule require, such as reuse of an existing component? A design decision introduced solely by the plan has no such authority.

Keep existing IDs and assign stable IDs to other distinct obligations before freezing. Record explicit non-goals and who established each boundary. When a source states no criteria of a given kind, say so. If the only obligation is the overall outcome, retain that single item. Apply the [stage and allocation checks](staged-delivery.md) to any approved split. A plan that omits a required step or a change description that discloses reduced functionality cannot silently narrow acceptance.

If part of the source is unreadable, identify the missing portion and its effect on coverage. Do not invent an exclusion from the files changed or treat a missing source as an empty list of requirements. A quality review can proceed without original criteria when only change quality was requested. When acceptance was requested and the basis cannot be established, explain what is needed and withhold an acceptance conclusion. Never silently substitute a quality review.

## Verify the handoff

[Choose the checks](routing.md) before creating a local scope. For acceptance supply the accepted sources and stable item IDs together. For a request made in conversation, preserve the exact authorized text, origin, item mapping and amendments in a private source outside the round. Use the established source for follow-ups unless the agreement actually changed. File hashes bind the supplied text. They cannot establish that it captured every obligation.

Read the resulting `scope.json` and `changeset.json` together. Match the full candidate, baseline and head where applicable, files, prior cursor, implementers, assignments, basis and approved deferrals against the request. Confirm that the recorded selection exposes the intended changes, including local edits that cancel one another. For a large change give reviewers the exact way to read the selected versions and the relevant additions, modifications and removals. For explicit file reviews state the limits on historical attribution.

If the target moved or the frozen assignment differs materially, stop relying on it. Create a fresh local round for changed inputs or return the discrepancy to the owner. Do not repair frozen files in place. Pass the same identifiers, source text and version instructions to every reviewer. Use [acceptance](contract.md) to judge the result only after identifying what is due.
