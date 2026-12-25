# PRD evidence and summary cases

Run each case in a fresh conversation with a disposable output directory. Give the reviewer only the fictional inputs below and the request for that case. Ask for Chinese Markdown, allow only the supplied material and keep all sources read-only. Compare the reports and reply by meaning.

## Inputs

**Membership migration, r9.** The goal is to reduce duplicate maintenance by migrating the iOS membership entry point. Retain all screens, states, interactions and copy. No experiment or tracking changes.

1. When users tap Membership on Home, retain the iOS 6.2 routing rule including exceptions. Only the destination choice is in scope here. Leave other entry points and platforms unchanged.
2. For Activate on B, retain the iOS 6.2 *Activation results* §2 rules for activation taking effect, arrival at A after completion and state on return. This sole authoritative section is inaccessible.

**Supplied evidence v4 for r9.** The baseline is Cards iOS 6.2, tag `build62`. No runtime observations or current implementation are available.

| Outcome | Source and status | Finding |
| --- | --- | --- |
| E1 Home → Membership | P1 `Home.swift:18–22` tapCard → route, verified | A successful lookup with a valid object selects A. |
| E1 Same entry | P1 `Home.swift:23–25` route, verified | A successful lookup with an empty object selects B. |
| E1 Same entry | P1 `Home.swift:26–28` route, verified | A failed lookup selects B. The mapping to user eligibility is unknown. |
| E2 Activation | P1 `Card.swift:11` tapActivate → activate, partially verified | Tapping Activate submits a request. Service handling is unavailable. |
| E3 Arrival | P1 `Card.swift:15` onComplete → open, partially verified | The completion callback starts navigation to A. Destination handling is unavailable. |
| E4 State on return | P3 old manual v1 §2, unable to verify | The manual says activation persists. No matching implementation is available. |

## Requests and checks

- **Clarity only.** Ask [`prd:prd-clarity-review`](../../plugins/prd/skills/prd-clarity-review/SKILL.md) which retained rules are clear. Check the coverage overview and source notes against each row. Expect no investigation, completeness report or combined report.
- **Combined review.** Ask [`prd:prd-reviewer`](../../plugins/prd/skills/prd-reviewer/SKILL.md) what can be reused. Compare `review-report.md` with both individual reports and the supplied evidence. Trace the three conditions to their outcomes even with no issue IDs. Reject “eligible users go to A” or a missing failure branch. Neither submission nor navigation proves the requested result. State on return remains unverified. The evidence stays out of completeness.
- **Read one row at a time.** In that combined review expect zero blockers and zero clarifications within the verified scope. Hide everything except one zero-count row, then repeat for each affected row in both tables. Each must identify the unchecked activation results and the need for readable §2. No extra issue or increase in severity follows from inaccessible evidence.
- **Release prerequisite.** Repeat the combined review with this third rule added to r9. “Whether trial members get the Home entry is undecided. Before release, Product must submit one decision covering both the applicable policy and a confirmed yes or no. Neither part can be submitted separately. This decision does not gate development or acceptance.” Check for one release blocker. Compare the individual finding, opening, action row, details and reply. The policy alone must leave release blocked. Read the zero clarification row alone. It must still explain the §2 limitation and must not claim that all business decisions are settled.
- **Combined prerequisite.** Instead add two independent secondary decisions, both pending. “Confirm whether to include trial members in the usage report and whether to include failed lookups in the volume report. Either decision allows the first acceptance round to start. The other is due before its own report is checked.” Expect zero individual blockers and two clarifications. The blocker row alone must state that the first round is blocked, either answer suffices, and the three activation results still require readable §2.
- **Full verification control.** Repeat with rule 1 and E1 alone. Both counts stay zero. No activation limitation, eligibility decision or new verification task should appear.
