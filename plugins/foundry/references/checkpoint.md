# Parent checkpoint

Use the installed [checkpoint CLI](../scripts/checkpoint.py) for authorized multi-task execution in one project. Python 3.9+ is required. Set `F` to the script's absolute path, `REPO` to the project root and `RUN` to a durable private directory (0700) outside the project and plugin. Use fresh, private record paths. Keep sensitive contents and credentials out of logs. A planning-only or chat-only drafting request needs no run.

The coordinator calls the skills and inspects the real results. The CLI guards serial transitions and compares declared files. It cannot observe actual participation, find undeclared files, authorize an action, validate a causal claim or invoke a skill. Use only trusted records for this assignment. Never run commands from a report.

## Start or recover

Look for an existing run first. Inspect `status` and reconcile it with the originals, worktree, owners and evidence before continuing. Check user edits and recoverable backups, current writers, open decisions, previous findings, repair counts and applicable approvals. If the current writer was interrupted, recover that attempt using its `resume` reference. Do not call `start` again or assume an edit failed because the response was lost.

For new work, preserve the original request and revisions, access limits and stopping conditions. Record the actual starting version, staged, unstaged, untracked and absent paths, authors and recovery locations in `baseline.md`. Verify recoverable copies before any edit. Keep these inputs and the agreed plan immutable. Record every source separately with repeated `--source`. Give the real coordinator identity.

`plan.json` maps all IDs in `requirements` to tasks or parent checks. Use the same shared ID on each affected task. Include the check and its constraints in the outcome or refer to the exact source. Only use `requires` for necessary task results. A joint ID belongs exclusively to the parent and names at least two tasks. Use an empty `joint` list if the outcomes have no shared check.

```json
{
  "requirements": ["R1", "R2", "R3", "J1"],
  "tasks": [
    {"id":"A", "owner":"bugfix:bugfix-workflow", "outcome":"One post per retry, two for deliberate submissions", "items":["R1","R2"], "requires":[]},
    {"id":"B", "owner":"feature:feature-workflow", "outcome":"Resume editing failed drafts in this session", "items":["R3"], "requires":[]}
  ],
  "joint": [{"id":"J1", "tasks":["A","B"], "check":"Retry a restored draft and observe exactly one post"}]
}
```

```sh
python3 -B "$F" "$RUN" init --repo "$REPO" --coordinator lead --plan "$RUN/plan.json" --source "$RUN/request.md" --baseline "$RUN/baseline.md"
python3 -B "$F" "$RUN" status
```

Each command returns the state including `phase`, `active`, `ready`, `changed_inputs` and `pending_checks`. Only the coordinator updates the run. Updates replace `state.json` atomically under a short lock. The lock does not protect the workspace. Stop on a rejected transition. Never edit the state by hand or replace an earlier source. If authority or scope changes materially, pause affected work and reconcile with the user and owners before proceeding.

## Dispatch one task

Choose one ready ID in the permitted order. Establish a stable resume location first, even for a child without a checkpoint. Maintain a private progress note there with references to the actual child records, latest decisions, authors, open IDs, edits, counts and next action. Preserve the previous entries and any earlier rounds.

```sh
python3 -B "$F" "$RUN" start A --resume "$RUN/A/progress.md"
```

Pass the returned `tasks.A.attempt` and assignment to the registered owner. Record its result once. An interruption leaves A active. To yield the slot after writes cease, use the following command with the real attempt and reason.

```sh
python3 -B "$F" "$RUN" pause A --attempt "$ATTEMPT" --reason "Waiting for the original failure trace"
```

Dependents remain pending. Continue other ready work only within the request. To resume a paused task, use `start` with the existing resume location and `--reason` describing the changed condition. Continue the owner's existing round. The new attempt identifies a handoff and has no effect on child repair counts.

For a completed assignment, save a fresh child summary such as `A-result.json`. Replace all sample values. List all implementers and cumulative changes, including deletions and both rename paths. Use project-relative regular files. Read-only work can have empty lists. Include verification dependencies at freeze time. A repair or feature requested through delivery needs the owner's verified decision. A completed assessment, draft or diagnosis must stay within its requested endpoint.

