# Recovery and record formats

Use `inspect` for current decisions, dependencies and evidence locations, `next` for the active assignment or a preview. Expand to `status` for the full state and history only when needed. Keep the run and every original record private. Never edit state.json or reuse a record path.

## Recovery

- Before reopening a task or replacing a verification round, collect finished observations. If reservations remain, stop and confirm all outstanding participants have exited before supplying `--drained ROUND` with the old round ID. A timeout alone cannot establish this. Keep the previous round intact. Reject late results from it. Supply the available `--slots` again when freezing.
- For `stale`, compare the named changes with user edits, versions and ownership. Recover lost immutable sources. On a material scope change preserve earlier decisions and resolve the changed obligations with the owners. Withhold a pass when the original cannot be established.
- If a writer is interrupted resume the active attempt. After a pause use `handoff` with the original resume reference and `--reason` describing what changed. This continues the owner's original work and repair count.
- Preserve failed and blocked IDs and require evidence addressing each on the next round. Check `prior_issues` for unresolved observations across rounds. A partial round leaves unobserved IDs open until a later pass for that ID. For new evidence alone on unchanged contents repeat `freeze` with a specific `--reason`. Collect fresh observations. Never relabel a stale observation.
- Use `reopen A --reason "J1 failed after recovery"` for corrections to A. This releases the freeze and returns dependent results for reassessment. Keep prior proof and unrelated work. Freeze again after the last change.
- Reopening the parent never grants a repair attempt. Return the counterexample to its owner. For a previously passed Feature on the same candidate reopen evidence and record the failure and pending correction before edits. Reopening a candidate alone does not charge a correction. Stop at the owner's limit or if the repair cannot be accounted for. Leave joint failures outside both assignments open for a scope decision.

## Revise a plan

For changed assignments within the same request, give [`foundry:foundry-plan`](../skills/foundry-plan/SKILL.md) the previous plan, original obligations, new evidence and current decisions. Confirm the affected scope with each owner. Keep the original baseline. Account for trial edits, authors, unresolved findings and repair counts before a transfer. If ownership or authority is unclear, stop the affected work.

Stop writers and finish or pause the active assignment. Apply the [recovery rules](#recovery) for drift and outstanding verification, including `--drained ROUND` if reservations remain. Before submitting a revision, check the owners' progress notes and the previous assignments in `status` history.

- **Retained changes.** Keep each task's cumulative files and authors on every subsequent `complete` or `finish`, including after `reopen`. Include reverted paths and their authors in the review of the final state. A read-only investigator cannot take over a writer's changes. Keep the implementation task and add a separate investigation if needed. A change without a bound review can transfer to Bugfix or Feature if the new owner can cover the entire obligation.
- **Scripted review.** Preserve the responsible workflow, Review history and any `--feature-run`. Keep the original `--review-dir` or supply a sealed continuation linked through `--prior`. Pass the current review to [replay](replay.md#owner-replay). Preserve those bindings even when they were first supplied during replay.
- **Review scope.** Before revising, compare all expected paths with the original Review selector. A continuation with explicit files must keep those roots. When resuming a reviewed assignment, supply planned paths to `handoff` with `--files app.py settings.py` to check coverage before edits. Stop if a path falls outside those roots, including paths discovered later. Keep the prior assignment and arrange a full independent review of the wider scope with all earlier obligations, findings and authors. If the original chain cannot cover the result, preserve the run and use a reconciled successor or equivalent records with the same limits. Withhold scripted delivery on the old run. Never omit files or substitute an unrelated review.
- **Started Feature.** Compare the proposed IDs with PRODUCT and TECH before revising. The parent retains every ID handed to Feature because the child may already have registered it. To move work on R2 from B to A, keep R2 in B's coverage and add R2 to A. Reopen the affected specifications on the existing child record, retaining earlier IDs, checks, approvals as applicable and the repair count. Reassignment grants no deferral. If shared coverage cannot represent the decision, pause before changing the plan. Reconcile an equivalent record with the owner or resolve a changed mandate as described below.

Write the revised plan to a fresh private path. Only include `--report` for new findings.

```sh
python3 -B "$F" "$RUN" replan --plan "$RUN/plan-2.json" --reason "Listing needs the retry result" --report "$RUN/caller-trace.md"
python3 -B "$F" "$RUN" next
```

- Keep all requirement IDs, joint IDs and joint check text. Preserve their meaning and update joint participants when the split changes. Add, split or remove unstarted work within that coverage. Keep every started task's ID and progress note even when its owner changes. Keep at least two tasks in a parent run.
- The old plan, assignments and any frozen round remain in `status` history. Original inputs, earlier plan files and reports stay pinned. Changed completed assignments and their dependents return to pending. Reordering `items` or `requires` alone preserves results. Adding even one shared requirement changes the receiving task. Paused tasks still need a reason to resume.
- If new evidence invalidates a completed result without changing its assignment, use `reopen`. A revision alone cannot authorize new work, erase a failure or extend a correction limit. After a revision freeze again and obtain new evidence for every task and joint check.
- A change to the actual obligations needs an explicit decision. Preserve this run and reconcile the amended scope, inherited work, baseline and remaining budgets before setting up a successor. A single remaining outcome goes to its specialist.

## Other records

For non-scripted results the owner provides its own JSON observation with matching `round`, task `id`, `owner`, exact `items`, `status`, `observation` and absolute `artifacts` paths. Record `failed` or `blocked` when evidence is adverse or missing. A blocked joint check may omit `by` if no independent observer is available. Use the same [collection command](replay.md) and require equivalent proof.

Earlier checkpoints retain their commands. Use `start A --resume "$NOTE"` and `finish A "$RESULT"` with a fresh owner summary.

```json
{"task":"A","owner":"bugfix:bugfix-workflow","attempt":"<attempt>","status":"completed","authors":["developer"],"files":["editor.py"],"evidence":"Failure replay and independent review in A/round1"}
```

For a separate coordinator report use `record "$REPORT"` with the absolute path of the participant's proof. Check the owner decision against that proof.

```json
{"id":"A","round":"<round>","owner":"bugfix:bugfix-workflow","items":["R1","R2"],"status":"passed","evidence":"Replay and both independent assessments cover the change","proof":"/private/run/A/final.json"}
```

```json
{"id":"J1","round":"<round>","by":"tester","status":"passed","evidence":"Observed one post after recovery and retry","proof":"/private/run/J1/observation.json"}
```
