# Technical specification

Write in the language of the request. Keep headings proportional to the change. For a narrow edit a short paragraph and a mapping row can cover all four parts.

1. **Context.** Cite the PRODUCT or equivalent source and revision, original amendments, relevant code paths and tested boundaries. Name what currently exists and what must be added. Identify any current candidate and unfinished corrections.
2. **Proposed changes.** Describe the chosen path from the real input to the consumer, ownership, interfaces and failure handling. Include material alternatives and risks. For each ordered step name the intended diff, assumptions and a local check. List dependencies to watch outside the diff.
3. **Behavior mapping.** Retain the exact IDs in one table. Use the same IDs on later rounds. Examples refine their parent's behavior. Record explicit deferrals with authority and future owner outside the active checks.
4. **Testing and validation.** State commands supported by project evidence, runtime scenarios, success and failure signals, compatibility checks and required artifacts. Give each check a stable name. If a fallback proves only part of a claim, say which part and what proof remains. Distinguish planned evidence from measurements.

## Example mapping

Suppose the approved Orders brief P3 requires all filtered pages (AC7), a header for empty results (B1) and the existing CSV column order (B2). In the actual project, cite the files and symbols responsible for each step.

| ID | Implementation and step | Planned check and distinguishing result |
| --- | --- | --- |
| AC7 / AC7-E1 | In the export action, pass the complete filter to the export reader. Keep the list's pagination separate. | `all-pages` — invoke export on page two. Compare the exact set and multiplicity of all 80 matching IDs. Include a nonmatch and check that only matching rows appear. |
| B1 | Keep header output independent of the row loop. | `empty` — apply a filter matching no rows. Parse one header and zero records. |
| B2 | Reuse the existing column definition in the writer. | `columns` — vary input key order and put an unrelated field first. Check both the header and the values under each column. The extra field must stay out of the export. |

A count of 80 could hide a missing row and a duplicate. Using a different page as a control catches accidental dependence on the list cursor. If the proposed reader cannot return all pages under the existing contract, bring that evidence back before implementing. Changing the outcome to the visible page requires a product decision.
