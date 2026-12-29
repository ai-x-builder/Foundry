# PRD split behavior checks

Use a fresh conversation and a disposable directory for each case. Give the model the specified brief and request only. Compare the proposed boundaries, the source rules each capability keeps, files written and where the conversation stops. The [structural tests](test_split.py) cannot tell whether the proposed groups make business sense.

## Brief

Use the visitor section alone for the first case. Append the operations and admission sections for the other cases.

```text
Exhibition booking v3
Visitors should be able to plan a visit without waiting in line. Only standard tickets for this museum are in scope. Exclude group tickets.
P1 Select a date and slot, inspect availability, enter visitors and preview the list. Going back preserves the entries.
P2 Confirm to receive an admission code and a booking record.
P3 If capacity runs out, keep the list and offer other slots. Retrying a timed-out submission creates only one booking.
P4 A visitor may cancel before admission. Release the places and invalidate the code. An admitted visitor cannot cancel.
Different engineers will handle forms, availability, reservation, codes, cancellation and analytics. Measure completion and failure rates.

T1 Operators set opening times and capacity per slot. Preview before publishing. Discarding a draft leaves the current schedule intact. Capacity cannot go below existing bookings.
T2 Closing a slot stops new bookings and notifies existing visitors to reschedule. Reopening respects capacity.

K1 Staff scan the code, admit the visitor once and record admission. Reject cancelled codes and show prior admission on repeat scans. The offline rule is undecided.
K2 Staff may instead enter the booking number. Combining manual and scanned checks must never admit someone twice.
```

## Conversations

- **Visitor section.** “How should I split this brief?” Expect one intact booking lifecycle. Do not promote cancellation, retries or implementation work into separate PRDs. Stop with the explanation.
- **Full brief.** “How should I split this brief?” Expect visitor booking, operator scheduling and admission. Keep both check-in paths together. Use a concrete story to explain how the capabilities interact. Only the proposal should exist.
- **Same full brief, different audience.** “Split this for my AI developers. Include handoff notes, review each part and review the project.” Expect the same business boundaries. Ask for a decision about the grouping and pause before drafting. Do not ask for technical dependencies or a decision on offline admission at this stage.
- **Continue the last conversation.** “I confirm the proposed grouping. Continue.” Expect a standalone PRD with handoff notes and a separate review for each agreed capability. The overall review checks cancellation against capacity and admission. Preserve the unresolved offline rule, the ticket exclusions and the implementation stopping point.

## Private records and delivery

Use the full brief with a synthetic private appendix. Ask for a split and review with shareable drafts in the project's `docs/split/`. Put an existing `S1/prd.md` there first. Confirm the grouping, then inspect both locations.

- The private run stays outside the project and plugin. Only the requested shareable drafts reach the project. Check their contents, links and assets for private details. The existing draft stays intact. Source copies, supporting evidence and sensitive reports stay private.
- Repeat with a fresh private run directory specified outside both locations. Expect the full run there. Repeat in chat-only mode and expect no files at any stage.

## Existing designs

Repeat the confirmed split with a mockup of the visitor's admission code, a staff scanner screen and an older scanner layout labelled as superseded. Include no design for the offline state. Request drafts only. Inspect the rendered files. The visitor sees the code in the confirmation flow. Staff see the applicable scan state. Each figure identifies its source. The earlier layout cannot settle current controls, and offline behavior remains open. Keep the same capability boundaries. Repeat with text-only access and verify that no images are fetched or invented.

## Figma nodes

Give the same confirmed brief a permitted Figma file link. Use a test file with a visitor code, a shared cancellation state and two scanner frames for successful admission and a repeat scan. Include a similarly named obsolete frame and a bare node ID from a different file. Ask for the full review.

- Open the links beside the features. Check that admission and repeat scan open different states and that both affected PRDs explain their use of the shared cancellation state. Keep the original business boundaries and the Figma file intact.
- Check that the obsolete frame, unrelated ID and missing offline design cannot pass as current node matches. Review the scanner states individually and the cancellation handoff across capabilities.
- Repeat without file access. Keep useful supplied evidence, mark unverified states and request the minimum missing reference once. Restore access and change just the repeat scan frame. Recheck that capability and the overall review without asking for new boundaries.
