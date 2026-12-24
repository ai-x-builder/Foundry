---
name: investigate-data
description: "Quantify counts, rates, distributions, trends and differences across periods, cohorts or experiment groups. Check definitions and data quality. Report measurements and uncertainty. Questions about what caused a change belong to causal investigation."
---

# Investigate data

Apply the [evidence guide](../../references/evidence.md) before inspecting the target. Identify the quantity or comparison requested and the smallest source that supports it.

## Make the comparison reproducible

1. Define the population, unit of analysis, inclusion rules, time window and time zone as relevant. For rates, identify the numerator and eligible denominator. Distinguish people, requests and events. Count retries according to the metric definition.
2. Check coverage and comparability. Look for missing periods, duplicates, join multiplication, late events, sampling or changes in instrumentation. For experiments, verify group assignment, exposure and the observation window before comparing groups.
3. Compute the requested result from permitted evidence. Check arithmetic against totals or a small independent calculation. Before aggregating, verify that counts are additive at the requested grain. Deduplicate overlapping groups when possible. If overlap is unknown and affects the result, report that the aggregate cannot be determined. Distinguish percentage points from relative change. A zero denominator leaves a rate undefined. Missing observations do not imply zero.
4. For trends or gaps, inspect relevant segments and changes in group mix when the data supports it. State the limits of small samples, incomplete windows or unmeasured uncertainty. If the necessary data is unavailable, give the narrowest useful calculation or query to run and label it as proposed.

## Report the measurements

Use the [report guide](../../references/report.md). Include the relevant counts, units, filters and calculation with the comparison. Make any exclusions or uncertainty visible beside the affected result. Keep associations and possible explanations separate from measured differences. Stop at the requested analysis without claiming a cause from a pattern alone.
