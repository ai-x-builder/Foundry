# Runtime observations

Use runtime observations to answer what actually happened during a particular operation, over a period of time, or within another defined scope. Record observations separately from implementation rules and keep the three source tiers intact.

## When to read records

- Check the necessary logs, execution records, configuration snapshots, transaction acknowledgments, or statistics only when the question concerns actual events and the user provides matching records or explicitly authorizes read-only access. Stay within the permitted subjects, times, and environments. If the user supplies only files, read only those files. Do not query platforms, fetch extra data, or run the system on your own.
- If the user asks only about a general rule, do not start checking observations just because you find a log link. If the user asks only about a specific occurrence, a separate code investigation is optional. If no usable records are available, state which outcome remains unconfirmed and what minimum evidence you need. Do not substitute defaults, documentation, or API definitions for actual records.

## Verify the links between records before reporting outcomes

1. Record the subject, environment, applicable version, event time and time zone, record source, and coverage. Distinguish the event time from the access time. Identify any unknowns. Specify whether the records cover one operation, a sample, a group, or the entire population.
2. Link records for the same operation through verifiable correlation fields. Distinguish separate attempts, retries, duplicate records, and the order of events. Explain how you linked the records without exposing real personal identifiers, raw logs, or full requests. If timestamps are close but no reliable link exists, do not combine records into one successful operation.
3. Determine the outcome from what each record actually means. Acceptance of a request, completion of processing, delivery reported by a provider, and a user reading the message are distinct outcomes. A missing receipt does not establish failure. A single sample cannot establish a general rule or support conclusions for an entire day or all users. For aggregate conclusions, check the denominator, time window, deduplication, and missing records.
4. If the records disagree with the code path, recheck the environment, version, feature flags, time, and identity of the sample. Document the implementation conditions and actual records separately, retaining any unexplained differences. Records establish only the observed outcomes within their scope. They cannot fill gaps in a code call chain or decide new rules for the product team.

## Include observations in the report

Use the label “Runtime observations” and link each observation to its entry by E ID and requested outcome. If the user asks about both an individual case and the whole population, assign different IDs and state each scope. Cite a traceable, redacted source. Specify what it proves and what you cannot infer. A brief report may use a dedicated column in the evidence table. A detailed report may use a separate subsection. Omit observations when the question does not concern actual events.

For example, the sender's code proves only that it submits a send request. A matching receipt for one message shows that the provider reported delivery. If the user asks about both the implementation and this occurrence, report “E1 · Delivery implementation — Partially verified. Code evidence ends at submission” and “E2 · Delivery of this message — Runtime observations show that the provider reported delivery. Whether the user read it remains unconfirmed.” Do not change E1 to Verified.
