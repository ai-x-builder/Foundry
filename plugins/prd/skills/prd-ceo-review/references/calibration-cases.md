# Decision calibration examples

Each hypothetical scenario stands on its own and illustrates when to choose one recommendation over another. Do not carry the conditions, thresholds, or conclusions from these examples into an actual report.

## What evidence would change the recommendation?

| Scenario | Example judgment |
|---|---|
| The click-through rate at a new entry point has risen. The team can cheaply check whether the original entry point lost traffic and whether total outcomes changed. | **Validate first**. Compare the target outcome for the same eligible users over the same period, counting each outcome only once across entry points. Measure any losses to the feature displaced by the new entry point. If users simply switched entry points, do not expand. |
| A comparable control group shows stable net benefits. Guardrail metrics have held steady or improved, the window of opportunity is approaching, and a smaller pilot would save little. | **Proceed**. Implement the scope supported by the evidence. Specify when to review the results and what would trigger a rollback. There is no need to repeat the validation. |
| The expected benefits are credible, but the only team that can deliver the work has a more urgent commitment. Further research cannot change the current resource constraint. | **Defer**. Specify when to reassess once resources become available or a viable alternative emerges. Avoid labeling the project as low value on that basis alone. |
| Repeated tests using consistent measures show a decline in overall benefits. The existing solution already meets the core need. | **Do not proceed**. Keep the existing solution and identify which new user segments or what new cost evidence could overturn the decision. |
| A service must migrate by a confirmed deadline. The minimum migration is authorized and feasible, and the proposal includes an optional redesign. | **Proceed** with the minimum work required for migration. Base the decision on the risk of disruption, the migration completion rate, and the ability to roll back. Assess the redesign on its own merits before including it in the initial scope. |
| The only material available is a description of the requirement or an implementation excerpt from a single platform. | Confirm only what the source supports. If an inexpensive test can check the core assumption, consider validating first. If a prerequisite is missing and cannot be verified yet, defer and explain what would allow work to resume. |
| A service has a mandatory cutoff. The only decision is whether to begin now, and the required authorization cannot arrive this cycle. | **Defer** the start. State the consequences of missing the cutoff and reassess as soon as authorization becomes effective. A further pilot cannot remove this constraint. |
| A temporary, reversible reservation preserves an opportunity without displacing other work. Permission to build is pending. The decision concerns only the reservation. | **Proceed** with the reservation if its value is supported. Specify when to release it and which later action needs separate approval. |
| A rollout must avoid increasing support demand. Incidents per user stayed flat, but exposure will grow. A quick check can establish whether the limit covers totals or rates. | **Validate first**. Lead with the unresolved definition and withhold expansion. Confirm the metric and compare like periods at the proposed scale. Reuse existing evidence if sufficient. |
| Every permitted rollout size would breach a non-negotiable capacity limit. Conversion improves. | **Do not proceed** with the proposed rollout. Identify any viable alternative and which change to the design or evidence would justify reconsideration. |

## Estimating business impact

### Compare equivalent outcomes

Use one target population, time period, currency, and definition of a valid order. Align eligibility, refund windows, and attribution. Deduplicate across entry points. If the total already reflects a shift between channels, do not subtract that shift again. With unequal group sizes, compare orders per eligible user before projecting totals. Explain any assumption required to transfer the results.

For each option, let **Q** be expected valid orders in the period, **m** the contribution per order after that option's variable costs, and **K** the remaining attributable costs in the period. Use 0 for the baseline and 1 for the proposed scope.

- Project each option separately. `Q = target eligible users × observed valid orders / observed eligible users`.
- Incremental valid orders are `Q1 − Q0`. With a reliable control, this equals the target population times the difference in orders per eligible user.
- **Incremental net contribution** is `(Q1 × m1 − K1) − (Q0 × m0 − K0)`. Count discounts, refunds, and variable costs once. Deduct only costs that have not already been included.
- Use `(Q1 − Q0) × m − (K1 − K0)` only for a common unit contribution. When unit contribution changes, the full calculation includes the effect on baseline orders too. If margins vary by segment, sum the segment contributions before deducting shared costs once.
- For expansion, use the smaller scope as the baseline. Include only changes caused by expanding, including changes to existing orders. Separate one-time and recurring costs. State the period to which each applies.

### Distinguish break-even from positive gain

When `m1 > 0` is constant and remaining costs are fixed over the relevant range, the proposed option matches the baseline at `Q* = (Q0 × m0 + K1 − K0) / m1` total orders. The smallest whole order count that avoids a loss is `max(0, ceil(Q*))`. A strictly positive gain requires `max(0, floor(Q*) + 1)`. Apply feasibility limits to both. For nonpositive or changing margins, compare feasible totals directly. A calculated threshold is not an observed outcome or an approved business target.

**Illustration.** In one month, the baseline yields 100 orders × $6 per order = $600. The proposal yields 110 × $5 less $20 in additional fixed costs = $530. Ten more orders reduce net contribution by $70. At that margin, 124 total orders break even and 125 yield a positive gain. Using only the ten extra orders to estimate the gain would miss the $1 reduction on each of the original 100.

### When data are limited

State missing inputs, decision thresholds, and what would change the result. Do not monetize clicks directly. Keep nonmonetary benefits and binding experience, safety, and delivery constraints separate. A positive estimate cannot override a prohibited loss. If no defensible monetary estimate exists, use direct measures such as time saved, risk exposure, or completion rate.
