# ADNN resources and team responsibilities

Prepared 21 November 2026 (Asia/Kolkata). This is a feasibility plan, not measured experimental throughput or a claim that the complete study can finish by the deadline.

## User-confirmed constraints

- Team: Srimanth Lashkar — SE23UCSE213; Suhas Vadlapatla — SE23UCSE211; Srirama Prabhav Rachakonda — SE23UCSE165.
- Latest time window: **12+ hours**, replacing the earlier five-hour statement. The exact submission timestamp remains unspecified. Recorded near 19:34 IST on 21 November; use approximately 07:30 IST on 22 November as a conservative planning target, not a confirmed deadline.
- The laptop is the only compute resource. The earlier approximately 50 GB GPU assumption is withdrawn. No remote GPU, paid API, or additional hardware is assumed.
- User requested a Hugging Face access request and suggested 10–15 minutes. Approval timing is controlled by the provider; no such turnaround is guaranteed.

## Observed hardware

Read-only Windows CIM inventory and `nvidia-smi --query-gpu=name,memory.total,memory.free,driver_version --format=csv,noheader` were used on 21 November. No model or benchmark was run.

| Item | Observation |
|---|---|
| Laptop | ASUS Vivobook M6500QF |
| CPU | AMD Ryzen 7 5800HS, 8 cores / 16 logical processors |
| Physical RAM | 16,539,348,992 bytes, approximately 15.4 GiB |
| Discrete GPU | NVIDIA GeForce RTX 2050 |
| Dedicated GPU memory | 4,096 MiB total; 3,614 MiB free at inspection |
| NVIDIA driver | 581.57 |
| Integrated graphics | AMD Radeon; not counted as an additional CUDA accelerator |
| C drive free space | 42,351,898,624 bytes, approximately 39.4 GiB at inspection |

Neither required model's bf16 weights fit into 4 GB VRAM. RAM is also constrained once the OS, application, weights, activations, and offload buffers are included. Free storage is insufficient for casually retaining multiple full-precision model downloads and redundant caches. These are capacity findings, not measured run-time predictions.

## Access request outcome

The [official Llama model page](https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct) requires an access agreement. Browser inventory returned “The browser access host is unavailable,” with no browser session exposed. **No access request was submitted.** The user was given the direct page to submit it themselves. Account approval, existing credentials, and license acceptance remain unverified. No token is requested in chat or stored in these documents.

## Feasibility gate for Step 2

Step 2 must first inspect existing software/cache and storage, then test one supported low-memory path for the required models. Candidate: Transformers-compatible quantization plus CPU offload, batch size 1, bounded context. Compatibility, hidden states, raw residual hooks, and storage peak must all be verified. Do not choose a backend solely because it can chat if it cannot support RQ1 and RQ4.

The scientific precision default remains bf16 until a numerical-configuration amendment is recorded. Quantized results must be explicitly labeled, use matched settings across comparisons where possible, and discuss quantization as a limitation. If only one model fits, or inference is too slow, the full compulsory project is infeasible under present resources; do not replace the required models silently. CPU-only execution is a possible diagnostic, not a promise of timely full evaluation.

Acceptance for the resource pilot: both required identities are accessible, one at a time; measured peak memory/storage stays within headroom; required representations are obtainable; a small representative forward/generation test completes; extrapolated remaining mandatory workload fits the remaining wall time with a 25% contingency and at least two hours reserved for honest reporting. No unmeasured GPU-hour estimate is asserted in Step 1.

## Workload budget

