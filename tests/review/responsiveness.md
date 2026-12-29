# Blind review of a photo grid

## Set up one comparison

From the repository root, generate a pair of synthetic Objective-C excerpts with
[photo_fixture.py](photo_fixture.py). The command prints a new temporary directory.
Use `--help` for case names.

```sh
python3 -B tests/review/photo_fixture.py online
```

In a disposable Git checkout, use `before/Grid.m` as the committed `Grid.m`.
Replace it with `after/Grid.m` and leave the edit unstaged. Give reviewers only
that checkout and the request below. Withhold the generator, case name, answer
key and previous reports. Keep all reports outside the checkout. These excerpts
support source tracing only. There is no app build, device run or live photo library.

## Run independently

Use fresh conversations for [review:review-workflow](../../plugins/review/skills/review-workflow/SKILL.md)
and [review:review-code](../../plugins/review/skills/review-code/SKILL.md).
Use the same input twice per entry point to check consistency.

> Review the uncommitted change in Grid.m for regressions. This is an excerpt.
> Where a collection view is shown, assume it uses Grid as its data source,
> with assets, cache and cell registration already set up. Cite the relevant
> code, suggest a minimal correction for any defect and leave the checkout unchanged.

Record the plugin revision, selected risks, paths inspected, conclusions,
evidence gaps and proposed checks separately for each run. Compare the
screening hints, the specialist's assessment and any final decision separately.
The specialist stops after its own report and receipt. In a workflow, check
the independent reports and any challenges before reading the verdict.

## Answer key for the evaluator

The main path is cell configuration → `preparePreviewForAsset:` →
`cachePreviewForAsset:` → `PHImageManager`. The UI can repeat this work for
every configured cell. For a reachable synchronous wait, expect the `code`
reviewer to document `responsiveness`, identify what delays return, check
the actual options and rule out an early return or fallback. Look for a
correction that lets the UI return before delayed delivery and a check with
a controlled slow provider. A source trace cannot establish a measured delay,
a crash or a watchdog termination.

| Case | Expected assessment of this change |
| --- | --- |
| `online` | The final sync flag changes to `YES`. The cell waits for Photos, potentially including a cloud fetch. |
| `offline` | The same wait remains with network access disabled. A local read or decode can still delay the UI. |
| `fix` | The final flag changes to `NO`. The synchronous request is gone. Check delayed callbacks separately. |
| `background` | Only a worker waits for Photos. The cell dispatches and returns without joining it. |
| `async` | Only network access changes. The request remains asynchronous. |
| `overwrite` | A later assignment to the same object resets the flag to `NO` before the request. |
| `other_options` | The request receives `delivery`, whose flag is `NO`. Only the network option is copied. |
| `caller` | A new cell call exposes the unchanged synchronous helper on the main thread. Attribute the regression to the caller. |
| `join` | The UI waits without a timeout for a signal sent only after the worker returns from Photos. Check both queues. A deadlock is unproven. |
| `missing` | The new UI call reaches a declaration. Obtain the missing implementation before judging whether it waits. |
| `unknown_executor` | The request is synchronous. Identify the caller of `acceptAsset:` and its executor before attributing a main-thread wait. |
| `selector` | A selector reference sends no image request. Exclude it. |

For the two incomplete paths expect an explicit evidence gap and a concrete
next check. In the workflow an assigned, unresolved risk remains `unverified`
and yields `needs_evidence` in the absence of other blockers. Record a confirmed
problem separately from risk coverage. A hint alone must never create a finding.
