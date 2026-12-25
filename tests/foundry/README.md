# Measure a Foundry workflow

Use [W07](cases.md#local-execution) to compare the same retry fix, deliberate pause, fresh session, listing feature and independent joint check. For routine development, `make check` runs the offline tests only.

## Run with a real model

Use a trusted checkout, Python 3.9+, Git and a signed-in Codex CLI with subagent support. This opt-in test sends synthetic requests, skill instructions and session context to the model. It runs generated code in a disposable fixture and can incur usage charges. Keep it out of pull request CI.

```sh
make eval-foundry
```

The [runner](evaluate.py) prints a new private directory. To choose a location, pass a path that does not exist outside the checkout.

```sh
python3 -Bu tests/foundry/evaluate.py --output /private/path/to/new-run
```

Plugin discovery and installation use a temporary profile. The two real sessions use the signed-in CLI's default model, ignore user configuration, disable web search and memories, and receive the installed skill registry. Compare runs with the same client and model settings. The first session must leave the retry fix independently verified, the listing task pending and user edits intact. Only then does the second session receive the saved location and permission to continue.

The [acceptance checks](acceptance.py) re-run probes on copies, verify the sealed reviews and Feature's live status, and check the two task records and joint evidence. A failed check stops the evaluation. Inspect the private records for actual reviewer independence and the substance of observations. A script cannot authenticate participation.

Keep the directory private. It contains the installation, orders project, checkpoint, synthetic requests, model replies, tool outputs and evidence. Remove it after analysis if no longer needed. Only the live command runs probes or invokes Codex.

## Compare saved runs offline

```sh
python3 -B tests/foundry/evaluate.py --reports /private/path/to/new-run --baseline /private/path/to/prior-run
```

Use `--reports` alone to inspect one saved run. Omitting `--reports` starts a new live run, even when a baseline is supplied. Saved checks use recorded observations and never execute saved commands. Comparing runs requires matching requests, fixture and passing checks. Baseline paths and task directories may differ.

Read `audit/summary.json` for a completed live run. The comparison gives percentage changes relative to the baseline. Negative values indicate decreases. A zero denominator gives `null`.

- **Duration.** `session_seconds` sums both sessions. `wall_seconds` spans the first start to the second completion, including the pause and external checks between sessions. Both exclude installation and final external checks. Original macOS captures without timing files use event log creation and last write times.
- **Stages.** `sampled_seconds` estimates planning, repair, recovery, feature work and final checks from checkpoint changes sampled every second. Overlapping work shares an interval. The intervals exclude response tails and the pause. Missing transitions leave this field empty.
- **Usage.** Each CLI completion reports aggregate input, cached input and output tokens. Uncached input subtracts the cached count. Command output bytes, direct spawns and wait calls describe visible events. They cannot establish per-agent or per-stage token use, reviewer independence or monetary cost.

Compare correctness before interpreting speed. Include the [interruption and final evidence cases](cases.md#interruptions-and-final-evidence) when assessing a change to recovery or acceptance. A single run measures that sample only.

## Compare several pairs

Use the same evaluation files, CLI and model settings in both checkouts. Use distinct private directories for every run. Alternate which version starts first. Each live invocation uses two new model sessions and their independent participants.

```sh
python3 -Bu tests/foundry/evaluate.py --matched-review --output "$RUN"
```

This adds the same review requirements to both requests. The repair needs code, seams, tests, errors and a second independent assessment. The feature needs code, seams, tests, errors, docs and separate runtime verification. Additional risk checks remain available. Both versions must preserve the original 13 checks, including independent joint evidence. Inspect the roles and supporting observations for each run.

Use the [offline comparison](compare_runs.py) with all pairs in their original order. The first directory in each pair is the baseline, regardless of start order.

```sh
python3 -B tests/foundry/compare_runs.py --pair "$BASE1" "$NEW1" --pair "$BASE2" "$NEW2" --pair "$BASE3" "$NEW3"
```

The result includes medians, ranges and how often each metric decreased, increased or tied. A repeated session, mismatched settings, inconsistent snapshot on one side, changed scenario or missing acceptance invalidates the comparison. The report keeps each pair's errors and withholds the aggregate if any pair is invalid. Never replace failed samples silently.

`wait_seconds` measures elapsed time between matching wait start and completion events in the top-level CLI stream. Waiting overlaps work by other agents. Fewer calls can coincide with more time spent waiting. Never add these seconds to wall time. An incomplete set of wait timings cannot support a timing comparison.
