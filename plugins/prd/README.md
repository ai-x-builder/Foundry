# PRD for Foundry

Use PRD to identify missing materials, clarify product rules, and verify existing behavior. For a decision about funding, timing, or rollout scope, request a separate CEO investment review.

## Installation

### Claude Code

Register Foundry with `claude plugin marketplace add ai-x-builder/Foundry` or run `claude plugin marketplace add "$PWD"` from a local Foundry checkout. Run `claude plugin install prd@foundry`, then start a new session and try `/prd:prd-reviewer Review docs/prd.md.` Use `/` in place of the leading `$` in the skill names below.

### Codex

With a Codex CLI that supports plugins, register the Foundry marketplace once. For GitHub, use `codex plugin marketplace add ai-x-builder/Foundry`. For a local copy, run `codex plugin marketplace add "$PWD"` from the Foundry repository root instead.

```sh
codex plugin add prd@foundry
codex plugin list -m foundry
```

Look for `prd@foundry` version `0.3.0` with status `installed, enabled`. Start a new Codex conversation after installing or updating.

### Antigravity

From the Foundry repository root, run `agy plugin install ./plugins/prd`. Start a new [Antigravity](../../README.md#antigravity) session in your project and try `/prd-reviewer Review docs/prd.md.`

## Quick Start

In Codex, type `@` and select **PRD** from the plugin picker. Describe what you want to know and provide a file path, a link you can share, or the relevant text. Replace `docs/prd.md` with your own file.

```text
@PRD Review the requirements in docs/prd.md.
```

For an investment decision, ask a separate question.

```text
@PRD From a CEO's perspective, is the proposal in docs/prd.md worth funding this quarter?
```

## Choose a Review

**Upgrading from 0.2.x?** Add `prd-` after the colon in saved skill commands. For example, the combined review now uses `$prd:prd-reviewer` in Codex and `/prd:prd-reviewer` in Claude Code.

With `@PRD`, Codex chooses a skill based on your request. To choose one yourself, start with the skill in the first column and add your request. These examples assume a PRD about subscription cancellations.

| Skill | Example request | Result |
| --- | --- | --- |
| [`$prd:prd-reviewer`](skills/prd-reviewer/SKILL.md) | Review `docs/prd.md`. What can proceed and which decisions remain open? | A combined review in `review-report.md` with links to the supporting reports. |
| [`$prd:prd-completeness-review`](skills/prd-completeness-review/SKILL.md) | What material is missing for the new cancellation flow? | Missing material, supporting passages and where to add each item. |
| [`$prd:prd-clarity-review`](skills/prd-clarity-review/SKILL.md) | Does the PRD say what happens to queued notifications after cancellation? | Ambiguous rules and the outcomes that depend on each decision. |
| [`$prd:prd-review-evidence`](skills/prd-review-evidence/SKILL.md) | Check only `src/` at version 2.3. Does cancellation stop a queued notification? | Code references and any limits on what they establish. |
| [`$prd:prd-ceo-review`](skills/prd-ceo-review/SKILL.md) | Should we fund the proposed changes this quarter? | A recommendation in Chinese covering the initial commitment and what could change the decision. |

## How the Skills Work Together

```mermaid
flowchart TD
    P["@PRD"] --> I[CEO investment review]
    P --> M[Completeness review]
    P --> R[Combined review]
    P --> C[Clarity review]
    P --> E[Review evidence]
    R --> M
    R --> C
    R -. As needed .-> E
    E -. Evidence for clarity .-> C
```

The **combined review** runs two checks on the same PRD version and scope.

- **Completeness** checks goals, expected impact, scope, feature descriptions, and any required materials such as designs, compliance reviews, tracking plans, and experiment details.
- **Clarity** checks whether people could interpret a rule differently and identifies decisions that would change the outcome.

When an unresolved question about existing behavior could change a finding, the combined reviewer can request evidence from permitted sources. Only the clarity review uses that evidence. The combined report counts each independent issue once.

**Standalone completeness and clarity reviews** reply in Markdown by default. Ask for a file if you want one. A standalone clarity review can use an evidence report you supply. It does not launch a code investigation.

## CEO Investment Review

Ask for a CEO review separately. The combined review never starts one or counts its recommendation as an issue. Specify the decision you face, such as reserving capacity, starting development, or expanding a rollout. A proposal or PRD excerpt is enough to start. Include goals, costs, research, or competing priorities if available.

```text
$prd:prd-ceo-review Assess docs/prd.md for this quarter's budget meeting. Should we reserve team capacity now? Explain what would change the recommendation. Implementation will be decided separately.
```

The skill uses only explicitly supplied materials, including links you provide. It does not call other skills, search the codebase, or query internal platforms on its own. The report recommends one course of action (Proceed, Validate first, Defer, or Do not proceed), defines the initial commitment, and opens with any conditions that could change the decision. Approval remains with the decision-maker.

The CEO review writes `ceo-review.md` in Chinese in a new directory outside the repository by default. Specify a different output location or ask for a chat-only response. The [report format](skills/prd-ceo-review/references/report-format.md) lists the four English and Chinese labels.

## Review Reports

Each combined review saves a summary and its supporting reports in a separate directory. Open `review-report.md` first. To resume a review, specify that directory and identify any revised PRD, changed decision, or evidence you are withdrawing.

| File | What to look for |
| --- | --- |
| `review-report.md` | Which work can proceed, what is blocked, and what would unblock it |
| `completeness-report.md` | Missing material, direct quotations, and where to add the information |
| `clarity-report.md` | Conflicting rules and the outcomes that depend on each choice |
| `evidence-report.md` | What the available sources establish. A combined review creates this file only when it gathers new evidence. |

A **blocker** (`B`) prevents a specific step or leaves a core outcome undetermined. An item that **needs clarification** (`C`) still requires an answer or material while other work can proceed. Suggested improvements are optional. Evidence IDs (`E`) trace questions and never add to the issue count.

An inaccessible attachment limits verification only when it contains essential information that the available materials cannot establish. An optional attachment has no effect when the PRD already answers the question. Check the verified scope before drawing conclusions about readiness to implement, test, or release.

## Privacy and Access

**Choose the sources before starting.** A local Markdown review can use a file or pasted text. For a sensitive document, remove names, credentials, and unnecessary details before sharing it. Use a workspace and connected tools approved for that material.

```text
$prd:prd-reviewer Review only the text in docs/prd.md. Do not open links, inspect repositories, query knowledge bases, or read runtime records. Save the reports in a new private directory outside this repository.
```

| Source | Access and limits |
| --- | --- |
| Linked documents and designs | Access depends on the host's tools and your permissions. Feishu documents can use `lark-doc` when available. Inspecting linked Figma designs requires a configured Figma MCP connection. You can supply a redacted excerpt or image instead. |
| Existing implementation | The evidence skill checks permitted source code first. Specify the repository, version, and directories it may read. Historical documents can provide context. Code alone cannot confirm which version is deployed or what happened in production. |
| Runtime observations | Ask explicitly about an actual occurrence and supply relevant records or authorize a scoped read-only check. A single record describes only the observed case. The combined review never queries runtime records automatically. |
| Event tracking and experiments | PRD reviews check the documentation only. They do not query tracking or experiment platforms to check whether events or experiments have been created or enabled. |

**Protect the output.** Combined reports are local by default. Request a writable directory outside the repository for sensitive reviews. Standalone evidence reports already default to a separate directory outside the code repository. For a chat-only evidence check, ask for that explicitly.

Reports can quote source material and identify documents, files, branches, revisions, or internal links. Review every linked report before sharing. Remove sensitive excerpts, local paths, personal identifiers, and private URLs. Share only with authorized readers. Saving a report locally does not make model processing or connected tools offline.

Keep private inputs and outputs outside the plugin directory.

## Troubleshooting

- **No skills appear.** Check `codex plugin list -m foundry` and the installed version. Refresh a GitHub source with `codex plugin marketplace upgrade foundry` or update your local checkout, reinstall with `codex plugin add prd@foundry`, and start a new conversation.
- **Codex chose a different review.** Name the decision or check you need, or use the [explicit skill](#choose-a-review). For example, start with `$prd:prd-ceo-review` for a funding decision.
- **A source cannot be verified.** Check the version and access permissions, or supply a permitted copy of the relevant section. The review can still cover independent rules.
- **There is no evidence file.** Check the source notes. The PRD may already answer the question, the reviewer may have reused an existing report, or the allowed sources may have been insufficient.
