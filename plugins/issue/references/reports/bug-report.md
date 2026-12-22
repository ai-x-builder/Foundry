# Bug Report

Use the [Bug Report template](../templates/bug-report.md) for a deviation from promised or previously working behavior. Name the symptom in the title. Use Why for the impact on users. Keep possible causes in Additional notes and label them as hypotheses.

## What to capture

- **Failure.** Describe the affected user or operation, trigger, expected result and actual result. Give the basis for the expectation, such as a prior version or documented rule.
- **Evidence.** Include available steps, input, environment, version, frequency and observed impact. Attribute reported results. If reproduction is intermittent, give the known conditions and a useful lead without inventing a reliable sequence.
- **Repair boundary.** State which behavior to restore and what must keep working. Leave the repair method open unless the user requires one.
- **Acceptance.** Describe how to replay the failure and observe recovery. Include a nearby comparison when needed to detect an overbroad fix. Keep unconfirmed thresholds open.

## Readiness

The default [readiness check](../issue-contract.md#readiness-for-a-specific-step) is whether diagnosis can begin. Look for a recognizable symptom, an expectation and a way to start checking the difference. A specific error, trace or repeatable input may be enough. A known root cause is unnecessary. A missing tolerance might affect final acceptance while diagnosis can proceed.

## Example

Support supplied the measurements below. The product owner separately confirmed the time limit and the requirement to preserve the file format.

```markdown
# CSV export slows from about 5 to 30 seconds for 10,000 orders in 2.4

**Type** Bug Report

## Problem

Support reports that exporting 10,000 orders takes about 30 seconds in 2.4,
up from about 5 seconds in 2.3.

## Why

Operations staff wait for the export to finish before returning to the order
list. The reported slowdown adds about 25 seconds to that wait.

## Desired outcome

Restore the previous export speed for this workload.

## Acceptance

- [ ] Each of three consecutive exports on the same setup finishes within 8 seconds.
- [ ] The exported fields and column order match the 2.3 file.

## Evidence

### Reproduction steps

1. Select the same 10,000 orders in each version.
2. Select Export CSV and time the wait until the file is ready to download.
3. Compare the elapsed times. Support measured about 5 seconds in 2.3 and 30 in 2.4.

### Environment

Versions 2.3 and 2.4 on the same machine with the same dataset.

### Logs

No logs were supplied. The timings come from support's comparison.

## Constraints and related work

Preserve the CSV fields and column order used in 2.3.

## Additional notes

The product owner confirmed the 8-second limit for each of three runs.
```
