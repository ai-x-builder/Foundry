# Recovery and record formats

Use `inspect` for current decisions, dependencies and evidence locations, `next` for the active assignment or a preview. Expand to `status` for the full state and history only when needed. Keep the run and every original record private. Never edit state.json or reuse a record path.

## Recovery

- Before reopening a task or replacing a verification round, collect finished observations. If reservations remain, stop and confirm all outstanding participants have exited before supplying `--drained ROUND` with the old round ID. A timeout alone cannot establish this. Keep the previous round intact. Reject late results from it. Supply the available `--slots` again when freezing.
- For `stale`, compare the named changes with user edits, versions and ownership. Recover lost immutable sources. On a material scope change preserve earlier decisions and resolve the changed obligations with the owners. Withhold a pass when the original cannot be established.
- If a writer is interrupted resume the active attempt. After a pause use `handoff` with the original resume reference and `--reason` describing what changed. This continues the owner's original work and repair count.
- Preserve failed and blocked IDs and require evidence addressing each on the next round. For new evidence alone on unchanged contents repeat `freeze` with a specific `--reason`. Collect fresh observations. Never relabel a stale observation.
- Use `reopen A --reason "J1 failed after recovery"` for corrections to A. This releases the freeze and returns dependent results for reassessment. Keep prior proof and unrelated work. Freeze again after the last change.
- Reopening the parent never grants a repair attempt. Return the counterexample to its owner. For a previously passed Feature on the same candidate reopen evidence and record the failure and pending correction before edits. Reopening a candidate alone does not charge a correction. Stop at the owner's limit or if the repair cannot be accounted for. Leave joint failures outside both assignments open for a scope decision.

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
