# From an observation to a delivery decision

## Design decision

An observation such as “opening a conversation feels slow” leaves several questions open.
An existing cache might be broken, a new cache might be useful, or most of the wait might
come from layout. Choosing a repair first would assume a contract and a cause. Choosing a
feature first could build something that does not improve the measured outcome.

Give Foundry a separate planning skill. The planner consumes evidence, tests the proposed
approach against the goal and names the work to commission. The workflow owns investigation,
dispatch, recovery and delivery. A user can take the plan away without starting any work.
The [workflow guide](workflow.md#how-foundry-coordinates-work) describes the operating procedure.

## Boundaries

```mermaid
flowchart TD
    Goal["User goal and constraints"] -->|Open questions| Investigate["Investigate"]
    Goal -->|Existing evidence| Plan["Foundry Plan"]
    Investigate --> Report["Findings and limits"]
    Report -->|Further work requested| Plan
    Plan -->|Requested drafts| Issue["Issue"]
    Plan -->|Authorized work| Execute["Specialist execution"]
    Plan -->|Incompatible method| Decision["User decision"]
    Decision -->|Revised direction| Plan
    Execute --> Review["Independent checks and Review"]
    Review -->|Correction| Execute
    Review -->|Single task passes| Deliver["Delivery decision"]
    Review -->|All tasks complete| Final["Final version and joint checks"]
    Final -->|Current evidence| Deliver
    Final -->|Implementation failure| Execute
    Final -->|Assignment changes| Plan
    Final -->|Cause in doubt| Investigate
```

| Decision | Evidence or output | Owner |
| --- | --- | --- |
| What is known? | A scoped explanation, measurement or feasibility finding, with version, sources and gaps | Investigate, when needed |
| Which findings affect the goal? | A short synthesis linking the original observations and conflicting evidence | Foundry |
| What should change? | A plan mapping obligations to outcomes, owners, dependencies, checks and open choices | Foundry Plan |
| Is a ticket needed? | Drafts for the agreed scopes, only on request | Issue |
| How should each change be made and checked? | The specialist's implementation, tests, review and decision on the same candidate | Each task owner with Review |
| Do the results work together? | Current owner evidence and independent observations for cross-task requirements | Foundry with independent verifiers |
| What can be claimed? | The outcome against the original goal, evidence, limitations and recovery information | The coordinating workflow |

These are separate decisions. The same evidence may answer several of them. For instance, a
trace already supplied by the user can establish a regression without another investigation.
An investigation request in a ticket describes future work. It cannot replace measured findings.
Keep the user's required method distinct from a suggestion. When a required method conflicts
with the evidence, leave the affected work open for the user's decision.

## One example, several paths

For a slow conversation screen, compare the same build conditions, device class, data volume,
cache state and definition of first usable content. Record a baseline and use the user's
success criterion. A faster local sample cannot establish a production percentile.

- A lookup violates the existing cache contract. Route the repair and regression coverage together to Bugfix.
- Opening offline is a new requirement. Route that behavior to Feature, including the behavior to preserve.
- Both outcomes are requested. Plan them separately and retain “a restored conversation shows each message once after reconnect” as a joint check if required.
- Layout dominates and the user requires a cache-only change. Report the conflict and the smallest decision needed. An unexplained slowdown alone does not authorize either change.

## Revising a running plan

Plan before initializing a multi-task run. Keep single outcomes with their specialist.
Pin any investigation records separately from original sources. Preserve the original baseline,
requirement IDs and joint obligations across revisions. A revision can redistribute work,
adjust dependencies and change owners within the same mandate, subject to the
[existing child records and review obligations](../plugins/foundry/references/records.md#revise-a-plan).
An actual change of mandate needs an explicit user decision and a reconciled baseline.

Use one atomic revision after writers and outstanding checks have stopped. Preserve the old plan,
round, results, progress references, authors and cumulative paths. Retain unaffected work.
Reassess changed tasks and their dependents. Keep started work traceable under its ID,
including trial changes, open findings and correction counts held by the specialist.
Require fresh final evidence after a revision. A new plan grants neither approval nor extra repairs.

## Acceptance

Exercise the [workflow cases](../tests/foundry/cases.md) with the same observation and different
requests. Compare investigation only, planning only, drafting and execution. Check that missing
evidence or a conflicting method stops the affected action. Test revisions with unfinished work,
stale inputs and outstanding verifiers. Confirm an unchanged sibling survives, a dependent is
revisited and no old proof can approve a new round.