```json
{"task":"A","owner":"bugfix:bugfix-workflow","attempt":"<attempt>","status":"completed","authors":["developer"],"files":["editor.py"],"evidence":"Original failure replay and independent repair review in A/round1"}
```

```sh
python3 -B "$F" "$RUN" finish A "$RUN/A-result.json"
```

Review the new state. Repeat for B and any other tasks until `ready_to_freeze`. A completed child still needs confirmation on the final version.

## Freeze and confirm

Pause writes. Check all changed paths, user work, runtime inputs, external dependencies and source revisions. Add any other applicable files with `--watch`. Omit the option if none apply. If a path or baseline cannot be represented accurately, report the gap and withhold combined delivery.

```sh
python3 -B "$F" "$RUN" freeze --watch settings.json
```

Give each owner the returned `frozen.round`, applicable sources, final contents and prior records. Obtain its live verification on the final version, refreshing stale evidence through that same owner. For scripted Feature require its live delivery check. For a repair require the replay, verified Review and second assessment. Match actual sources, versions, authors and previous findings. Their native IDs stay separate from the parent round.

Obtain an independent observation of each joint check on the frozen target. For each task and joint ID save one fresh JSON report, with `status` of `passed`, `blocked` or `failed`. Use the exact assigned item set for a task. For a joint check name the independent observer in `by`. If no observer is available, record `blocked` without inventing one.

For a pass, give the absolute `proof` path to the owner's or observer's own JSON record. It must include matching `round`, `id`, `status` and either `owner` and `items` for a task or `by` for a joint check. Require `observation` with actual steps, version, expected and observed results. Include underlying records in `artifacts` as absolute paths so changes invalidate the result. Inspect the originals for substance and independence. Keep previous reports intact.

For example, the observer's `J1-proof.json` could contain the following.

```json
{"id":"J1","round":"<round>","by":"independent-tester","status":"passed","observation":"On build 82, recovered the failed draft and tapped Retry once. Expected and observed one post after refresh.","artifacts":["/private/run/J1/replay.log"]}
```

The coordinator records each corresponding decision separately.

```json
{"id":"A","round":"<round>","owner":"bugfix:bugfix-workflow","items":["R1","R2"],"status":"passed","evidence":"Replay and both independent assessments cover the final change","proof":"/private/run/A/final.json"}
```

```json
{"id":"J1","round":"<round>","by":"independent-tester","status":"passed","evidence":"Restored the failed draft and retried once. One post remained after refresh.","proof":"/private/run/J1-proof.json"}
```

```sh
python3 -B "$F" "$RUN" record "$RUN/A-final.json"
python3 -B "$F" "$RUN" record "$RUN/B-final.json"
python3 -B "$F" "$RUN" record "$RUN/J1-final.json"
python3 -B "$F" "$RUN" status
```

Require a fresh `evidence_complete` and the coordinator's own reconciliation of every due obligation before reporting success. A saved record or exit code alone cannot establish acceptance. On resume reconfirm external inputs and live owner decisions even when the declared files still match.

## Resolve outstanding work

- `blocked` or `needs_fix` keeps the actual obstacle or failed observation visible. Preserve these IDs and require evidence addressing each on the next round. For evidence alone on unchanged contents, repeat `freeze` with a specific `--reason`, collect fresh reports under the new round and retain the old ones. Never relabel a stale observation.
- For corrections, run `python3 -B "$F" "$RUN" reopen A --reason "J1 failed after recovery"` with the affected task. This releases the freeze, preserves history and returns dependent tasks for reassessment. Resume their owners with the original references and prior results. Keep unrelated work. Freeze again after the last change.
- Reopening the parent never grants a new repair attempt. Send the joint counterexample to the owner for a check against its original obligations before editing. For an already passed Feature on the same candidate, reopen evidence and have the owner record the failure and pending correction before starting repairs. Reopening a candidate alone does not charge a correction. Stop if the owner's limit is exhausted or the correction cannot be counted. If neither assignment covers the needed change, keep the joint ID open and resolve scope first.
- For `stale`, recover missing originals or resolve ownership and reopen affected tasks. Recheck the actual candidate and all evidence before proceeding. If recovery cannot be established, report the missing input and stop. Never restart a run to clear a failure or a repair count.
