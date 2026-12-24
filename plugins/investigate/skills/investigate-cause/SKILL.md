---
name: investigate-cause
description: "Explain why an observed outcome occurred or test a proposed cause. Diagnose failures, regressions, CI errors, shifts in metrics or experiment outcomes. Return causal evidence or the missing check. Leave repairs to Bugfix and ticket drafting to Issue."
---

# Investigate a cause

Apply the [evidence guide](../../references/evidence.md) before inspecting the target. Identify the observation to explain and whether the user wants an open diagnosis or a test of a specific claim.

## Trace the cause

1. Establish the expected and actual outcomes, trigger, affected population or inputs, and relevant conditions. Check the premise itself. A reported explanation is a hypothesis until verified.
2. Reproduce the behavior when practical. For a failure, record the environment, command or action and decisive output. When reproduction differs from the reported behavior, compare relevant conditions and test differences that could explain the discrepancy. For a change in a metric, verify comparable definitions, coverage and cohorts before attributing it to a release or intervention.
3. Test competing explanations. Trace each link from the suspected trigger to the result. Try a contrasting case, vary one condition, or compare exposed and unaffected groups while accounting for other differences. Timing or correlation alone cannot establish causation.
4. If a repair has already been attempted, trace the original failure on the actual pre-edit baseline, including existing user changes. Record the candidate separately. If the baseline cannot be recovered and that affects attribution, leave the cause open.

## State what the evidence establishes

Use the [report guide](../../references/report.md). Give the verdict for the causal question first. Name the claim it covers. Report measurements as observations so a verified change in a metric cannot be mistaken for a verified cause.

- `confirmed` — Evidence establishes the causal chain under the stated conditions. Describe its impact and the alternatives ruled out. A cause in another system can be confirmed.
- `refuted` — Evidence disproves the reported premise or the specific causal claim being tested. Give the decisive counterexample or other proof.
- `inconclusive` — A necessary observation is missing or a plausible competing explanation remains. One unsuccessful reproduction establishes only that run's result.

Ruling out one suspect may leave an open diagnosis unresolved. If asked why, keep testing the remaining explanations within scope and report any gap. For a repair assessment, include the original expectations and how to replay each affected path. Leave the local repair decision to the caller. Return evidence only, even when the parent assignment includes a fix.
