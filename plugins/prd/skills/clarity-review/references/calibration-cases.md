# Calibration cases for issue severity

Read this file only when it is hard to judge an issue's severity, a possible feature omission, or the safety of an assumption. Use the cases to calibrate your judgment. Do not reuse their product decisions.

## Case 1 — A small, fully specified requirement

**Input.** The PRD states that signed-in users see a result page once after successfully paying for an order. It specifies the trigger, content, dismissal method, behavior on returning, and request failure message.

**Expected assessment.** Mark the result page “Covered” and omit it from issue details. Do not invent issues because the PRD omits unrelated roles, recommendation policies, or historical data.

## Case 2 — A minor exception can be resolved safely

**Input.** The primary flow, intended users, and outcome are clear. The PRD does not say whether to hide a decorative image if it fails to load.

**Expected assessment.** If the failure leaves the primary flow, user entitlements, key states, and explicitly required metrics unchanged, safely conclude that the primary flow continues and the image has no effect on the outcome. Omit it from issue details and preserve feature coverage. Use “Needs clarification” only if the image conveys official copy, a key action, or compliance information, or if the failure changes a product outcome and stakeholders must choose how to handle it.

## Case 3 — Conflicting rules for a core frequency cap

**Input.** One section of the PRD says “Show only once per account”. Another says “Show only once per device, regardless of account”. There are no rules for multiple devices or switching accounts.

**Expected assessment.** The two limits give different display decisions when accounts or devices change. Classify the conflict as one blocker. Under **Interim handling**, write “The team cannot determine who should see the content on a shared device or after switching devices until the product owner specifies whether the cap applies per account or per device.”

## Case 4 — An optional reference is inaccessible

**Input.** The PRD fully describes goals, affected users or entities, flows, rules, states, and official copy. A linked Figma file is inaccessible but contains only colors, spacing, and illustration placement.

Note the access limitation. Those visual details do not affect understanding of the feature, which may still be “Covered”. If a key interaction or official copy appears only in the inaccessible design, mark just that content “Unable to verify”.

### A required reference is inaccessible

- The primary flow says only “See the attachment for the definitive flow”, and the attachment is inaccessible. Mark the flow “Unable to verify” and list the material that requires restored access. Do not claim a business decision is missing.
- The primary flow is clear, but refund boundaries depend on an inaccessible attachment. Identify the verified primary flow and the unverified refund boundaries separately. Do not give the access limitation an issue ID.
- The same PRD also specifies conflicting account- and device-based display caps, independent of the inaccessible attachment, which does not cover frequency. Assess that conflict separately and retain a well-supported blocker finding.

## Case 5 — Sources conflict

**Input.** A button says “Continue” in the PRD and “Submit” in the design. It is unclear whether clicking it immediately produces a business outcome. The PRD gives neither source precedence.

**Expected assessment.** Record both sources and the behavioral differences side by side without choosing between them. If the labels imply different actions and outcomes, use “Needs clarification” or “Blocker” according to the impact on core behavior. Discard the candidate if the labels are synonymous and behavior is unchanged.

## Case 6 — A check does not apply

**Input.** The requirement only revises existing help text. Its scope is clear. Rules, actions, states, and metrics stay the same.

**Expected assessment.** Mark checks for a complete state machine, failure fallbacks, and historical data rules as inapplicable. Do not request those additions. Raise an issue only for ambiguous wording or a conflict with existing rules.

## Case 7 — A reversible failure path can be resolved safely

**Input.** The primary flow and outcome are clear. A noncritical guidance component depends on optional configuration, and the PRD omits what happens if that configuration is absent. The component has no effect on eligibility, entitlements, quotas, core states, or the primary outcome.

**Expected assessment.** The narrowest safe interpretation is “If the configuration is missing, omit the guidance, continue the primary flow, and do not record the guidance as shown.” This branch requires no business choice between product outcomes, so omit it from issue details. Use “Needs clarification” only if different fallbacks change a user-visible result, state, count, or metric and genuinely require a business decision.

## Case 8 — Avoid forcing an assumption about a critical failure branch

**Input.** A user's request to claim a benefit returns an unknown status. The PRD does not say whether the benefit was granted, whether the user can retry, or whether the attempt counts against the claim limit.

**Expected assessment.** If the primary flow is identifiable, “Needs clarification” may apply. Do not assume success, failure, or an automatic retry because the answers affect entitlements, remaining attempts, and key states. Explain that no safe assumption is possible and business confirmation is required because this branch determines entitlement to the benefit and an irreversible state. Do not select a default merely to avoid repeating a phrase.

## Case 9 — Assess clarification needs individually within one review

**Input.** The same PRD omits both the default sort order of a noncritical list and who is responsible after a cross-role approval fails.

**Expected assessment.** Discard the sorting candidate if eligibility, entitlements, costs, core outcomes, and explicit metrics remain unchanged and nearby rules or the least disruptive interpretation resolve it. Responsibility after a failed approval affects duties across roles and requires a business decision. Retain it as “Needs clarification” with no safe assumption. Finding both candidates on a checklist does not mean both belong in the report.

## Case 10 — Describe one root cause in full only once across categories

**Input.** The PRD omits who an eligibility rule applies to. The same gap affects the feature's audience, scope boundaries, and handling of existing users. Three check categories flag it.

