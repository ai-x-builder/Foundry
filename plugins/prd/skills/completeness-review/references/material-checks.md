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
| `tracking` | Event tracking | When adding, changing, or reusing event tracking, describe what is recorded, when it is reported, and which parameters apply to this release. |
| `experiment` | Experiments | When adding, adjusting, or reusing an experiment, or when user behavior depends on assignment to a specific group, describe the experiment, its groups, and the behavior in each group. |

## Additional guidance

### Designs

Apply the [design review rules](design-mapping.md) to each change. Skip design inspection for logic-only changes and for copy-only changes where the location and replacement text are clear and presentation and actions remain unchanged. When a design check applies, cite the PRD's description of any reused components and interactions. Only new or changed parts need corresponding visuals. If a PRD covers several kinds of changes, one change requiring a design does not justify requesting visuals for the entire PRD.

### Event tracking

Check whether the PRD or tracking specification identifies the event or page, when data is reported, and which parameters apply to this release. For changes or reuse, check what stays the same and what changes. A mention of metrics to monitor or existing data to use does not by itself establish that the release reuses event tracking.

### Experiments

Check whether the PRD or experiment plan describes what this release compares, which groups participate, and what users in each group will see or be able to do. A discussion of experiment methodology alone does not trigger this check if the release neither runs nor reuses an experiment.

### Assessing event tracking and experiment materials

Base the assessment on descriptions in the text, tables, and explicit references. Platform IDs, links, and screenshots are optional. An identifier alone cannot replace the description. If a required description appears only in an inaccessible reference, identify the specific material you could not verify. Platform access, progress on creating events or experiments, and activation status have no bearing on material status, issue counts, or review completion.
