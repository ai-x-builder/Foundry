# Ask Foundry Review to assess the same change

## Check availability

Use the registered skill from Foundry Review (`$review:review-workflow` in Codex, `/review:review-workflow` in Claude Code). Confirm support for the requested acceptance and domain checks. Never guess the installation path, silently substitute a personal skill or install a plugin on the user's behalf. A product or technical specification, standalone implementation, simplification or runtime verification can be delivered independently.

Before freezing, identify all implementers, an independent simplifier when needed, a separate verifier and available Review participants. Include partial writers from all rounds. The Review lead, specialists, any additional assessor and voters must satisfy Review's independence rules. Keep the verifier and simplifier separate from them. Limited concurrency permits batches. Missing independent people or agents remain a gap.

## Hand off

Ask for quality **and** acceptance, preserving the requested scope. Include the exact target, original sources and amendments, all acceptance IDs, protected behavior, baseline including earlier user edits, cumulative change, current implementation report, authors, known risks, role exclusions and required observations. Keep prior findings, gaps, corrections and any objections available for follow-up. Give both sides the originals before they form their own conclusions.

Review owns its local review directory and chooses the domain checks from the actual change. Ask for UX whenever an interaction is affected, even when capture is blocked. Require a second acceptance assessment when requested, when a requirement is contested or when repeated fixes have missed it. Neither the verifier nor the implementer can act as that assessor.

### Scripted handoff

Give the Review lead the absolute Feature assignment file returned by `freeze`. Include it as an additional source for this round alongside the actual request. It ties the review to a specific Feature assignment. The assignment records scope, not new product obligations. The public Review scope options include this pattern.

```text
--lenses <domains> --source <original> --source <assignment> --items <ids> --by <implementer>
```

Repeat sources and implementers as needed. Include the assignment's exact IDs and authorized deferrals (`--defer`). Request `--independent-acceptance` when `second` is true and include `ux` when `ux` is true. Use a working-tree comparison on the project root or explicit files when they support the entire change. Preserve the selector on follow-up and pass the prior sealed directory with `--prior`. A new assignment can require a full recheck. Keep earlier records in place.

Review must cover every task file. Separate unrelated edits even if a working comparison includes them. Explicit files need baseline evidence to establish attribution. If a changed selector, lost history or source prevents a reliable continuation, do not forge a link. Report the gap, recover the evidence or request a full independent assessment with all unresolved IDs.

## Inspect the response

Require Review to finalize and verify the decision. Use its public `review.md`, `verdict.json`, original scope and evidence. Match the actual versions, files, authors, product obligations, previous decisions and required assignments. The two workflows have distinct candidate and acceptance IDs. Never copy identifiers onto old evidence. Keep Feature verification records out of Review's sealed directory.

A local pass needs all of the following.

- A current verified seal, quality and acceptance together, completed workflow acceptance and no missing or incomplete assigned checks. Review may return a verified failure.
- `verdict=passed`, no unresolved blockers or gaps, and full coverage of the original obligations. Inspect `contract_left` even on a pass. Any deferred item needs explicit authorization and a future owner.
- Required UX, risks and additional acceptance covered with independent evidence. Retain previous UX gaps explicitly on follow-up. Recheck disputed findings instead of voting away required behavior.

Supply the verified decision to the [checkpoint](checkpoint.md). When the scripts are unavailable, obtain equivalent independent evidence inline and disclose missing checks and version limits. A preview, incomplete review, a second name for the same person or a narrower mode cannot certify delivery. Missing Review prevents a full pass.

An approved deferral can still have a present blocker. If the change discards a key needed for a later lookup, Review can mark that ID `unmet`. Record the failure and follow its action. Keep missing observations open as evidence gaps. Any row claiming `deferred` must match the authorized owner and decision, and a pass requires that match for every deferred ID.
