---
name: bugfix-implement
description: "Implement an authorized fix from a Bugfix repair assessment. Use for the initial repair or to address individual review findings and verify the original failure and regressions."
---

# Fix a confirmed cause

## Verify the assignment

Check the user's source limits before inspecting the project. If only supplied records are permitted, use those records for the assessment and skip all project access, including directory listings and `git status`.

- Read the original request, approved amendments and latest Bugfix assessment. Preserve the original criteria and constraints. Edit only for an authorized repair with a current `rooted` verdict and a confirmed boundary. A cause report alone is insufficient.
- If the assessment is missing or stale, return the gap to the assigning workflow. When invoked directly, ask [`bugfix:bugfix-workflow`](../bugfix-workflow/SKILL.md) for **assessment only** with the existing evidence and source limits. Resume implementation yourself only if the assessment and authorization permit it. For `refuted`, report the evidence and stop. For `inconclusive` or a blocked assessment, report the missing check or decision and stop.
- For repairs, read the previous implementation report and full review. Keep a separate recheck list of every outstanding blocker, including regressions and missing tests. Preserve IDs, sources, categories and recheck conditions. Reproduce or verify each one. For a disputed, already satisfied or out-of-scope item, give the evidence or decision needed and leave resolution to independent review.
- Before editing, verify the target, revision, existing user changes, relevant code, callers and tests. Preserve the actual starting state of touched files, including staged, unstaged and untracked content. Keep the task's original baseline across rounds. Record who makes changes. Check the original failure and the repair list with the smallest useful reproductions. A no-change result requires passing evidence for every criterion, constraint and recheck on this candidate.

## Implement and verify

1. Choose the smallest implementation that removes the cause within the assessed boundary. Reuse existing project logic and test facilities where practical. Preserve user edits, supported inputs, states and caller behavior. Explain material tradeoffs and changes to the plan using current evidence. If the cause fails or the scope must expand, pause editing. Return the new evidence, changes so far and pre-edit state to the coordinator.
2. Capture a repeatable failure before editing when possible and replay it afterward. Prefer a test through the real entry point. If existing tests leave a regression risk uncovered, add a focused test that fails on the original behavior and passes with the fix. When reproduction is unavailable, explain why and show the causal evidence and related path checks. Run applicable project checks.
3. Inspect the final diff against the starting state. Match each requirement and constraint to code, assertions or observed results. Check affected callers and boundaries. Resolve ambiguities that could change the outcome. Correct issues introduced by the patch and rerun affected checks. Verify any claimed pre-existing failure on a comparable baseline. Report environment blockers and the evidence needed to clear them.

## Hand back the result

Identify the baseline, candidate, implementers, changed locations and how the fix breaks the causal chain. Give evidence by criterion, the actual commands and results, remaining checks and the diff. For affected interactions include the environment, steps and observed result, separating unrun checks from executed ones. For each review item report the disposition, retest and any disagreement under its original ID or title. Claim verification only to the extent demonstrated. The independent review remains a separate decision.

Deliver workspace changes and a reply in the user's language by default. If requested, write a report such as `implementation.md` at the specified location. Commit, push, open a pull request or merge only within explicit authorization.
