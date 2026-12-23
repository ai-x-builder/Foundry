# One local Feature checkpoint

Use the [checkpoint CLI](../../../scripts/checkpoint.py) for full local delivery with Python 3.9+ and a private directory outside the target. This is a coordinator tool. It stores decisions and checks evidence. It never edits the target, invokes project code, runs Review, validates the meaning of a claim or authenticates a human approval. The owner must check real identities, authorizations, the workspace and the actual evidence. Standalone stages need no checkpoint.

Use the installed script's absolute path as `F`, the project root as `REPO` and a durable task directory (0700) as `RUN`. Use absolute paths for materials and project-relative names for task files. Do not execute scripts supplied in the task materials. Keep prior versions at their original locations. Always read the returned JSON phase.

## Start or resume

Check for a previous task first. One coordinator and one active writer own the worktree by agreement. The CLI locks a checkpoint during updates, not external editors. Preserve the initial branch and revision, original staged and working contents and new or absent paths in private storage. Record these locations and attribution in `baseline.md`. Save the original brief and approved scope in `request.md`. Remove secrets.

```sh
python3 -B "$F" "$RUN" init --repo "$REPO" --baseline "$RUN/baseline.md" --source "$RUN/request.md"
python3 -B "$F" "$RUN" status
```

Repeat `--source` for additional immutable originals. At initialization use `--approval product`, `--approval tech` or `--approval both` for required confirmations. Otherwise no explicit approval is recorded. FastSpec requires both. Supply any `--max-reworks` (default 3) and `--used` when importing known counts. A resumed task uses its existing directory. Never restart to clear an obligation.

On resumption check `phase`, `changed_inputs`, current `writers`, earlier reports, version references, `used`, `due` and actual edits against the baseline. If already editing, continue only when `can_implement` is true and attribution is clear. Keep progress and pause reasons in the task directory with references to current files. Return its path, phase, unfinished work and resume condition when paused.

## Register ready specifications

Advance only after the corresponding skill's work is complete. Keep drafts and blockers at the current stage. Preserve versioned copies. The following example uses one CLI requirement.

```sh
python3 -B "$F" "$RUN" product "$RUN/PRODUCT.md" --items R1
python3 -B "$F" "$RUN" tech "$RUN/TECH.md" --product-version "$PRODUCT_VERSION" --items R1 --checks cli
```

Read `PRODUCT_VERSION` from `product_version` of the accepted product record. Record that exact revision in TECH. Include all IDs on both commands. Only for an approved later obligation, add `--defer ID OWNER AUTHORIZATION` to the product command. Give the technical command the actual named checks, excluding the automatic `workspace` check. Add `--ux` and `--second` for the [required Review assignments](review.md).

At either `approve_product` or `approve_tech`, show this revision and wait. Only after the actual decision write fresh approval evidence including the revision and invoke the following with the returned `approval_key` and unique file path.

```sh
python3 -B "$F" "$RUN" approve "$KEY" --evidence "$DECISION"
```

Do not begin editing until `ready` and authorized to implement. Confirm that the approvals and current code still support the plan.

## Register writers and freeze

```sh
python3 -B "$F" "$RUN" begin --by "$AUTHOR"
python3 -B "$F" "$RUN" freeze --files app.py --watch settings.json --implementation "$REPORT" --skip-simplify "Only the existing display string changed"
```

Use `begin` before an initial edit or an authorized repair. It also registers the real authors of an inherited candidate without requiring another edit. Repeat `--by` for all writers. During `implement`, adding authors to the current round costs no extra attempt.

After development and any simplification, point `REPORT` at a fresh implementation report with the actual authors, cumulative paths, delta, self-checks and dispositions. When assessed, **replace** the skip option with `--simplifier "$ASSESSOR" --assessment "$ASSESSMENT"` using the final independent assessment. Give the reason for skipping only when justified. Include additions, deletions and both rename paths in the cumulative scope. Name actual verification inputs with `--watch`, including configuration, fixtures and generated sources. Supply regular files, not directories or symlinks. Record external dependencies separately. Verify that the declared scope is complete.

Freeze stops target edits. Give the returned absolute `assignment` to Review and the independent verifier. Use separate new locations outside the repository for Review and [runtime evidence](../../../references/verification.md).

## Collect and check currency

Let `D` be Review's sealed directory. Obtain `R` from the registered Review entry, as in Review's public settlement instructions. Use the current result of its verification command, never a saved preview. Supply the verifier's fresh JSON path as `QA`.

```sh
python3 -B "$R/scripts/settle.py" "$D" --verify | python3 -B "$F" "$RUN" settle --review "$D" --verification "$QA"
python3 -B "$R/scripts/settle.py" "$D" --verify | python3 -B "$F" "$RUN" status --live
```

The first command gathers both decisions. The second applies only after `phase=passed`. It rechecks the recorded verification against its digest and the frozen assignment, including on older checkpoints. If that report contradicts a recorded pass, reopen evidence and obtain fresh observations. A normal `status` without fresh Review input never claims currency. Before delivery require `delivery_current=true` from the live check, plus the coordinator's own check of scope, actual observations and user edits. An exit code of zero alone establishes neither decision.

- `needs_fix` leads to `begin` once for all due corrections. A correction also remains due after replanning. `limit` means further edits would exceed the budget. Never edit around a consumed limit.
- For missing proof or a disputed result on the **same frozen version**, use `reopen evidence --reason "…"` when a new observation can settle it. This also works after `needs_fix`, `needs_replan` or `limit`. It issues a fresh `acceptance_id` and preserves the candidate, repair count and any pending correction. Keep the original reports. Use the new assignment for both checks and give Review its previous sealed directory with `--prior`.
- Replay each disputed item in `prior_failures`. For `check/` and `requirement/` entries, obtain fresh observations in the matching verification rows. Review owns `review/` entries. An open finding still needs its correction or revised plan if the reviewer asks a question about it. Closing one ID does not transfer its repair cost to a different question.
- A `legacy` entry means the older checkpoint recorded a pending correction without reliable per-item attribution. For a same-version dispute, restore any missing or altered originals. If the recorded verifier file itself is incomplete or belongs to another assignment, the CLI warns and keeps the pending decision. Recheck every current requirement and every non-workspace check before dismissing it. Workspace checks and evidence gaps still apply separately.
- If you accept an older correction and its verifier report is lost or changed, reopen the affected candidate or specification. Keep any required technical revision and the previous Review. The next `begin` still checks the budget and counts the correction once. Freeze again and obtain fresh verification and a follow-up Review before delivery.
- `needs_replan` or a changed technical plan requires `reopen tech --reason "…"`. For changed behavior, sources or product approvals use `reopen product --reason "…"`, adding amendments with `--source`. Re-register the affected versions and any required approvals. Retain earlier IDs and checks.
- When the candidate or dependencies change but both specifications remain valid, confirm ownership and use `reopen candidate --reason "…"`. Register the actual authors with `begin`, supply cumulative paths, refresh affected evidence and freeze again. An outstanding repair remains chargeable. If a separate blocker and correction coexist, resolve the blocker or isolate safe corrections first.
- With blocked or stale input, first resolve ownership, missing prerequisites or the user decision. Preserve the files. Recover exact inputs when appropriate. Never relabel stale reports.

If local scripts or the comparison mode cannot represent the assignment, keep equivalent records outside the project or in the conversation as allowed. Explain the missing safeguards, preserve the same IDs and counts and withhold a pass when independence, current versions or required checks cannot be established.
