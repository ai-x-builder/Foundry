# Validate a proposed blocker

A challenge tests two judgments separately. Could this problem actually occur? If it could, does fixing it belong to the work being reviewed? A different answer to either question can change the disposition of a finding.

## Prepare one ballot for the round

After collecting the reports, check the attribution and IDs in [findings.json](verdict.md). Use the installed [settlement tool](../../../scripts/settle.py) with the current round.

```sh
python3 -B "$R/scripts/settle.py" "$D" --ballot
```

Match the returned `candidate` with the assignment. Compare `eligible` to the ordinary blockers. A failed obligation belongs in coverage. Return misclassified items to synthesis before proceeding. Leave protected findings, incomplete checks and other gaps out of the vote. With an empty list, proceed directly to settlement.

Otherwise arrange for three people or agents to review **the entire eligible list independently**. Give each a different output slot, the same ballot digest, originals, comparison and evidence. Withhold the other responses. You can arrange the checks in batches. Wait for each outcome or explicit failure. Keep authors, specialists, acceptance assessors, the coordinator, simplifiers, runtime checkers and anyone else involved in this work off the panel. Record actual participation even when a contributor withdraws a report.

## Investigate each ID

Read the referenced code, its consumer, the applicable rules and the promised outcome. Use the [evidence standards](../../../references/strategy.md) for the finding's category. Stay read-only. Use existing materials without installing tools or running another suite.

- Decide `real` using the strongest counterexample to the finding. Is there a supported route to the effect or a binding rule the implementation breaks? A naming preference or untidy diagnostic alone is insufficient. For a proposed deletion, verify both the saving and what protects the behavior afterward. For a test gap, follow the alleged escaping regression. For a family of sites, check the common mechanism and tell the coordinator about disputed members individually.
- Decide `belongs` from the agreed task and the same input on both versions. Suppose the claim concerns an incorrect page count in a PDF. If the baseline already miscounts, check whether this change introduced another way to reach it, increased the impact or undertook to fix the count. Any of these can bring it into scope. So can a new public promise that the existing count now contradicts. If the defect is real and entirely unrelated, use `real=true` and `belongs=false` to flag a discovery. If the assignment covers current files alone, judge relevance to that assignment without inferring history.

When evidence cannot settle an item, abstain by omitting its row. Use an empty `votes` array if necessary. Each reviewer supplies their own `verify-1.json`, `verify-2.json` or `verify-3.json`. For example, a reviewer clearing an allegation about blank pages might return the following.

```json
{
  "ballot": "<value returned by --ballot>",
  "reviewer": "<your identity>",
  "votes": [
    {
      "id": "F4",
      "real": false,
      "belongs": true,
      "reason": "The new range filter affects this export. Both versions count the blank page at pdf.py:47 before filtering text. The three-page fixture still reports three."
    }
  ]
}
```

Use exact eligible IDs once each, JSON booleans and reasons grounded in locations, controls and version evidence. Duplicate keys, nonfinite numbers or a malformed vote invalidate the file.

## Audit the tally

Report the participating identities from `voters`, the counts for each ID and all warnings. Matching responses by one identity count once for that issue. Conflicting responses by one identity cancel that person's vote on the issue. An excluded voter, invalid or missing file, stale digest or omitted response contributes no opposition. Report these limits honestly. Never supply another reviewer's response.

A vote supports the blocker when both answers are true. Otherwise it counts against it. Read the first applicable row.

| Eligible opposition on this ID | Result |
| --- | --- |
| Fewer than two distinct reviewers | Keep the blocker. |
| At least two reject `real` | `disproved` |
| At least two confirm `real` and reject `belongs` | `discovery` |
| The opposing votes are split across reasons | `note` |

Keep any outstanding inventory and risk checks open regardless of disposition.

## Recognize stale evidence

Regenerate the ballot and obtain new responses if scope, findings, bound evidence or eligibility changes. Version 4 covers the presence and contents of specialist and simplification evidence even for submissions left out of synthesis. Retain prior participants in `participants` and register known runtime checkers there in advance.

A locally owned round binds runtime receipts too. For caller-owned work with eligible blockers, the runtime contribution to the digest is the set of excluded identities. Filing a receipt for an already excluded checker or collecting that same person's result leaves this contribution unchanged.

A caller may complete verification later. On historical replay enforce today's voter exclusions and require exact agreement with the recorded decision under its original protocol. Fresh ballots and explicit previews apply the current eligibility rules.
