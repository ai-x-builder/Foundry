# How to tell what a test protects

Consider a museum's label printer. A curator submits one label. The spooler accepts jobs by ticket and returns the original job for repeated uses of that ticket. If an acknowledgement times out, the client may retry once. A confirmed job should appear once in the queue. After two timeouts the curator should see “unconfirmed” and be able to reconcile the ticket. The first request might already have succeeded.

Use the project's actual contract in place of these example rules. Keep a short record for each candidate case showing its runner, inputs, path through production code, observable result and decisive check.

## Find the cases the project can run

Start with the documented command and the build or CI configuration for the relevant target. Follow suite registration, discovery patterns, tags and platform conditions. Check disabled rows, skips, expected failures, optional services and shards. Distinguish a case run by default from one available only in a separate job. An empty selection can exit successfully. Where execution matters, confirm the case names, parameters and results in the runner's output.

Search beyond the changed symbol. For the printer, try the public command, the old adapter name, the timeout code, the label fixture, queue queries and the curator's visible status. Follow callers into integration, end-to-end, contract and property tests. Inspect generated cases, snapshot contents, custom matchers and shared assertions. Check which values generators permit and which fields normalizers discard. Record where you looked and any inaccessible suite before making an absence claim.

## Reconstruct one invocation

Expand the parameter row and all fixture defaults in setup order. Trace the real entry point through validation, dispatch, the selected implementation and the injected collaborator. Check that the runner installs the double on the instance the caller uses. A fixture with an invalid collection ID can satisfy an expected error before the spooler sees a request. A stub that replaces the retrying client itself can manufacture the expected result.

Locate the exact point where failure occurs. A timeout before acceptance and a lost acknowledgement after acceptance look alike to the caller. Only the latter can expose a duplicate in this example. Check that the simulated spooler implements ticket reuse and retains earlier jobs. A map indexed by label text could silently collapse two jobs with different tickets.

Wait for the operation's terminal signal and observe the queue after pending work settles. Follow returned promises, scheduled retries, cancellation and callback assertions. Verify that asynchronous failures reach the runner. Use fresh tickets and isolated queues to exclude residue from other tests. If order matters, compare the case alone with the relevant sequence.

If a shared fake changed, check each affected use. Choose the narrowest stable entry that retains the behavior in question. Move to an integration case if a unit fixture replaces that behavior.

## Look for a result that separates two versions

Suppose a developer moves ticket allocation inside the retry loop. The first job is accepted, its reply is lost, and the retry creates a second job. A case that asserts only “confirmed” still passes. So can a case that counts exactly two transport calls. Check for a queue count, a ticket identity check or any indirect protection elsewhere before concluding this error escapes.

Use adjacent controls to distinguish failures.

| Spooler behavior | Expected evidence |
|---|---|
| Acknowledges immediately | Confirmed, one new job |
| Accepts but loses the first reply, then acknowledges | Confirmed, one new job for the submission |
| Loses both replies after accepting | Unconfirmed after the permitted retry, one recoverable job under the original ticket |

The queue observation survives changes to the retry implementation. To challenge a redundancy claim, also submit two independent requests for identical label text. Both should print. This catches deduplication by content that the single-submission cases would miss. Check whether a cheaper fixture can actually lose a reply **after** persisting a job and expose both queue entries.

## Calibrate the evidence

A static trace can show that a matcher ignores job count. It cannot establish that a particular CI job ran. Cite the inspected expressions and label inferred results. If the conclusion depends on runtime scheduling, discovery or an unavailable platform, specify the smallest observation still needed.

When authorized, use a verified disposable copy with isolated local data and no external effects. Run the relevant project cases unchanged first. In a separate copy introduce just the plausible ticket allocation error. Hold runner selection, inputs and timing controls constant. Compare the same cases and confirm the wrong queue state really occurs. A compilation failure or unrelated timeout cannot demonstrate sensitivity to duplicate jobs.

If useful, try a separate reviewer probe that checks the queue on both versions. Confirm it passes on the good version and fails on the faulty one for the expected reason. Identify this probe as reviewer evidence. Only checks already shipped with the project count toward existing protection. Report the exact selection and outcomes, including skips, and limit execution claims to what ran. If an existing assertion catches the error, cite it and withdraw that counterexample.
