# Checking how designs map to features

## Identify what changed

Assess each screen, action, and state separately. If a delivery standard specified by the user or explicitly adopted by the PRD imposes additional requirements, cite the relevant provision.

| Change | Evidence required |
|---|---|
| Logic only, with no change to the interface or user actions | Skip the design check. |
| Copy replacement only | Skip the check if the screen, location, and replacement text are clear and the styling, layout, and meaning of the action remain unchanged. No screenshot or previous design is required. |
| Reuse of existing components and interactions | If the PRD identifies the scenario and the existing component or state to reuse, cite that passage. No component ID, link to the previous design, or redrawn design is required. |
| New or changed screen, layout, interaction, or visually distinct state | Check the designs for the changed parts, including any experiment groups with distinct visuals. |

If all design checks are skipped, omit `figma` from the table and the material count. If replacement copy is missing, identify the text to supply. That gap alone does not warrant requesting a design. If the button action or the outcome also changes, treat it as an interaction change. If the existing dialog is reused but a new error screen is added, check the design only for the new error screen.

## Check the applicable materials

1. Look for evidence in the text, tables, and explicit references. Use adjacent paragraphs to identify what is being reused. For example, if the post composer's error handling section says “Reuse the composer's existing error message” and the presentation and actions are unchanged, this confirms reuse. If the PRD says only “Reuse the existing design” and several styles could apply, simply recommend specifying which existing design to use and where.
2. Where designs are required, inspect the actual design files, nodes, or embedded images accepted by the project. When reading Figma, use the Figma MCP available in the current environment to inspect screens or layers by node. Map each feature and key state to its location in the design. One image can cover multiple items. A generic file link alone cannot establish that all states are covered.
3. Use a single `figma` entry to list features, source locations, and either evidence of reuse or the location of each design. Mark it “Complete” when you can verify all applicable parts. If you confirm that a required description or visual is missing, mark it “Needs additional material” and request only the missing parts. If an entire required design is missing, report that gap once.
4. Use “Unable to verify” when an inaccessible required reference is the only reason you cannot reach a conclusion. If you have independently confirmed a gap, retain “Needs additional material” and flag the inaccessible part separately. When the available description is sufficient to confirm reuse, an inaccessible supplementary link does not reduce completeness.
