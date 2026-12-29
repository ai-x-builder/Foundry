# Internal coverage checks

Use these supporting records only after the user has confirmed the proposed boundaries. Keep each `S1/prd.md` focused on the [product scenario](child-prd.md). Readers should be able to use the child PRD independently of the files below.

## Preserve the baseline

In `checks/requirements.md` identify the original source, version or access time, scope, amendments and the user's actual decision, including any limits on later work. Record the exact [proposal key](planning.md#check-the-proposal) once in backticks, e.g. `proposal@1234567890abcdef`. On resumption preserve the original key of an earlier confirmed plan. Keep the confirmed `decomposition.md` unchanged. Never infer confirmation from the key or generate a decision on the user's behalf.

In source order assign a stable R key to each independently verifiable obligation. Keep the original ID and passage alongside it, including where one ID contains several obligations. Preserve conditions, exclusions, exceptions, shared rules, data and design requirements, experiment differences, priorities and open decisions. Record the specific limits of unreadable references.

## Record the mappings

Use one Markdown table starting with `| ID |` in each supporting file. Put each version key in its own inline code span in the visible text. Comments, code blocks, link definitions and link titles cannot supply records. The table columns below are in order. Localize the other headings and prose. Use positive numeric suffixes, comma-separated ID lists, outer pipes and a separator row. Keep rows together and separate other sections with blank lines.

| File | Columns | Purpose |
| --- | --- | --- |
| `checks/requirements.md` | ID · Source · Obligation | One R row per original requirement with its location. |
| `checks/S1.md` and peers | ID · Section | For each R covered by that child, name the exact second-level heading in its PRD without `##`. Several R rows may point to one section. |
| `checks/joint-checks.md` | ID · Participants · Obligations · Scenario and expected result | One J row per combined check with at least two S IDs and the relevant R IDs. Include project-wide goals here with the outcomes that contribute to them. Omit when none apply. |
| `checks/coverage-matrix.md` | ID · Destinations · Status · Basis | One row per original R with all S and J destinations or `-` when none. Explain what establishes coverage or remains open. |

Escape literal pipes in table cells as `\|`. For a heading such as `## Publish | Retry`, enter `Publish \| Retry` in the Section column. Example mappings for the [publishing PRD](child-prd.md#check-the-document-in-isolation) in `checks/S1.md` follow.

```markdown
| ID | Section |
| --- | --- |
| R1 | From draft to published post |
| R2 | Acceptance examples |
```

## Record Figma matches

When a capability has Figma references, keep one table in `checks/figma/S1.md` or its peer. Use a local F ID per feature, state and target. Repeat an assigned R ID for multiple states and repeat the same node for every applicable requirement. Cite the source, revision or access time and what was seen or remains uncertain. Skip this file for capabilities without Figma references.

```markdown
| ID | Requirement | Feature and state | Target | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | R1 | Picker with current track | https://www.figma.com/design/ExampleKey/Editor?node-id=12-34 | verified | Editor v3, current row checked |
| F2 | R1 | Search with no matches | https://www.figma.com/design/ExampleKey/Editor?node-id=12-56 | verified | Editor v3, query retained |
| F3 | R2 | Replace unavailable track | 21:7 | candidate | Appendix v2, file unknown |
| F4 | R2 | Retry failed submission | - | missing | Editor v3, no retry frame found |
```

- `verified` requires an [inspected node](designs.md#match-figma-nodes) and a plain HTTPS node URL in Target. Put a labeled inline Markdown link to it in the exact section mapped to that R. Use a single `node-id` parameter. The validator compares file or branch and full node ID, treating `12-34` and `12%3A34` as equivalent.
- `candidate` accepts a node URL or a bare ID with its source. Label any candidate shown in the draft as unverified.
- `missing` uses `-` for a needed state without a target. Leave file-level references in the evidence. Omit unrelated controls and logic-only rules.

Record every inline node link in its mapped section, including links in the section heading and list steps. Move node links from the introduction to the step they illustrate.

## Check meaning in both directions

1. Read the original independently of the inventory, including tables, notes and amendments. Match each obligation to the inventory and then to **every** applicable draft or parent check. A missing inventory entry can escape a table check.
2. Read each draft and joint check back against its sources. Verify the cited sections really explain the relevant behavior. Check actors, branches, thresholds, exclusions and the difference between all, any and minimum conditions. Preserve undecided choices as such.
3. Use `covered` only for equivalent meaning across all required destinations. Use `partial` for incomplete transfer, `missing` for no transfer, `drift` for changed intent and `unknown` for insufficient evidence. An explicitly pending choice can be faithfully preserved as pending.
4. Repair errors within agreed boundaries and repeat affected checks. A material change in the proposed split returns to [confirmation](planning.md#confirm-or-revise). Never drop an obligation to clear a discrepancy. Name any unresolved scope and what would settle it. Claim complete coverage only after checking the whole source and every destination.

## Run the checks

Use the [validator](../scripts/validate_coverage.py) from the installed skill in the same run directory. For drafts without review, run only the first command.

```sh
python3 -B "$SKILL_DIR/scripts/validate_coverage.py" "$RUN"
python3 -B "$SKILL_DIR/scripts/validate_coverage.py" "$RUN" --children
python3 -B "$SKILL_DIR/scripts/validate_coverage.py" "$RUN" --reviews
```

1. **After drafting**, check the proposal version, actual PRD headings and both directions of the mapping. The key printed for each child binds its draft, section mapping, inventory, Figma records and the local images embedded using the [design format](designs.md#show-it-in-context). The validator works offline. Reviewers verify the actual linked designs and update the records when a remote revision changes. Include only the current key in backticks, e.g. `S1@1234567890abcdef`, in the supporting information of all three child reports.
2. **After the child reviews**, use `--children` to check each set of reports and obtain the overall key for the current split and reports.
3. **After the overall review**, use `--reviews` to check the earlier records, overall key and final table. Reassess changed inputs before replacing a stale key.

Exit 0 means the records agree structurally. The script cannot establish approval, semantic coverage, actual review work or readiness. Exit 1 flags open coverage or review limits. Exit 2 signals inconsistent or missing records. Repair authoring errors and preserve genuine limitations. If scripts are unavailable, manually compare versions, destinations, sections and reports and disclose the missing check. Never invent keys.
