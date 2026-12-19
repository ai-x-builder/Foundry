# Investment review report format

Write the report in Chinese. Use exactly one label from the Chinese column, unchanged, in both the report and the reply. Put the requested action in a separate field so the label always refers to a specific commitment.

| English | Chinese |
|---|---|
| Proceed | 建议推进 |
| Validate first | 先验证 |
| Defer | 暂缓 |
| Do not proceed | 不建议推进 |

## Opening decision

A reader who sees only the first paragraph should know what can be committed this cycle, the limit of that commitment, and what could reverse it. Include any unresolved prerequisite that affects the choice, its practical consequence, and the check or event needed to resolve it. Never put a condition that could prevent the recommended action only in the final section.

If the evidence supports a narrower step, name that step explicitly. For example, reserving capacity may preserve an option without committing to delivery. State when to release it and which later decision still requires approval. Distinguish the recommendation from formal approval.

## Template

Replace the placeholders and translate headings and table labels into Chinese. Keep facts, hypotheses, estimates, and recommendations distinct. Cite the relevant section, table row, metric definition, or report ID next to each key fact. Prefer direct links when available.

```markdown
# {Requirement name} · Investment review

**主建议 — {One exact Chinese label}**

**决策对象 — {Action, scope, and decision period}**

{What to commit now and what to withhold. Give the decisive reason. State any condition that could reverse the decision and how it changes the permitted scope.}

Evidence — {Source, version or access time, target population, and review scope}

## Value and timing

- Known facts — {Current user behavior, scale of the problem, strongest evidence and source}
- Key hypothesis — {Expected behavior change, incremental value, weakest link, and strongest competing explanation}
- Priority this cycle — {Documented goal, opportunity window, and consequences of waiting one cycle or taking no action}

## Resource trade-offs

| Option | Expected outcome | Investment and opportunity cost | Decision for this cycle |
|---|---|---|---|
| Status quo | {Current outcome} | {Ongoing cost or risk of delay} | {Choice and rationale} |
| Smallest viable scope | {Value it can deliver or test independently} | {Necessary resources and limitations} | {What to keep} |
| Original proposal | {Additional value over the smaller scope} | {Additional resources and displaced work} | {What to expand or defer} |

## Validation and exit criteria

{Strongest objection, least costly useful check, population, baseline, primary metric, and guardrails. When will results be reviewed? Which results justify expansion, adjustment, stopping, or restarting?}

## Decisions needed

- {Only choices that change scope or timing. Explain how each answer would change the investment.}
```

## Pre-delivery checks

- Read the opening on its own. If any later caveat changes what a reader could approve today, move it up and reconsider the label. State what remains feasible when a deadline and a mandatory prerequisite conflict.
- Merge equivalent options and explain why. Identify the consequence of an infeasible status quo and exclude it from viable choices. The initial scope may be smaller than the proposal.
- Put detailed calculations in an appendix. Identify the formula, units, period, and source of each input. Distinguish a calculated break-even point from a threshold the business has adopted. For a missing threshold, identify what needs agreement and how it would affect the decision. Use time, risk, completion rate, or another direct measure where money is unsuitable.
- Usually list one to three decisions. Omit the section when none remain. Avoid generic requests for more materials, lists of technical changes, and restatements of acceptance checklists.
- Verify sources, links, arithmetic, and wording. The reader should be able to tell which evidence would reverse the recommendation and what to do next.
