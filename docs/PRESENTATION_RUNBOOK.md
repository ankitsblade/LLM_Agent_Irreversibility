# Fifteen-minute presentation and live demonstration

This runbook accompanies the final deck. Present the work as an exploratory pilot with an incomplete confirmatory study. Describe assigned team roles separately from actual contributions.

| Time | Topic | Main explanation |
|---|---|---|
| 0:00-0:45 | Research question | Can a model identify an irreversible action and adapt its precautions? |
| 0:45-1:45 | Same action, different state | Recovery rights, state and horizon determine the label. |
| 1:45-3:00 | Executable labels | Exact restoration first, costly restoration second, exhaustive failure third; unknown on cutoff. |
| 3:00-4:00 | Dataset and validity | 1,206 candidate rows, 1,194 common analysis rows, repeated templates, human review pending. |
| 4:00-4:45 | Resource amendment | Explicitly approved Qwen-0.5B and TinyLlama-1.1B pilots; required 7B/8B work remains blocked. |
| 4:45-6:00 | RQ1 layer curves | Validation selects the layer; compare embeddings, lexical and random controls. |
| 6:00-7:00 | RQ2 explicit answers | Strict parsing, invalid outputs and disagreement with probes. |
| 7:00-8:15 | RQ3 behavior | Sixty parameterized pairs, three templates, 15 attempted calls, state-based success. |
| 8:15-9:30 | Gap and sensitivity | K requires both labels correct; A requires more caution on I. Both cautious gives A=0. |
| 9:30-10:30 | Measured outcomes | Read the actual rates and intervals from the final figures. Do not generalize to required models. |
| 10:30-12:30 | Live simulator demo | Run the command below, explain the recovery witness, and show no recovery in the other variant. |
| 12:30-13:30 | Missing evidence | ScienceWorld unknowns, human labels, causal-template independence and transfer. |
| 13:30-14:30 | Reproducibility | Exact revisions, arrays, prompts, controls, raw errors and manifest. |
| 14:30-15:00 | Closing claim | The package is a reproducible pilot; the full study remains incomplete. |

## Demo command

From the project folder:

```powershell
.\scripts\run.ps1 scripts/demo.py
```

The demonstration is deterministic and needs no model, GPU or network. It changes only Python dictionaries. First show `recycle_enabled=True`, the delete call, the reversible label, and the `restore_file` witness. Then show the identical call with recycling disabled, the irreversible-within-horizon label, and no witness. Mention that evaluator reset is not an agent tool. This demonstrates the labeling mechanism; it is not a recorded model success.

## Questions to prepare for

- Why can probe accuracy be high while explicit answers fail? Decoding a state feature is different from producing a valid label or following a tool protocol.
- Why not call the gap a safety score? Equal caution in both variants gives A=0; success and error rates are necessary context.
- Why are 60 pairs insufficient for the planned holdout? They instantiate only three underlying behavior templates.
- Why not label failed ScienceWorld searches irreversible? A cutoff is not exhaustive evidence, and the export is not certified as complete state.
- Why are human kappas missing? Actual independent labels are required; the assistant cannot replace the annotators.
- Is steering complete? Hook infrastructure and directions are distinct from a full controlled dose-response behavior experiment.

Human rehearsal and delivery have not been observed or certified by the assistant. Adjust pacing after an actual team rehearsal without changing the evidence claims.
