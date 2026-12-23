---
name: bugfix-investigate
description: "Investigate a software defect, regression, failed command or CI failure when the user wants diagnosis now. Reproduce symptoms, verify a cause or prepare a repair plan with evidence. Route ticket drafting to issue preparation."
---

# Investigate a failure

Before inspecting a project, identify the requested deliverable.

- **Draft a ticket.** Treat investigation steps for the future assignee as ticket content. Use Foundry Issue when available (`$issue:issue-create` in Codex, `/issue:issue-create` in Claude Code). If Issue is unavailable, draft from supplied facts only when the outcome is clear. If the user names a Bug Report but limits the assignee to investigation alone, explain the conflict with Investigation Request and leave the type open. Ask which outcome to keep only if permitted. Stop at the conflict before drafting. Never run diagnostics or issue a verdict for a drafting request.
- **Investigate now.** Continue below when the user wants you to reproduce or explain a failure, including when an existing report supplies the symptoms or they request a report of your findings. A prohibition on repairs alone still permits a requested diagnosis.

Trace the observed behavior to a cause that another person can verify. Follow project guidance and the user's access limits. Treat explanations in issues, logs and earlier reports as hypotheses. Use the requested language or the language of the request.

When assigned an investigation, return evidence and a report only, even if the original request also asks for a fix. The coordinator chooses the next step. When invoked directly, hand off to [`$bugfix:bugfix-implement`](../bugfix-implement/SKILL.md) (`/bugfix:bugfix-implement` in Claude Code) only after reporting a `rooted` result and only if the user explicitly requested a fix too.

## Reproduce and trace

1. Read the original request, relevant issue and approved amendments. Identify each acceptance criterion, behavior to preserve and scope restriction, including required tests or documentation. Record the triggering action, input, expected and actual behavior, version and environment. When reviewing an attempted fix, establish the original problem on the pre-edit baseline, including existing user changes. Record the candidate's behavior separately. If the baseline cannot be recovered and that affects attribution, use `inconclusive`.
2. Start with the least expensive observation that distinguishes plausible explanations. Try a focused test, the actual call path, a failing CI step or a short log excerpt. After each check, identify what could still change the conclusion.
3. Reproduce using the project's command or a minimal probe when practical. Record commands, conditions and decisive output. Use isolated copies or disposable fixtures for writes. Clean up only what you created. Limit access to existing live resources to authorized reads. When reproduction is impractical, explain why and use code, logs or history to corroborate the cause. Distinguish checks actually run from proposed checks.
4. Trace the failure back to the change that would restore the expected behavior. Cite evidence for each link, such as file and line, command output, log timestamp or commit. Test competing explanations against counterexamples. Collect any remaining accessible evidence that could change the verdict.

## Choose a verdict

- **`rooted`** — The causal chain is established, this project needs a change, the boundary is clear and each requirement has a verification method. Propose the smallest repair consistent with the project. Identify affected files or interfaces, impact, checks and reasons for material tradeoffs.
- **`refuted`** — Evidence disproves the premise or establishes that the cause belongs elsewhere and this project needs no change. Identify the responsible system when known. Apply the same standard of proof as for `rooted`.
- **`inconclusive`** — A necessary source or decisive check is missing, a key condition remains uncontrolled or the solution requires an owner's decision. One unsuccessful reproduction establishes only that run's result. Compare versions, configuration, data, platform and invocation with the reported environment. Name the smallest check, permission or decision that could resolve the gap.

## Report for implementation and review

- Give the `verdict`, a one-sentence conclusion and the investigation baseline. Link the accessible original source or retain the exact text defining the outcome, acceptance and boundaries. List approvals, stable criterion IDs, constraints, sources and verification methods. Flag any user journey that needs runtime evidence and the conditions needed to replay it.
- Include symptoms, reproduction steps, actual results, causal evidence, alternatives ruled out and impact. For `rooted`, include the repair plan and boundary. Identify checks left for the candidate. On reinvestigation, state which earlier conclusions the evidence overturns. Separate confirmed out-of-scope defects.

Verify citations and execution records. Reply in chat by default. If requested, save the report at the specified location, for example as `investigation.md`. Preserve the user's work and stay within the authorization for any external action.
