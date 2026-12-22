# Exercise the caller's next decision

Choose the probes relevant to the affected operation and its actual guarantees. Suppose a queue delivers three independent envelopes A, B and C. Its consumer archives confirmed deliveries and schedules outstanding ones. Use a disposable queue, an offline destination that records each accepted ID and a controllable clock. Keep a trace of calls, completions, receipts and consumer decisions. Run the same relevant pairs on the original and candidate versions and after any repair.

## Establish a working run

Submit A, B and C with valid destinations, let all three acknowledgments arrive and drain background tasks. Check the destination's IDs against the archived entries and the pending queue. Save this trace. Now give the worker an empty queue. Compare its response and the scheduler's next action with a failed queue read that also produces an empty list. Determine whether the scheduler must distinguish idle from unavailable and where it gets that information.

## Break one delivery

Make B fail while A and C remain deliverable. Observe whether A's receipt survives, C starts and finishes, B stays actionable and the consumer learns the correct outcome for each. Delay A until after B fails to expose abandoned background work. Compare with a failure to open the shared queue before any work is known. Pinpoint which boundary may legitimately stop work in each run.

Where the API promises never to throw or to return an outcome for every item, list every operation from argument evaluation inside the API through final disposal. Check conversions, iterator creation and advancement, resource acquisition, callback bodies, asynchronous completion and cleanup outside the protected block. Exercise each reachable escape. Determine whether a bad entry can be skipped safely or iteration itself has become impossible.

For JavaScript, substitute a successful promise, a synchronous throw on invocation and a returned promise rejected after the function returns. Observe both the immediate call and settlement. A surrounding catch may cover only invocation. Check what the caller awaits and whether an unobserved callback can still fail after apparent success.

## Follow progress through recovery

Start with at least one confirmed delivery. For success, partial completion, rejection of further work and exhausted retries, inspect every return shape and typed exception. Track required nonzero counts or receipt IDs through wrappers to the code choosing the next envelope. Check rejection before any progress separately. Would the scheduler restart at A, skip B or archive an undelivered envelope?

Pause immediately before and after each consequential write, acknowledgment and event. Interrupt, inspect durable records and temporary files, then restart and resubmit the same logical work. Compare receipts, locks, pending entries, event counts and actual deliveries against the promised transaction boundary. Test re-entry while the first attempt still owns a resource. If compensation is required, fail the undo step as well. Establish whether recovery remains possible and who learns that intervention is needed.

If there is a fallback, let it succeed, delay completion, then try a run where the fallback itself fails. Check for premature success and whether the caller can identify an unrecovered failure.

Keep the primary send failure fixed. First let cleanup succeed, then fail cleanup too. Inspect which cause survives, whether the resource is released and what the consumer does. Also try a successful send followed by failed cleanup. Would retrying repeat an accepted delivery?

## Separate reasons for stopping

Compare a transient failure followed by recovery, a permanent refusal, explicit cancellation and persistent transient failures through the retry limit. Record attempt counts, delays and the terminal signal. Advance past a timeout, let the replacement attempt finish, then release the original callback. Reverse the order as a control. Check which attempt owns the receipt and whether old cleanup clears new work.

If routing depends on message text, hold the underlying failure constant and replay two documented or observed wordings from supported providers or versions. Cite their sources. Compare any stable machine code with the text-based decision. Try an unknown code and verify that the responsible party still sees a failure. For capability detection, compare genuine absence with authorization denial and timeout. Establish which results permit the fallback and whether it still delivers the promised outcome.

## Inspect each destination for sensitive details

Choose a synthetic marker for a field protected by an applicable rule. Introduce it through the real input path, then trigger the same rejection with and without the marker. Trace nested causes, rendered messages, retry records, structured logs, telemetry and user responses to their actual audiences using local collectors. Check raw and transformed forms at each exit. Capture only safe evidence of presence or removal. Confirm authorized recipients can still distinguish a retryable fault from a permanent refusal after redaction.

## Record the pair

For each case, save the changed condition, the unchanged control, execution order and the final consumer's result. Cite the exact branch or assertion explaining any cleared concern. Label paths traced only in code. Report missing fixtures or unobserved required outcomes explicitly and identify the smallest additional check that would settle them.
