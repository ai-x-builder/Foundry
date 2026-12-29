# Bring existing designs into each child PRD

## Match the screen to the behavior

Use the user's permitted sources and the [design review rules](../../prd-completeness-review/references/design-mapping.md). Look in the original, embedded images, adjacent table cells, approved amendments and explicitly referenced designs. Inspect the actual visual before pairing it with an entry point, action, state and outcome. Check the applicable platform, variant and revision. A filename, nearby heading or general design file link is insufficient.

Use current product designs first. Label a flow diagram, reused interface or earlier option by its role. If a visual conflicts with the current decision, explain the difference beside it and identify the rule that governs. If precedence is unclear, preserve the question. Keep competitor examples, research screenshots and unrelated material out of the design sequence.

## Match Figma nodes

Work read-only. Split the references among the PRDs. Leave the Figma files, layers and permissions unchanged.

1. Start with the features and visually distinct states in the confirmed scope. Collect permitted file, branch and frame links, including links inside tables and any existing node lists. With only an export or bare IDs, keep the source and ask once for the relevant file or frame link if needed. Continue with the available evidence.
2. Use the Figma MCP to inspect the supplied file or branch. With a file link, locate the relevant pages and sections in its metadata. With a node link, start there and inspect related states within scope. Narrow large files by journey, labels and surrounding frames. Check each candidate's actual preview and layer context against the actor, action, state, platform and revision. Inspect prototype connections when a transition matters.
3. Choose the most specific frame, instance or variant that shows the behavior in context. Preserve the effective file or branch key and the full node ID. Check the direct link opens that target. A page, component library, flow starting point or similarly named layer alone cannot establish a match. Never infer IDs from screenshots, export names or document anchors, or attach a bare ID to an unrelated file.
4. Link each verified state beside its rule or caption. Name the feature and visible state in the link text. For a composite frame identify the relevant region. Give distinct states separate links when available. Reuse the same node wherever it applies, explaining each use. Keep the [node records](coverage.md#record-figma-matches) in supporting files.

If access fails, the revision conflicts or several frames remain plausible, mark the affected state unverified and explain why. Preserve useful candidate references with their origin. For a missing state say what is missing. An independently sufficient screenshot or documented reuse can still support the requirement. When a link arrives later, recheck the relevant nodes and dependent reviews within the confirmed boundaries.

## Show it in context

Place each relevant visual beside the step it explains, followed by a short caption with the state, source location and applicable version. Keep rules and acceptance examples readable without the image. Reuse a shared asset in each affected PRD, explaining the part that matters there. Avoid repeating the same image within a single document.

For portable files, save permitted originals once under `source/` inside the private run directory. Put each image on its own line with descriptive alt text and a path relative to the child file. Inside a list, align the image with the step's text so it renders within the step. Use angle brackets or percent encoding for paths with spaces. For example, a child draft could include this passage.

```markdown
Closing the picker without selecting a replacement keeps the current track.

![The picker marks the current track and offers a replacement](../source/picker.png)

*Editor v3. [Picker with current track](https://www.figma.com/design/ExampleKey/Editor?node-id=12-34) shows the check mark. [Search with no matches](https://www.figma.com/design/ExampleKey/Editor?node-id=12-56) keeps the query visible.*
```

If only a link can be shared, cite the specific frame, node, page or block and describe what was verified. Preserve access restrictions. Never paste temporary download credentials, embed remote resources or publish assets to make them visible. In chat, show the permitted preview or give the precise source link.

## Check what the reader sees

Inspect the rendered draft and any packaged copy. Check that images load, text is legible at full size, captions match and source links resolve. Include the referenced assets in delivery. A missing transfer is a drafting error. Repair it before review.

For each child, walk the feature states in the source through to the inline links, then check each linked node against the state it claims to show. Account for relevant supplied nodes left out as obsolete, out of scope or unresolved. Keep node verification separate from requirement coverage. A static preview alone cannot confirm runtime behavior.

When no usable visual exists, keep the supported text. Identify the particular missing state or inaccessible reference only where a design is needed. Omit empty design sections for logic-only changes or clearly documented reuse. Do not invent visuals or treat a diagram as evidence of an unseen interface. Recheck affected drafts and reviews when a design changes.
