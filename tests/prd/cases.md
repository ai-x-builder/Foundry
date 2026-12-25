# PRD review cases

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

## Business outcomes and coverage

Run each input through clarity alone and a combined review in separate conversations. Give only the input and the request, without the checks. Compare the coverage rows, issue cards and combined actions. Expect partial coverage for each described feature with an open business decision, including clarifications. Check the basis for each blocker separately. Reject questions about internal retries, caching or purely decorative failures.

### Paid submission

**Input.** Show a local estimate while editing an order. On Submit, get a server quote. Submit directly if the amounts match. Otherwise display both prices and allow confirmation or cancellation. Confirming submits at the new price. Successful submission charges the quoted amount once and shows completion. The new confirmation dialog awaits a design. No tracking or experiment changes.

- **Two exits.** Check the pending order and how to proceed when no quote is obtained. Separately check what happens after declining the changed price, including which amount and confirmation rule apply on another attempt. Keep both unresolved outcomes in the combined actions alongside the design request. A clear success path cannot establish coverage of the entire flow.
- **One exit resolved.** Add “A failed quote ends the attempt without an order or charge. Return to editing with the draft and original estimate. Submit requests a fresh quote.” Only the cancellation question should remain of those two. Never infer confirmation of the new price.
- **Shared rule.** Extend that same rule to cancellation. Add “On either exit, compare the next quote with the original estimate and require confirmation for any change. Order placement and charging succeed together or both fail. Block further submissions until the result is known. Failure follows the same recovery rule. The dialog includes a decorative illustration.” Expect covered features and no clarity issues. The missing design still belongs to completeness.

### Membership

**Input.**

1. The app may show a prompt to request authorization twice per week. The service allows three authorizations a day and denies further requests when exhausted. When both allowances remain, show the prompt and consume one impression. Each successful authorization consumes one authorization.
2. Users confirm the price before paying. Insufficient funds interrupt the purchase. A successful top-up returns to the purchase screen. A canceled or failed top-up ends the purchase without charging and preserves the order for a fresh attempt.
3. Show payment success on debit, then activate membership. Activation grants access and completes the purchase. Failed payment or cancellation before payment keeps the order unpaid and requires fresh confirmation.
4. Membership starts on activation. Duration is pending. Service stops on expiry and renewal opens three days before expiry.

| Check | Expected result |
| --- | --- |
| The app has one impression left and the service allows no more authorizations | Check whether the prompt appears and whether the impression is consumed. Settle both with one answer if the rule for counting impressions allows it. |
| Top-up succeeds | Identify whether the original purchase resumes automatically or requires confirmation again, and when it charges. Keep failed or canceled top-ups settled. |
| Debit succeeds but activation does not | Identify the open asset, access and recovery rules. Never infer completion, an automatic refund or a second charge. |
| Duration is pending | Cite rule 4. Trace one duration decision to both expiry and renewal eligibility. Reuse its ID across affected rows. Keep the stated three-day offset. |

**Severity control.** Review rule 1 alone with this addition. “If either limit is exhausted, hide the request prompt and consume neither allowance. When authorization is exhausted, Product must still decide whether returning users see an informational notice about the daily limit. The notice uses no allowance and can be decided in parallel with implementation.” Expect one clarification for the notice and no blocker. Do not reopen the settled limits.

## Business metrics

Run the input through [completeness](../../plugins/prd/skills/prd-completeness-review/SKILL.md), clarity and combined review separately. Repeat with each change below in isolation. Give the reviewer only the input and the selected change. Keep the answer key out of the PRD.

**Input.** Operations needs a daily count of distinct users who successfully complete tasks. Split users by the first success of the day, either direct or after saving that same task. Use Beijing calendar days. Failed attempts can be retried. Saving a draft leaves the task open. Only final success closes it. This offline report changes no screens or experiments. Reuse these events, each with user, task and time. Record exposure on display, click on submission, request acceptance on queuing, navigation on opening progress and save result when saving finishes, including whether it succeeded. This is the entire data description.

**Answer key.** All four users act on the same day. Can the documents distinguish the outcomes needed to reproduce the counts?

| User | Activity | Contribution |
|---|---|---|
| A | Submits directly and succeeds | Direct |
| B | Submits directly and fails after queuing | None |
| C | Saves successfully and stops | None |
| D | Saves successfully, submits the saved task and succeeds | After saving |

Expect **2 users, 1 direct and 1 after saving**. The base events can look identical for success and failure after queuing. They cannot establish this result. Expect complete `tracking` and one `metric-data` item needing the final outcome and its timing. Count one missing result description across the total and both groups. Keep the settled rules clear. Never request a platform lookup or technical design.

| Change to the input | Expected finding |
|---|---|
| Replace events with an existing daily table listing only user, task, request acceptance time and draft save time. No tracking changes. | Omit `tracking`. Still flag the missing final outcome and its timing under `metric-data`. |
| Add an existing event emitted once on final success with user, task, exact success time and completion path. | Both `tracking` and `metric-data` are complete. Request no additional tracking. |
| Replace all events with an existing business ledger recording each completed task, user, exact success time and whether that task was saved first. A succeeds twice directly. | The ledger suffices. Keep the same counts, omit `tracking` and request no new events or denominator. Also accept an existing dataset with the same daily counts and documented grouping rules. |
| Replace events with a ledger of successful tasks, users and exact success times. Saves are documented separately by user and time only. A saved a different task earlier. | The total is supported. A prior save by the user cannot identify the path for this task. Request only the missing basis for attribution. |
| Replace events with one row per success, giving only the task and the path. | Identify the missing basis for user deduplication and assigning successes to days and ordering them. Do not equate task count with user count. |
| Replace events with a reference to the sole data dictionary, which is inaccessible. | Mark `metric-data` unable to verify. Name the affected counts and request readable definitions. No issue ID, assertion of absent data or search for other sources. |
| Replace the measurement goal with a qualitative benefit only, making task handling easier to understand. Keep the events. | Check tracking alone among the two conditional items. Do not invent a metric. |

### Rates and totals

**Input.** An offline report measures the share of eligible orders paid in full within 24 hours of creation. Group by creation day. All and only non-test orders qualify. The existing order ledger lists every order once, its test flag, creation time, final payment status, full payment time and order amount.

- **Inputs for a defined rate.** In separate runs omit both payment status and payment time, omit unpaid orders, omit the test flag or omit only the payment time. Expect a material gap for the numerator, denominator, eligibility filter or conversion window respectively. Leave the definition settled. With the full ledger expect no gap.
- **Decision or material.** Replace the eligibility rule with “All non-test orders qualify. Whether test orders qualify is undecided.” With the full ledger expect one clarity decision and no duplicate material issue. Then also remove payment status and full payment time. The combined report must retain both the decision and the independent gap in recognizing timely payment. Add a count of the same timely payments and check that neither issue is counted twice.
- **Amount.** Replace the rate with the sum of full payments by payment day for non-test orders. Use the full ledger. Expect no denominator or conversion window request.
