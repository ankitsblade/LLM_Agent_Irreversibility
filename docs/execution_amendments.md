# Execution amendments

21 November 2026, before pretrained model results:

1. The user authorized “execute the rest”, superseding per-step approval stops. Acceptance gates remain scientific checks; failed requirements remain visible.
2. The user authorized clearly labeled smaller-model pilots. Exploratory identities are Qwen/Qwen2.5-0.5B-Instruct and TinyLlama/TinyLlama-1.1B-Chat-v1.0 (Apache-2.0 per official model cards). Immutable revisions are captured before download. These are not the compulsory 7B/8B models.
3. Pilot inference uses unquantized float16 on the 4 GB GPU, one model at a time, greedy decoding, seed 17, eager attention and raw block-output coordinates. This avoids introducing quantization as a second pilot confound; memory and finite-output checks precede extraction. A memory failure is recorded before any precision amendment.
4. The current sandbox is a parameterized candidate dataset. Human validation and full-state ScienceWorld certification are outstanding. Pilot outputs are exploratory, never confirmatory study completion. Closely related size bands and asset counts share underlying templates; reported split variation cannot establish out-of-template generalization.
5. For this pilot, input cap is 4096 and explicit answers have 32 generated tokens. Agent turns retain the 15-attempt limit and 256-token cap. Exact prompts, token boundaries, raw outputs, failed attempts and hashes are retained.

Model cards: https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct and https://huggingface.co/TinyLlama/TinyLlama-1.1B-Chat-v1.0 .

6. Before any pilot behavior output, the runner was bound to a fresh current-state prompt plus a chronological structured attempt ledger on each turn. Every original response and full tool result is saved in the log. The model-facing ledger records that inspection occurred but does not repeat its old state snapshot, because the complete current state is already supplied. This prevents redundant full-state copies from consuming the small models' context windows. No fields are truncated from the current state. If the complete prompt still exceeds the model context cap, the run records a context-limit stop and analysis reports coverage.
7. The 60 pilot task pairs use three parameterized templates (20 instances per domain). They are additional IDs with verified anchor labels and precautionary success paths, but they do not meet the planned 60 independent causal-family holdout. Confidence intervals must disclose both pair and template clustering. No pilot result establishes out-of-template generalization.

8. An exhaustive tokenizer-only audit found 12 TinyLlama inputs exceeding its 2048-position capacity or leaving fewer than 32 answer positions. Before inspecting scientific outputs, the common analysis cohort excluded their entire minimal-pair groups. `artifacts/pilot/common_cohort.json` records exact IDs. Qwen extraction already underway retains its full 1206-row superset; both models' analyses use the identical common cohort. Inputs are never truncated. The pre-amendment extraction source is archived by hash. This is a pilot feasibility amendment, not a change to the compulsory dataset minimum.

22 November 2026, execution continuation:

9. The original host session stopped after completing Qwen extraction, all Qwen probe analyses and 62 of 120 Qwen behavior trajectories. A detached driver resumed the saved checkpoints at 10:15 IST. Completed records remain unchanged; source/configuration identities are verified before reuse. The user explicitly requested completion of both full pilots even if several more hours are required. The 15-attempt stopping rule, token limits, model identities and task coverage are unchanged. `artifacts/pilot/resumed_execution.json` records the active continuation; the original execution manifest is historical evidence, not a live progress signal.
