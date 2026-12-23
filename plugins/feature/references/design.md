# Carry a design from scope to verification

Apply these rules to the selected interface and its observable behavior. Use only authorized access. For nonvisual changes omit the design work.

## Product scope

Identify each selected page, frame, node, component or supplied reference, the revision, states and supported viewports. For Figma inspect the actual selected nodes with available tools. When the user has confirmed there is no design, note that fact and use explicit requirements and existing project conventions. Distinguish this from an unavailable source.

If direct access fails, use exports, screenshots, recordings or notes only where they support both implementation and comparison. Record what was inaccessible and which details the fallback establishes. Request the smallest missing view, state or decision when observable behavior would otherwise be a guess. Continue independent work. An inaccessible in-scope detail stays unresolved.

In PRODUCT include **Design source** and, for supplied designs, **Visual contract**. Keep an unambiguous mapping such as the following.

| ID | Surface | Reference and revision | State | Device or viewport |
| --- | --- | --- | --- | --- |
| D1 | Recent searches | Supplied frame A, revision 2 | Long term | Small phone |
| D2 | Recent searches | Recording B, revision 2 | Selection with keyboard open | Small phone |

Replace the example with actual references. The selected material governs observable details even when prose omits measurements. Use the visual contract for gaps or conflicts in states, assets, interactions, adaptation, overflow, accessibility, focus, motion and any deviations with their approval and visible impact. Avoid duplicating the design in prose.

## Implementation and comparison

In TECH map every selected combination to its owning code, reusable components, style tokens, assets and capture method. Keep the source available during editing. An unsupported product expectation goes back for a product decision. A new technical dependency outside the agreed plan needs technical revision.

During verification pair every selected combination with inspectable evidence of this exact build. Compare structure, copy, assets, layout, styles, overflow, interaction, accessibility and transitions as applicable. Use a recording or event evidence when a screenshot cannot demonstrate behavior. Identify the source and actual capture, difference, authorization where applicable and result for each ID.

Give the pairs and the specific journey to Review for independent UX inspection. An unapproved visible discrepancy needs correction. Missing source or capture leaves an evidence gap. Retest affected states after changes.
