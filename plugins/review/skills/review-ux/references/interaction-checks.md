# Interaction checks

Choose a supported task and a condition that could change its outcome. Keep the data and starting state fixed while varying that condition. When several changes interact, try them together after isolating each one. Record which dimensions apply, what you observed and which checks still need evidence.

| Dimension | What to try | What to verify |
|---|---|---|
| Page layout | Fill the view with realistic long content. Open overlays, banners or a sticky footer near a safe area. Scroll to both ends. | Look for overlap, clipping, truncation and overflow. Can the user still read the decisive text and reach the full action without a system bar or another layer covering it? |
| Screen adaptation | Compare narrow and wide screens, portrait and landscape, default text and large Dynamic Type or equivalent font scaling. For resizable windows, try resizing mid-task. For [foldable displays](#foldable-displays), use a separate fixed viewport for each layout. | Check reflow, scroll position, selection and access to the next step. Distinguish allowed wrapping or scrolling from lost information. |
| Interaction behavior | Tap or click once, then repeat rapidly during a delay. Swipe or scroll inside a nested view. Try Back and the platform's back gesture before and after completion. | Check which control receives the input, whether one intent produces one result and where navigation leaves the user. Compare a tap with a cancelled gesture. |
| State feedback | Hold a response, then return an empty result, an error or a success for the same action. Try a refresh with earlier content present. | Check loading, empty, error and success feedback in order. Can users distinguish no results from a failed load, tell whether their action completed and identify the next available action? |
| Recovery | Fail once and retry. Cancel while pending. Interrupt the task, return and release the old response after a new attempt. | Check whether the intended input survives, cancellation takes effect and retry is reachable and safe. Look for stale feedback, duplicate effects and controls left disabled. |
| Keyboard and focus | Focus the last field with the software keyboard open. Move between fields, trigger validation, dismiss the keyboard and return. Use Tab and Shift+Tab where supported. | Check whether the keyboard covers a field or action, focus gets trapped or jumps, or input loses its value, selection or in-progress composition. Can the user reach the error, correct it and submit? |
| Accessibility | Use VoiceOver or the supported screen reader to navigate, identify and activate controls. Check repeated items, icon buttons, modal entry and dismissal, and changed status. | Verify accessible labels, roles, values, state, reading order and action reachability. Check an equivalent route for gesture-only actions. Record what was exposed in the accessibility tree separately from what was spoken. |
| Motion | Interrupt an animation by reversing it, navigating back or starting the next action. Repeat after normal completion and with reduced motion where supported. | Compare the visible end state, focus, hit testing and underlying state. Check that an invisible overlay or skipped completion cannot keep interaction blocked. |

## Foldable displays

Review the layout in each supported posture independently, including folded, unfolded and half-open. Check text wrapping, content overflow and access to primary actions at each available width and height. For two-pane layouts, check that both panes have enough room for their content and controls.

**Out of scope** — Exclude hinge occlusion and continuity between the cover and inner displays from probes, findings, evidence gaps and retest suggestions. For example, start and finish a failed save and retry at one fixed size. Start a fresh case at the next size.

## Work through a failure

Suppose a user edits the last field of a sheet and a failed save offers **Retry**. On a compact screen with large text and the keyboard open, the button appears below the visible region. Record the viewport, insets and state. Try scrolling the sheet, dismissing the keyboard and reaching Retry by the supported focus path. Compare the same failure at default text size. If scrolling exposes the button and preserves the edit, that answers the reachability concern. Check whether the error itself was visible or announced separately.

If Retry remains unreachable, identify the container or focus rule that prevents access. Repeat on the baseline and check other sheets using that rule. After a repair, repeat the failed save, activate Retry twice while the request is delayed, then let it succeed. Verify the value was saved once and the user can leave the sheet. If only a cropped screenshot is available, report the visible portion and request the missing full-state or interaction evidence before claiming the user is stuck.
