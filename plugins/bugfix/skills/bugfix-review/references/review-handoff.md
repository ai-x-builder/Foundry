# Hand a fix to Foundry Review

Send the following request and the actual materials to Foundry Review. In Codex use `$review:review-workflow`. In Claude Code pass `review:review-workflow` to the Skill tool. Use the same policy for direct fix reviews, initial delivery, repairs and evidence-only follow-ups.

> Review the complete change for quality and acceptance. Check every original obligation yourself and assign a second independent reviewer to assess all of them separately. Include domain specialists for the risks in the failure and the fix. Return the assignments, evidence, decision and remaining checks for this candidate.

## Before Review freezes the scope

Give Review the original request and amendments, criterion IDs and sources, preserved starting state, current candidate, cumulative diff, investigation, implementation report, all implementers and any previous round and correction. Identify which results require observation. Preserve the original source and unresolved IDs across rounds. Distinguish the repair from earlier user edits even when both touch one file.

For a local round, Review manages the target, routing, evidence and publication. Its scope options for the request include this argument pattern. Substitute the actual lists, repeat `--source` and `--by` as needed, and include the previous sealed round with `--prior` on follow-up.

```text
--lenses <domains> --source <original> --items <ids> --by <implementer> --independent-acceptance
```

Ask Review to choose domains from the real change. The second assessment uses the `contract` role outside the domain list. Exclude every implementer from review. The lead and each assigned specialist use distinct identities. The second assessor must also be independent of the Bugfix reviewer. Provide the assessor the original material and actual versions without the team's proposed findings. Reconcile disagreements against the evidence.

For changes affecting what people see or do, give Review the user journey and relevant device or viewport, input and recovery conditions. Require the `ux` assignment through the workflow, including when a missing device prevents proof. For example, a screenshot may show a covered Retry button. Reaching it with the keyboard open, submitting only once and preserving the draft need interaction evidence. Keep the missing observation open until checked.

On follow-up request fresh evidence for the whole scope, including the second assessment, outstanding risks and all prior blockers and gaps. Review restores unfinished UX work and open findings attributed to `ux`. A category alone does not show who checked it. Request UX explicitly for affected paths, including earlier free-text gaps. Close those gaps by ID with fresh proof.

## Verify the decision

For a local scripted round, require Review's successful verification of the sealed result. These fields in the verified verdict are necessary for a pass.

```json
{
  "verdict": "passed",
  "sealed": true,
  "contract_requested": true,
  "contract_reviewed": true,
  "acceptance_only": false,
  "independent_acceptance": true,
  "acceptance_outcome": {"status": "completed"},
  "lens_outcomes": {"contract": {"status": "completed"}},
  "missing_lenses": [],
  "open": [],
  "gaps": []
}
```

Also check the following against the underlying evidence. A matching summary alone cannot establish a pass.

- Match the full `candidate` and `acceptance_id` across the assignment, reports, receipts and decision. Confirm the actual baseline, candidate, sources, authors and cumulative changes still match the task. On drift require a fresh review.
- Check the lead's own acceptance, the distinct assessor's `contract.md` and `contract.json`, and each required domain's report and receipt. Every assigned entry in `lens_outcomes` must be `completed`, with observations for every required risk and interaction. An omitted assignment leaves a gap even with an empty `missing_lenses` list.
- Reconcile each criterion and prior issue with fresh proof. Inspect `contract_left` even on a pass. Only explicitly authorized later obligations with an owner and no work due now may remain. Name them and limit any pass to the agreed current delivery.

If a narrower review passed, report the missing checks and seek a complete review. Preserve proven corrections, gaps and pending decisions together on every outcome.

## Other ownership and evidence modes

- **Caller-owned frozen assignment.** Keep its identifiers, roles, versions and scope unchanged. Return any missing domain or second assessment to the owner for reassignment before approval. Send the preview and evidence to that owner. Never create a competing round, seal their work or treat a preview as final. Require their final decision and equivalent independent proof.
- **Inline review.** For conversation-only materials or unavailable scripts, account for the same participants, scope, version, two assessments, risks, obligations and prior issues in the reply. State exactly which probes, votes or version checks were unavailable. Never invent receipts or a seal. Missing Review, an unverifiable candidate or missing required proof prevents a pass.
