# Investigate plugin

## Overview

Investigate explains why something happened, traces how a system works or measures a change. Each skill works independently and returns [findings, evidence and open questions](references/report.md) in chat. You can also request a saved report.

## Requirement

Give the question and the [sources Investigate may use](references/evidence.md). A single investigation can combine code, logs and data. No other plugin is required.

- **Causes.** Describe the trigger, what you expected and what happened. Include any hypothesis you want to test.
- **Systems.** Identify the version, platform and constraints that matter. You can trace current behavior, compare implementations or check whether a proposal is feasible.
- **Data.** Specify the metric, time range, population and authorized fields. Prefer aggregated or redacted inputs. Save sensitive findings in a private location.

## Feature

Suppose a dashboard counts each message ID once. Last week 90 of 100 messages succeeded. This week 160 of 200 succeeded. The retry policy changed between weeks.

| Skill | Example request | Result |
| --- | --- | --- |
| [`$investigate:investigate-cause`](skills/investigate-cause/SKILL.md) | Did the retry change cause the drop? | `inconclusive`. The totals alone cannot isolate the policy effect. Compare similar traffic with and without the change. |
| [`$investigate:investigate-tech`](skills/investigate-tech/SKILL.md) | How does the dashboard count two successes for one message? | The stated rule counts the ID once. Verifying the deployed query requires another source. |
| [`$investigate:investigate-data`](skills/investigate-data/SKILL.md) | How much did the success rate change? | The rate fell from 90% to 80%, a drop of 10 percentage points, even though more messages succeeded. |

### Try a comparison

This example needs only the supplied numbers.

```text
$investigate:investigate-data Use only this excerpt. Our dashboard divides
distinct message IDs with a success event by distinct message IDs sent.
Last week 90 of 100 succeeded. This week 160 of 200 succeeded.
We changed the retry policy between weeks. Compare the success rates.
```

### Use the findings

A [cause investigation](skills/investigate-cause/SKILL.md#state-what-the-evidence-establishes) identifies the claim it confirms, refutes or leaves open. An upstream failure can be `confirmed` even when the client behaved correctly. Ruling out one hypothesis can leave the actual cause unknown.

Give the findings to [Bugfix](../bugfix/README.md#feature) to decide whether your project needs a repair. To draft an investigation request for someone else, use [Issue](../issue/README.md#feature) and describe the evidence you want back.
