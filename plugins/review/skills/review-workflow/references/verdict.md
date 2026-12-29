# Findings and settlement

Use the files supplied by the owner or produced by [scope.py](../../../scripts/scope.py). All specialists use the same [submission protocol](../../../references/specialist.md). The coordinator verifies their work and writes `findings.json` in the round directory. The scripts check structure, binding and votes. They do not judge the truth of free text.

## Input example for review schema 3

Read `scope.json`. The following example assumes the selected lenses are code, seams and tests, with `--risk schema seams --risk parsing code` and two original requirements. Replace every example identity, location and observation. Keep the explicit empty maps or arrays when applicable.

```json
{
  "candidate": "<scope.candidate>",
  "acceptance_id": "<scope.acceptance_id>",
  "synthesizer": "lead",
  "participants": ["runtime-checker"],
  "reviewers": {"code":"reader","seams":"compat","tests":"tester"},
  "lens_outcomes": {
    "code":{"status":"completed"},
    "seams":{"status":"completed"},
    "tests":{"status":"completed"}
  },
  "acceptance_outcome": {"status":"completed"},
  "risk_coverage": {
    "schema":{"status":"checked","invariant":"Old records still load","probe":"Read a v1 record without kind","evidence":"It restored the saved value."},
    "parsing":{"status":"checked","invariant":"Empty input selects the default","probe":"Pass an empty value to both readers","evidence":"The new reader raises at parser.py:18. See F1."}
  },
  "coverage": {
    "R1":{"status":"met","evidence":"The v1 compatibility test preserved the saved value."},
    "R2":{"status":"unmet","sources":["tests"],"action":"correct","evidence":"The required cancellation test is absent."}
  },
  "blockers": [
    {
      "id":"F1","category":"behavior","sources":["code"],"action":"correct",
      "claim":"Import rejects empty optional values","locations":["parser.py:18"],
      "impact":"Existing exports with blank fields fail to import.",
      "evidence":"The baseline used the default. The new import raises ValueError. Restore defaulting and replay both inputs.",
      "causal_class":{
        "invariant":"Both import paths accept a blank optional value",
        "mechanism":"Conversion runs before default selection",
        "method":"Enumerate both readers registered in formats.py",
        "affected":["parser.py:18"],"clean":["legacy.py:24"],"remaining":[]
      }
    }
  ],
  "gaps": [],
  "resolved": {},
  "notes": [],
  "discoveries": []
}
```

### Execution and risk checks

- `reviewers` associates lens IDs with actual identities. Keep anyone who worked without submitting, or withdrew evidence, in `participants`. Authors, reviewers, the synthesizer, other known participants and verification roles cannot vote.
- `lens_outcomes` records the [observed status](../../../references/specialist.md) of every selected lens. Use `{"status":"completed"}` only for completed work. For `failed`, `not_run` or `insufficient_evidence`, add a concrete `reason`. A missing status, report or valid receipt leaves the lens incomplete. A report cannot override a failed outcome. The script checks the recorded handoff. It has no access to independent runtime telemetry.
- `risk_coverage` covers every risk in the frozen `risks` map. For `checked`, record the invariant, actual probe and evidence, including any failure. If blocked, use `{"status":"unverified","evidence":"Legacy reader unavailable"}`. Missing rows and incomplete owners leave a gap. Use `{}` when no listed risk applies. If a risk was overlooked, record the omission in `gaps` and correct the next scope.

### Responsiveness evidence

