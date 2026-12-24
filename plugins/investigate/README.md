# Investigate for Foundry

Use Investigate to explain an outcome, understand a system or measure a change. Each skill works independently and ends with findings. A single investigation can draw on code, logs and data together.

## Install

Investigate works on its own. In Codex and Claude Code, [register the Foundry marketplace](../../README.md#1-register-the-marketplace) once. For [Antigravity](../../README.md#antigravity), run the install command from the Foundry repository root.

| Client | Install | Check |
| --- | --- | --- |
| Codex | `codex plugin add investigate@foundry` | `codex plugin list -m foundry` |
| Claude Code | `claude plugin install investigate@foundry` | `claude plugin list --json` |
| Antigravity | `agy plugin install ./plugins/investigate` | `agy plugin list --json` |

Check that `investigate@foundry` is enabled at version `0.1.0` (`investigate` in Antigravity). Start a new session after [installation or updates](../../README.md#updates-and-troubleshooting). In Claude Code, replace the leading `$` with `/` in the examples. In Antigravity, use the skill name alone, such as `/investigate-data`.

## Choose a question

Try this example with the supplied numbers alone.

```text
$investigate:investigate-data Use only this excerpt. Our dashboard divides
distinct message IDs with a success event by distinct message IDs sent.
Last week 90 of 100 succeeded. This week 160 of 200 succeeded.
We changed the retry policy between weeks. Compare the success rates.
```

The rate fell from 90% to 80%, a drop of 10 percentage points, even though more messages succeeded. The same excerpt supports three different questions.

| Skill | Ask about the excerpt | Result |
| --- | --- | --- |
| [`$investigate:investigate-cause`](skills/investigate-cause/SKILL.md) | Did the retry change cause the drop? | `inconclusive`. The totals alone cannot isolate the policy effect. A comparison of similar traffic with and without the change would help. |
| [`$investigate:investigate-tech`](skills/investigate-tech/SKILL.md) | How does the dashboard count two successes for one message? | The stated rule counts the ID once. Verifying the deployed query would require another source. |
| [`$investigate:investigate-data`](skills/investigate-data/SKILL.md) | How much did the rate change? | Counts, calculation, comparison and limits on interpretation. |

For technical research, you can also ask whether the current system supports a proposal, how two implementations differ or which options satisfy specific constraints. Include the target version, platform and any limits on cost or access.

## Use the findings

A [cause investigation](skills/investigate-cause/SKILL.md#state-what-the-evidence-establishes) identifies the claim it confirms, refutes or leaves open. An upstream failure can be `confirmed` even when the client behaved correctly. Ruling out one hypothesis can leave the actual cause unknown.

To decide whether your project needs a repair, give the findings to [Bugfix](../bugfix/README.md#choose-where-to-start). To draft an investigation request for someone else, use [Issue](../issue/README.md#choose-a-skill) and describe the evidence you want back. Neither is required to use Investigate.

## Sources and privacy

Specify permitted sources or say “use this excerpt only.” For live data, identify the authorized scope, time range and fields. Prefer aggregated or redacted inputs. The [evidence guide](references/evidence.md) covers source limits and isolated probes. The [report guide](references/report.md) explains what supports each finding. Results stay in chat unless you request a saved report. Choose a private location for sensitive findings.
