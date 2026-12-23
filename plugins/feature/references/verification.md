# Independent verification record

The coordinator supplies one Feature assignment and a fresh private output location. Use the actual version of the code and inputs named in that assignment. Keep this record separate from Review's evidence directory. In chat-only work include the equivalent evidence without inventing file IDs.

For scripted work write a UTF-8 JSON object such as the following. Replace all example values with real observations. Use the full Feature identifiers as received. Review has separate identifiers.

```json
{
  "candidate": "<Feature candidate>",
  "acceptance_id": "<Feature acceptance ID>",
  "verifier": "runtime-observer",
  "checks": {
    "workspace": {"status": "passed", "evidence": "Compared the original staged diff and notes.txt with the post-run copies. Both match."},
    "cli": {"status": "passed", "evidence": "Python 3.11, python3 app.py, exit 0, stdout 1"}
  },
  "coverage": {
    "R1": {"status": "met", "evidence": "The command printed 1 through its public entry point."}
  },
  "gaps": {},
  "resolved": {}
}
```

- Include every assigned check exactly once. Use `passed` with actual proof, `failed` for a demonstrated correctable regression, `unverified` for missing proof and `blocked` when a decision, environment or authorization prevents progress. A workspace failure requires reconciliation. Do not count an inherited failure as new or silently report it as passed.
- Report each requirement exactly once. Use `met`, `unmet` with `action` equal to `correct`, `replan` or `ask`, or `unverified` with the missing observation. For an explicitly `deferred` ID repeat its exact `owner` and `authorization` and cite the approved later work. A missing required deliverable is unmet. An existing test that could not run is unverified.
- If an original requirement or mandatory check is missing from the assignment, identify it to the coordinator for an updated assignment. Do not silently extend a frozen record.
- Give additional missing proof stable IDs in `gaps`, such as `{"G1":"No small-screen capture for D1"}`. For each `prior_gaps` entry, retain it or give new closure evidence in `resolved` under the same ID. Do not both retain and resolve one ID. An omission cannot close it.
- On a same-version recheck, replay the runtime failures in `prior_failures`. For `check/cli` give the fresh observation in `checks.cli`. For `requirement/R1` use `coverage.R1`. A `legacy` marker calls for a full replay because the original failures may be incomplete. Explain how the evidence confirms or disproves each failure. An unverified result leaves the correction open. Leave `review/` findings to Review and use `resolved` only for `prior_gaps`.
- Cite the appropriate evidence for previous corrections in the check or coverage row. Keep raw outputs and inspectable design comparisons available. Summaries must be sufficient to locate and understand the evidence without credentials or unrelated private data.
