# Feature Request

Use the [Feature Request template](../templates/feature-request.md) for a new capability or a deliberate change in behavior. Describe what the user should be able to do and why it matters.

## What to capture

- **User and scenario.** Identify who encounters the limitation, when it occurs and the consequence. Separate the current behavior from the proposed experience.
- **Outcome.** Describe what the user can do or observe when the change ships. Keep suggested designs, storage choices and implementation techniques optional unless explicitly required.
- **Scope.** Identify included flows, exclusions, constraints and behavior to preserve. Raise questions about permissions, failures or edge cases only where the answer changes the requested result. For recovery features, flag unresolved rules about how long saved work survives and what clears it.
- **Acceptance.** Turn each confirmed outcome into an observable check with a condition, action and expected result. Flag undecided product rules separately.

## Readiness

The default [readiness check](../issue-contract.md#readiness-for-a-specific-step) is whether planning can begin. The affected user, desired change and key boundaries should be clear enough to compare approaches. A technical design can follow. If two plausible readings lead to different user outcomes, identify the decision needed and which step it affects.

## Example

The team wants to keep working during exports and receive an in-app notification on success. Failure handling is still open.

```markdown
# Let operations staff keep working during a CSV export

**Type** Feature Request

## Problem

Operations staff currently wait for an order export to finish before
returning to the order list.

## Why

Each export interrupts work on other orders. Staff need to know when
the file is ready without waiting on the export screen.

## Desired outcome

Let staff continue processing orders while the export runs in the background.
Notify the requester in the app when the file is ready.

## Acceptance

- [ ] After starting an export, the requester can open another order while it runs.
- [ ] When the export succeeds, the requester receives an in-app notification.
- [ ] The file retains the existing CSV fields and column order.

## Constraints and related work

Preserve the CSV fields and column order. Improving export speed is out of scope.

## Additional notes

How should the requester learn that an export failed?
```
