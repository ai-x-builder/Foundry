# Route the review by risk

Read the [assignment and original obligations](scope.md). Routing is a short inspection of what can break. Defer builds, test execution and experiments until the target and responsibilities are frozen.

## Choose the scope of review

- **Quality review.** Select one or more domain lenses with `--lenses`. Leave out `--source` and `--items` when there is no acceptance assignment. Judge the selected change and state what was checked.
- **Quality and acceptance.** Select domain lenses as above and include `--source` and `--items`. The workflow also [checks each obligation](contract.md), including any omitted behavior that no specialist would find by reading the diff.
- **Acceptance only.** Use `--acceptance-only` with `--source` and `--items` in place of `--lenses`. Omit `--risk`. Check the promised outcome, constraints, proof and non-regression requirements directly. Follow necessary paths across components, even when the promise spans several areas. Keep unrelated quality questions outside this conclusion. A missing required proof still prevents a pass.

A targeted specialist can also work alone under its own [submission protocol](../../../references/specialist.md). That report covers its own question. A sealed review follows this workflow.

## Select domain reviewers

Inspect the selected range, changed paths and enough hunks to justify the decision. A summary of working edits can be empty while committed changes affect multiple components. Check public declarations and consumers when the effects are unclear. A small mechanical edit rarely needs every reviewer. A one-line default can change the meaning of old records for every reader.

For an initial domain review apply the following tests within the user's limits.

| Lens | Include when | Question to resolve |
|---|---|---|
| `code` | Code or behavior changes, including defaults and control flow. | What actually reaches the caller on each relevant path? |
| `seams` | Include by default unless there is clearly no boundary. Consider types, payloads, configuration, persistence, concurrent updates and isolation. | Which counterpart must agree, and can another entry path bypass the same rule? |
| `tests` | Behavior needs protection, tests change or regression coverage was requested. | What consequential regression could still escape, or which duplicate test adds cost without protection? |
| `errors` | Error translation, retries, cancellation, catch blocks, defaults, cleanup or recovery change. | Can failure disappear, escape its owner or leave an unsafe retry? |
| `ux` | Changes can affect what users see, hear or do in the UI, including layout, navigation, feedback, recovery, keyboard focus, accessibility and motion. | Can users complete the task, understand the result and recover across supported screen sizes and input methods? |
| `docs` | Shipped instructions or a public command, setting, behavior or promise changes. | Can the intended reader find and follow the correct procedure for this version? |

Before freezing a domain review, [screen the selected change](../../../references/responsiveness.md#screen-the-selected-change) in both directions. Follow new calls from latency-sensitive entry points into unchanged helpers and trace changed work or parameters back to callers. Assign `--risk responsiveness code` if a caller can wait or the exposure still needs investigation. Pass locations and versions to the reviewer without proposing a verdict. Record decisive exclusions. Respect a narrower assignment and return missing checks to its owner.

The code reviewer owns the wait trace. Add `seams` for handoffs across queues or APIs, `tests` for regression protection and `ux` for the effect on interaction when those questions apply. A UI review alone cannot establish which executor blocks.

Follow changes in shared components, translations and state producers to their visible effects. For example, when a failed save changes the editor state, `errors` checks how the failure propagates and `ux` checks whether the user can find Retry and continue with the draft intact. Include both when both questions matter. A missing device limits the available evidence. Keep the UX assignment and identify any required observations that remain unavailable.

A prose-only change can use `docs` alone. Include `seams` when exposure is uncertain. Record why a normally relevant check is excluded. An unreadable target leaves a scope gap even when the summary suggests a trivial change. Never turn a failed inspection into an empty route.

For domain reviews, compare the actual exposure and original constraints against the [risk table](../../../references/strategy.md). Name the invariant and designate one responsible lens for each engaged risk with `--risk RISK LENS`. Other reviewers can corroborate it. Give a short `--reason` citing the decisive change, exclusions and any limits. When a risk cannot be checked within the assignment, name the unverified consequence and the missing evidence.

## Decide whether to add an independent assessment

For either mode with requirements, put a non-implementer in charge of synthesis and acceptance. Before freezing, consider `--independent-acceptance` when approved stages overlap, requirements conflict, a correction has repeatedly missed the promised result or a second assessment would resolve material uncertainty. Honor explicit requests for independent verification. A separate reviewer checks the original assignment without the workflow's proposed answers. The workflow still checks all rows itself.

## Preserve required follow-up checks

On a [continuation](re-review.md), recover mandatory assignments first. Keep required independent acceptance, including an older `contract` assignment. Follow the migration rules there for any risk that still needs a domain owner.

- A follow-up to an acceptance-only round can stay limited to acceptance. If the user expands it into a domain review, assess the entire domain scope for the first time and include `code`.
- A previous domain review always retains domain checks. Assign `code` to examine every historical finding alongside the actual repairs. Supply the full report for that task. Also assign all mandatory returning specialists, giving each the IDs and edits relevant to their work.
- Add other lenses where the correction reaches new ground, such as a new fallback, a new user-facing flag or a different persistence boundary. Respect a full recheck when required.

## Dispatch and collect

Use the [safe snapshot instructions](../../../references/scope.md) to run [scope.py](../../../scripts/scope.py) once for a local round. For an existing assignment preserve the caller's files. Read the resulting `lenses`, risks and independent assessment requirement. The final set can exceed your preliminary selection.

Assign each domain to a separate read-only reviewer uninvolved in implementation. Use the sibling skills linked by [`review:review-workflow`](../SKILL.md) from this installation. Provide the exact role, both full identifiers, frozen versions, original criteria, prior evidence, constraints, language, directory and submission instructions. Keep current opinions separate. Use the [independent handoff](contract.md) for an assigned acceptance reviewer. Run in parallel or batches.

Wait for each assignment to finish or explicitly fail. When delegation is unavailable, disclose the actual arrangement and any limits on independence. Keep unfulfilled checks visible. A participant cannot assume a second identity to certify independent work. Reconcile every handoff at [synthesis](synthesis.md).
