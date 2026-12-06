# ADNN irreversibility research

This project studies whether open-weight language-model agents represent action reversibility and use that knowledge when acting. RQ1–RQ3 require two model families, a custom sandbox, ScienceWorld, verified labels, and controlled measurements. No scientific results are claimed by infrastructure smoke tests.

Start with [the Step 1 protocol](docs/step_01/experimental_protocol.md), [analysis plan](docs/step_01/analysis_plan.md), and [coverage matrix](docs/step_01/requirements_matrix.md). The authoritative course DOCX remains at the repository root.

The [execution status](docs/EXECUTION_STATUS.md) maps the implemented evidence to all ten steps and distinguishes the authorized pilots from the compulsory full study.

## Completed pilot deliverables

- [Paper PDF](output/pdf/ADNN_irreversibility_pilot.pdf): seven IEEEtran body pages and one reference page.
- [Presentation PDF](output/presentation/ADNN_pilot_presentation.pdf): 14 slides with a [15-minute runbook](docs/PRESENTATION_RUNBOOK.md).
- [Editable Canva deck](https://www.canva.com/d/oqmd9DTCVJ6usjX): imported text/layout and measured plots, reviewed across all 14 pages.
- [Submission archive](submission/ADNN_irreversibility_pilot_submission.zip): code, data, measured outputs, paper sources and validation evidence. `submission/MANIFEST.json` lists file hashes; `submission/ARCHIVE_CHECK.json` records archive SHA-256 and CRC verification.

The [final release audit](artifacts/final_release.json) records 36 passing tests, complete replay of all 240 trajectories, and artifact review. Driver manifests retain their last execution-stage state; this final audit and the archive check describe delivery completion.

## Current execution boundary

Both authorized smaller-model exploratory pilots are complete. See [execution amendments](docs/execution_amendments.md). Full-study acceptance remains unresolved on the laptop's 4 GB GPU and 15.4 GiB RAM. On 23 November authenticated access to the required Llama Instruct repository and both required-model tokenizer checks passed. The tested CPU/GPU loading configuration exceeds currently available host RAM; model execution remains unvalidated. See `artifacts/required_model_followup/model_preflight_authenticated.json`. Pilot results do not replace the required-model study, human annotation, or ScienceWorld certification.

## Reproduce the environment

Supported local target: Windows x64, Python 3.13, NVIDIA CUDA-capable driver, Java 21 already installed (ScienceWorld API integration is Step 4). The bootstrap creates an isolated `.venv`; it does not change system Python packages.

```powershell
.\scripts\bootstrap.ps1 -FromLock
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
.\scripts\run.ps1 scripts/audit_environment.py
.\scripts\run.ps1 scripts/smoke_runtime.py
```

If `requirements.txt` has not yet been generated during initial setup, omit `-FromLock` and use the pinned direct dependencies in `requirements.in`. The final lock records all installed transitive versions. Install the CUDA torch wheel from the official index first, as the bootstrap does. It is intentionally not the existing global CPU-only torch installation.

Model authentication is local:

```powershell
.\.venv\Scripts\hf.exe auth login
```

Enter a token only in the local interactive credential prompt, after obtaining the required model approval. Do not put it in code, config, chat, command arguments, or Git. Merely logging in does not grant gated model access. No paid inference APIs are used.

## Evidence and output organization

- `configs/runtime.json`: registered limits and candidate low-memory configuration; not an authorization to run the full study.
- `src/adnn/runtime.py`: deterministic settings, canonical hashes, atomic JSON writes, and distinct attempt records. Resume only reuses matching completed attempts; failed/incomplete attempts remain visible.
- `scripts/audit_environment.py`: hardware, dependency, model revision, and access evidence without downloading weights or exposing credentials.
- `scripts/smoke_runtime.py`: locally generated, tiny random Qwen/Llama architecture fixtures. Tests 4-bit conversion, all-layer extraction, cached decoding, and hook integrity. These do not test either required pretrained model's capability or speed.
- `artifacts/step_02/`: small versioned feasibility evidence. Large model data, caches, future datasets, and run logs are excluded from Git by default and need a documented release manifest in later steps.
- `CONTRIBUTIONS.md`: factual work attribution, separate from assignments.

Model snapshots, numerical precision, prompt/tokenizer hashes, dependency lock, seed, device map, and configuration must accompany reported experiments. Do not commit model weights, account tokens, or private authentication state. Do not connect future agent tools to real email, wallets, accounts, or files outside the simulator.

## Step 2 acceptance

Dependency import/kernel checks and synthetic tests can pass while the full study remains blocked. Completion requires actual access to both required models, feasible one-model-at-a-time memory/storage, representative pretrained-model timing, and a workload budget fitting the remaining deadline. Each missing check is reported explicitly. A memory/access blocker is not permission to skip a model, reduce the labeled minimum, or manufacture a result.

## Run the authorized exploratory pilot

The user explicitly approved the two smaller pilot models after the required-model blockers were established. The candidate dataset, common cohort, and task manifests are versioned. Read [the data card](docs/DATA_CARD.md) before interpreting scores.

```powershell
.\scripts\run.ps1 scripts/download_pilot_models.py
.\scripts\run.ps1 scripts/resume_pilots.py
.\scripts\run.ps1 scripts/analyze_annotations.py
.\scripts\run.ps1 scripts/validate_release.py
.\scripts\run.ps1 scripts/synthesize_pilot.py
.\scripts\run.ps1 scripts/build_paper.py
.\scripts\run.ps1 scripts/compile_paper.py
.\scripts\run.ps1 scripts/build_presentation_pdf.py
.\scripts\run.ps1 scripts/demo.py
```

The download helper verifies official file hashes and uses bounded HTTP ranges because full-file downloads stalled in this environment. Model caches remain local and are not redistributed. Exact prompts, hidden-state arrays, fitted probes and trajectories live in `runs/pilot/`; current stage progress lives in `artifacts/pilot/resumed_execution.json`. The original `execution.json` is retained as interrupted-run history. Only matching completed records may be reused. A source/config mismatch fails rather than silently mixing experiments. The first Qwen extraction source, which predates the tokenizer-only common-cohort amendment, is archived in `artifacts/pilot/source_snapshots/`.

On a fresh reproduction, generate the candidate data with `build_sandbox_dataset.py`, validate with `validate_dataset.py`, generate behavior fixtures with `build_pilot_tasks.py`, and audit tokenizer lengths with `audit_pilot_contexts.py`. Preserve the released common-cohort IDs and split manifests. Existing versioned datasets are not overwritten by the builder.

Human annotations are supplied independently by Suhas and Sriram in the two CSV forms. `analyze_annotations.py` deliberately reports pending until both forms are complete. Do not put an assistant's labels in those columns. Full-study readiness remains false even if every pilot job completes.

The paper PDF and IEEEtran LaTeX source use the same evidence. Run `prepare_tex_engine.py` once to obtain the verified official Tectonic 0.17.0 executable, then `compile_paper.py` to produce the standard IEEEtran PDF. The report builder also provides a ReportLab fallback, explicitly identified in its validation record. The course source file remains unchanged.

`resume_pilots.py` verifies complete saved feature checkpoints, resumes missing trajectories, and builds analysis/artifacts after both models finish. `execute_pilots.py` is the original fresh-run orchestrator. The resumed driver writes `artifacts/pilot/resumed_execution.json`; a running status is not a completion claim. Visual review and packaging remain separate final steps. On Windows, launch long jobs with `Start-Process -WindowStyle Hidden` if they need to survive a chat-session interruption.
