---
name: feature-product
description: "Write, revise or check PRODUCT.md for one feature from a request, PRD, issue, design or existing specification. Use to define observable behavior, edge cases and scope before technical design. Stop at the product decision."
---

# Define the behavior of one feature

Produce the product specification in the user's language. Follow the [shared handoff](../../references/handoff.md). Keep the target code read-only. Work only on PRODUCT. `feature:feature-workflow` owns approvals, checkpoints and progression to TECH.

## Establish what the consumer can rely on

1. Read the original request, permitted sources, approved amendments and any existing behavior IDs. Identify the intended consumer and outcome. A UI user sees screens and interactions. API and library callers see operations, results and errors. A command user sees output and exit status. A data reader sees what survives save, reload and upgrade.
2. Keep the assigned outcome narrow. Separate observed behavior from requested behavior. Preserve explicit constraints, compatibility promises, required deliverables and exclusions. A confirmed amendment supersedes older examples for the same scope. Record what it replaced. Unadopted proposals stay outside confirmed obligations and do not block an already decided scope. If the authority or scope of conflicting sources is unclear, preserve both as an open decision.
3. When an existing product specification covers the request, check its version, sources and coverage using the same rules as a new draft. Revise only where authorized.
4. For interface work, establish whether a design exists from the materials or ask when missing design intent would affect the result. Before drafting behavior, apply the [design scope and visual contract](../../references/design.md). For nonvisual work omit design questions and sections.
5. If no usable request is available, identify the smallest missing input. Otherwise draft the supported behavior now, keeping unresolved choices distinct. Honor limits on follow-up questions throughout.

## Write PRODUCT.md

Read the [product format, boundary checklist and examples](references/product.md). Start with a brief **Summary** and put the observable rules in **Behavior**. Group longer lists by user journey, operation, role or lifecycle state.

- Each behavior gets one stable ID and an observable promise. Keep supplied IDs, including external acceptance IDs. For new behaviors use `B1`, `B2`, … across the entire document. Never restart numbering at a heading or renumber surviving items on revision. Link merged or superseded IDs to their earlier obligations and the authorizing decision.
- Trace the default journey from input through visible states to the result. Check availability, alternate paths, failure, recovery and what must stay unchanged. Use the boundary checklist to catch consequential omissions. Include only applicable, supported rules. Never turn a checklist prompt into an invented limit, default or requirement.
- Use a BDD example when two plausible interpretations produce different outcomes. Under the complete parent rule, give it a stable ID such as `B4-E1`, a scenario title and concrete conditions, action and result. Use Given / When / Then when helpful. Skip obvious restatements. Resolve any conflict with a current rule before treating the affected behavior as settled.
- Use Mermaid only if a flowchart clarifies branching choices, a state diagram clarifies a lifecycle, or a sequence diagram clarifies interactions across visible participants. Explain the key decision in prose and tie paths to numbered behaviors. Skip diagrams for simple linear changes.
- Keep internal types, algorithms, storage choices, implementation steps, test plans and validation commands out of PRODUCT. Retain any explicitly mandated engineering constraint or proof as a sourced obligation. Leave its method to TECH. Avoid a duplicate acceptance checklist.

## Clarify one decision at a time

1. List all unresolved blockers briefly as statements with affected IDs. A blocker changes observable behavior, scope, compatibility or the ability to use the design. For non-blocking uncertainty record the assumption, impact and why the outcome is unchanged. Leave routine engineering choices to TECH.
2. If blockers remain, ask only one question at a time. Prioritize the choice that most affects the next revision or settles other questions. Ask it directly in a standalone conversation or return it to the coordinator. If questions are disallowed, mark the gaps and stop without asking. If material is missing, identify the needed source.
3. When options help, offer one or two concrete product outcomes and their user-visible consequences. Recommend a choice only when the goal or evidence favors it. Label it as recommended and briefly explain why. Allow another answer. Never treat a suggestion as a default.
4. After each answer update the affected rules, examples and diagrams, preserving IDs and the decision source. Recheck the full blocker list, retire questions the answer settled and ask only the next unresolved one. A clarification resolves only the decisions it actually addresses.

## Hand back PRODUCT

Check against all sources, examples, exclusions and selected designs. Can a reader predict each settled outcome without guessing, even with the examples and diagrams removed?

- Keep readiness in the handoff. Return the specification or location, source and revision, covered IDs, assumptions, open decisions and readiness. Flag any material change that makes TECH stale.
- “Only edit PRODUCT” limits the files you can change. “Return only the document” limits the response too. In the latter case keep unresolved topics in the document, omit the separate handoff and ask no follow-up. Keep process status out of product behavior.

Stop here. Do not request or record approval, write `GATES.json` or checkpoint state, edit TECH or launch another stage.
