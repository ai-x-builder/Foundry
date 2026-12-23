---
name: feature-implement
description: "Implement one authorized feature or a scoped correction from matching product behavior and technical instructions. Edit the local target, update tests and self-check the result. Use for implementation alone or an assigned step."
---

# Implement and self-check one change

Read the [shared handoff](../../references/handoff.md), original request, current product requirements, technical design and project instructions. Confirm that the plan maps the current behavior IDs and any required approvals apply. Standalone work may use equivalent complete instructions. A specification-only request stops before edits. Respect the assigned scope and endpoint.

## Establish the starting point

Check the exact branch, revision, existing staged, unstaged and untracked changes and actual callers. Preserve recoverable working contents, staged versions and absent paths before changing them. Keep these private outside the project. A digest only detects drift. Do not reset, stage, discard or overwrite the user's work. Preserve an overlapping edit if safe separation is uncertain.

On continuation recover the actual prior diff, authors, completed steps, remaining work and decisions. In a repair read the full prior findings, verifier's observations, simplification decisions, objections and retest conditions. In a coordinated run wait for the coordinator's current edit assignment. Never open a competing task, consume a second repair attempt or edit during frozen checks.

## Make one verifiable step at a time

- Find the smallest change that serves an assigned behavior. Reuse existing conventions and components. Where possible, first demonstrate the missing behavior on the starting state or add a regression assertion that would catch it.
- Change only the necessary code, configuration, tests and requested project documentation. For UI use the exact [design reference](../../references/design.md) before editing each surface and exercise the affected interaction. Preserve the other assigned requirements while changing shared code.
- Run a focused check through the relevant path after each step. If a self-check fails, distinguish a new failure from an inherited one with a comparable baseline. Fix problems introduced within the agreed approach and rerun. Finish with applicable builds, static checks, tests and cumulative regression checks. State exactly what could not run.
- Apply accepted simplifications, then repeat the affected checks. For each correction, address the evidenced cause across the affected paths. Do not weaken a test, hide an error or change the expected behavior to obtain a pass.
- If a key assumption fails, preserve the current work. Return the counterexample, affected IDs, actual changes and the smallest decision needed. Identify whether the product behavior or only the technical plan is affected. Leave unrelated failures, new scope and unresolved ownership to the caller.

## Return the implementation

Report the actual writer of every edit, including partial steps. Give the cumulative change from the original start and the delta for this round. Include additions, deletions, both ends of renames and dependencies that affect verification. Provide an ID-to-location mapping, executed commands, environment, results, unresolved checks, departures from the plan and the next step. On a repair identify each prior issue's disposition and retest under its original ID.

On interruption, mark untested edits and where to resume. A successful self-check establishes readiness for independent assessment only. Standalone work ends with the local edits and report. Do not assign yourself independent acceptance.
