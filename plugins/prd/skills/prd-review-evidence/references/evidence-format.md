# PRD review evidence report format

Use `evidence-report.md` by default. Do not assign B/C IDs. Organize the report by requested outcome. Avoid repeating the same material in the summary, table, and appendix.

## Report language

Render the templates and all labels in the chosen delivery language. In Chinese reports use the corresponding terms from this table. Retain the original text of quoted evidence.

| English | Chinese |
|---|---|
| PRD review evidence · Code verification status · Runtime observations | 需求评审取证 · 代码核验状态 · 运行观测 |
| Verified · Partially verified · Unable to verify | 已核验 · 部分核验 · 无法核验 |
| P1 Code · Evidence | P1 代码 · 依据 |
| P2 Knowledge base · Recommendation | P2 知识库 · 建议 |
| P3 Documents or agreements · Reference | P3 文档或约定 · 参考 |
| Consistent · Differences found · Cannot compare yet | 一致 · 存在差异 · 暂无法比较 |

## IDs and statuses

- **Identify the question first.** Each E ID tracks one independently answerable question about a specific outcome. Put the answer and its evidentiary limits in the findings column. Use separate rows under the same E ID for different subjects, versions, or conditions. Each row must have one ID, one outcome, and one code verification status where applicable. Put intermediate steps used only to support the reasoning under “Findings and limitations”. Reuse the same ID across sources, tables, and citations.
- **Submission only.** Once the code confirms the call, mark “Request submission” as Verified. If the user did not ask about saving the data, at most note that the evidence ends at the request.
- **Database write only.** If the code proves only request submission, mark the database write as Partially verified. Do not write “Submission verified, database write unverified” in one cell.
- **Both submission and database write.** Use E1 and E2, each with its own status. If the user also asks whether a specific record was actually saved to the database, record that runtime observation under E3.
- **Multiple sources for one outcome.** Distinguish “P1 Code · Evidence,” “P2 Knowledge base · Recommendation,” and “P3 Documents or agreements · Reference” in the same row. Move details to the citations as needed. Recommendations and references get no separate code status. Searching a path alone does not establish code evidence.

| Code verification status | When to use it |
|---|---|
| Verified | The actual code for the matching version establishes the requested outcome under the stated conditions. |
| Partially verified | The code establishes only some steps toward the outcome. Identify the last verified step and the missing link. |
| Unable to verify | No applicable code evidence is available. Explain whether the version differs, sources are restricted, source code was unavailable, the search found no match, or only recommendations or references were available. |

Use only these three code statuses in the selected language. For runtime observations alone or entirely new requirements, omit the status column or use “—” for inapplicable rows in a mixed table. If the question concerns an existing implementation and only a manual is available, still write “Unable to verify.” If there is no valid source, describe the limitation. Never invent a citation. Missing runtime records do not affect facts already established by code.

## Choose the report length

Prioritize the user's explicit format and delivery requirements. Decide whether to expand the report based on how clearly a single table can present outcomes and conditions. The number of E IDs alone should not determine length. Both formats apply the same evidence standards and may be cited in subsequent reviews.

### Brief report

Use this format for a single question or a few independent items with clear conditions. Include only a one-sentence conclusion, one table, and the minimum necessary citations. Put the scope, version, reasons for using lower tiers, and limits on verification in the relevant row or citation. Keep only applicable columns. Include runtime observations and their scope only when the user asks about actual outcomes.

```markdown
# PRD review evidence · {Topic}

{Summarize the most important outcome and the limits of its applicability in one sentence.}

| ID and outcome to verify | Source and purpose | Code verification status | Findings and limitations |
|---|---|---|---|
| E1 · {Subject, conditions, requested outcome} | {Source category and purpose} | {Single status} | {What the evidence establishes and any relevant gaps} |

**Sources** — {Requirement or user question, baseline, time of investigation, locations of the original text and evidence, and minimum conditions for any further verification}
```

### Detailed report

Use this format when one table cannot clearly convey cross-system handoffs, branching differences, conflicting materials, version changes, or multiple outcomes. Select sections in the order below and omit those that add no distinct information.

1. **Business findings and scope.** Start with how far the existing behavior can be reused and what remains uncertain. Identify the PRD version or user question, subject, scenario, baseline, time of investigation, and source restrictions.
2. **Verification by outcome.** Use the brief report table, adding conditions and scope of reuse as needed. Alternatively, write a short paragraph per E ID that identifies the requested outcome, how each source is used, a single code status, and the finding. If multiple systems contribute to one outcome, trace the handoffs in the evidence.
3. **Runtime observations.** When the [conditions for observations](observations.md) are met, give the scope of the records, actual outcome, and limitations. Skip anything already documented separately in the relevant entry.
4. **Outcome comparison.** Include this section only when the user needs a comparison and it adds information. Match the subjects or versions on the same input, branch, and outcome. Use “Consistent” or “Differences found” for implementations only when code evidence exists for each side. Retain subjects with missing evidence and mark them “Cannot compare yet.” Keep findings within their verified scope. When comparing actual records, specify the observation scope separately.
5. **Verification limits.** Consolidate gaps shared across entries, the minimum conditions for further verification, and the related IDs. Omit this section if the rows already make those points clear.
6. **Evidence appendix.** Index sources, conditions, and versions by E ID. Include only the information needed to trace the evidence. Combine shared citations where useful, keeping the outcome for each item clear.

## Citations and follow-up work

- Every report must identify the original question, source, applicable version or access time, and locations needed to find the material again. Include direct links when available. Omit local machine paths from shared copies.
- For P1, record the source of the actual implementation, evidence identifying its revision, conditions under which it applies, and the symbols, files, and line numbers that determine the outcome. Include the repository, branch, commit, and relevant local changes when applicable. For P2 and P3, provide the knowledge base or document name, section, link or path, update time or revision, access time, and reason for using a lower tier. State when a date is unknown.
- When resuming, match the original verification question in the legacy `code-evidence.md` or current report by the relevant passage, subject, conditions and outcome being investigated. Keep its E ID even if the answer, available evidence, or status changes. Re-evaluate each row and explain what changed. Matching IDs alone never carry a previous finding forward.
- Give a newly asked independent question its own unused ID after the previous maximum. If a legacy ID combines several items, retain it for the original main question only when you can identify that question unambiguously. Assign the others new IDs after the highest number in the previous report. If the main question is unclear, give every item a new ID, map the old ID to each new outcome, and retain the old ID only as a historical index. Never reassign withdrawn or invalid IDs to other questions.
- Before delivery, check IDs, statuses, citations, and links row by row. One E ID cannot answer two questions. Remove repeated passages. Confirm that the brief report retains the applicable conditions, runtime observations have left the code statuses unchanged, and recommendations or references are never presented as facts.
