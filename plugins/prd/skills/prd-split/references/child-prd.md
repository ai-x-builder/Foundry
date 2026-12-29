# Write one PRD for a product review

Once the user confirms the boundaries, write `S1/prd.md` and its peers in the requested language. Give each a descriptive title and at least two distinct second-level headings (`##`) with content. Use headings that fit the scenario. Write for someone who has never read the project brief.

## Follow the user through the change

- Open with the affected user, the problem in context, the benefit and what will change. Identify the entry point and the result that ends this flow. State what is excluded and what stays as it is.
- Describe the normal path in order. Specify the initial state, triggers, meaningful choices, feedback and final observable result. Put exceptions, cancellation, failure, retry and recovery beside the steps they affect. Explain what is retained or lost. Include only applicable branches and preserve the source's conditions.
- Name each dependency by what it supplies. Explain what can be reviewed using a known input and what requires a joint check. Restate the shared limits needed to understand this flow. [Show the relevant designs and link each available Figma state](designs.md#match-figma-nodes) at the point of use.
- Give concrete acceptance examples with starting conditions, action and expected outcome. Include a counterexample that could expose a wrong interpretation when useful. Distinguish the expected result from any proposed option or open product choice. For an unresolved branch, say what changes with the decision and who can settle it.
- Include local success measures, definitions and tracking when specified. Keep project forecasts, rollout dependencies and cross-flow metrics at the parent unless they change this outcome. Preserve original IDs and source locations in a short source note. Keep audit rows, issue counts and review commentary out of the draft.

## Check the document in isolation

Put away the original, other drafts and the tracking files. Can a reader explain why this change matters, walk a normal and an exceptional path, tell what lies outside the work and write an acceptance example? If they need to look up an R ID or another PRD for the core behavior, rewrite the affected passage. Then verify the result against the original. Never fill a gap by guessing.

For example, a publishing PRD can keep the following decisions together while the catalog team separately reviews which recordings qualify.

```markdown
# Publish a photo with music

Authors want to share a photo with a soundtrack. They can choose, replace or remove music without starting over. This change applies to photo posts. Videos stay unchanged.

## From draft to published post

The author adds a photo, chooses a track from the available catalog and previews the result. Closing the picker without choosing a different track keeps the selection. Removing the track leaves the photo and caption intact. Publishing saves the final choice.

If the selected track becomes unavailable before submission, keep the draft and offer a different track or publication without music. If publication fails, retain the draft for retry.

## Acceptance examples

- Select A, replace it with B and publish. The post plays B.
- Withdraw B before submission. Remove it and publish. The photo and caption remain, with no soundtrack.
- Retry a timed-out submission. One post appears. Two deliberate submissions of the same photo still produce two posts.

## Related work

Catalog management supplies the eligible tracks. The project review checks a withdrawal during editing across both capabilities.

Source — Photo publishing brief v2, §3, POST-7 and POST-8.
```
