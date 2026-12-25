# Feature plugin

## Overview

Feature helps you define, build and verify one feature in your project. You can stop at a product specification, ask for a technical plan or continue through implementation and independent checks.

## Requirement

- **Specifications.** Describe the outcome you want or share a PRD, issue or [design](references/design.md). Include constraints, existing decisions and anything that must stay unchanged.
- **Implementation.** Provide access to the project and the behavior and technical plan to follow. Feature can prepare both plans as part of the workflow.
- **Verified delivery.** Provide a runnable target, an independent verifier and [Review](../review/README.md#requirement). The workflow's checkpoint tool needs Python 3.9 or later. Repository reviews also require Git.

## Feature

Use the workflow for both specifications together, a complete change or a task you want to resume. Choose an individual skill to stop after that stage.

| Skill | Example request | Result |
| --- | --- | --- |
| [`$feature:feature-workflow`](skills/feature-workflow/SKILL.md) | Implement and verify tap-to-search. Show me the plan before coding. | Local changes, evidence for each requirement and any open issues. |
| [`$feature:feature-product`](skills/feature-product/SKILL.md) | Define what happens when I tap a recent search. | A product specification with behavior, boundaries and open decisions. |
| [`$feature:feature-tech`](skills/feature-tech/SKILL.md) | Map the approved behavior to code and tests. | A technical plan linking each requirement to implementation and checks. |
| [`$feature:feature-implement`](skills/feature-implement/SKILL.md) | Connect the history row to the existing search action and run the tests. | Code changes, test results and unfinished steps. |
| [`$feature:feature-simplify`](skills/feature-simplify/SKILL.md) | Do we need a second copy of the search term? | A read-only assessment of simpler options and how to check them. |
| [`$feature:feature-verify`](skills/feature-verify/SKILL.md) | Run this build and count requests from one tap. | Independent observations, failures and missing evidence. |

## Workflow

```text
$feature:feature-workflow Tapping a recent search should send exactly one
request and show results for that term. Keep manual search working.
Wait for my approval of the technical plan before coding. Verify both paths.
```

1. **Define the behavior.** [PRODUCT.md](skills/feature-product/references/product.md) captures both the new interaction and the existing search behavior to preserve.
2. **Plan the change.** [TECH.md](skills/feature-tech/references/tech.md) maps each requirement to code and a test. In this example the workflow pauses for [approval](references/handoff.md#decisions-and-revisions). A request for specifications alone ends here.
3. **Build and test.** The implementer makes the local change, runs tests and applies accepted simplifications. Existing edits stay separate.
4. **Verify the result.** The [verifier](references/verification.md) counts requests and checks the visible results. [Review](skills/feature-workflow/references/review.md) independently checks quality and acceptance on the same change.

Showing the right results while sending two requests still fails the first requirement. The final report explains what passed, what needs correction and which checks could not run.

### Corrections and resumption

The workflow allows three repair rounds by default. You can set a different limit, including zero. Gathering missing evidence does not consume a repair round. To resume, provide the [private checkpoint](skills/feature-workflow/references/checkpoint.md#start-or-resume) and any new decisions.

Changes stay local unless you authorize a commit, push or publication. See [delivery and recovery](../../docs/workflow.md#delivery-and-recovery) for how Feature preserves work across interruptions.
