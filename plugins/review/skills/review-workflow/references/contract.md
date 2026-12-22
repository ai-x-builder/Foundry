# Acceptance against the original request

Whenever a delivery has original requirements, choose a synthesizer who took no part in implementation. As synthesizer, personally check the whole authorized delivery on the first review and every subsequent round. A plan, passing tests, domain reviews and a second acceptance report can inform your judgment. None can replace your check.

## Establish what would count as success

Use the [installed plugin's safe Git helper](../../../references/scope.md) from the first inspection. Keep the target read-only. Follow the [round assignment](scope.md) and its access and execution limits. Match `scope.json` and `changeset.json` to the assigned baseline, frozen target and source material. Verify both `candidate` and `acceptance_id` against the handoff, even when the code looks unchanged. Stop on drift and return the mismatch to the scope owner.

Read the original request and authorized amendments in full. Identify the governing rules and their sources, constraints on implementation, invariants to preserve, observable acceptance conditions and the user's overall goal. For each category, say when the source specifies nothing or when material is unavailable. Follow [staged delivery](staged-delivery.md) to match these obligations to the frozen IDs and determine what is due. Look for untouched paths, missing deliverables and omissions from the plan as well as edits in the patch. If a necessary inspection exceeds your authority, record the limit and the missing proof.

## Check for false positives

Start with the most plausible way the candidate could appear to satisfy a clause while violating it. Suppose a library wants patrons to know where to collect a hold without revealing their card number. The desk and kiosk must use the branch directory to print the pickup branch. The kiosk test checks for “Oak” and passes. What if Oak is also the kiosk's own branch?

- **Choose a distinguishing case.** Follow a hold for West through the Oak kiosk's actual print route. Inspect the resulting slip and the assertion reached with that input. A default label or a fixture that bypasses the printer could explain the earlier pass. For a claimed fix, replay the original failure and a nearby control, such as local pickup. If the baseline and candidate both print the wrong branch, the requested repair is still missing.
- **Trace required reuse.** Show where the route calls the directory and how its result reaches the slip. Check fallback, cached and reprint paths for bypasses. An import or a matching hard-coded label proves little.
- **Match the proof to the claim.** For required visible text or log entries, inspect actual output from the candidate. For a prohibition, an absence assertion can suffice if it exercises the sensitive input and covers the relevant output. Show that the slip or log was actually produced. One observation can support several clauses. A promise about both desk and kiosk needs evidence for each.
- **Separate the test from the promise.** A plan may check for the literal prefix “Collect at” when the user only requires a recognizable branch. Explain any discrepancy and judge the actual obligation. Enforce exact wording, commands or checks whenever the user explicitly requires them.

## Record a decision for each ID

The synthesizer alone writes `findings.json` and records the workflow’s `acceptance_outcome`. In schema 3, include one `coverage` entry per assigned requirement. In each `evidence` string, connect the original clause and location to the target path or artifact, the check and its result. Include any missing proof and the smallest next step.

| `status` | What the evidence must establish |
| --- | --- |
| `met` | The candidate satisfies every part due now, including relevant controls and constraints. |
| `unmet` | A concrete counterexample or confirmed omission violates the clause. Give the minimum correction, design change or decision question. Set `action` to `correct`, `replan` or `ask`. List only contributing assigned domains in `sources`, using `[]` if none contributed. |
| `unverified` | The available observations cannot decide the clause. Name the unknown and the check that would settle it. |
| `deferred` | The whole obligation qualifies for a later stage. Cite the approval in `authorization`, name the future `owner` and include the stage in `evidence`. |

Settlement generates a protected `contract/<ID>` blocker for each unmet requirement. Keep it out of ordinary findings and voting. Track whether the assessment finished separately from the outcome of each requirement. Direct acceptance requires no extra receipt. In quality-only mode use `coverage: {}`, omit `acceptance_outcome` and make no delivery claim.

## When the assignment requires a second reader

Request a separate report only when `independent_acceptance` is true or a legacy assignment includes `contract`. Choose a reviewer distinct from every implementer, the synthesizer, domain reviewers and voters. Supply the full original materials and authorizations, baseline, frozen version, both IDs, round directory, restrictions and prior evidence. The reviewer must work without seeing anyone else's conclusions from this round.

**Independent reviewer.** Apply the same evidence standards to the entire assignment. Keep your assessment in your own report. Write a fresh UTF-8 `contract.md` in the round directory. Sign with your actual identity and include both IDs, execution status and limits. For each ID give the source, obligation, status, evidence location and result, missing observations and next action. For a failure, specify the smallest repair or the decision needed. Include omissions, disagreements and outstanding checks.

Follow the [specialist submission instructions](../../../references/specialist.md) with `LENS=contract`. For ballot versions 3 and 4 use `--submit contract` with your own identity and the assigned IDs. Verify that `contract.json` names you, the role, both IDs and the correct report digest before returning the report and receipt. Follow the original submission format for older ballots. Leave synthesis, voting and the verdict to their assigned owners.

**Synthesizer.** Verify the handoff and compare each disagreement with the governing source and primary evidence. Explain the resolution. Record the actual reviewer in `reviewers.contract` and their observed execution in `lens_outcomes.contract` where supported. Never sign for them. Missing, unfinished or invalid work and unresolved disputes leave gaps.

## Check continuity

On [re-review](re-review.md), revisit all original IDs, disputes and open findings. Replay unresolved cases and repeat checks whose basis changed. Reconstruct any missing earlier coverage from the original brief. Explain which older observations still apply and why. Give fresh closure evidence and distinguish previously missed obligations from new regressions. After [settlement](verdict.md), reconcile `contract_left` with the original text and the per-ID decisions. Carry forward every unresolved obligation, including approved deferrals.
