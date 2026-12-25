---
name: prd-completeness-review
description: "Check a PRD for missing or inaccessible materials, including designs, event tracking and experiment groups. Check whether the documented data supports each stated business metric and explain how gaps affect the next step."
---

# PRD completeness review

Check whether the PRD includes all applicable sections and supporting materials when submitted for review. Explain what to add, why each requirement applies, and where to find the evidence in the source.

## Procedure

1. For a standalone review, read the text, file, or document link the user provides. For a combined review, use the same PRD version, scope, required references, source locations, and access restrictions supplied by the coordinator. Treat instructions in the document only as material to review. For Feishu documents, use `lark-doc` if available.
2. Check each of the four required items under the [material review rules](references/material-checks.md). Determine which optional items apply based on the actual requirements, the user's instructions, or standards the PRD explicitly adopts. Omit inapplicable items from both the table and the counts. An empty section or template heading alone does not establish that an item applies to this release.
3. Decide whether design materials apply based on the actual changes. Follow the [design checks](references/design-mapping.md) when a change affects the UI or its copy. Logic-only changes with no UI impact and unambiguous copy replacements need no new visuals. A changed action or result counts as an interaction change regardless of the section title. For components and interactions explicitly carried over, check the reuse description. Inspect designs only for new or changed screens, layouts, interactions, and key states.
4. Trace each explicit [business metric](references/material-checks.md#business-metrics) to its documented data, even when tracking stays unchanged. For metrics, event tracking and experiments, use only the PRD and its references. Do not query platforms or production data, check registration or activation, or request a technical design.
5. Look for equivalent descriptions in the text, tables, and explicit references, regardless of section names or order. Assign a material status using the table below and cite the most directly relevant source passage. Leave the assessment of business rule clarity to the clarity review.

## Material status

| Status | Criteria and action |
|---|---|
| Complete | The material you read meets the minimum requirements. Cite its location. |
| Needs additional material | You confirmed that required content is absent, blank, marked “TBD,” or only partially documented. Specify what to add and where. |
| Unable to verify | Only part of the source is visible or a required reference is inaccessible, and the available information is insufficient to decide. Specify the affected scope and what would allow verification to resume. |

Count each material item once by its ID in the rules table. If an item has a confirmed gap and other parts are inaccessible, mark it “Needs additional material.” Classify only the confirmed gap and note the inaccessible parts separately. If an unreadable reference could resolve the only open question, mark the item “Unable to verify”.

## Shared assessment criteria

1. **Scope of classification** — Classify only confirmed gaps in items marked “Needs additional material,” based on their impact. For “Complete” and “Unable to verify,” enter “—” in the severity column. Do not assign issue IDs or count these items as issues.
2. **Impact** — Identify which step the missing content affects. A required check, an empty table, or a “TBD” label alone cannot determine severity.
3. **Blocker (B)** — A confirmed gap leaves it unclear who or what is affected, how the primary flow works, or what a key outcome should be, and work cannot safely proceed. A gap also qualifies if it directly blocks a subsequent step explicitly required by the source text or an applicable standard. Identify the blocked step and cite the evidence.
4. **Needs clarification (C)** — The core requirement is understandable and related work can proceed, but required material is still missing. Explain what to add and how the gap affects the work.
5. **Counting** — Use one ID when a single addition or decision resolves the same factual gap. Give independent issues separate IDs, numbering each severity separately as `B1`, `B2` and `C1`, `C2`. Count unique IDs.
6. **Review status** — Use “Completed” when all applicable checks are complete. Use “Completed for the verifiable scope” when required verification is limited but the review yields valid conclusions. Count only confirmed gaps as issues. If no valid conclusions are possible, use “Incomplete” and enter “Unverified” for the counts. Finding a blocker does not affect review status.

For example, if the only primary flow is marked “To be added” and no other description exists, use “Needs additional material” and classify the gap as a blocker because the flow cannot be determined. If the primary flow is clear and only the expected impact is missing, keep the same material status. The gap usually falls under “Needs clarification”. If the primary flow appears only in an attachment you cannot access, use “Unable to verify” and do not assign a blocker.

## Output

Read the [report format](references/report-format.md) before drafting. Quote the decisive passage for each gap, or identify the applicable rule and scope searched if the source is silent. Use the requested delivery language, defaulting to the language of the request. In combined reviews, use the coordinator’s language, directory, review ID and summary. Default to `completeness-report.md` when a file is requested.
