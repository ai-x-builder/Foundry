# Reproduce a code finding

Use the authorized comparison and the scope limits that came with the request. For a snippet, identify the visible part of the call chain and any conclusions that would require the rest of it.

## Build a pair of cases

Write down a prediction for a user of the changed code. Choose the smallest input that would disprove it, then vary one thing to get a control. Read the affected files in full where available. Include what was removed, how callers reach the edited code, the next consumer and the tests that should distinguish the cases. Normally stop exploring after two hops from an edit. Within the permitted area, finish a necessary end-to-end trace and follow a proven cause to its other sites.

For example, a photo editor promises to leave the original image intact after an export. Try choosing a different file, then a second name that resolves to the original in a disposable fixture. Check the source bytes after the operation. A new file picker could expose a long-standing overwrite path, or an earlier check could already refuse the second name. Trace the actual path comparison before attributing damage.

Use equivalent starting conditions on both versions when available. Decide separately for each affected route.

- If an earlier failure now reaches another supported caller or costs more to recover from, show the difference.
- If the task promised to eliminate that failure, cite the promise and try the reported steps. The repair can still be outstanding when both versions produce the same result.
- Record a proved, unrelated old problem as a discovery. With only one version available, report the evidence for that version.

Compare new instances with their peers. For example, identify every registered exporter that uses the faulty path check. Give a reproducible way to find the set, state the rule they share and explain how it fails. Run the case against each member, including those that handle it correctly. Keep unexamined members visible as gaps. Combine sites only where the cause and remedy coincide.

## Trace latency-sensitive calls

Apply the [responsiveness checks](../../../references/responsiveness.md) even when the edit contains no wait primitive. Start from the changed caller as well as the operation. Follow dispatch, forwarding methods and the final argument object until you can establish who waits for what, even beyond two hops. Compare the same entry and slow input on the baseline and candidate. An unchanged blocking helper can become a regression at a new call site.

For each path in `code.md`, cite the entry, forwarding sites and final call. Give the executor and wait relationship, effective parameters, slow branch, repetition, fallback and attempted disproof. State whether you confirmed or ruled out the wait, or which evidence is missing. If a required trace stops at an unknown caller, implementation, executor or contract, use `insufficient_evidence` and identify the smallest check to finish it.

## Check a proposed simplification

Identify which requirement the extra path or state serves and the cost it imposes. Look for a facility the project already provides. Walk the alternative through interruption, retries and cleanup as well as normal completion. An export helper that writes directly to the destination may leave a truncated file on cancellation where the current design stages a replacement. Verify all promised effects before recommending removal.

## Choose evidence the environment can support

Use the project's documented invocation and locally available dependencies on authorized, isolated copies. Verify the selected configuration and reproduce environment-sensitive results before calling them regressions. Record exactly which paths executed. Keep inferences from reading the code separate from observations.

Create private test data and temporary resources, including a disposable database if needed. Check the destination before starting. If the probe would touch live data, a service or another user's resources, leave it unrun and state the missing observation. Clean up the fixtures and processes you created.

For a visible interaction, first confirm permission, a suitable browser or device tool and an isolated build using synthetic data. Exercise the journey when possible. For a misleading result, hang or other failure, record the steps and the last observable state. Include a redacted capture when permitted. If interaction is unavailable, continue tracing the code and identify any required behavior that still needs observation.

## Reopen a previous decision

In an assigned follow-up, take every ID from the previous report, including those other specialists raised. Compare the original claim, implementation response and actual repair. Try the control at each relevant exit again. For each ID show what confirms the fix, supports a decline, reproduces the defect or prevents verification. Identify any evidence the original specialist still needs to supply. Check for new failures caused by the repair and distinguish them from earlier oversights. Respect a full recheck when requested. The coordinator owns closure.
