# Planning guide

## Find complete business capabilities

Read the brief across sections, tables, exceptions and approved amendments. Privately identify what changes for each user, operator or business. Distinguish commitments, examples, alternatives and later phases. Keep open decisions visible where they affect the scope.

As you read, note which source figures, Figma files, node references and states belong to each journey. A screen can serve several capabilities, and several frames can describe one action. Mention design uncertainty in the proposal only if it changes a boundary. Save [design assets and node mappings](designs.md) with the drafts after confirmation.

1. **Start with the result.** Describe what someone wants to accomplish, what prompts them to start and how they know it worked. A capability can also serve the business directly, for example keeping the catalog eligible for public use.
2. **Gather the full lifecycle.** Normally keep creating, viewing, changing and cancelling the same business record together for the same user. Include the steps, screens, entry points, data, rules, permissions, recovery paths and measurements that deliver the result. Preserve priorities and rollout phases within that capability.
3. **Try merging neighboring groups.** Walk through one realistic example across their boundary. Keep discovery, inspection, saving for later and acting on the same item together when they form one natural user journey. The ability to leave early, separate tests, code owners, release dates or AI sessions alone do not justify separate PRDs.
4. **Test the remaining boundaries.** Name the business objective that would disappear if each group were removed. Keep a separate capability when it has a distinct purpose, a usable result and a meaningful acceptance scenario of its own. Shared screens, data or a joint release can span distinct capabilities. If both groupings are plausible, prefer the broader one that still tells a coherent story.
5. **Recheck the original.** Give each rule a clear home. Repeat shared constraints wherever they affect behavior. Keep project goals and checks that only make sense across capabilities with the parent. When regrouping earlier plans, account for each earlier scope and preserve its source IDs without carrying over the old task count.

Count the resulting groups last. Use no target, range, maximum or standard list of categories. Even when asked to split a long brief, keep it intact if every action serves the same capability. A later step deserves its own PRD only when the brief establishes a distinct business purpose, such as a separately operated refunds service spanning several kinds of orders.

For example, an author who searches for a track, changes it, previews a post and retries a failed submission is still trying to publish a post with music. Keep those steps together. If the brief also enables operators to decide which recordings may be offered, catalog management has its own purpose and acceptance scenario. Removing a recording while an author is editing is a joint check. A different brief about running a public music search service could make search a capability in its own right.

For the reader, group listening to a post, browsing related examples, collecting the song and starting a post with that song. Hand over to publishing when the reader starts editing their own draft. For the operator, group eligibility and the order of featured recordings within catalog management. A service that helps authors find music for their draft has a different success measure.

## Present the proposal

Make the boundary decision easy to understand. Lead with a short end-to-end story and the recommended grouping. Give each capability a plain, action-oriented title. In a few sentences cover who benefits, the result, which related functions stay together, where responsibility passes to another capability and one recognizable success example.

Keep business dependencies and proposed sequencing brief. Distinguish source priorities from suggestions. Explain what can proceed together and what needs joint verification. Name the source version and any material limits. Avoid invented owners, dates and commitments. Leave the implementation breakdown, exhaustive rule inventory and technical options out of the proposal.

When confirmation is needed, ask about the grouping in the reply. If a boundary is genuinely uncertain, explain the practical consequence of moving it and ask only about that choice. Do not ask the user to confirm IDs, individual controls, algorithms, metrics or an entire list of product decisions. Keep approval status and the question out of the document.

## Check the proposal

For a file-based split, keep only `decomposition.md` in the new run directory. Give each capability a unique second-level heading starting with S and a positive number, a space and a title, such as `## S1 Publish a post with music`. Write the scope below it. Other headings can introduce context or sequencing. Omit links to future drafts.

Use the [read-only validator](../scripts/validate_coverage.py) with Python 3.9+, resolving `SKILL_DIR` from the installed skill and `RUN` from the dedicated output directory.

```sh
python3 -B "$SKILL_DIR/scripts/validate_coverage.py" "$RUN" --proposal
```

The check verifies the proposal structure and prints a private version key. It cannot decide whether the grouping makes business sense or whether the user confirmed it. If scripts are unavailable, check the IDs and boundaries manually and disclose the limitation.

## Confirm or revise

- Use the user's actual decision in the conversation or an explicitly supplied approval for the same version and boundaries. Acknowledging the workflow, a plan embedded in a PRD, a key, silence or asking about one choice cannot approve a split. When a confirmed plan was supplied directly, capture it faithfully and check its structure without demanding another approval.
- For a requested change, revise the proposal, preserve unaffected IDs and decisions, and explain what moved and why. Stop for confirmation of the changed boundaries unless the user already specified and approved the exact revision. Retain the original delivery limits. Partial agreement leaves the remaining boundaries open.
- On resumption compare the agreed proposal and source with the current inputs. If scope, ownership of a capability or dependencies change materially, return the affected boundaries to the user before drafting. If only a rule inside an agreed capability changes, update that scope and recheck dependents. Preserve earlier runs and the confirmed proposal. Use a fresh directory for a revised proposal so it cannot inherit old approvals or reports.
