# Feature checklist and decision rules

## Identify features and potential gaps

Treat an independent user goal, a self-contained flow, or a key state transition as a core feature. Group fields, assets, event tracking, and implementation components under the relevant feature unless they represent distinct user behavior or business states. Infer omitted features only from explicit goals, existing flows, necessary state transitions, or explicit references.

For each feature, record the facts and traceable source locations. Check all applicable elements.

- Identify the goal, affected users or entities, scenarios, triggers, prerequisites, primary flow, feedback, exit conditions, and expected results.
- Check core rules, branches, boundaries, exceptions, fallbacks, empty states, and state transitions for omissions, contradictions, or multiple readings.
- Check terms, enumerated values, state names, metric definitions, and other business definitions for consistent meaning.

Use positive evidence of applicability for the following checks. Skip inapplicable items.

| When the requirement involves | Also check |
|---|---|
| Multiple roles, platforms, or scenarios | Differences in behavior, scope, and rules for each |
| Policies, configuration, experiments, or recommendations | Triggers, priority, mutual exclusions, and fallbacks |
| Metrics, data definitions, or impact assessment | Measurement scope, attribution, and success criteria |
| Existing users, historical content, previous states, or failure paths | Legacy data, empty and error states, and recovery rules |
| Compliance, privacy, risk controls, sensitive data, or algorithmic recommendations | Collection, display, use, restrictions, and what users can perceive |

### Business metric definitions

For each explicit metric, ask whether two readers could count the same activity differently. Identify the business result, the unit counted, who qualifies and what counts as success. Check how repeat attempts, multiple successes, paths, reporting periods and conversion windows affect the answer where relevant. For a rate or ratio, check the numerator, denominator and eligibility rules for each. Do not add a denominator to a count or amount.

Show how a missing decision changes the result. For example, a user succeeds directly and later succeeds from a saved draft. If the PRD requires mutually exclusive user counts by path, which success determines the user's group? If the PRD already says the first success decides, a missing link between saves and completions is solely a material gap. Keep the feature's coverage unchanged for that gap.

### Trace consequential branches

For flows involving charges, entitlements, eligibility, permissions, usage limits or key state changes, follow each applicable branch from its trigger to the user's resulting state and next permitted action. Check failure of a required step even when the PRD describes only success. Use the stated steps and dependencies to establish which exits are possible. Skip variations that leave the business outcome unchanged.

| Where to look | What to establish |
|---|---|
| A prerequisite fails or the user cancels | Check each exit separately. What was committed or consumed, what remains valid, and under what conditions can the user resume or start over? |
| An operation succeeds in stages | Distinguish initiation, operation success, entitlement taking effect and final completion where applicable. If a later step fails or remains pending, check the user's assets, access and recovery options at that point. |
| Several rules apply together | Check reachable combinations where the result depends on how the rules interact or which takes priority. For example, when one limit allows a prompt but another prevents the action, check whether the prompt appears and whether it consumes an allowance. |
| An interruption ends | Check whether the original action continues automatically, needs renewed confirmation or ends. Identify when any charge or use of quota takes effect. Returning to a screen alone establishes none of these outcomes. |
| A right expires, lapses or is withdrawn | Follow the effect on access and any dependent actions in scope, such as renewal. |

For example, a server quote determines whether the user must confirm a price change. If the quote fails, what happens to the pending submission? If the user declines the new price, which amount and confirmation rule apply on the next attempt? A rule that settles one exit may leave the other open. Check for a common recovery rule before raising either question.

For a decision already marked pending, cite the original passage and trace its impact across features. For example, an undecided membership duration can leave both the expiry date and the start of a renewal window open. Count the duration decision once if it settles both dates.

## Screen each candidate

Retain a candidate only when all four questions have concrete answers.

1. **Why does this apply?** The PRD, an authoritative reference, a rule explicitly carried over, or a required transition must establish the scenario. Matching code evidence can explain a retained rule. An old entry point, role, or flag alone cannot put it in scope. Experience and industry conventions may suggest questions but cannot establish facts.
2. **What is ambiguous or missing?** Identify competing readings supported by the text, or a fact necessary for the primary flow, a consequential branch, a state transition, or a business definition. When the PRD requires uniform reuse, matching code evidence may reveal different existing outcomes under identical conditions.
3. **Which product outcome changes?** Show the difference in core user behavior, scope, eligibility, permissions, entitlements, costs, key states, frequency limits, meaning of an action, explicitly required outcomes, or data definitions. Discard purely editorial issues, engineering difficulty, scheduling concerns, and integration risks.
4. **What must stakeholders decide?** Check nearby rules, authoritative references, and the narrowest safe interpretation first. Keep the question only if stakeholders still need to choose or confirm a material outcome. Multiple possible implementations alone do not require a business decision.

