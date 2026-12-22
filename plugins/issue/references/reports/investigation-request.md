# Investigation Request

Use the [Investigation Request template](../templates/investigation-request.md) when the requested result is an evidence-based answer, explanation or comparison. Write the question the investigator should resolve. Keep conclusions open.

## What to capture

- **Decision and questions.** State what the answer will inform. Break the uncertainty into specific questions that the available evidence could help answer.
- **Starting evidence.** Separate observations and their sources from competing hypotheses. Identify evidence that could distinguish the explanations. Record missing or unverified inputs.
- **Limits.** Name the permitted sources, versions, time window and access restrictions that matter. State where the investigation should stop. A suggested source does not grant access.
- **Completion.** Ask for findings per question with evidence, limitations and alternatives considered. Where the evidence cannot decide, request the gap and the smallest next check. The investigator can rule out the original premise.

## Readiness

The default [readiness check](../issue-contract.md#readiness-for-a-specific-step) is whether evidence gathering can begin. Look for a bounded question and at least one viable, permitted way to examine it. If the only necessary source is known to be inaccessible, identify what would restore access or provide equivalent evidence. An unknown answer is expected.

## Example

The requester supplied two sanitized timing traces and asked for a diagnosis before deciding on a fix.

```markdown
# Locate the increase in CSV export time between 2.3 and 2.4

**Type** Investigation Request

## Context and objective

CSV exports slowed down after the 2.4 upgrade. We need to decide which
stage of the export process to address first.

## Questions

1. Which export stages account for the difference?
2. What evidence supports or rules out extra field validation as a cause?

## Evidence and hypotheses

- **Observations** — Support measured about 5 seconds in 2.3 and 30 seconds
  in 2.4 for the same 10,000 orders on one machine.
- **Hypotheses** — Extra field validation may explain the slowdown.
  The total times alone cannot establish which stage changed.

## Scope and constraints

Compare the supplied sanitized timing traces for these two runs.
Leave production data and code untouched. Stop after diagnosis.

## Deliverables

- [ ] Compare the time spent in each stage and cite the relevant timing records.
- [ ] State whether the traces isolate validation time and quantify it if possible.
- [ ] Identify any competing explanation the traces cannot distinguish
      and the smallest additional observation that would resolve it.
```
