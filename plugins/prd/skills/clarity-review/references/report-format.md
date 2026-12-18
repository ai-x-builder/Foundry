# Clarity report format

For a standalone review, deliver Markdown in the reply or use `clarity-report.md` if the user requests a file. In a combined review use the supplied directory, filename, review ID, language, and summary template. The clarity report contains the final assessment, with no separate preliminary draft.

## Language and labels

Write headings, tables, summaries, issue cards, source notes, and the delivery message in the same language. Keep direct quotations in their original language and preserve links, filenames, B/C/E IDs, technical literals, and material IDs. Use the corresponding column below for English or Chinese. For another requested language, use consistent local equivalents.

| English | Chinese |
|---|---|
| Requirements clarity | 需求清晰度 |
| Core feature | 核心功能点 |
| Blocker / Blockers | 阻塞项 |
| Needs clarification | 待澄清项 |
| Completed | 已完成 |
| Completed for the verifiable scope | 已完成可判断部分 |
| Incomplete | 未完成 |
| Unverified | 未核实 |
| Covered | 已覆盖 |
| Partially covered | 部分覆盖 |
| Missing | 缺失 |
| Unable to verify | 无法核验 |
| Interim handling | 临时处理 |
| Provisional interpretation | 临时理解 |
| Assumption | 假设 |
| No safe assumption | 无法安全假设 |

## Report order

1. **Title and summary.** Put the review status, number of core features reviewed, and blocker and clarification counts immediately below the title. If any verification is limited, name the inaccessible source, affected scope, and conditions for resuming beside the summary. If the review is incomplete, give the source and scope, mark counts unverified, and explain only why the review could not finish and how to resume. Do not issue a product conclusion.
2. **Source and scope.** Identify the PRD, version or access time, and review scope. Include the review ID when provided. If evidence was used, changed, or sought, briefly record the revision identifier, baseline, original sources, purposes, what was accepted or excluded, and why. Keep recommendations, references, and observations here, including observation scope and limitations. Link available reports. Exclude withdrawn or invalid links.
3. **One-sentence finding.** Summarize how well the PRD identifies and describes features and covers boundaries and exceptions. Mention only the highest severity or main type of gap. With no issues after full verification, “No obvious issues found” suffices. With limited verification, qualify that statement as “No issues found within the verified scope” and identify any unresolved scope.
4. **Core feature coverage overview.** List every core feature, coverage status, short PRD location, and related issue IDs. Use “—” when there are none. Distinguish verified and inaccessible portions of the same feature. State the number of wholly unverifiable features separately. When P1 evidence confirms retained behavior without a remaining decision, add a brief citation here.
5. **Issue index and details.** Include these only for confirmed issues. Sort blockers first, then items needing clarification. Prefer PRD order within each level. Omit empty groups.

## Present each decision once

Use an index of at most four columns for severity, ID, core feature, and decision needed. Summarize the decision in a short phrase. Keep all reasoning and impact on the issue card.

Use the heading `ID | Severity | Core feature` for one vertical card per independent decision. Name all affected features when a single decision spans several. Use these fields in order.

1. **Requirement location** — Give a section heading, table row, page, block link, or short passage. Link to the source where possible.
2. **Business decision** — Ask one direct question before the evidence. Include options such as A and B only when the text supports multiple reasonable readings. Without that support, ask the question alone.
3. **Current evidence** — Cite facts establishing applicability and the ambiguity or omission. For conflicts, cite both sides and show their different behavior. Aim for 2–4 distinct, necessary facts. If using reported P1 code evidence, separate current requirements from existing behavior. Attribute the latter to the attached report and identify the E ID or entry, outcome, subject, and conditions.
4. **Reason for severity** — State in one affirmative sentence why this gap warrants this level. Avoid repeating the evidence or justifying a category by ruling out another.
5. **Material impact** — Describe what changes for users, business rules, or data definitions in a short paragraph or up to three short points for distinct effects.
6. **Interim handling** — For B, state what cannot proceed or be determined until the named decision is made. For C, give the single interim approach selected under the skill's C rules and explain its basis or risk.
7. **Suggested additions to the PRD** — Identify 1–3 rules, states, scope definitions, or criteria needed to close the gap. Exclude technical solutions. If more independent decisions are needed, split the card.

Preserve necessary evidence even when it exceeds the suggested lengths. For three or fewer issues, combine the index and cards in a compact three- or four-column table only if all required information fits in short sentences. Otherwise keep the cards. Use IDs and short topics for cross-references instead of repeating the evidence, conclusions, and suggested additions.

## Optional views and final checks

- Only when requested, index unclear feature descriptions and gaps in boundaries or exceptions by category, ID, and short topic. The same ID may appear in several categories.
- For an explicitly requested meeting agenda, action list, or confirmation checklist, provide the direct questions with IDs. Merge questions a single answer resolves and cite all relevant IDs.
- Before delivery, check each issue for positive scope evidence, a specific ambiguity or omission, a material difference, and a remaining business decision. Remove unsupported issues and reconcile coverage links and counts. Use distinct B/C IDs for totals. E IDs and access limitations do not count as issues.
