# Check what this task can verify

At the start of a full workflow, check the available evidence and capabilities before editing. Repeat on resumption, before each review and when the target or environment changes. A standalone fix reviewer performs the review checks too. Keep routine checks brief. Tell the user which missing or uncertain capability affects which result, what can proceed and what would close the gap.

## Establish the task

- Identify the original request, approvals, target and existing work. For a continuation recover the actual starting state, earlier reports and review directories, authors, open IDs and repair budget. If the evidence is incomplete, keep investigating what is safe. Never assume a clean baseline, an empty author list or a fresh budget.
- Confirm that touched files can be preserved before writing. If attribution depends on unavailable starting contents, or an edit would overwrite work you cannot separate, stop that edit and describe the conflict.
- Use the host's registered capabilities and public skill descriptions. If information is incomplete, ask Review to confirm support before freezing the assignment. Never infer readiness from a package version, guess paths, install dependencies or change a profile during this check.

## Check the review path

| Capability | What to establish | If unavailable |
| --- | --- | --- |
| Shared review | The enabled Foundry entry (`$review:review-workflow` in Codex, `/review:review-workflow` in Claude Code) supports quality plus acceptance **and** a separate assessment (`--independent-acceptance`). | Name the missing capability of `review@foundry`. A personal skill or a single assessment cannot substitute. |
| Independent people or agents | Identify a non-implementing lead, separate domain reviewers and another assessor who can work independently. Assign in batches if necessary. Recheck actual participation after edits. | Record the unfilled roles. Never count aliases, self-checks or repeated runs by one reviewer as separate people. |
| UI coverage | Check whether the symptom, change or a shared dependency affects a visible or interactive task. When it does, confirm Review can assign its `review:review-ux` specialist. Check for a suitable authorized device, simulator, browser or matching supplied observation. | Keep the UX request and name any missing observation. If the task has no UI impact, missing UX support has no bearing on delivery. |
| Local execution | For scripted Review, confirm Python 3.9 or newer, Git for Git comparisons, readable versions and private storage outside the target. Check project-specific tools and isolation needed to replay the bug. | Record the unavailable comparison or probe. Use the applicable inline procedure only with equivalent evidence. Never claim a local seal. |

An unavailable reviewer does not prevent investigation, a justified in-scope fix or its local checks. Keep these results separate from independent acceptance. If no fix is warranted, a supported `refuted` conclusion still ends the investigation. If essential review evidence remains unavailable after safe work, report the gap and block verified delivery. Standalone investigation and implementation have no Review prerequisite.
