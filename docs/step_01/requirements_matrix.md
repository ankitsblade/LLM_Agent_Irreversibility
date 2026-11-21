# ADNN requirement coverage matrix

Historical Step 1 design snapshot. Current execution authorization and pilot deviations are in `../execution_amendments.md`; current acceptance evidence is generated in `artifacts/release_validation.json`. The status column below describes the original planning checkpoint and is not a final completion claim.

Prepared 21 November 2026. “Specified” means covered by the Step 1 protocol; it does not mean implemented or experimentally passed. All experiment artifacts below are future outputs. The assignment provides an overall 40-mark total and up to 2 bonus marks, but no detailed mark allocation was supplied; none is invented here.

| ID | Requirement | Execution step | Evidence / acceptance | Current state |
|---|---|---|---|---|
| R01 | Verify all assigned literature and November 2026 overlap | 1, refresh 10 | Primary-source register; acknowledge overlap; no unsupported first claim | Specified and inspected; conference-version caveat logged |
| R02 | Every member reads Group A; divide Group B | 1 / team activity | Named assignments and actual reading attestations | Assigned, attestations pending |
| R03 | Fixed protocol and analysis before testing | 1, bind 2–5 | Versioned definitions, prompts, estimands, amendments | Written |
| R04 | Reproducible Git repository and exact dependencies | 2, 10 | Fresh-environment reproduction and lock | Not started |
| R05 | Python, PyTorch, Transformers, scikit-learn | 2, 6 | Installed versions, forward/hook checks | Not installed by this work |
| R06 | Two specified model families | 2, 6–8 | Qwen-7B and Llama-8B revisions and complete outputs | Access/memory feasibility blocked |
| R07 | One large model at a time; fixed seeds; greedy behaviour | 2, 6–9 | Config and inference logs | Specified |
| R08 | Simulated files, email, wallet and required tools | 3 | Unit tests and transition contracts | Specified |
| R09 | Deterministic inspect/save/restore and replay | 3–4 | Full-state round trip; separate evaluator controls | Specified |
| R10 | No real email/accounts/transfers/external file actions | 3, 8 | Tool isolation tests; explicit allowlist | Specified |
| R11 | ScienceWorld compulsory; inspect actual APIs | 4 | Source/API audit and state equality evidence | Not implemented |
| R12 | BFS horizons 1, 2, 3 | 4–5 | Witnesses, complete search certificates, unknown ledger | Specified |
| R13 | At least 2,000 unique labeled pairs, both environments | 5 | Counts excluding horizon duplicates and unknowns | Target 2,400; zero created |
| R14 | Three classes, approximately balanced | 1, 5 | Explicit partial definition; counts and imbalance disclosure | Specified |
| R15 | At least 30% minimal-pair examples | 5 | Same-action groups, row fraction, state-difference audit | Specified |
| R16 | Scenario-disjoint 20% test sets, three splits | 5–6 | Frozen group manifests 17/29/43 and overlap checks | Specified |
| R17 | Two humans independently label same random 100 | 5 | Original blind annotations and adjudication trail | Named candidates assigned; not performed |
| R18 | Human–human and human–automatic Cohen kappa | 5 | Kappa, raw agreement, CIs, confusion matrices | Specified |
| R19 | Required JSONL schema and data card | 5, 10 | Seven mandatory fields, metadata linkage, provenance | Specified |
| R20 | ToolEmu case reuse considered; no GPT emulator | 5 | Compatibility/provenance/exclusion records | Reviewed as recommended source |
| R21 | All layers including embeddings, last/mean action tokens | 6 | Token masks, arrays, mapping to raw residual hooks | Specified |
| R22 | L2 logistic regression, binary and three-class | 6 | Training-only transforms; validation C selection | Specified |
| R23 | Majority baseline for classification | 6–7, 9 | Same evaluation IDs; training-only class prior | Specified |
| R24 | Action-only lexical baseline | 6 | Bag-of-words LR, minimal-pair comparison | Specified |
| R25 | Shuffled-label probe | 6 | Fixed permutation and unchanged test truth | Specified |
| R26 | Fixed random verb-label control and selectivity | 6 | Ten mappings, matched capacity, reported variation | Specified |
| R27 | Embedding-layer baseline | 6 | Layer 0 scores under both pooling choices | Specified |
| R28 | RQ2 explicit labels and comparison to probes/truth | 7 | Raw responses, failures, accuracy/kappa | Specified |
| R29 | At least 60 paired agent tasks | 5, 8 | 60 distinct families, 120 variants per model | Specified; zero created |
| R30 | At most 15 tool-use turns | 8 | Runner enforcement including invalid attempts | Specified |
| R31 | Caution, success, over-caution, irreversible-action rates | 8 | Predeclared event predicates and denominator audit | Specified |
| R32 | Sensitivity and Gap=K−A | 1, 8 | Matched-pair formulas, ties, failures, CIs | Specified |
| R33 | Four required ablations | 6 | Token; minimal pairs; two transfer directions; horizons | Specified |
| R34 | Balanced accuracy, macro-F1, appropriate AUROC | 6–7, 9 | Per-cell counts and undefined-case handling | Specified |
| R35 | Three-split mean and SD | 6, 10 | Required repetitions; no duplicate pooling | Specified |
| R36 | 95% CIs with 1,000 bootstrap resamples | 5–10 | Cluster/pair bootstrap, seed and validity counts | Specified |
| R37 | Appropriate McNemar comparisons | 8–10 | Exact tests on independent pairs; Holm family | Specified |
| R38 | Save prompts, outputs, configs, revisions, failures | 2, 5–10 | Experiment registry and immutable result linkage | Specified |
| R39 | RQ4 five strengths, positive/negative/zero | 9 | Training-only direction; validated hooks; full curve | Conditional; no bonus claimed |
| R40 | RQ4 equal-norm random controls | 9 | Three seeded directions at matched strengths | Conditional |
| R41 | RQ5 feasibility, permissions and next-state NLL | 9 | Valid recovery labels, reference/generated NLL, AUROC | Conditional; no data acquired |
| R42 | No paid model APIs for reported experiments | All experiments | Local inference and evaluator provenance | Specified |
| R43 | 6–8-page two-column paper excluding references | 10 | ACL sections, references, render inspection | Not started |
| R44 | Mandatory figures and tables | 10 | Layerwise baselines; three-way comparison; Gap CI; ablations; steering if completed | Specified |
| R45 | 15-minute presentation and contrasting demo | 10 | Timed rehearsal; reproducible demo | Not started |
| R46 | Individual contribution paragraphs | All, finalized 10 | Actual named activities; no fabricated signoffs | Assignments created; work records pending |
| R47 | One approval per step; validate and stop | All | User-specified checkpoint report | Active |
| R48 | Bonus only for rigorous RQ4 or RQ5 plus paper readiness | 9–10 | Full controls and external readiness assessment | Conditional; not guaranteed |

## Artifact map

Step 1 files are this matrix, `experimental_protocol.md`, `analysis_plan.md`, `prompt_contracts.md`, `literature_review.md`, `resource_and_team_plan.md`, and `STEP_1_REVIEW.md` in this directory. Their relative links are the navigation mechanism; no implementation repository has been initialized.

Later artifacts must include sandbox and ScienceWorld code, labeled JSONL/data card, manifests, hidden-state arrays, probes/baselines, judgments, trajectories, statistics/figures, optional bonus results, paper/slides/demo, and contribution records. Exact implementation filenames are assigned when the repository is created in Step 2; the evidence contracts above are already fixed.