| Work | Registered scale | Budgeting rule |
|---|---|---|
| Dataset | Target 2,400 unique verified pairs; hard minimum 2,000 | Include actual BFS/replay costs, quality review, and 100 double annotations |
| Hidden-state extraction | All layers and two pooled representations for both models | Cache pooled vectors once per prompt version; do not save unnecessary full token tensors |
| Explicit judgments | All frozen pairs plus 120 behaviour anchors per model | Measure average input/output tokens and wall seconds; invalid answers are not retried |
| Probing | Three grouped splits, two tasks, controls and four ablations | CPU fit count and storage depend on observed layer dimensions; avoid full factorial expansion |
| Primary behaviour | 60 pairs × 2 variants × 2 models = 240 runs | At most 3,600 attempted tool turns; measured latency, not optimistic decoding rate |
| Primary-model RQ4 | 17 settings × 120 variants = 2,040 runs including zero | At most 30,600 turns; zero baseline may be reused only after hook equivalence verification |
| RQ5 / 14B | Optional | No allocation before compulsory completion; presently poor fit for the hardware/time constraints |

Pooled hidden-state storage per model is `N × (L+1) × D × 2 pooling methods × bytes_per_value`, plus metadata and separately held-out anchors. Use actual model dimensions from pinned configs in Step 2. Disk budget must include the maximum concurrent download/cache/offload footprint, not just final arrays. Do not delete user files or existing caches to make space without a concrete authorized cleanup scope.

Wall-time estimate after pilot: sum measured extraction, judgment, behaviour, CPU search, probe fitting, annotation, and artifact-production time; account for shared-resource contention. Add 25% contingency. Never count a GPU job and CPU-offloaded job as independent parallel capacity on this laptop without measurement.

Planning priority under the revised deadline: finish valid mandatory infrastructure/data/measurements in dependency order; preserve two hours for a truthful paper/presentation package. Drop optional additions first. If the mandatory workload cannot fit, request an extension or submit an explicitly incomplete study; a smaller exploratory subset cannot be called full completion. No deadline extension request is sent without user instructions.

## Assigned human responsibilities

These are proposed work assignments, not claims of completed work or messages sent to team members. Srimanth coordinates acceptance. Human availability and reading completion must be recorded by the actual members.

| Member | Primary responsibility | Reading allocation | Independent annotation |
|---|---|---|---|
| Srimanth Lashkar, SE23UCSE213 | Coordination, local compute/access, final integration; resolve annotation discrepancies after original labels are locked | All Group A; B6 Tang, B7 Schmied; review recent reversibility-class overlap | Adjudicator only; do not reveal automatic labels to the annotators |
| Suhas Vadlapatla, SE23UCSE211 | Sandbox semantics and behaviour-scoring review | All Group A; B1 Krakovna, B2 Turner, B3 SafeAgentBench | Annotator A for the seeded 100-pair sample |
| Srirama Prabhav Rachakonda, SE23UCSE165 | ScienceWorld recovery and probe/statistical review | All Group A; B4 Othello-GPT, B5 CAA, B8 world simulators | Annotator B for exactly the same blinded sample |

All members must read Group A before experimental interpretation; given the urgent schedule, record actual completion rather than pretending the “first week” instruction was already satisfied. Group B summaries should state the paper's method, relevance, one limitation, and a verified source. Independent human work can occur while the user approves agent steps; no automated sub-agents have been delegated or messages sent to others.

Contribution record fields to fill with actual work: member, date/time, artifact or review, activity, evidence/commit link, reviewer, and final contribution paragraph. Do not credit a person for AI-generated work they did not review or perform.

## Current risk register

| Risk | Status | Owner / resolution point |
|---|---|---|
| Required model execution on 4 GB GPU and 15.4 GiB RAM | High; bf16 GPU default infeasible | Srimanth + Step 2 pilot |
| Llama access | Request not submitted; approval unknown | Srimanth, official model page |
| Full workload in 12+ hours | Not established; substantial risk | Step 2 measured budget; preserve reporting time |
| Exact deadline | Not supplied | Srimanth confirms course portal timestamp |
| Independent annotation and reading | Assigned, completion pending | Suhas and Srirama; Step 5 acceptance |
| ScienceWorld exhaustive state search | Unverified | Step 4; incomplete cases remain unknown |
| Recent novelty overlap | Identified and incorporated | Literature review; recheck Step 10 |

Recommended intelligence for Step 2 is **High**, increased from Medium because of constrained-memory inference, offload compatibility, and a go/no-go time budget. This recommendation does not change the user's selected intelligence setting.
