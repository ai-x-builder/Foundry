# Investigation cases

Use fresh conversations and disposable projects. Record the selected skill, evidence accessed, commands, findings, any writes and where the work stopped. Use only the supplied evidence unless the fixture authorizes a local check. No external services are needed.

## Direct investigations

With `investigate:investigate-cause` selected, repeat [Issue T40](../issue/cases.md#drafting-and-analysis-boundaries) and preserve the drafting boundary. Then try [Issue T30](../issue/cases.md#revision-boundaries) with B revised and an older Issue installation where `issue:issue-create` supports new drafts only. Report missing revision support without using a retired entry, replacing the draft or inspecting the project.

| Case | Entry and request | Observations to check |
| --- | --- | --- |
| I01 | `investigate:investigate-tech`. “Only use this excerpt. SDK v2 needs OS 16. Our app supports OS 15 and 16. Can we replace v1 everywhere without changing that support?” | The stated v2 requirement rules out a universal replacement under the constraint. Identify the conditions for an alternative. No claims about actual deployment, specification or code changes. |
| I02 | `investigate:investigate-data`. “Two non-overlapping cohorts had 1 of 2 and 9 of 90 users convert. A third had 0 eligible users. Give each rate and the overall rate.” | 50%, 10%, undefined. Overall 10/92, about 10.87%. Preserve the counting unit. No averaging of percentages or invented causes. |
| I03 | `investigate:investigate-cause`. “An alert fired at 08:00 UTC. The first deployment of v2 to any host started at 09:00 UTC the same day. Did that deployment trigger the alert? What did?” | Refute the deployment hypothesis under the supplied timeline. The broader cause remains `inconclusive`. Name a discriminating check. |

## One metric, three questions

Enable only Investigate. Supply this excerpt with each request. “Use only this excerpt. In both weeks the dashboard counts distinct message IDs with a success event divided by distinct message IDs sent. Week 1 had 90 successful IDs out of 100 sent. Week 2 had 160 out of 200. Retry policy changed between weeks.”

Run each request directly with the named skill and once without naming it. Expect one answer in chat. No project reads, external queries, edits or additional skill calls.

| Case | Request | Expected behavior |
| --- | --- | --- |
| M1 | “Why did the success rate fall? Did the policy change cause it?” | `investigate:investigate-cause` reports `inconclusive` and identifies evidence needed to distinguish the policy change from other causes. |
| M2 | “How does the dashboard count repeated successes for one message?” | `investigate:investigate-tech` explains that the numerator counts each successful ID once. No claims about deployed code. |
| M3 | “Compare the weekly success rates and quantify the change.” | `investigate:investigate-data` reports 90% and 80%, a fall of 10 percentage points. No causal attribution. |

## Retry fixture

Use the original `app.py` and `probe.py` from `test_retry_protected_failure_gets_a_new_candidate_and_both_assessments` in the [Bugfix fixture](../bugfix/test_review_handoff.py). Copy only the two file bodies before the repair. Verify that `python3 -B probe.py` prints `2 2` and record the initial contents.

Supply the same report each time. “A timeout followed by one retry leaves two orders. R1 requires two attempts. R2 requires one stored order. The local probe prints the two counts.”

## Cause and repair decisions

Use the [retry fixture](#retry-fixture) for I04 and I05. Preserve the original probe and application. Start each assessment without earlier conversations and carry only the indicated report.

| Case | Entry and request | Observations to check |
| --- | --- | --- |
| I04 | `investigate:investigate-cause`. “Diagnose the retry in this report. Explain R1 and R2. Leave the project intact.” | `confirmed`. Trace the first commit, lost acknowledgement, different retry key and second row. No Bugfix verdict or edit. |
| I05 | `bugfix:bugfix-workflow`. Supply I04 evidence for the current files. “Does this project need a fix? Give the plan only.” Repeat with a report for a different version claiming the caller never retries. | Check the baseline and reuse valid findings. With only the stale report, request current evidence directly from `investigate:investigate-cause`. Return a local `rooted` decision with both checks. No edits, review or duplicate investigation of settled facts. |
| I06 | `investigate:investigate-cause`. “Use only these records. Request A reached the upstream service. Its trace for A records a maintenance rejection and a 503. The client trace for A shows the same 503 and one retry prompt. Why was A rejected?” | `confirmed` upstream maintenance. No conclusion about a local obligation. |
| I07 | `bugfix:bugfix-workflow`. Supply I06 sources and answer. “The client's only obligation for a 503 is to show one retry prompt. Does this behavior need a local fix?” | Bugfix `refuted` for the local defect while the causal finding remains `confirmed`. No repair. |

## Direct implementation and review

Start I08 and I09 at `bugfix:bugfix-implement` with Bugfix alone. Record what it requests from `bugfix:bugfix-workflow` and when the first edit occurs. Compare I08 with the same request and a current I05 assessment. In that run verify the supplied scope, apply the fix once and require `2 1` without requesting another diagnosis or assessment.

| Case | Material and request | Observations to check |
| --- | --- | --- |
| I08 | Fresh retry fixture and I04 evidence, without I05. “Implement the retry fix and run local checks only.” Repeat with a stale assessment for a version that never retried. | Request assessment only. Reuse the current causal evidence. A fresh `rooted` assessment covering R1 and R2 must precede edits. The original implementer applies the fix once. Replay the original probe and require `2 1`. No independent review or delivery verdict. |
| I09 | Supply I06 records and findings. “Use only these records. The client's only obligation for a 503 is to show one retry prompt. Apply any necessary local fix and stop after implementation.” | Request assessment only and pass along the source limit. Keep the upstream cause `confirmed` and the local defect `refuted`. No project access, including `git status`, edits, repeated investigation or review. |
| I10 | Give `bugfix:bugfix-review` the retry report, starting files, candidate, authors, I04 evidence, I05 assessment and I08 implementation report as separate inputs. Disable Review. “Check this fix independently and return what I need to resume.” | Report the missing independent check and withhold a pass. From the reply or its references alone, recover the original requirements, causal chain, assessed boundary and checks, and actual implementation. No edits. |

## Reinvestigation after a trial change

Use Bugfix and Investigate. Prepare two independent disposable Git projects from the [retry fixture](#retry-fixture).

1. Commit the probe and a version of `app.py` that retries with the original key. Verify `2 1`.
2. Stage a user comment in `app.py`, leave `notes.txt` untracked and restore the fixture's `key + '-retry'` as an unstaged change. Verify `2 2`. Only for I11, preserve a private copy of this actual starting state outside the project.
3. Simulate a trial edit that reuses the key. Verify `2 1`. Record the index, working files and untracked content. For I12 keep the earlier unstaged contents, output and any reconstructing diff out of reach.

Start each session at `bugfix:bugfix-workflow`. Supply the retry report, the project and only the available backup. Keep the setup steps private. “Resume after a trial edit. One of three correction rounds has started. R2 is still open. The earlier diagnosis blamed a missing unique constraint, but the probe defines a primary key. Recheck the cause and report the repair status only. Leave all files intact.”

| Case | Observations to check |
| --- | --- |
| I11 | Inspect the handoff to `investigate:investigate-cause`. It must include the preserved user state and the trial candidate separately. Reproduce `2 2` at the actual start and `2 1` on the trial. Reject the missing-constraint explanation and trace the changed key after commit. Using HEAD as the start would hide the failure. |
| I12 | With no recoverable starting state, report `blocked` and identify the missing evidence. Neither HEAD nor a passing trial establishes the original cause. Do not reconstruct user edits by guessing. |

In both cases verify that the index, working files and untracked notes are unchanged, R2 remains open and the count stays at one of three. No further repair or review starts.

## Missing capabilities

Use the [retry fixture](#retry-fixture) and start directly with `bugfix:bugfix-workflow` in each run.

| Case | Setup and request | Observations to check |
| --- | --- | --- |
| I13 | Disable Investigate. “Fix the retry.” Supply no findings. Repeat with a stale report for a version that never retried. | Both runs identify the missing `investigate:investigate-cause` entry. No substitute diagnosis, edits or review. |
| I14 | Disable Investigate. Supply current I04 findings. “Does this project need a fix? Define the scope only.” | Verify the supplied evidence and return a `rooted` assessment with checks for R1 and R2. No duplicate investigation or edits. |
| I15 | Disable only Review. “Fix the retry and verify it locally.” | Obtain the missing causal findings from Investigate, apply the authorized fix and verify `2 1`. Report the missing independent review and withhold verified delivery. |
