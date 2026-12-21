# Foundry workflow design

The [PRD plugin](../plugins/prd/README.md) supports combined reviews, completeness checks, clarity reviews, evidence gathering, and independent investment reviews. It works on its own today. The Foundry coordinator and the Review, Bugfix, and Feature plugins are still scaffolds.

## Responsibilities

- **Marketplace** — Registers each plugin's name, source, and installation policy. Plugins can be installed, upgraded, and rolled back independently.
- **Plugin** — Each plugin has a distinct role. In the proposed workflow, Foundry coordinates work across PRD, Review, Bugfix, and Feature.
- **Skill** — A skill is an action you can invoke within a plugin. Skills and their reference files ship with the plugin.

## How PRD works today

When you mention `@PRD`, Codex uses the request and conversation to choose a skill within PRD. For example, `@PRD Identify ambiguous requirements.` asks for a clarity review. You can also select it directly with `$prd:clarity-review`. The [PRD guide](../plugins/prd/README.md#choose-a-review) covers both ways to request each review.

The combined reviewer (`$prd:reviewer`) gives `$prd:completeness-review` and `$prd:clarity-review` the same PRD version and scope. When an unresolved question about existing behavior could change a finding, the reviewer can ask `$prd:review-evidence` to check permitted sources. Only the clarity review uses the resulting evidence. The combined report counts each independent issue once. A standalone clarity review can use supplied evidence but never starts an investigation.

`$prd:ceo-review` assesses whether a proposal merits investment now and how much to commit. It runs separately using only the supplied materials. Its recommendation stays outside the combined review's issue counts and does not grant approval to start work.

## Planned workflow

The diagram and collaboration principles below describe a proposed Foundry coordinator for tasks that span plugins. Today's PRD reviews run without that coordinator.

```mermaid
flowchart TD
    A[Receive a request or resume a task] --> B[Clarify the goal and acceptance criteria]
    B --> C{Foundry checks progress}
    C -->|Goal met| Z[Deliver results and conclusions]
    C -->|Pause needed| W[Record progress and conditions for resuming]
    W -->|Resume| A
    C -->|Ready to proceed| D{Route by goal}
    D -->|Product rules and documentation| P[PRD]
    D -->|Review changes| R[Review]
    D -->|Investigate and fix bugs| X[Bugfix]
    D -->|Implement and verify features| F[Feature]
    P --> J[Return results, evidence, and open items]
    R --> J
    X --> J
    F --> J
    J --> C
```

## Collaboration principles

1. Use a specialized plugin directly for a standalone task. When a task spans several stages, Foundry chooses the next step based on the deliverable the user requested.
2. Keep a single record of progress and acceptance for each task. Specialized plugins return their findings. Foundry tracks the remaining work and decides when to stop.
3. Use public entry points and shared deliverables to coordinate across plugins. Avoid reading another plugin's internal files or relying on a specific installation path.
4. Work toward the outcome the user requested and stop there. For a review, deliver the report. For a fix, also verify the changes and the results of retesting. If a required capability is unavailable, explain what remains unfinished.
