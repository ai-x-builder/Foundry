# PRD for Foundry

Use PRD to decide which product questions need an answer before work can proceed. It checks whether the necessary materials are available, whether the rules lead to consistent outcomes, and what existing behavior the team can verify.

## Install

With a Codex CLI that supports plugins, register the Foundry marketplace once. For GitHub, use `codex plugin marketplace add ai-x-builder/Foundry`. For a local copy, run `codex plugin marketplace add "$PWD"` from the Foundry repository root instead.

```sh
codex plugin add prd@foundry
codex plugin list -m foundry
```

Check that `prd@foundry` is enabled. Version `0.2.0` introduces all four skills below. If GitHub still offers the `0.1.0` scaffold, use a local checkout containing the skills. Start a new Codex conversation after installing or updating.

## Choose a skill

| What do you need? | Skill | Result |
| --- | --- | --- |
| What can proceed, and what must the team decide? | [`$prd:reviewer`](skills/reviewer/SKILL.md) | A combined report for the product manager, with links to the underlying reviews |
| What material is missing or inaccessible? | [`$prd:completeness-review`](skills/completeness-review/SKILL.md) | A checklist covering goals, expected impact, scope, and feature descriptions, plus applicable designs, compliance, analytics, and experiments |
| Could two people reasonably apply the rules differently? | [`$prd:clarity-review`](skills/clarity-review/SKILL.md) | Feature coverage and separate questions for decisions that change user or business outcomes |
| What happens in a specific version under specific conditions? | [`$prd:review-evidence`](skills/review-evidence/SKILL.md) | A read-only investigation with a source, scope, and verification status for each question |

The combined review gives both reviewers the same PRD version and scope. The completeness review checks the submitted materials independently. The clarity review flags questions about prior behavior that could affect the decision. The coordinator requests evidence only when needed and permitted, then consolidates findings that one answer would resolve.

Standalone completeness and clarity reviews reply in Markdown by default. Ask for a file if you want one. A standalone clarity review can use an evidence report you supply. It does not launch a code investigation.

## Read the reports

Each combined review uses its own directory. The directory name identifies the review. To resume it, specify that directory and identify any revised PRD, changed decision, or evidence you are withdrawing.

| File | What to look for |
| --- | --- |
| `review-report.md` | Which work can proceed, what is blocked, and what would unblock it |
| `completeness-report.md` | Missing material, direct quotations, and where to add the information |
| `clarity-report.md` | Conflicting rules and the outcomes that depend on each choice |
| `evidence-report.md` | What the available sources establish. A combined review creates this file only when it gathers new evidence. |

A **blocker** (`B`) prevents a specific step or leaves a core outcome undetermined. An item that **needs clarification** (`C`) still requires an answer or material while other work can proceed. Suggested improvements are optional. Evidence IDs (`E`) trace questions and never add to the issue count.

An inaccessible attachment is a verification limit. Zero issues within the verified scope leave that attachment unassessed. Check the reported scope before drawing conclusions about readiness to implement, test, or release.

## Privacy and access

**Choose the sources before starting.** A local Markdown review can use a file or pasted text. For a sensitive document, remove names, credentials, and unnecessary details before sharing it with Codex. Use a workspace and connected tools approved for that material.

```text
$prd:reviewer Review only the text in docs/prd.md. Do not open links, inspect repositories, query knowledge bases, or read runtime records. Save the reports in a new private directory outside this repository.
```

| Source | Access and limits |
| --- | --- |
| Linked documents and designs | Access depends on the host's tools and your permissions. Feishu documents can use `lark-doc` when available. Inspecting linked Figma designs requires a configured Figma MCP connection. You can supply a redacted excerpt or image instead. |
| Existing implementation | When prior behavior matters, the evidence skill checks permitted source code first. Specify the repository, version, and directories it may read. A knowledge base can support recommendations and historical documents can provide context. Neither proves implementation. |
| Runtime observations | Ask explicitly about an actual occurrence and supply relevant records or authorize a scoped read-only check. A single record describes only the observed case. The combined review does not query runtime systems or experiment platforms automatically. |

**Protect the output.** Combined reports are local by default. Request a writable directory outside the repository for sensitive reviews. Standalone evidence reports already default to a separate directory outside the code repository. For a chat-only evidence check, ask for that explicitly.

Reports can quote source material and identify documents, files, branches, revisions, or internal links. Review every linked report before sharing. Remove sensitive excerpts, local paths, personal identifiers, and private URLs. Share only with authorized readers. Saving a report locally does not make model processing or connected tools offline.

Keep private inputs and outputs outside the plugin directory.

## Troubleshooting

- **No skills appear.** Check `codex plugin list -m foundry` and the installed version. Refresh a GitHub source with `codex plugin marketplace upgrade foundry` or update your local checkout, reinstall with `codex plugin add prd@foundry`, and start a new conversation.
- **A source cannot be verified.** Check the version and access permissions, or supply a permitted copy of the relevant section. The review can still cover independent rules.
- **There is no evidence file.** Check the source notes. The PRD may already answer the question, the reviewer may have reused an existing report, or the allowed sources may have been insufficient.