**Expected assessment.** If all three categories require the same decision about who is covered, create one issue ID. Include one index row, `C1 | Needs clarification | Eligibility rule | Who is covered`, give the full explanation once on the C1 card, and reference only its ID in the coverage overview. Omit all three category indexes and the separate checklist by default. When explicitly requested, each category index may cite `C1 (Who is covered)`. The checklist should contain one direct question, “C1 — Who does this rule apply to?” Avoid duplicating details under each category.

## Case 11 — Discard unsupported assumptions about roles

**Input.** The PRD says users who enter a certain type of group see an introduction to a feature. The design reads “You can use this feature”. Neither the text nor its references mention administrators, ordinary members, or permission differences.

**Expected assessment.** Do not ask “Can only administrators use this?” or “Do members without permission see it?” No positive evidence establishes multiple roles or differing permissions, so the applicability test fails. Do not assume a restricted role exists and then flag the PRD for omitting rules about it.

## Case 12 — Request failures do not automatically raise requirements issues

**Input.** A noncritical tip depends on the API field `type=1`. The PRD specifies that the tip is omitted for this attempt if the API fails and marked as shown only after successful display. It omits timeout duration, automatic retry count, and handling of late callbacks.

**Expected assessment.** Timeout duration, retry count, and callback ordering are implementation details. The existing rules determine the product outcome. On failure, the tip stays hidden and no display state is recorded. Omit these details from the issue list unless they change visible feedback, use of an allowance, entitlements, or metric attribution.

## Case 13 — A provisional assumption cannot replace a necessary business decision

**Input.** The PRD says both “Show a benefit reminder once on the payment success page” and “Show a benefit reminder on the next visit to the home page”. It does not say which takes priority or whether both appear. Either choice lets development proceed temporarily, but the choice changes the user journey, display count, and impression criteria.

**Expected assessment.** Both readings have textual support and materially different product consequences. Stakeholders must decide the location, priority, and number of displays. Retain the issue as “Needs clarification”. You may give a provisional interpretation to help work proceed. The ability to implement either option does not resolve the issue safely.

## Case 14 — A failed attempt does not automatically use up the first opportunity

**Input.** The product attempts to show a noncritical introduction when the user “first visits an eligible page”. The eligibility request is not retried during that visit. The dialog is marked as shown only when actually visible. The PRD does not specify whether to reassess eligibility on the next natural visit after a failed first request.

**Expected assessment.** The PRD explicitly requires actual visibility before marking the dialog as shown. The word “first” alone cannot establish that a failure permanently consumes the opportunity. Resolve this safely with the least disruptive interpretation. After a failure, skip display and record nothing for that visit. Reassess on the next natural visit if no display has been recorded. This preserves eligibility, entitlements, and display state and requires no business choice between core outcomes. Omit it from issue details. Keep it only if the PRD explicitly counts a failed attempt against the sole opportunity or the opportunity itself represents a key entitlement, cost, or core policy.

## Case 15 — A PRD review evidence report is supplied

- **Explicit change.** The old component supports only summaries. This release explicitly requires the full text. The target is settled. The need to adapt the component does not indicate a gap in the requirements.
- **Retained rule.** This release keeps the original entry point's cancellation rules. Matching code evidence confirms that canceled attempts do not count against the limit. In the absence of other conflicts, accept the finding without asking again. If the evidence establishes only that a cancellation request was sent, do not infer how it affects usage.
- **Eligibility and display.** Accounts without nicknames may participate in transactions, yet this release requires showing the other party's nickname. If no alternative identifier is available and that hampers identification, clarify the display rule. If the current data contract already guarantees a nickname, discard the candidate.
- **Differences across platforms.** For the same benefit, verified behavior on one platform counts claims by account and on another by device. If this release requires one common rule, specifies no baseline, and eligibility cannot be safely determined, classify the issue as a blocker. Do not infer a conflict if each platform explicitly retains its own behavior or only one platform was verified.
- **Old report.** A report with the same name checked a different entry point. The audience and rules have changed. State why you excluded the report, assess the current PRD, and leave decisions on the new rules open.

## Case 16 — Multiple sources and resumed reviews

- **Partial verification.** Code establishes only that a cancellation request is sent. A maintenance manual states that canceled attempts do not count against the limit. Accept the sending step, but the effect on usage remains unverified by code. If the PRD requires a definite counting rule, the manual alone cannot close the issue.
- **Historical agreement.** An old design reposted to a knowledge base remains a reference. When the user explicitly chooses “Failed attempts do not count” for this review, apply that decision to the current requirements. Do not cite the old design as proof of implementation.
- **Source changes.** A legacy `code-evidence.md` contains verifiable code that counts an attempt in the applicable version. The user replaces it with a new report using the same E ID but containing only a knowledge base recommendation. Reassess the question previously resolved by code evidence. Retain any independent, explicit decision in the PRD.

## Case 17 — One ID covers different outcomes

- **Splitting a legacy ID.** A legacy report puts “Task submitted” and “Notification delivered” under E4. A follow-up splits them into two outcomes, with code evidence only for submission. Do not transfer the submission finding to delivery. Apply the same rules to a brief table and a detailed appendix.
- **One observation.** One receipt shows that the provider reported delivery. It cannot establish that all notifications are delivered or read. If the new report only adds that receipt, update the observation notes and retain the previous code assessment and other issues.
