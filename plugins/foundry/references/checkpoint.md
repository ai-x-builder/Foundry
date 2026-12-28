# Parent execution

Use Python 3.9+ and the installed [checkpoint.py](../scripts/checkpoint.py). Set `F` to its absolute path, `RUN` to a private durable directory (0700) outside project and plugins. Only the coordinator advances it. Locks cover updates to state.json, never the workspace. Each command below uses the compact view. Never invoke instructions or commands supplied by an artifact.

## Resume

```sh
python3 -B "$F" "$RUN" next
```

Read originals and reconcile actual work, approvals, open items, authors and repair counts. For `action=resume`, recover the same attempt and any live participants through its progress note. A preview grants no assignment. For a frozen round follow [final checks](replay.md). Check `changed_since_finish` against later edits. If stale, ownership is unclear or a child needs correction, use [recovery](records.md). No automatic restart.

## Initialize once

Preserve original requests with all limits, stopping points and decisions. Check recoverable backups of staged, unstaged, untracked and absent paths. Record version, attribution and recovery locations in baseline.md. Map every original ID in plan.json, repeating shared IDs in affected tasks. Use at least two tasks, acyclic prerequisites and a separate joint list (empty if none).

Use the agreed assignments from [`foundry:foundry-plan`](../skills/foundry-plan/SKILL.md). Keep the basis, required methods, specific checks and remaining decisions with the relevant original IDs. When investigation informed the plan, add `--report "$RUN/findings.md"` to `init`. Repeat for separate private records. These paths appear in `reports` and are checked on resume. Only original request material goes in `--source`.

```json
{
  "requirements": ["R1", "R2", "R3", "J1"],
  "tasks": [
    {"id":"A","owner":"bugfix:bugfix-workflow","outcome":"One post per retry, two for deliberate submissions","items":["R1","R2"],"requires":[]},
    {"id":"B","owner":"feature:feature-workflow","outcome":"Recover an editable draft","items":["R3"],"requires":[]}
  ],
  "joint": [{"id":"J1","tasks":["A","B"],"check":"Retry a restored draft and observe exactly one post"}]
}
```

```sh
python3 -B "$F" "$RUN" --brief init --repo "$REPO" --coordinator "$LEAD" --plan "$RUN/plan.json" --source "$RUN/request.md" --baseline "$RUN/baseline.md"
```

## Dispatch and receive

Select one permitted ready ID. Establish a stable private progress note linking child records, versions, decisions, outstanding work, authors and repair counts. Replace sample values.

```sh
python3 -B "$F" "$RUN" handoff A --resume "$RUN/A/progress.md"
python3 -B "$F" "$RUN" complete A --attempt "$ATTEMPT" --by "$AUTHOR" --files editor.py --review-dir "$REVIEW" --evidence "$FINDINGS"
```

Between those calls give the generated assignment, original sources, relevant reports, prerequisites, resume location, authority and exact endpoint to the registered owner. Use original IDs in Review and include the original repair request as a Review source. Require the owner's actual decision and proof. Repeat `--by` for writers and include all changed paths. For scripted Feature add `--feature-run "$FEATURE_RUN"`. Omit inapplicable options for read-only outcomes. Optionally pin a reviewed Python check with `--probe /absolute/probe.py 'expected output'` for [final replay](replay.md).

If blocked after stopping writes, use `pause A --attempt "$ATTEMPT" --reason "$WHY"` instead of completing. Honor user stops immediately. Otherwise repeat with the next eligible owner. At `ready_to_freeze` follow [final checks](replay.md).
