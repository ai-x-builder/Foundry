# Review Request

Use the [Review Request template](../templates/review-request.md) to commission an assessment of an existing change, design, document or other artifact. Identify the work and the judgment the reviewer should make. Leave the verdict to the reviewer.

## What to capture

- **Target.** Identify the artifact, revision and comparison baseline where relevant. Record a missing target or version as a gap. A link alone does not establish that the content was inspected.
- **Objective.** Specify the decision, areas of concern and exclusions. A quality review can focus on stated risks. An acceptance review needs the original requirements and applicable approved changes.
- **Basis.** Identify the criteria, relevant scenarios, evidence available and limits on what the reviewer may inspect. Separate suspected risks from confirmed findings.
- **Completion.** Request a conclusion and supporting evidence for each focus area. Ask for the consequences of any findings and identify checks that could not run. A negative or inconclusive assessment can satisfy the request.

## Readiness

The default [readiness check](../issue-contract.md#readiness-for-a-specific-step) is whether the review can start. Confirm that the intended reviewer can identify and obtain the target and has a basis for the requested judgment. If several revisions could apply, clarify which one to review. A known access restriction with no equivalent copy blocks inspection. Checking the issue's readiness leaves the artifact unevaluated.

## Example

The requester identified a patch and supplied an approved performance target and a reference file. The reviewer still needs to check both criteria.

```markdown
# Assess the export optimization for speed and CSV compatibility

**Type** Review Request

## Target and objective

Review revision 3 of the supplied export patch. Determine whether it meets
the approved performance target without changing the CSV layout.

## Focus areas

- Export speed across repeated runs.
- Compatibility with existing consumers that rely on column order.

## Review criteria

- Each of three consecutive runs must finish within 8 seconds.
- The fields and their order must match the supplied 2.3 CSV.

## Scope and constraints

Limit the review to CSV export. Use the same machine and 10,000-order
dataset as the support comparison.
Time each run from selecting Export CSV until the file is ready to download.

## Deliverables

- [ ] Report the timings for each run and a conclusion against the limit.
- [ ] State whether the CSV layout matches, cite the comparison and explain
      how any differences would affect consumers.
- [ ] Identify unverified criteria and the evidence needed to resolve them.
```
