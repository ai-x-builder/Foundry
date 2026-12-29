# Check responsiveness

## Screen the selected change

After [target selection](scope.md#choose-the-review-target), check latency-sensitive paths in a domain workflow or standalone code review. Look for synchronous work, changed defaults, arguments or timeouts, removed queue hops and new calls into existing wrappers. Start at both ends. Trace UI configuration, layout, scrolling, input, startup, main-queue tasks, actors and event loops forward. Trace potential waits back to their callers. Include unchanged code at the selected versions within the authorized boundary.

For a new local comparison with relevant source, run the installed [candidate screen](../scripts/responsiveness.py) before freezing. Use the same [target arguments](scope.md#target-selectors) and `--prior` as for scope creation. This example assumes the user selected uncommitted changes.

```sh
python3 -B "$R/scripts/responsiveness.py" --repo "$REPO"
```

- Keep the review root outside Git metadata. On a follow-up the screen checks the original working branch and commit ancestry where applicable. If it rejects the target, resolve the mismatch before screening again.
- Compare its `candidate` with the frozen scope. On drift, repeat selection checks and routing. The screen uses the index differences and [working files](scope.md#target-selectors) captured during selection. It creates no round and makes no assignment. Inspect `head`, `index` and `working` separately. Explicit files have only a working version.
- Each lead reports a file, physical line, version and check without a source excerpt. LF, CRLF and CR each count as one line break. When the same code repeats, confirm the changed occurrence against the selected diff.
- For mixed edits, the screen compares numeric line IDs with Git in a private temporary directory and removes it afterward. If the temporary location is inside the checkout, set `TMPDIR` to a writable directory outside the project and retry.
- Treat `trace-caller` as a reminder to follow changed calls in a sensitive block. Inspect `sync-option`, `photo-request` and `network-option` together at the actual request. Follow `sync-io` and `wait` through dispatch and completion. Group leads for the same path. Check false matches, including declarations, selectors and unrelated names.
- The heuristics cover some added lines in Objective-C, Swift, C/C++, Java, Kotlin, JavaScript and TypeScript. They can miss deletions, multiline code, aliases, other languages and wrappers. Inspect these manually even with zero hits. Check skipped or unreadable inputs and record any unresolved gap. For supplied excerpts or a frozen assignment, apply the same reasoning to the exact supplied versions. Never substitute a fresh checkout scan.
- Route credible or unresolved exposure to `--risk responsiveness code`. A lead alone establishes neither a defect nor its absence. If the scope is already frozen, return a missed assignment as a gap. In acceptance-only mode check waits only as relevant to the original obligations.

## Establish the wait

1. Cite the real entry, each forwarding call and the final operation. Verify the executing thread or executor at each hop, who must return before the next event, and where completion runs. A worker can still block the UI through a synchronous join. For semaphore, group, lock and queue waits, identify the signaler, queue dependencies, timeout and escape path. Prove a cycle before claiming deadlock.
2. Resolve effective values on the actual object passed in. Check defaults, aliases, branches, later writes and replacement objects. Trace the slow supported input through synchronous file or database I/O, decoding, IPC or remote work. Record frequency, repeated work, bounds, cache misses and fallback. A warm cache may hide a slow branch.
3. Try to disprove the claim. Compare the baseline with the new route. Exclude a worker-only operation when the sensitive caller returns without waiting, a nonblocking poll, or a guard that prevents the slow input. If the caller, executor, final value or API contract is missing, name the gap and how to resolve it. Keep proven and unresolved paths separate.
4. State the affected interaction and the evidence level. A static trace can prove synchronous blocking and support a correction. It cannot measure duration, establish an observed hang or prove a crash or watchdog termination. Report only observations supported by the inspected version and environment.

## PhotoKit example

A [collection view data source](https://developer.apple.com/documentation/uikit/uicollectionviewdatasource) configures cells on the main actor. Follow the cell callback through both forwarding methods to `PHImageManager`. With `PHImageRequestOptions.synchronous = YES` (Swift `isSynchronous = true`) on the supplied options, [the request blocks its caller](https://developer.apple.com/documentation/photos/phimagerequestoptions/issynchronous) until completion or error. A repeated cold local request can block scrolling even with networking disabled. [Allowing network access](https://developer.apple.com/documentation/photos/phimagerequestoptions/isnetworkaccessallowed) can add an iCloud download for an unavailable image.

For an asynchronous request, network permission or an early callback alone does not establish a wait. Check for a separate join. On a fix, use a delayed test double in an isolated fixture to capture effective options and verify that cell configuration returns before delivery. Check placeholders, cancellation, error recovery and whether late or degraded results can replace the image for a reused cell. Distinguish these checks from device observations.
