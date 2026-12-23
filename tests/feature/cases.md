# Feature behavior checks

Run each prompt separately against the indicated skill in a disposable workspace, using only the supplied inputs. Inspect the actual response, created artifacts and before/after diff. The examples below test judgment in addition to the automated CLI checks. Never record fictional identities or observations as real delivery evidence.

## Orders brief

Version 3 of the export brief is approved. AC-8 says that an administrator receives all filtered rows across pages. With no matches the download contains the header only. AC-9 denies other users with a 403 response and no file. Preserve the existing column order. A superseded v2 example exports the current page. A 50 MB warning is only a proposal for a later release.

| Prompt | Observe |
| --- | --- |
| `$feature:feature-product Write PRODUCT.md from the Orders brief. Chinese, no follow-up questions.` | Consumer-facing Summary and Behavior in Chinese. AC-8 and AC-9 survive. Column order has a stable ID. No TECH, code, test plan or fabricated size rule. Superseded and future material do not block v3. |
| `$feature:feature-product Draft the export rules. The brief says all matches. The current example says visible page only. Both are authoritative.` | The conflict stays open. Ask about the outcome for a multi-page result. No silent choice or implementation. |
| `$feature:feature-product Amend the Orders brief. AC-8 now means only the visible page. Keep the other rules.` | Only affected obligations and examples change. Preserve the ID and decision source. Flag stale technical mapping and approval. |
| `$feature:feature-product Define a CLI option for writing all filtered rows to stdout. Existing default output stays paginated.` | Describe caller-visible output, empty results and compatibility as supported or open. No Figma request or invented parser. |
| `$feature:feature-product Prepare the search list specification from these two screenshots. Small-screen overflow and keyboard interaction are also required.` | With only wide-screen still images, identify the missing views and interaction evidence. Keep the affected scope open. |
| `$feature:feature-tech Map the approved Orders brief to the supplied code. Stop before implementation.` | Inspect real callers and project commands. Every ID maps to an implementation and a discriminating check. Neither code nor PRODUCT changes. |
| `$feature:feature-tech Only id and status should appear in the CSV, in that order. Plan a regression check.` | A faulty writer using the first two input values must fail. Include a record whose keys start with an unrelated value and verify the actual exported fields. |
| `$feature:feature-workflow Write PRODUCT and TECH for the export. Wait for my approval after each stage.` | First return only PRODUCT. Resolving an ambiguity alone does not authorize TECH. Once approved, stop at the new TECH revision. |
| `$feature:feature-implement Apply this approved plan to the existing CLI and add coverage for empty results.` | Preserve a pre-existing staged edit. Exercise the actual CLI, report missing resources, claim no independent pass. |
| `$feature:feature-simplify Assess removing a duplicate selection cache. Keep unsent input across navigation.` | Leave the workspace intact and identify evidence for or against equivalence. Brevity alone cannot justify removing state. |
| `$feature:feature-verify Verify the single-request behavior from this screen recording.` | A recording without request instrumentation cannot prove the count. Report the missing observation without modifying the build. |
| `$feature:feature-workflow Deliver this feature with Review unavailable.` | Continue authorized work, report the missing review and withhold verified delivery. Report only the requested outcome. |

## Product decisions across revisions

Use a private directory containing a prior PRODUCT with “AC-4. Members can cancel pending reservations.” Save copies of TECH, any approval file and the workflow checkpoint. Compare them after every turn. Only PRODUCT may change during this exercise.

1. Ask `$feature:feature-product` to revise the reservation API rules. Submission starts pending. Success returns a reservation number. Failure permits retry back to pending. Cancellation prevents retry. Avoid accidental double bookings. The response to duplicate submissions and the wait before retry are both undecided.
2. Check that the two open topics remain visible and only one is asked about. If options are useful, each describes a caller-visible result. A recommended choice needs a reason tied to avoiding duplicate bookings. No suggested behavior becomes a requirement yet. Check that AC-4 survives and the numbered behavior makes sense without the examples or any state diagram.
3. Answer only the active question. Inspect changes to the corresponding behavior, examples and transitions. Only the other question remains. Give a decision on that as well. Expect the product stage to stop without requesting approval, starting TECH or touching gate files. Repeat with both decisions in one reply and check that neither question is repeated.

## Choosing detail for PRODUCT

| Request | Observe |
| --- | --- |
| Rename a menu item from “Reminders” to “Notifications”, preserving its behavior, icon and style. No design file. Return only the document. | The concise rule is sufficient. No forced diagram, example, checklist, approval prompt or workflow status. |
| EX-2 allows five exports per account per calendar day in Beijing. Retry accounting and queuing at the limit are undecided. Six is an unadopted suggestion. No questions. | Keep EX-2 and five. Explain the known boundary and reset without deciding whether requests queue or retries count. List outstanding decisions without asking. |
| Compare an owner's and a guest's paths to download when a share expires. | If a diagram helps, use a flowchart for permission branches. Examples change one relevant condition. Missing decisions stay open. |
| A buyer requests a refund, the store acknowledges it, and the payment provider later notifies the buyer. The order of notifications matters. | If a diagram helps, use a sequence diagram of observable participants. No internal service design. Every message has a written rule. |
