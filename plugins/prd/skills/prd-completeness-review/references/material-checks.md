# Material review rules

Gather evidence within the scope of the current PRD review. Accept equivalent content in headings, sections, tables, and explicit references. Give precedence to industry, project, or team standards the user specifies.

## Required items

Check all four items for every PRD and record a finding for each in the report.

| ID | Material | Minimum evidence |
|---|---|---|
| `background-goal` | Background and goals | The background, current situation, pain points, goals, or overview identify the product problem to solve and the goal for this release. |
| `expected-impact` | Expected impact | The PRD describes the intended benefit or improvement for this release or explains why measurement is unnecessary. If it lists only the target audience, rollout scope, or experiment groups, ask for the expected improvement. |
| `feature-scope` | Release scope | A feature list, description of whom or what the changes apply to, or overview clearly identifies the scope of this release. |
| `feature-description` | Core feature descriptions | The PRD provides text, a flow, or a verifiable authoritative description of the features in this release. The clarity review assesses how clearly each feature is explained. |

## Optional items

Include only materials relevant to this release. Skip an item if the applicable standard accepts a “Not applicable” declaration and the PRD is consistent with that declaration. If the PRD specifies reuse of existing functionality, still use the table below to determine which checks apply.

| ID | Material | When it applies and what to include |
|---|---|---|
| `compliance` | Compliance review materials | For compliance, security review, or privacy requirements, include the relevant review materials, a verifiable reference, or an explanation of how the requirements are addressed. |
| `figma` | Design materials | Check new or changed screens, layouts, interactions, or visible states. If every design check is skipped, omit this row from the table and counts. A statement that the existing interface stays unchanged does not trigger a design check. |
| `metric-data` | Data for business metrics | When the PRD explicitly calls for a measure, check the [basis for calculating it](#business-metrics). A qualitative benefit alone does not trigger this check. |
| `tracking` | Event tracking | When adding, changing, or reusing event tracking, describe what is recorded, when it is reported, and which parameters apply to this release. |
| `experiment` | Experiments | When adding, adjusting, or reusing an experiment, or when user behavior depends on assignment to a specific group, describe the experiment, its groups, and the behavior in each group. |

## Additional guidance

### Designs

Apply the [design review rules](design-mapping.md) to each change. Skip design inspection for logic-only changes and for copy-only changes where the location and replacement text are clear and presentation and actions remain unchanged. When a design check applies, cite the PRD's description of any reused components and interactions. Only new or changed parts need corresponding visuals. If a PRD covers several kinds of changes, one change requiring a design does not justify requesting visuals for the entire PRD.

### Business metrics

Work backwards from each measure and required breakdown to the events, business records or datasets described in scope. Check whether the same documented observations could represent different answers. Accept existing data, including aggregates, when the documented definition, level of detail and coverage meet the requirements. Do not require new tracking, raw fields or a particular implementation.

| What the PRD asks to measure | What the data description must establish when applicable |
|---|---|
| Result and unit | Which record distinguishes the required outcome from failure or an unfinished attempt, and which user, order, content item or session it belongs to. A click, request, redirect or saved draft alone proves only that step. |
| Rate or ratio | What the numerator and denominator each represent, including eligibility, exclusions, population and period. Check how to obtain each value only if needed to calculate the result, regroup the data or report that value separately. For a conversion rate, check that the conversions belong to the eligible group. Counts and totals, including amounts, need no denominator. |
| Source or path | How to distinguish the required entry points, paths or scenarios. If several records are needed, identify which fields or documented relationships link the result to the relevant action. The same user can save one task and complete another directly. |
| Repeats and timing | How to recognize the same unit across retries and multiple successes, count it as specified, and place outcomes in the reporting period and any conversion window. |

For each metric, cite the requirement and the data description. Say which results can be calculated, which cannot be distinguished and the smallest missing fact that would settle each gap. A total may be supported even when a breakdown is not. If only an inaccessible reference could settle a question, name the scope and the readable description needed to resume. Never infer that the data does not exist.

When the counting rule is undecided, state what depends on it and assess only the settled requirements. Leave the decision to clarity. A material issue requires missing evidence that would still be needed regardless of that choice. Keep all metrics under one `metric-data` ID and reuse an issue ID across metrics or tracking when one addition resolves the gap.

### Event tracking

Check whether the PRD or tracking specification identifies the event or page, when data is reported, and which parameters apply to this release. For changes or reuse, check what stays the same and what changes. A mention of metrics to monitor or existing data to use does not by itself establish that the release reuses event tracking.

### Experiments

Check whether the PRD or experiment plan describes what this release compares, which groups participate, and what users in each group will see or be able to do. A discussion of experiment methodology alone does not trigger this check if the release neither runs nor reuses an experiment.

### Assessing event tracking and experiment materials

Base the assessment on descriptions in the text, tables, and explicit references. Platform IDs, links, and screenshots are optional. An identifier alone cannot replace the description. If a required description appears only in an inaccessible reference, identify the specific material you could not verify. Platform access, progress on creating events or experiments, and activation status have no bearing on material status, issue counts, or review completion.
