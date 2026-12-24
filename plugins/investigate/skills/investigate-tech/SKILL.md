---
name: investigate-tech
description: "Explain how a system works, trace dependencies or metric definitions, compare implementations, or assess technical options and feasibility. Return verified behavior, constraints and tradeoffs. Leave feature specifications and implementation to their owners."
---

# Investigate a technical question

Apply the [evidence guide](../../references/evidence.md) before inspecting the target. Identify the mechanism, compatibility question or decision the user needs to understand. Establish relevant versions, platforms and constraints.

## Trace behavior or evaluate options

- **Existing behavior.** Start at the relevant entry point. Follow the conditions, calls, state changes and data transformations that determine the answer. Check configuration, feature flags and alternate paths when they affect the result. For a metric, trace the event, counting unit and aggregation rule.
- **Differences and dependencies.** Compare the same scenario on each target. Identify the first material difference and who consumes the result. Separate a declared dependency from a reachable use.
- **Feasibility and options.** Establish the current capability and the conditions a solution must satisfy. Check versioned primary sources and, when useful and authorized, a small isolated probe. Compare options against the same constraints, including compatibility, operational cost and risks where relevant. Identify the assumption or experiment that could change the recommendation.

## Report the technical findings

Use the [report guide](../../references/report.md). Cite the path or source behind each conclusion. Distinguish documented intent, behavior inferred from code and behavior actually observed. Identify any untested environment or configuration that limits the answer. For feasibility, explain what can work, under which conditions and what remains unknown. Stop before writing an implementation specification or changing the system.
