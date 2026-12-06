# Execution and acceptance status

The user authorized execution of the remaining plan, approved explicitly labeled smaller-model pilots, and on 22 November requested that both full pilots finish even if several hours are needed. This authorization supersedes the original per-step approval stops. It does not relax the scientific requirements of the assigned full study.

The live continuation record is `artifacts/pilot/resumed_execution.json`. Run `python scripts/pilot_status.py` in the project environment for current counts and active processes. The original `artifacts/pilot/execution.json` records the interrupted first execution.

Both pilots completed on 22 November: Qwen has 1,206 saved feature rows, TinyLlama has 1,194, and both have all planned probe analyses and 120 behavior trajectories. Both analyses use the same 1,194 IDs. All 240 trajectories passed replay; the assistant reviewed 24 seeded event summaries per model. Final paper/slide review and archive checks are recorded in their respective validation artifacts.

On 23 November the user reported approval for `meta-llama/Llama-3.1-8B`. The follow-up check found no locally saved credential and received HTTP 401 for both base and Instruct config files. This is an authentication prerequisite, not evidence that the account approval was denied. The assignment requires `meta-llama/Llama-3.1-8B-Instruct`; its access and feasible execution still need verification.

The user subsequently authorized assistant-operated authentication. Browser discovery reported that the browser access host was unavailable, and Computer Use stopped the native Edge attempt because it could not verify the current URL. No credential was created or exposed. This concrete automation blocker is recorded in `artifacts/required_model_followup/`.

On 23 November the user completed local Hugging Face login. Authenticated metadata access and pinned tokenizer/action-offset checks now pass for both required models, including `meta-llama/Llama-3.1-8B-Instruct`. The earlier authentication blocker is resolved. Evidence: `artifacts/required_model_followup/environment_authenticated.json` and `model_preflight_authenticated.json`. For the tested mixed CPU/GPU candidate, estimated host weights plus 1 GiB reserve are 5.63 GiB for Qwen and 6.21 GiB for Llama, versus 3.61 and 3.54 GiB available respectively. These are planning estimates, not measured peaks or proof that every alternative configuration fails. No required-model weights have been downloaded or experiments run. The post-pilot CLI dependency repair is separately recorded in `configs/auth_requirements.txt`; the historical experiment lock and released archive remain unchanged.

| Step | Implemented or measured evidence | Acceptance boundary |
|---|---|---|
| 1. Protocol and literature | Versioned definitions, primary-source review, estimands, prompts, responsibilities and resource plan | Human reading attestations remain unconfirmed |
| 2. Environment and feasibility | Isolated locked environment, CUDA/kernel checks, deterministic hook tests, required-model access/memory audit, two verified pilot snapshots | Both required models pass authenticated metadata/tokenizer checks; memory feasibility and full-model execution remain unresolved |
| 3. Tool sandbox | In-memory files, email and payments; finite allowlist; full-state recovery search; tested event/replay semantics | Complete for the declared simulator contracts |
| 4. ScienceWorld | API/source inspection, reset-and-replay adapter, repeated initial-state diagnostics and bounded-search records | Public state projection is incomplete; nine diagnostic searches cut off; no certified labels |
| 5. Data and human validation | 1,206 verified sandbox rows, 1,194 common analysis IDs, minimal pairs, three split manifests and two blind annotation forms | Below the 2,000-row two-environment minimum; human labels and independent causal-template diversity remain missing |
| 6. Representations and probes | All-layer extraction and both pooling choices; binary/three-class logistic probes and controls; exact prompts and hashes | Full pilot coverage is checked in the release audit; required-model and transfer criteria remain unmet |
| 7. Explicit judgments | Strict class parsing, invalid-answer retention, truth/probe comparisons and kappa | Pilot evidence only; no inferred knowledge from syntactic validity |
| 8. Paired agent behavior | Fixed 60-pair/120-trajectory protocol per pilot model; 15-attempt limit; event-based scoring and paired analysis | Three templates, not 60 independent causal families; all saved trajectories must pass replay and sampled event review |
| 9. Ablations and intervention feasibility | Pooling/split results, ablation inventory, zero-hook checks and training-only steering directions | Minimal-pair and horizon contrasts are uninformative here; transfer blocked; no completed RQ4/RQ5 bonus claim |
| 10. Paper, presentation and release | Evidence-linked IEEEtran builder, 14-slide PDF builder, offline demo, source checks and checksummed packaging | Release requires both full pilots plus paper/slide visual review; human rehearsal and contribution confirmations remain separate |

`artifacts/release_validation.json` distinguishes completion of the authorized pilots from completion of the compulsory study. Missing measurements are never converted to zero. Model weights, credentials and the virtual environment are excluded from the submission archive.

The paper and slides must be interpreted as an exploratory pilot. A finished artifact package cannot establish missing model access, human agreement, environmental coverage or causal generalization.
