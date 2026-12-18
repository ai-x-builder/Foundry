# Completeness report format

## Output

Use the requested delivery language, defaulting to the language of the user’s request. In combined reviews use the language and summary supplied by the coordinator. Use one language for headings, table labels, statuses, summary and reply. Preserve source quotations, identifiers, and filenames. For Chinese output use these equivalents.

| English | Chinese |
|---|---|
| Material completeness · Blockers · Needs clarification | 材料完整性 · 阻塞项 · 待澄清项 |
| Complete · Needs additional material · Unable to verify | 齐备 · 需补充 · 无法核验 |
| Completed · Completed for the verifiable scope · Incomplete · Unverified | 已完成 · 已完成可判断部分 · 未完成 · 未核实 |

For a standalone review, deliver the results directly in Markdown. If the user requests a file, default to `completeness-report.md`. For a combined review, use the supplied directory, filename, review ID, and summary format. In both cases, include the source, version or time of access, and review scope.

Begin with the review status and the counts of blockers and issues needing clarification. Then give the material counts for “Complete,” “Needs additional material,” and “Unable to verify.” These three counts must add up to the number of material items reviewed. Count issues by the independent actions needed to fill the gaps. Do not substitute material counts for issue counts. If verification is limited, add a note beside the summary explaining the impact and what would allow verification to resume. Do this even if only part of one item is affected.

The recommended review table uses five columns labeled “Material ID and requirement”, “Material status”, “Issue ID and severity”, “Source evidence and impact”, and “What to add”. Show items requiring action first and place expected impact immediately after background and goals. Distinguish the quotation from the assessment of impact in the evidence cell.

- For each confirmed gap, quote the shortest decisive passage verbatim in the evidence cell. Cite its section, row, or block and link directly when possible. Include the wording that makes the check applicable if the gap would otherwise be unclear. A paraphrase, heading, or link alone is insufficient.
- For a genuine omission with no passage to quote, identify the applicable rule and the scope searched. Quote any available trigger for the requirement. For inaccessible material, cite only the readable reference and state what access is needed.
- For complete items, give a traceable location. Keep all excerpts in the original language. Check quoted text against the source before delivery.

Before delivery, confirm that each of the four required items has a finding and check each optional item that applies to this release. Use one ID from the rules table per material item and keep all steps for that item together. Findings for event tracking and experiments cover documentation completeness only. Omit platform status and any limits on platform verification. Store any retained verification files in the same directory as the report and add Markdown links to them in the corresponding items.