For an assigned `responsiveness` risk, the owner is `code`. A checked row also needs a nonempty `traces` array. Give all seven fields as concrete text for each distinct path, including paths cleared by a control. Cite the inspected version and locations. This example shows a static [PhotoKit trace](../../../references/responsiveness.md#photokit-example) in `risk_coverage`.

```json
{
  "responsiveness": {
    "status": "checked",
    "invariant": "Cell configuration returns without waiting for image delivery.",
    "probe": "Compare the final options with the asynchronous baseline on a cache miss.",
    "evidence": "Static trace on the candidate confirms a new main-thread wait. See F1.",
    "traces": [{
      "call_chain": "Grid.m:14-18 cellForItemAtIndexPath -> preparePreviewForAsset at Grid.m:22-23 -> cachePreviewForAsset at Grid.m:26 -> PHImageManager at Grid.m:30-33",
      "executor": "UIKit data source runs on main. Both calls are inline and the request blocks until delivery or error.",
      "parameters": "Grid.m:28-29 sets synchronous and networkAccessAllowed to YES on the options passed at Grid.m:33.",
      "slow_path": "Cold local image preparation or download of an uncached cloud asset",
      "frequency": "Once per configured cell during scrolling",
      "fallback": "The error callback runs after the wait. No earlier return.",
      "counterexample": "Turning off networking removes the download branch but still permits a synchronous local wait."
    }]
  }
}
```

If a necessary trace lacks evidence, use `unverified` with the unresolved location, missing fact and next check in `evidence`. Keep partial traces in the specialist report. Record a substantiated defect separately under the usual finding or requirement rules. Coverage alone never creates a blocker.

### Workflow acceptance

In schema 3 with requirements, apply the [acceptance guide](contract.md). Give `acceptance_outcome` the execution status of your own check. Use the same four statuses and reason rules as for domain reviewers. A completed check can prove a violation or establish that a supplied evidence package is inconclusive. Being unable to run a required check leaves the assessment incomplete. Missing execution evidence or a known implementer certifying their own work prevents acceptance. Omit this field in quality-only reviews and use empty `coverage`.

- **Acceptance only.** Set `reviewers`, `lens_outcomes` and `risk_coverage` to empty objects when no separate assessment is assigned. Supply the identifiers, synthesizer, workflow outcome and per-item coverage as above. Use empty arrays for no blockers and no gaps. Keep `resolved` for rechecks.
- **Independent second assessment.** When `independent_acceptance` is true, add the independent reviewer to `reviewers.contract` and their execution to `lens_outcomes.contract`. Preserve the workflow's own outcome. The reviewer must be distinct from the synthesizer, domain reviewers and implementers. Include any unreported participant in `participants`. Check their `contract.md` and `contract.json` before reconciling the rows. An incomplete assignment or an unfinished workflow check leaves otherwise satisfied rows unverified in `contract_left`. Retain the underlying observations in `coverage` for the next review.

### Requirements and findings

- Only credit a domain in `sources` for new evidence when its review completed with a valid report and receipt. This applies to every credited domain, including in unmet coverage rows. For an independent workflow observation use `synthesis` on ordinary findings or an empty source list on an unmet requirement. Keep incomplete assignments in `lens_outcomes`. The workflow retains prior credits on the same open ID even when that specialist cannot complete the recheck.
- `coverage` gives each original ID a status and concrete `evidence`. Use `met`, `unmet`, `unverified` or `deferred`. Missing or unverified items prevent a pass. A deferral needs an explicit `authorization`, an `owner` for the future work and, locally, a matching `--defer`. Record any unmet item with its `action` and specialist `sources`. It creates a protected blocker such as `contract/R2`. Keep the original ID in coverage and avoid a duplicate ordinary finding.
- `blockers`, `notes` and `discoveries` use the same record shape. Require a unique stable `id`, `category`, `sources`, `claim`, `locations`, `impact` and `evidence`. Cite one or more project-relative locations such as `src/a.py:42` or `src/a.py:42-46`. For missing work, cite the affected entry point or the relevant existing definition. Use selected domain IDs or `synthesis` as sources. Keep `contract` only on inherited protected findings. Such a finding remains outside the ballot. New requirement failures go through `coverage`. Reserve `contract/`, `verify/` and `gap/` for generated IDs.
- Only blockers take an [action](synthesis.md). Use the [category criteria](../../../references/strategy.md). For `ownership`, `complexity` or `redundant_test` blockers supply both `simplification` and `preservation` as concrete text. For `test_gap` blockers supply `regression` and `assertion`. The other categories are `behavior`, `documentation`, `ux` and `other`.
- Include `causal_class` whenever a defect identifies a finite set of sites sharing the same cause. Record the invariant, mechanism, enumeration method and disjoint location lists. Include at least one affected site. Use empty arrays for no clean controls or no remaining checks. Unchecked members create a separate gap, even after a vote demotes the finding.
- `gaps` lists other missing checks as distinct strings. `resolved` maps each closed ID from `prior` or `prior_gaps` to fresh recheck evidence. Every open prior blocker needs a disposition. Never both retain and close one ID. A prior gap remains open until explicitly closed. Missing lenses and unverified risks have their own rechecks.

### Compatibility

New local scopes carry `review_schema` 3, ballot version 4, the risk assignments and two booleans, `acceptance_only` and `independent_acceptance`. A caller can select the same format in its frozen scope. Caller-owned delivery reviews lacking original criteria retain an evidence gap. Use these rules for a schema 3 assignment.

- Supply each list of IDs as a JSON array of distinct, exact strings, even with one entry. Only IDs in `requirements` can appear in `deferred`. Use separate identities for each assigned review. The independent assessor must also differ from the synthesizer.
- Carry every open ID in `prior`. Map each known ID to its source array in `prior_sources`. An inherited `contract` source protects the finding before voting. If you also provide `protected`, it must be a subset of `prior` consistent with those sources. Keep `prior_gaps` as a separate map from gap IDs to descriptions. For every previous blocker keep it open or supply closure evidence. Omission cannot close it.

For frozen schema 2, keep the original assigned lenses, including any `contract` reviewer. Use the [independent handoff](contract.md) for that role. Use the example above without `acceptance_outcome`, add the actual reviewer and execution for each selected lens and keep the original coverage and risk assignments. Retain protected sources and the original format when replaying history.

Preserve earlier scopes without `review_schema` and their original receipt format. In that case keep notes and discoveries as strings, omit incomplete lenses from `reviewers`, put every incomplete check in `gaps` and include the detailed observations and outstanding requirements in the human report. Never add schema fields to an existing scope.

## Decide and publish

Run the [challenge](challenge.md) on the actual findings before settlement. Wait for every submission and vote to finish. Preview the decision with [settle.py](../../../scripts/settle.py).

```sh
python3 -B "$R/scripts/settle.py" "$D" --preview
```

A zero exit status means the calculation succeeded. Read the `verdict` after demotions. In priority order, outstanding actions `ask`, `replan` and `correct` yield `blocked`, `needs_replan` and `needs_fix`. Otherwise gaps yield `needs_evidence`. Only a round with no blockers and no gaps yields `passed`. Preserve warnings and scope limits regardless of outcome.

Read the settled `findings` for the original records and their final `disposition` (`blocking`, `disproved`, `note` or `discovery`). Use `open` for current blockers, including generated requirement failures. Check `contract_left` for every outstanding requirement, even on a pass. An authorized deferral remains here with its approval and owner. A quality-only review has `contract_requested=false` and cannot certify completion.

**Standalone coordinator.** Use one publisher. Run both commands and confirm the returned decision and `sealed: true`.

```sh
python3 -B "$R/scripts/settle.py" "$D" --finalize
python3 -B "$R/scripts/settle.py" "$D" --verify
```

Deliver `review.md` and `verdict.json` together. The former preserves the workflow's Chinese section labels. Write the evidence and user-facing summary in the requested language. The latter records the decision and evidence hashes. Verification checks both files, inputs, history, current candidate and original sources. Without an option, settlement previews a new review or verifies existing outputs. A preview with `sealed: false` never certifies a review.

On contention, wait for the publisher and verify. If interrupted, preserve edited or partial files before recovery. Retry in place only with identical outputs and intact evidence. On drift stop and prepare a [new round](re-review.md). Never overwrite or infer success from the Markdown alone.

**Caller-owned coordinator.** Return the preview decision and a fresh `review.md` covering both IDs, scope, evidence by requirement, open findings, gaps, previous dispositions, votes and next checks. The caller owns its final receipt, other verification tracks, counters and delivery. Never run standalone `--finalize` or replace a caller receipt.
