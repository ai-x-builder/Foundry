# Evidence sources and verification

## Select implementation evidence for each outcome

For outcomes and branches that require verification of an existing implementation, first check whether matching source code is available, then determine how far it supports the conclusion. Stop investigating answered parts and carry only unresolved gaps to the next tier. Use only sources the user permits. When the user specifies several materials for comparison, check them side by side.

| Priority and confidence | When to use it | What it establishes |
|---|---|---|
| P1 Code · High | First follow the [code evidence guide](code.md) to check the active implementation and execution path. | **Code evidence.** Confirm only the steps proved for the relevant version and conditions. |
| P2 Knowledge base · Medium | If the source code is unavailable, covers a different version, or proves only some steps, use the [knowledge base guide](knowledge-base.md) for the remaining questions. | **Recommendations.** Cite the source and suggest how to verify the recommendation. A recommendation cannot verify an implementation. |
| P3 Relevant documents or agreements · Low | If the knowledge base is unavailable or leaves questions open, use the [documents and agreements guide](documents.md) to investigate the gaps. | **References.** Report only what the material described or agreed on at the time. It cannot establish implementation. |

- You may use guides and indexes early to locate code. Classify sources by the original content. A historical PRD republished in a knowledge base remains P3. Check the original text yourself. Links, search snippets, and secondhand accounts are insufficient. Even mutually consistent recommendations and references cannot qualify as code evidence.
- Retain verified steps and explain why you moved to a lower tier. If no tier provides usable material, write “Unable to verify” and give the reason and minimum requirements for further verification. Do not infer that the feature is absent.
- When sources conflict, first align the version, entry point, population, feature flags, and outcome. Report different conditions separately. Under identical conditions, prefer the higher-tier source that is applicable and traceable, and flag the disagreement. If sources at the same tier still conflict, cite them side by side and leave the disputed outcome unverified. Neither the number of sources nor a lower-tier source can settle the dispute.

## Verify implementation and observed behavior separately

- **Implementation path.** Check whether you can read the relevant implementation at the specified path, in the current workspace, or through an authorized code source. Follow project guidance and verify the version, actual entry point, and effective configuration. If the user gives no version, use the working tree under review. State any limits on identifying the baseline. Hold other inputs constant while tracing routing, exceptions, fallbacks, and state changes. If the evidence ends at sending a request or accepting a task, stop there. Do not infer successful downstream processing. For reuse, compare the conditions, actions, outcomes, and fallbacks in the original and target scenarios. State whether this release has integrated the reused behavior.
- **Runtime observations.** Follow the [runtime observations guide](observations.md) only when the user asks what actually happened and has supplied relevant records or explicitly authorized the check. If no records are available, say which outcome you cannot confirm. Do not query platforms on your own. Static code cannot prove that a particular event took a specific path. Runtime records fall outside P1–P3 and cannot change the code verification status.
