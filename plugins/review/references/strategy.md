# Review strategy

## Check risks against the actual change

Read the changed paths, their callers and the relevant project rules. Use the table when choosing checks and again before reporting. Within the requested scope, investigate unclear exposure. A change confined to prose usually needs only the claims checked.

| Risk ID | What to try on an isolated target |
|---|---|
| `schema` | Read an old record with the new reader. Check omitted fields, defaults and any supported rollback. |
| `concurrency` | Interleave two updates to one resource. Let an older callback arrive last and check the final state. |
| `responsiveness` | [Trace waits](responsiveness.md) when a change adds synchronous work, changes its effective inputs or exposes an existing helper to a new caller on a latency-sensitive path. Can the UI, main queue or event loop keep serving work on a cache miss? |
| `isolation` | With synthetic identities, check that access and output stay within the intended account, resource and permission boundaries. |
| `data_loss` | Interrupt a replacement before and after the durable write. Check what survives recovery and a retry. |
| `integration` | Trace a value through the real adapter and its consumer. Compare success with an unsupported value or a dependency failure. |
| `lifecycle` | Cancel, resume or deliver a late result. Check who owns completion and cleanup, including after a terminal state. |
| `parsing` | Compare valid input with the nearest ambiguous or malformed input. Trace both to the value the caller receives. |

For each risk you cover, record the ID, the invariant, the probe you used to try to break it, and evidence of the result with its location. A trace can establish a code path. Label it as static analysis. Where a required probe cannot run, identify the missing evidence and a concrete way to obtain it. Report uncovered risks to the owner even if every assigned check succeeded.

## Distinguish suspicion, proof and missing evidence

Use suspicious syntax or an unexplained difference as a starting point. Check the affected callers, actual guard conditions and authorizing rule. Keep a finding only when the evidence establishes its claim and impact. The same standard applies to notes and discoveries. An imagined future caller, a possible change in requirements or an unsupported preference has no place in those lists.

Record gaps independently of findings. For example, a caller that rejects null before dispatch can rule out a suspected crash. A missing runtime needed to exercise a required recovery path leaves that check unverified. A demonstrated crash in a different supported path remains a finding even while recovery is unverified.

## Finish a demonstrated pattern

Once a defect points to a finite set of sites sharing **the same invariant and failure mechanism**, enumerate that set within the permitted scope. Record the discovery method, for example the owning registry or a reproducible search for callers. Check each member with the same discriminating case. Report one finding per cause and correction, listing affected members, examined clean members and remaining unchecked members. Cite locations and evidence, and flag any remaining gap. File proximity alone does not establish a common cause.

For example, if one restore path drops a saved option, trace every restore path registered for that option. Record which lose it and which preserve it. On follow-up, replay the full set, including the passing controls.

## What can justify blocking

Specialists supply evidence. The coordinator weighs impact against the cost of correction and assigns severity. Cite any applicable project rule, exception or explicit requirement. Separate defects introduced, exposed or worsened by the change from unrelated earlier problems. Keep preferences out of findings.

- **`behavior`, `documentation`.** Show a supported input or task, the expected result and the concrete failure or false promise. Identify who relies on it. A missing required deliverable is a separate acceptance failure even when no changed path exposes it.
- **`ux`.** Show how a supported user journey breaks or becomes materially harder. Identify the screen state and input method, the action or feedback affected, and the consequence. Check whether a supported alternative preserves the task for the same users. Keep visual preferences out of findings.
- **`ownership`.** Show both declarations, why they must agree and what enforces agreement. Even if values match today, a new manual synchronization obligation can justify blocking when the cost or violated rule is concrete and a single source or enforced consistency check demonstrably preserves behavior. Respect build boundaries and deliberate independent contracts.
- **`complexity`.** Name the extra state, path or dependency and the work or risk it creates. Demonstrate a smaller design that preserves the required behavior, including errors and compatibility. A shorter implementation alone proves little.
- **`test_gap`.** Identify consequential behavior, a plausible regression that would escape the existing checks, and a stable assertion that would catch it. Check existing protection across layers.
- **`redundant_test`.** Show the simplification, the retained assertions covering every outcome the removed case or dependency protects, and the cost saved. Preserve explicitly required proof.

Use `other` only when none of these categories applies. Name the specific rule and impact.

When a structural or test simplification lacks that proof, keep any supported improvement advisory. Missing evidence for a required check still prevents a clean review.
