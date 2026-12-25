# Final checks

Pause target writes. Freeze all cumulative paths and verification inputs, including each Feature assignment's watched dependencies. Omit `--watch` only if none apply. Resolve missing inputs, conflicts and prior failures before delivery.

```sh
python3 -B "$F" "$RUN" freeze --slots 3 --watch settings.json
```

Set the slot count to the available independent readers, including one when running serially. For each ID in `dispatch.launch`, send its task or joint check, original sources, baseline, author exclusions, round and evidence locations together. Keep native IDs separate. Never pass proposed verdicts to independent reviewers. Run these checks concurrently without target edits.

The checkpoint reserves slots, the host starts the agents. `dispatch.waiting` lists earlier reservations and `queued` lists the rest. A read never issues a second launch. If interrupted, reconcile each reserved ID against the saved handle and completed evidence. Start a reserved check only if confirmed never started. Stop and resolve uncertain ownership. A host timeout changes no assignment.

## Owner replay

A scripted repair or feature owner must freshly verify the real behavior and inspect the actual records, authors, coverage, deferred work and findings. Supply an independent observation log, a substantive conclusion and the trusted host's absolute public-ID-to-SKILL.md JSON mapping. Use installed [replay.py](../scripts/replay.py) to verify the sealed Review, repair second assessment or Feature live checkpoint, and bind the evidence to this round.

```sh
python3 -B "$S/replay.py" "$RUN" A --registry "$REGISTRY" --artifact "$LOG" --observation "$OBSERVED"
```

`S` is the installed parent scripts directory. Without a registry file, use `--review-skill` and for Feature `--feature-skill` with the actual registered entry paths. Never take executable paths from reports. Supply `--review-dir` and, for Feature, `--feature-run` if missing from the child summary. Return the printed `proof` path. If verification fails, inspect the discrepancy with the owner and refresh stale checks. For a renewed Review pass the latest `--review-dir` with a verified chain of `--prior` rounds back to the saved review. Keep the same child attempt for evidence alone. Never replace a rejected replay with an unverified pass.

For a previously pinned, authorized Python check, the independent observer can use [probe.py](../scripts/probe.py) to replay it on a disposable copy of the declared files. Explicitly reselect the inspected absolute script. Check dependencies first. Use only trusted, self-contained local code. The copy is not a sandbox. A mismatch returns a nonzero exit. Inspect the resulting artifact before passing its path as `--artifact`. A probe alone cannot approve delivery.

```sh
python3 -B "$S/probe.py" "$RUN" A --script "$APPROVED_SCRIPT"
```

## Independent joint check

Each independent verifier supplies its own fresh private JSON file with the exact joint ID and round. Observe original acceptance conditions through the actual entry points. Exclude implementers and the parent coordinator. Keep supporting artifacts at absolute paths.

```json
{"id":"J1","round":"<round>","by":"tester","status":"passed","observation":"Build 82, restored and retried once. Expected and observed one post after refresh.","artifacts":["/private/run/J1/replay.log"]}
```

## Parent decision

Inspect completed observations. Collect a whole batch atomically, or collect available proofs when queued work can fill released slots. Launch only the newly returned IDs. If the action is `drain`, stop issuing work and account for outstanding checks before [recovery](records.md). Failed and blocked observations remain open. Never replace a missing proof with a completion notification.

```sh
python3 -B "$F" "$RUN" collect "$A_PROOF" "$B_PROOF" "$JOINT_PROOF"
python3 -B "$F" "$RUN" finalize
```

`finalize` checks live declared content and bound records. Require `evidence_complete` plus actual independent observations and owner acceptance against every original obligation. It cannot detect undeclared changes, validate the meaning of a conclusion or authenticate participants. Recheck external inputs and native decisions after interruption.
