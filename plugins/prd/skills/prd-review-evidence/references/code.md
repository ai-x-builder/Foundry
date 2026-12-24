# P1 · Code evidence

Choose the path to trace based on the outcome you need to establish. What a page displays, whether a request is accepted, whether data is written, and whether a change later takes effect can all be separate outcomes. Investigate only steps that could change the current assessment.

## Locate the code that actually runs

- Start with the source of the trigger and the implementation that determines the outcome. Useful starting points include action names, events, APIs, state fields, job names, and rule IDs. If the question concerns a single rule, first locate where it runs. Avoid assuming a user interface exists.
- Use project documentation, registrations, dependency resolution, configuration precedence, and build or deployment choices to confirm which code the target version actually uses. Exclude disabled implementations, examples, tests, and obsolete directories with the same name. Declarations, interfaces, and binaries support conclusions only about what they expose. If a search finds nothing, recheck which project owns the implementation and which callers use it.
- Record the version from the source you actually inspect. For Git repositories, you can use `git -C <directory> rev-parse --show-toplevel`, `git -C <repository> status --short --branch`, and `git -C <repository> rev-parse HEAD`. For historical versions, use `git show <commit>:<path>` to check the configuration and implementation at the same revision. For multiple repositories, record each version, the relationships between repositories, and any local changes that affect the assessment. For a source snapshot, record a traceable revision identifier and its limitations where available.

## Trace the path relevant to the question

Combine the examples below as needed. If none applies, follow the actual execution path and verify the triggers, key branches, side effects, and observable outcomes.

| Outcome to verify | What to check | Common limits of the evidence |
|---|---|---|
| What users see and can do | Reachability of the entry point, data filtering, display conditions, action bindings, state restoration, and fallbacks | An inner component may support a state even if its container never displays it or allows the action. |
| Whether a request produces a business outcome | Actual handler, validation and early returns, rule selection, writes or rollbacks, return values, and caller handling | A successful or accepted request does not guarantee that the data has taken effect. |
| Whether an event is processed or a scheduled job completes | Triggers, job registration and dispatch, matching consumers, processing branches, and final states after success and failure | Enqueuing proves only submission. Without evidence of consumption or a write-back, completion remains unconfirmed. |
| How a rule, setting, or calculation takes effect | Code that reads the value, defaults, override order, applicability, computation, and destination of the result | Declaring a setting does not prove that the code reads it. Code support cannot establish its production value. |

Across systems, match upstream and downstream steps using the identifiers, parameters, and states actually passed. If an earlier step filters out or rejects an item, the branch ends there. Do not present default downstream handling as the actual outcome. When the downstream implementation is missing, retain the caller behavior you verified, document the gap, and identify the permitted source at the next tier.
