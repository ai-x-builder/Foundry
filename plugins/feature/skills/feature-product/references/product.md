# A product specification a caller can read

Use the requested language. Preserve filenames, source identifiers and public names. A short feature can fit in a paragraph and one behavior. Omit unused sections and example text. On revision keep the source revision, IDs and decision history available to the caller.

## Suggested shape

```markdown
# {Outcome from the consumer's perspective}

## Summary
{Who can do what, and what changes for them?}

## Behavior
{Original ID or B1}. {Condition, action and observable outcome.}
{Original ID or B2}. {Boundary or preserved behavior.}
```

Include the source and revision beside the relevant obligation or in a short source list. Add goals and exclusions only where they resolve a scope question. With a design include **Design source** and **Visual contract** as described in the [design guide](../../../references/design.md). Put unresolved decisions near the affected item or group several under **Open questions**. Distinguish blocking decisions from assumptions.

## Check behavior at the boundaries

For each operation, identify who can use it, the starting conditions, the input or trigger, the normal result, visible transitions and what must remain true. Include cases where the operation is unavailable or explicitly excluded. Cover empty, pending, denied, failed and canceled outcomes when they can occur.

Use the rows below to find omissions. Keep a question only if different answers would change an in-scope result. Skip unrelated rows and omit the checklist from the specification.

| When the feature involves | Compare from the consumer's perspective |
| --- | --- |
| Inputs and selection | Omitted, empty, malformed, duplicate or stale input. Which items are included, in what order and how often? What survives filtering and pagination? |
| Limits and time | Just below, at and beyond a known size, count, duration or quota. What can the user still do? When can they retry after a cooldown or rate limit? |
| Identity and permissions | Different roles or accounts, revoked access mid-action and switching accounts. What is still visible, editable or downloadable? |
| Pending work and recovery | Failure before or after a visible effect, offline use, timeout, cancellation and retry. What remains, what is lost and how can the user tell? |
| Overlapping actions | Repeated taps, concurrent sessions, delayed responses and related features changing the same object. Which result appears and can an effect happen twice? |
| Persistence and lifecycle | Leave and return, restart, restore, save, discard, undo, reset, creation or deletion. What survives each boundary? |
| Compatibility and migration | Existing data, missing fields, older clients and settings, deprecated inputs and mixed versions. Which previous outcomes must keep working? |
| Privacy and disclosure | What each party can see in screens, responses, exports, copies, shares, errors, diagnostic logs, audit history or telemetry. |
| Interactive surfaces | Keyboard and focus changes, assistive access, resizing, overflow, motion and missing states. Keep all observable details of the selected design binding. |

For example, a brief saying “up to 50” may settle the count but leave the outcome of adding item 51 open. Do not silently choose truncation, rejection or eviction. If the source only says “fast”, do not invent a time target.

## Choose BDD examples

Use an example where an input, role or prior state changes the answer. Good candidates include permissions, filters, billing, approval rules, recovery and migration. Omit examples for simple copy edits, small layout adjustments, obvious happy paths or broad visual requirements already covered by the design.

- State the complete rule first. Place each example immediately under its parent with a stable derived ID and a short scenario title. Keep external parent IDs such as AC7. Preserve surviving example IDs when editing.
- Pick concrete values that expose the ambiguity. When useful, use **Given** for observable preconditions, **When** for one action and **Then** for the visible outcome. A contrasting case can change just one condition. Skip mocks, fixtures, selectors, assertions and executable Gherkin suites.
- If an example introduces a new obligation, establish the source and update the numbered behavior first. If an applicable example contradicts a rule, keep the decision open. Never use an example alone to authorize behavior.

## Worked example · Export filtered orders

The following fictional brief supplies all of these decisions. The user already named one rule AC7. Other IDs are new. The example makes an empty export distinguishable from an export of every order.

```markdown
# Download the orders currently selected by filters

## Summary
Store managers can export all matching orders, including matches on later pages. The source is the approved Orders brief, revision 3, “Filtered export”.

## Behavior
AC7. The download contains each order matching all active filters exactly once, across every page, as of the time the manager starts the export. It excludes all other orders.

- AC7-E1 · Export from page two
  - Given 80 matching orders, 20 per page, and one excluded order
  - When the manager starts the download on page two
  - Then all 80 matching orders appear once each and the excluded order is absent

B1. If no orders match, the download contains the normal header and no order rows.

B2. The existing column names and order are preserved, including for an empty export.
```

## Clarify one blocking choice

Suppose a different brief only says “export the current list” (AC7) and asks for a decision on empty results (B1). Do not import either outcome from the worked example. The stated goal is to avoid merging files by hand.

**Open decisions** — AC7, which pages to include. B1, what happens when nothing matches. Both affect the user. Show both topics but ask only about AC7 first.

> With 80 matches and 20 visible on page two, which orders should be in the file?
>
> - **All 80 matches (recommended).** One file covers the full filter, so the manager avoids merging four downloads.
> - **The 20 visible orders.** The file exactly matches the page on screen. Other pages require separate downloads.

The user can give a different answer. If no goal or evidence favors a choice, omit the recommendation. One suggested outcome can suffice when the user only needs to accept or override a well-supported proposal. Do not offer technical alternatives as product choices.

If the user answers “all pages”, revise AC7 and AC7-E1, then ask about B1 only if still open. If the same reply also specifies a header-only file for no matches, update both rules and finish without repeating the question. Do not infer approval. If questions are forbidden, present only supported behavior and the unresolved topics.

## Choose a Mermaid diagram

Use a diagram only when the reader can answer a question more easily from it. Skip short linear flows, minor copy or layout edits and diagrams that repeat a clear list.

| Reader's question | Mermaid form | What to show |
| --- | --- | --- |
| Which path can each role take? | `flowchart` | Branches by permission, input or choice and their visible outcomes. |
| Which states can a user reach or leave? | `stateDiagram-v2` | Lifecycle, cancellation, retries and terminal states. |
| Who sees what first? | `sequenceDiagram` | Ordered interactions across user-visible participants, such as a buyer, store and payment provider. |

Consider a separate brief for background downloads. The user wants to know when a job can return to Pending. Only a failed job can do so.

- JOB-1. A submitted export appears as Pending.
- JOB-2. A successful pending export becomes Ready and offers a download.
- JOB-3. A manager can cancel a pending export. It stays Canceled and cannot be retried.
- JOB-4. A pending export that fails becomes Failed. Retrying it returns it to Pending.

```mermaid
stateDiagram-v2
    [*] --> Pending : JOB-1 Submit
    Pending --> Ready : JOB-2 Finish
    Pending --> Canceled : JOB-3 Cancel
    Pending --> Failed : JOB-4 Fail
    Failed --> Pending : JOB-4 Retry
```

Use the actual product vocabulary and behavior IDs. Explain the decision the diagram clarifies. Check every arrow against the written rules, including on revision. Omit unresolved transitions or flag them as open in prose. Keep internal components and data flow in TECH. Removing the diagram must leave the obligations intact.

## Nonvisual example · A command-line reader

Suppose the caller requires old files to keep working. Express the result as “B3. When a file omits the optional label, the command still lists the record, leaves the label column blank and exits successfully.” If explicit empty labels have different meaning, give that case its own outcome. The parser, fallback logic and regression command belong in TECH.

## Revision check

If a later approved brief changes AC7 to “visible page only”, keep AC7 and record the replacement source. Update AC7-E1 to the 20 visible orders, keep B1 and B2 intact if unaffected, and flag the old TECH mapping for revision. A suggested change with no decision stays open. Never edit an already approved source just to match existing code.
