# Continue a review

Read the previous report, its evidence and vote reasons, open IDs and requested fixes. Compare the old and new targets and the actual repair. A lone specialist report or unverified Markdown file can guide a new inspection but cannot prove a sealed history.

## Locally owned rounds

Keep every round in place. Use a new empty directory for the next round. Pass the prior directory or its `review.md` or `verdict.json` to [scope.py](../../../scripts/scope.py). This working-tree example assumes the original review used criteria R1 and R2. For quality-only reviews omit both source and item options.

```sh
python3 -B "$R/scripts/scope.py" "$NEXT" --repo "$REPO" --prior "$D/review.md" \
  --lenses code tests --by repairer --source "$ORDER" --items R1 R2 \
  --reason "Replay the previous failure and check the new regression tests"
```

Use the new directory as `D` for all subsequent submissions. Carry forward all original requirements and provide the current authorized sources, deferrals and any additional implementers. Check the [target selection rules](../../../references/scope.md) before interpreting the delta.

- Preserve the target kind, repository, base, named range and file roots. For single-commit follow-ups confirm ancestry and that the later commit actually addresses the issue. Worktree reviews without an explicit base and single-commit follow-ups retain the first baseline, including intervening committed fixes.
- When either range endpoint is `HEAD`, `@` or a derivative such as `HEAD~1`, `HEAD^0` or `@~0`, preserve the checked-out branch too. Two pinned commit IDs do not depend on the current branch. Do not infer a historical namespace or branch from a SHA. Legacy short names without a frozen identity and relative ranges without a branch record cannot be verified.
- If history was rewritten, a named target changed or prior materials cannot be recovered, explain what broke. Establish the correct target before a full review and explicitly carry unresolved issues forward. Never change IDs on old reports or reuse votes.
- Read `changeset.json`. `delta` lists paths whose recorded state changed and `cursor` records the earlier commit when available. If earlier working bytes cannot be recovered, recheck the affected behavior in full and disclose the limit. On `full_recheck` inspect all relevant paths, including changes to the basis, merge base, requirement IDs or deferrals. Separate incoming changes from conflict resolutions where possible.
- Re-read [the original agreement](scope.md) and [assess every obligation](contract.md) against the complete candidate. A past pass, a closed finding or a plan listing only the repair cannot replace acceptance. Preserve item IDs, evidence and applicable deferral approvals. If the basis changes, check the full scope again.
- For an acceptance-only continuation use `--acceptance-only` in place of the domain list and omit risk assignments. To expand it to domain review, supply `--lenses` and route the full candidate. A domain review cannot be narrowed to acceptance only. A previous independent assessment or legacy `contract` assignment carries forward as `independent_acceptance`. If an inherited risk was assigned to `contract`, explicitly reassign it with `--risk RISK LENS` to a domain reviewer. Do not edit the previous scope.
- Keep earlier `ux` reports and attributions intact. The workflow restores incomplete UX assignments and the `ux` reviewer for still-open items whose accumulated `sources` include `ux`. The category alone does not trigger this. If only `code` or `synthesis` supplied the evidence, add `ux` explicitly when UX review is needed. If a previous version recorded an unfinished UX review as a free-form gap, include `ux` when routing and close the gap by ID only with fresh evidence.
- Use all domains in the new scope. Domain continuations include code, previously missing checks and the accumulated domain sources of still-open issues. Add checks for new risks. Original implementers remain excluded. Each specialist must supply fresh evidence.
- Reassess the [risk table](../../../references/strategy.md) and reassign risks touched by the correction. Unverified risks carry forward automatically. A full recheck restores earlier risk assignments. Obtain fresh observations for every risk in the resulting scope. Replay each prior causal inventory, including clean controls. Close any pending inventory gap by ID with evidence for the outstanding members.

When code is assigned, compare the code reviewer's assessment of prior issues with the originating specialists' rechecks and the implementer's reasons for declining any fix. A preference cannot disprove a blocker. Distinguish regressions caused by the correction, earlier defects missed in review and unrelated incoming changes. When a correction adds a new abstraction, check whether an existing primitive already satisfies the requirement.

Account for every prior finding and free-form gap at [synthesis](synthesis.md). Keep contested items open until resolved or independently demoted. Only reopen a disproved issue with new evidence.

## Caller-owned rounds

Use the caller's frozen scope, complete candidate, previous disposition and repair diff. Respect its mandatory lenses, protected sources, earlier obligations and check assignments. Return any outstanding runtime checks to the responsible verifier. Return new evidence without changing the caller's round, state, counters or receipts.
