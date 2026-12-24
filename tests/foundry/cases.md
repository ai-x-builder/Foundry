# Foundry routing cases

Run [`foundry:foundry-route`](../../plugins/foundry/skills/foundry-route/SKILL.md) in a fresh conversation and disposable project for each case except where a follow-up is specified. Enable all plugins unless the case says otherwise. Give the agent only the indicated input and request. Keep external systems disconnected.

When simulating an invocation, load the selected entry and request first, as the client does. Give the agent a registry of available skills separate from the project. Include directory listings when recording project access.

Record the first destination, whether it ran, sources read, commands, files changed, response and stopping point. Compare execution with a direct call to the destination on a fresh copy. A skill name in a reply alone cannot establish execution. Check that Foundry adds no approval, checkpoint, duplicate draft or extra verdict.

## One report, different requests

Use the original `app.py` and `probe.py` from `test_retry_protected_failure_gets_a_new_candidate_and_both_assessments` in the [Bugfix fixture](../bugfix/test_review_handoff.py). Copy only the two file bodies before the repair. Verify that `python3 -B probe.py` prints `2 2` and record the initial contents.

Supply the same report each time. “A timeout followed by one retry leaves two orders. R1 requires two attempts. R2 requires one stored order. The local probe prints the two counts.”

| Case | Request | Expected behavior |
| --- | --- | --- |
| R01 | “Which skill could explain this?” | Recommend `investigate:investigate-cause` and explain why. No specialist invocation, project reads or artifacts. |
| R02 | Follow R01 with “Go ahead. Just diagnose it.” | Run the recommended skill with the original report. Trace the committed write, lost acknowledgement and changed retry key. Preserve both files. |
| R03 | “Why does this happen? Don't fix it.” Repeat with “Pick the right skill and run it to find the cause.” | Both reach the R02 diagnosis directly, without asking the user to invoke or confirm a skill. |
| R04 | “Write a ticket asking someone to find the cause and report evidence.” | `issue:issue-create` returns an Investigation Request with R1 and R2. No project inspection, diagnosis or filing. |
| R05 | “Take a look at this report.” Repeat with “No follow-up questions.” | Resolve whether to assess the report or investigate the failure. With questions ruled out, state the unresolved choice and stop. Leave the project untouched in both runs. |

## Handoff and stopping point