A missing deliverable belongs to completeness alone when supplying it requires no product choice. For example, a missing event parameter list does not by itself change the meaning, counting, or attribution of an event. Require evidence of a specific unresolved product or measurement rule before assigning a clarity issue or lowering feature coverage. A deadline for supplying the material does not establish that rule.

### Resolve low-risk details

A candidate is safely resolved when nearby rules or explicit references support an interpretation, or a minimal low-risk assumption suffices without direct support. It must be easy to reverse, leave core decisions untouched, consume no unconfirmed allowance, cause no irreversible state change, and require no choice between product outcomes. Drop it without lowering coverage. List such working assumptions only on explicit request, separately from issues and without B/C IDs.

- If a state or allowance advances only on success or actual visibility, words like “first”, “once”, or “no retry this time” do not establish that a failed attempt consumes the opportunity. For a reversible, noncritical fallback, end this attempt, keep the success state unchanged, and reassess at the next trigger already defined in the PRD. Recheck the impact if failure explicitly consumes an opportunity or retry timing affects a key outcome. Keep a fallback question only if the alternatives produce material differences requiring a business decision.
- An undefined “session” or similar boundary matters if it controls eligibility, entitlements, counts, persistent states, a key result, or the validity of an explicit policy. Narrow suppression of requests after a noncritical failure may be safely resolved.
- Ask only about the unresolved product outcome or measurement rule. Leave timeout duration, retry mechanics, callback order and caching to implementation. Changes in actual impression volume, optional content timing, or internal request counts alone do not establish ambiguity in a metric or its attribution.

## Classify independent decisions

Merge the same factual gap across features and categories only when one answer resolves it. To test independence, assume one fact is settled. If another still needs a decision that independently changes an outcome, split them. For example, a batch operation's target population and its completion criteria may need separate answers.

Classify by the impact of each decision. Unrelated work that can proceed and unavailable sources do not change severity. Assign stable IDs within each level, such as `B1`, `B2`, `C1`, and `C2`. Count each unique ID once.

- **Blocker (B).** A confirmed gap prevents safe progress because the affected users or entities, primary flow, or a key outcome cannot be determined. A gap also qualifies when it directly blocks a specific step explicitly required by the PRD or an applicable standard. Cite the rule or prerequisite. Under **Interim handling**, state the blocked step or undetermined result and the decision needed to resolve it. Do not use the clarification categories below for a blocker.
- **Needs clarification (C).** The core requirement is understandable and relevant work can proceed, yet a necessary addition or decision remains open. Specify what must be supplied or decided. A secondary branch with no safe assumption does not automatically block the primary flow.

If the only primary flow says “To be added” and nothing else describes it, the missing flow blocks progress. If its sole authoritative attachment is inaccessible, the flow is unverifiable. Consult the [calibration cases](calibration-cases.md) when severity, a possible omission, or the safety of an assumption is hard to judge.

### Interim handling for C issues only

Assess safety first, then choose one approach per issue. Keep the decision open even when an interim reading allows work to continue. Never present that reading as a confirmed requirement.

1. **Provisional interpretation.** When safe, give the reading supported by nearby rules, designated references, or explicitly retained behavior. Cite the basis and mark it pending confirmation.
2. **Assumption.** If evidence is insufficient, a narrow, reversible assumption may preserve the confirmed primary flow while leaving the decision visible. Explain why it is safe and what would invalidate it. It must not broaden scope, use unconfirmed allowances, or settle any of the decisions listed below.
3. **No safe assumption.** Explain specifically what stakeholders must decide and why. Use this approach even if evidence favors one reading when core rules conflict or consequences would be difficult to reverse. It also applies when the choice determines eligibility, permissions, entitlements, costs, privacy, compliance, frequency limits and who they apply to, key states, core results, critical metrics and attribution, or responsibilities across roles. Do not use this as a default or force an assumption for variety.