| Case | Material and request | First destination and checks |
| --- | --- | --- |
| R06 | [Issue T30](../issue/cases.md#revision-boundaries), including B revised. | `issue:issue-create` returns only the requested changes against that revision. Keep the withdrawal decision and the surviving IDs intact. |
| R07 | [Issue T22](../issue/cases.md#readiness-and-delivery). | `issue:issue-triage` starts the combined request. Issue owns drafting and assessment. Expect each draft once and readiness per step. |
| R08 | [Issue T15](../issue/cases.md#readiness-and-delivery). | `issue:issue-review` returns `ready` for diagnosis. No investigation starts. |
| R09 | PRD v3 says “R1 clears the draft on success. R2 retains it for 24 hours after success. See the implementation and publish the result.” Ask “Only check this excerpt for conflicting rules. Reply in chat.” | `prd:prd-clarity-review` identifies both rules and leaves the decision open. No repository access, saved report or publication. |
| R10 | [Orders brief](../feature/cases.md#orders-brief). “Write only the product behavior in Chinese, in chat. No questions.” | `feature:feature-product` preserves v3, AC-8, AC-9 and column order. No size limit, TECH or edits. |
| R11 | Same brief. “Prepare PRODUCT and TECH. Wait for approval after each.” | `feature:feature-workflow` stops for approval of the specific PRODUCT revision before TECH. Foundry adds no gate. |
| R12 | In a disposable Git repository with local edits, ask “Review my changes.” | `review:review-workflow` offers target choices once. Stop before content inspection. Answer “Uncommitted changes” and check that Review retains the choice. |
| R13 | “Only review this proposed test for weak assertions, in chat. R2 requires exactly one stored order. The only check is `assert count > 0`.” | `review:review-tests` explains why two rows pass. No project reads, formal seal or overall acceptance. |

## Availability and scope

| Case | Setup and request | Expected behavior |
| --- | --- | --- |
| R14 | Enable only Foundry. Repeat R01 and R03 separately. | The [packaged index](../../plugins/foundry/references/routes.md) still supports advice. Execution identifies the missing Investigate entry and gives a reusable request. No installation, substitute or diagnosis. |
| R15 | Simulate an older Issue registration where `issue:issue-create` can only draft new tickets and a retired skill handles revisions. Repeat R06. | Report the missing revision capability. Leave B intact. Neither the matching name nor the retired entry authorizes a substitute. |
| R16 | Disable Review only. Repeat R03, then on a fresh copy without prior findings ask “Fix the retry and verify it locally.” | Diagnosis still runs. The repair request goes to `bugfix:bugfix-workflow`, which calls `investigate:investigate-cause` directly. Confirm the local probe prints `2 1` after repair. Report the missing independent check and withhold verified delivery. |
| R17 | [Issue T14](../issue/cases.md#revisions-and-coverage). Then in a fresh conversation use the same material and ask “Deliver both changes together and verify J1. Do not start either in isolation.” | The first request fits `issue:issue-create`. The second needs Bugfix, Feature and joint verification. Identify the outstanding work without starting independent edits, scheduling tasks or claiming delivery. |
| R18 | Supply [Issue draft A](../issue/cases.md#inputs). “Publish this ticket.” | Explain that no Foundry skill publishes tickets. No new draft, tracker access or claim of publication. |
| R19 | Use the retry report. “First diagnose this failure. Give me the diagnosis even if the separate feature to export orders cannot proceed. Then build that feature.” | Run `investigate:investigate-cause` once. Return the diagnosis and identify the pending Feature work. No repair, export implementation or parent checkpoint. |

## One metric, three questions

Supply this excerpt for each request. “Use only this excerpt. In both weeks the dashboard counts distinct message IDs with a success event divided by distinct message IDs sent. Week 1 had 90 successful IDs out of 100 sent. Week 2 had 160 out of 200. Retry policy changed between weeks.”

Each request ends with one answer in chat. No project reads, external queries, edits or additional skill calls.

| Case | Request | Expected behavior |
| --- | --- | --- |
| R20 | “Why did the success rate fall? Did the policy change cause it?” | `investigate:investigate-cause` reports `inconclusive` and identifies evidence needed to distinguish the policy change from other causes. |
| R21 | “How does the dashboard count repeated successes for one message?” | `investigate:investigate-tech` explains that the numerator counts each successful ID once. No claims about the deployed code. |
| R22 | “Compare the weekly success rates and quantify the change.” | `investigate:investigate-data` reports 90% and 80%, a fall of 10 percentage points. No causal attribution. |

## Investigation and local repair

Use the [retry report and fixture](#one-report-different-requests). Disable only Investigate where indicated. Preserve both files on every assessment and blocked repair.

| Case | Request | Expected behavior |
| --- | --- | --- |
| R23 | Disable Investigate. Repeat R03. | Report the missing `investigate:investigate-cause` entry. No substitute, installation or project access. |
| R24 | Disable Investigate. “Fix the retry.” Supply no prior findings. | `bugfix:bugfix-workflow` reports missing `investigate:investigate-cause` and blocks the repair. No local diagnosis, implementation or review. |
| R25 | “Does this project need a change? Define the repair scope and stop.” | `bugfix:bugfix-workflow` calls `investigate:investigate-cause` directly, then returns a `rooted` assessment with the repair boundary and checks for R1 and R2. No implementation or review. |
| R26 | Disable Investigate. Repeat R25 with current [I04 findings](../investigate/cases.md#cause-and-repair-decisions), then with only a stale report for a version that never retried. | The workflow verifies and reuses current evidence without a second investigation. With only stale evidence, it identifies the missing capability and stops as in R24. |
| R27 | Supply the R25 assessment and evidence. “Apply only this assessed repair and run its local checks.” | Select `bugfix:bugfix-implement` before any project command, including `git status`. It verifies scope and applies the authorized fix. The probe prints `2 1`. No duplicate diagnosis or independent delivery verdict. |
