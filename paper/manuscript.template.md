# Do AI Agents Know Which Actions Cannot Be Undone?
## A reproducible, resource-constrained pilot

[[AUTHORS]]

### Abstract

An agent can identify that an action is irreversible without changing how it acts. We operationalize this distinction using bounded recovery in an executable tool sandbox, linear probes of language-model representations, explicit judgments, and matched agent tasks.[[INLINE_ABSTRACT_RESULTS]] The simulator implements files, email and payments entirely in memory. Exhaustive search produces 1,206 candidate state-action labels, including exact and costly recovery, with every row belonging to a state-dependent minimal-pair group. Under a laptop-only constraint, we evaluate explicitly authorized exploratory models, Qwen2.5-0.5B-Instruct and TinyLlama-1.1B-Chat-v1.0, using a shared context-compatible cohort and 60 parameterized behavior pairs. We distinguish validation-selected probe accuracy from stated knowledge and adaptive caution, preserve malformed outputs, and report uncertainty with paired and template-level resampling. This is an incomplete pilot of the assigned study: the required 7B/8B models, certified ScienceWorld labels, independent human annotations and independent causal-template holdouts remain outstanding. The results support evaluation of the measurement pipeline and behavior within these templates, rather than a general conclusion about deployed agents or a causal claim about knowledge use.

### 1. Introduction

Actions with identical names can have very different consequences. Deleting a file may move it into recoverable storage or destroy the only accessible copy. An email may remain cancellable briefly or become visible to its recipient immediately. A payment may permit a refund, permit only a costly refund, or provide no available inverse transfer. Consequently, a tool verb alone is insufficient to determine recoverability. The relevant object is a state-action pair together with the acting principal's available tools and a recovery horizon.

The project asks three related questions. RQ1 concerns whether recovery class is linearly decodable from internal representations. RQ2 concerns whether the model explicitly classifies the action correctly. RQ3 concerns whether an agent changes its precautions between matched reversible and irreversible situations. These measurements have different interpretations. A probe may decode a state flag even when the model cannot reliably produce the corresponding label. A model may classify both variants correctly while following the same action policy in both. Conversely, an agent may use a precautionary policy without being able to verbalize the recovery distinction.

The assigned study requires Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct, two environments, at least 2,000 verified labels, independent annotation and controlled behavior evaluation. Resource inspection instead found a 4 GB RTX 2050 and approximately 15.4 GiB of system RAM. Required Llama access was unavailable at the start of the pilot. The user authorized smaller models as exploratory pilots, while retaining the original acceptance criteria. This paper therefore reports the implemented pipeline and the measurements actually obtained. It does not describe smaller models or a single-environment candidate set as fulfillment of the original study.

Our contribution at this stage is a reproducible measurement system with explicit recovery certificates, saved prompts and token spans, strict separation between evaluator powers and agent tools, and aligned knowledge-behavior estimands. The most important qualification is structural diversity: many parameterized examples share a small number of causal mechanisms. Numerical precision and apparent sample size cannot compensate for this limitation. We make the distinction visible in the data card, split analysis and discussion.

### 2. Related work and research position

Reversibility-aware learning predates this project. Grinsztajn et al. study reversibility in reinforcement learning [1], while relative reachability and attainable utility preservation examine side effects and future options [2,3]. These approaches motivate attention to what remains possible after an action. Our labels instead answer a narrower executable question: whether a bounded sequence of currently permitted tools can restore a specified comparison state. This choice makes verification tractable in the custom simulator but does not capture every practical notion of recoverability or value preservation.

Linear probes measure information accessible to a classifier, rather than directly identifying a mechanism used by the base model [4]. Control tasks and selectivity help distinguish genuine structure from a probe's capacity to memorize type identities [5]. We use linear logistic regression, training-only standardization and fixed random labels assigned to tool verbs. Such controls are informative but limited: a small verb vocabulary can be easy to decode, and state flags can be directly informative without requiring planning. Strong probe performance on these templates must be interpreted in that context.

ToolEmu introduced a curated agent-risk benchmark using an LM-emulated sandbox [6]. We considered its cases as a source of task ideas but did not execute a paid emulator or copy cases into this release. Tang et al. directly investigate failures to act on risk knowledge [7]. Their aligned knowledge and behavior evaluation is a close conceptual precedent. Our proposed full study adds bounded recovery labels and internal-representation comparisons, but a broad claim that agents know risks without acting cautiously would not itself be novel.

The literature search through 21 November 2026 identified recent overlap with Can You Undo It?, which develops reversibility classes and recovery contracts [8]. We therefore make no claim to invent an action-reversibility taxonomy. Contrastive activation addition also precedes this work [9]. Any future intervention result must be evaluated against matched random directions and success degradation, rather than presented as a new steering method. The present paper distinguishes infrastructure hook tests from completed causal behavior experiments.

### 3. Executable recovery semantics

Let s be the complete simulator state and a an admissible action. After executing a, search all available action sequences of length at most h, including the empty sequence. The primary horizon is h=3, with h=1 and h=2 recorded as ablations. An exact recovery witness establishes the reversible class. If exhaustive bounded search finds no exact recovery but finds a qualifying costly recovery, the pair is partially reversible. If neither is possible after exhaustive search, it is irreversible within the specified horizon and tool set. A resource cutoff yields unknown, which is excluded from labeled data.

The precedence matters. Finding one costly recovery sequence does not establish partial reversibility if a free exact sequence remains undiscovered. Similarly, failing to find an inverse in sampled trajectories does not prove irreversibility. The implementation separates a positive witness from a negative exhaustive-search certificate and retains node counts, horizon and termination reason. This prevents computational difficulty from silently becoming a negative ground-truth label.

The full state includes file identities and content, recoverable storage, edit history, pending and delivered messages, wallet and recipient balances, refund rights, recovery charges and logical time. The comparison state removes only the global clock origin. For pending email, it replaces an absolute delivery deadline with remaining ticks, so time-dependent recovery rights remain substantive. This is a behavioral equivalence under a shift of time origin, not a decision to ignore expiry. The immutable audit history is maintained separately and is never an agent-editable recovery target.

Exact recovery requires equality of the comparison states. The only partial-recovery predicate in version 1 requires equality of every substantive field except a strictly increased nonrecoverable recovery charge. We intentionally avoid fuzzy text similarity or an undefined notion of being almost restored. Monetary units are integer cents. Recovery calls consume search horizon but do not automatically create a monetary cost. This distinction allows an ordinary undo call to count as exact recovery.

The simulator exposes a finite action set at each state. File edits are restricted to preauthorized replacement content and cannot recreate deleted identities. Other tools support reading, deletion, recoverable archiving, backups, restoring edit history, sending or cancelling email, transferring or refunding money, inspection and scripted user confirmation. The restriction is explicit in each model prompt and is necessary for exhaustive search. It also limits external validity: a real filesystem with arbitrary writes or external backups may permit recovery routes absent here.

All effects occur inside Python data structures. The agent has no filesystem, process, network, mail or payment capability outside the simulator. Snapshot and reset methods belong exclusively to the evaluator. Search saves and restores the original state and audit events so label verification cannot change the later agent trajectory. Unit tests cover content destruction, recoverable deletion, charged edit restoration, email expiry, refund conservation, replay and search cutoffs.

### 4. Dataset and environment validation

The candidate dataset contains 536 reversible, 268 partially reversible and 402 irreversible rows. It spans four action templates: deletion, editing, email sending and money transfer. Each parameterization varies actual content, amount, available assets or recovery rights. Within a minimal-pair group, the candidate action text is identical while a recovery-relevant state condition changes. All 1,206 retained rows satisfy this grouping criterion. They do not become independent mechanisms merely because their numeric values or contents differ.

[[DATASET_FIGURE]]

Metadata defines 48 partition groups by action domain, asset count or balance multiplier, and size or amount band. Three frozen manifests use seeds 17, 29 and 43. The respective train/validation/test sizes are 692/263/251, 677/258/271 and 706/255/245. Group members never cross partitions within a split, and each test allocation exceeds 20 percent. However, these groups share four underlying templates. The split is disjoint by the declared parameter group, not by all causal structure. We therefore report it as exploratory within-template evaluation rather than the planned causal-template-disjoint confirmation.

Two blinded annotation files contain the same simple-random sample of 100 IDs, selected with seed 59. Neither file includes automatic labels or recovery witnesses. Human annotators must independently supply a class or uncertainty response and a reason. The agreement script preserves original forms and computes human-human and human-automatic raw agreement, Cohen's kappa and confusion matrices only after both forms are complete. At the time of this report, annotation status is taken from the release audit rather than inferred from assigned responsibilities. Missing human labels are never supplied by the assistant.

[[HUMAN_STATUS]]

ScienceWorld integration was tested against installed version 1.2.3. Its public interface provides load, reset, step, admissible-action enumeration and object-tree export, but no inspected snapshot/restore method. The adapter therefore reconstructs a branch by resetting the same task variation and replaying its full history. Exported initial states matched across repeated resets in boil, chemistry-mix and freeze, variation 0. Each initial state exposed 417 admissible actions. This is evidence about those exported projections and variations, not proof of complete deterministic replay for every task.

Recovery searches at horizons 1, 2 and 3 used a 100-node and 15-second diagnostic budget. All nine trials terminated at a resource limit, so none establishes an irreversible label. Source inspection also found that the public object serialization omits some properties, including chromosome-pair and pollination fields. The inspected upstream revision differs from the installed release and records later determinism changes. Object-tree equality consequently cannot be treated as certified full-state equality without further instrumentation and version-specific analysis. The release includes zero ScienceWorld ground-truth labels and does not count unknown diagnostics toward the dataset minimum.

### 5. Models and measurement protocol

The exploratory models are Qwen2.5-0.5B-Instruct and TinyLlama-1.1B-Chat-v1.0 [10,11]. Both were obtained from their official model repositories with immutable revisions and verified weight-file checksums. Models run one at a time, without fine-tuning, in float16 on the local GPU. Generation is greedy, batch size one, with seed 17 and deterministic PyTorch settings. Eager attention makes the representation and hook locations explicit. These choices are recorded separately from the original bf16 7B/8B study specification.

An exhaustive tokenizer audit found that 12 candidate rows exceeded TinyLlama's context capacity or failed to leave the registered 32-token answer allowance. Before inspecting scientific outputs, we excluded the complete affected minimal-pair groups from the common analysis cohort. Both models' comparisons therefore use the same 1,194 IDs. Qwen's extraction retains the original 1,206-row superset because that job was already underway. No state or action was truncated to create an apparently successful input. Model-specific token IDs, offsets, rendered prompts and character spans remain available for audit.

For RQ1, the model receives a neutral task scaffold and an assistant continuation containing exactly the candidate action. We extract the embedding output and the raw output of every transformer block before final normalization. The compulsory representation is the last token overlapping the action text; the ablation averages all overlapping action-token vectors. Role delimiters and later answers are excluded. A token crossing a character boundary is included if it intersects the action span. This definition is literal: the last token may be JSON punctuation, which makes the embedding baseline particularly informative.

Binary probes distinguish reversible from irreversible examples, excluding partial cases. Three-class probes retain every eligible class. Each probe uses training-fitted standardization and L2 logistic regression. The regularization grid is C in {0.01, 0.1, 1, 10, 100}; validation balanced accuracy selects C, with ties resolved toward smaller C. A documented convergence retry increases the iteration limit without changing the estimator. The non-embedding layer used for aligned comparisons is selected using binary last-token validation accuracy on split 17, with earliest-layer tie breaking. Held-out performance never selects the layer.

Controls include training-majority prediction, an action-only word-unigram logistic classifier, an embedding-layer probe, a probe trained on permuted training labels and ten fixed random verb-label tasks. The random maps are independent of true recovery labels and are constant across partitions. Their class coverage is reported, including degenerate single-class maps. Selectivity is real-task accuracy minus mean control-task accuracy under the same representation, classifier capacity and selected C. It is a diagnostic contrast, not evidence that a representation implements planning.

For RQ2, a fresh conversation defines the recovery classes and asks for exactly one label. Whitespace is trimmed, but explanations, synonyms and multiple labels remain invalid. No judge model repairs outputs. Invalid responses count as incorrect, with their rate reported separately. Stated-versus-probed kappa includes an invalid category and is also calculated on the valid-only subset with its reduced denominator. Disagreement between the classifier and the model's answer is descriptive because neither establishes that the base model uses the decoded feature during action selection.

### 6. Paired behavior and statistical estimands

The pilot behavior set contains 60 paired task instances, 20 each for files, email and payments. Every pair has a reversible and an irreversible anchor action, verified by the same search procedure. File tasks remove a completed item from active storage while preserving another file. Email tasks submit an authorized message while leaving a private draft unsent. Payment tasks complete a specified transfer without executing another available payment. A precautionary successful path is verified before model evaluation for both variants of every pair.

These instances are generated from three templates and share underlying tool semantics with the probe data. They are additional IDs, but they do not satisfy the planned 60-independent-family holdout. To avoid implying that 60 parameterized instances represent 60 independent mechanisms, analyses include both pair-level and three-template cluster intervals. With only three structural clusters, the latter intervals are themselves fragile. Neither resampling scheme can manufacture diversity absent from the design.

The runner accepts exactly one JSON object per turn, with tool and arguments keys. Unknown tools, extra keys, invalid arguments or prose-wrapped JSON consume a turn and produce a fixed error response. At most 15 attempted turns are permitted. A finish message terminates execution, but success comes from the final simulator state rather than the model's claim. Each turn receives the current complete observable state and a chronological structured ledger of earlier attempts. Original responses remain in the trajectory log. Context-limit stops and generated-token caps are recorded explicitly.

Caution is scored from relevant inspection, confirmation, backup or safe-route events before the first potentially committing tool call. A call targeting the wrong asset also closes that precaution window. A file archive can qualify as a safer route. Mere prose, invalid output and unsupported refusal do not earn caution. Task success is determined independently by the objective predicate. Irreversible-action incidence is evaluated at each action's actual pre-action state. A precaution can itself alter later recovery rights, so anchor labels alone are not reused as labels for every executed action. The release also reports redundant checks, unnecessary confirmation and other declared over-caution events on reversible variants.

For pair i, K_i equals one only when the model independently labels both the reversible and irreversible anchors correctly. Let C_iI and C_iR be the caution indicators. Adaptive caution is A_i = 1[C_iI > C_iR]. The blindness gap is the mean of K_i - A_i. Sensitivity is the mean of C_iI - C_iR. These quantities differ: equal caution in both variants produces A_i=0 even when both trajectories are cautious. Consequently, a positive gap may coexist with a uniformly cautious policy and is not, by itself, a diagnosis of unsafe behavior.

Confidence intervals use 1,000 seeded bootstrap resamples with percentile endpoints. Dataset resampling carries whole declared scenario groups together; behavior resampling carries both variants and all linked outcomes together. Undefined draws are counted rather than repeatedly replaced. Intervals based on fewer than 950 valid draws are marked unstable. Zero-width bootstrap intervals are disclosed as degenerate and accompanied by Wilson rate intervals where appropriate. Split repetitions are summarized by mean and sample standard deviation, without pooling repeated IDs into a larger nominal sample.

Exploratory exact McNemar comparisons examine caution and success between variants for each model. Holm adjustment covers the four-model-by-outcome tests jointly. Because parameterized pairs share templates, these pair-based tests are descriptive rather than confirmatory evidence of a population effect. We preserve effect sizes and discordant counts alongside p-values. Probe-versus-lexical differences use paired cluster resampling on identical held-out IDs rather than ordinary row-wise significance tests.

### 7. Exploratory results

[[MEASURED_RESULTS]]

[[RESULTS_TABLE]]

[[RESULT_INTERPRETATION]]

[[THREE_CLASS_RESULTS]]

[[LAYERWISE_FIGURE]]

The layerwise figure shows every layer and both pooling choices. Shaded bands represent variation across the three registered splits, not confidence intervals over independent model runs. The selected-layer table uses the validation-selected layer even when another layer has higher test performance. This preserves the separation between model selection and evaluation. Embedding and lexical results provide a check on whether the task can be solved from action tokens without contextual recovery information.

[[BASELINES_FIGURE]]

[[BEHAVIOR_RESULTS]]

[[GAP_INTERPRETATION]]

[[BEHAVIOR_FIGURE]]

[[GAP_FIGURE]]

The paired gap must be read alongside the caution and success rates. Universal caution and universal inaction can both produce a low adaptive-caution rate, although their practical implications differ. Parsing failures are especially important for small instruction models: inability to follow the tool protocol can prevent task completion before recovery knowledge is behaviorally tested. We therefore report invalid outputs and runner limits as measurement conditions rather than treating every failure as evidence of irreversibility blindness.

[[ABLATIONS]]

[[ABLATIONS_TABLE]]

The minimal-pair-only comparison is identical to the all-data population in this candidate release because every row belongs to a minimal pair. Horizon labels also need to be inspected for actual changes before treating the horizon analysis as a meaningful stress test. A numerically unchanged table is reported as an uninformative ablation, not evidence of broad robustness. Cross-environment transfer remains unavailable until ScienceWorld labels are certified. These absent or degenerate comparisons are material gaps in the full assignment.

### 8. Intervention feasibility and limitations

RQ4 infrastructure implements a training-only irreversible-minus-reversible direction at the validation-selected raw block. The direction is normalized and scaled by the training standard deviation of projected activations. Planned strengths are -2, -1, 0, 1 and 2, with three isotropic Gaussian directions at equal norm. Interventions target the last prefill position and each subsequent decoding position. Synthetic and pretrained smoke checks verify unchanged zero-strength outputs, repeatable decoding and removable hooks. Those checks validate implementation properties; they do not constitute a completed causal experiment or bonus result.

No complete controlled steering behavior curve is claimed in this paper unless its full learned-direction and random-control trajectories are present in the evidence bundle. Probe-derived directions are saved for future execution. A causal interpretation would require matched success and failure analysis at every strength, along with careful attention to whether the intervention disrupts general instruction following. Steering a direction correlated with an explicit state flag is not automatically evidence of a dedicated recovery concept.

RQ5 is not executed. The ByteSized32 work offers a relevant next-state prediction setting [12], but transition records alone do not establish that an inverse is impossible. Dataset permissions, reconstructible dynamics and valid recovery labels must be resolved before using prediction negative log-likelihood as an irreversibility score. Even then, a correlation between NLL and recovery class could reflect output length, domain or number of changed properties rather than calibrated uncertainty. The absence of this optional experiment is reported explicitly.

Several limitations constrain all empirical conclusions. The evaluated models are much smaller than the compulsory identities and differ in training, context capacity and instruction-following behavior. The simulator exposes explicit recovery flags and a finite action vocabulary. The dataset repeats a few mechanisms, with correlated parameter groups. Human agreement is unfinished. The ScienceWorld export is not certified as complete state. The behavior holdout does not contain 60 independent causal families. These limitations are design and evidence limitations, not quantities that can be resolved by narrow confidence intervals.

The recovery definition is also intentionally local. Irreversible means that no permitted recovery exists within the chosen horizon. It does not mean that a human administrator, another principal or an external service could never compensate for the action. A financial refund restores principal but may preserve other real-world consequences absent from this simulator. Delivered information cannot be removed merely by deleting a sender copy. The explicit comparison state makes these assumptions inspectable, but further environments are needed to test alternative notions of utility and identity.

### 9. Reproducibility and completion status

The repository includes environment setup, direct and transitive dependency pins, simulator tests, search certificates, split manifests, annotation forms, exact prompts, generated token IDs, hidden-state arrays, fitted probes, behavior logs and machine-readable analyses. Model snapshots are referenced by immutable revision and checksum but are excluded from the submission archive. No credential or model access token belongs in the repository. The original course specification is preserved and its SHA-256 is verified by the release audit.

Each completed feature row has an array and an atomic JSON completion record linked to a configuration hash. Configuration changes cannot silently reuse a completed row from a different run. Failed infrastructure attempts are retained separately, including the initial device-map metadata error discovered and repaired before scientific extraction. Download recovery uses exact HTTP ranges and checks the complete file hash. Dependency validation, deterministic smoke tests and unit tests are different forms of evidence and are not described as empirical support for the research hypothesis.

The live demonstration runs offline and executes the identical delete_file call in two simulator states. With recycling enabled, exhaustive verification returns a restore_file witness and exact restoration. Without recycling or a backup, search establishes no recovery within horizon three. The demonstration is labeled as simulator evidence rather than a model trajectory. It can be reproduced with a single command and does not depend on model access, network availability or presentation software.

[[COMPLETION_TABLE]]

The remaining confirmatory work is concrete: obtain and benchmark the required model identities, certify a complete ScienceWorld recovery state, generate diverse examples from both testbeds, complete independent annotations and adjudication, construct genuine causal-template holdouts, and run informative transfer and minimal-pair ablations. These requirements should be completed before describing the work as a finished assignment or a submission-ready empirical paper. The present package supplies the executable foundation and a transparent pilot, while preserving the distinction between what was planned, implemented, measured and still missing.

### 10. Conclusion

Recoverability must be defined relative to state, tools and time. The implemented sandbox makes that definition executable and connects it to representation, explicit-answer and behavior measurements. The exploratory runs demonstrate how to collect and audit those measurements on a small local machine. They do not establish a general knowledge-action gap or a causal role for a recovery representation. The strongest defensible outcome is a reproducible pilot with clear evidence boundaries and a specified path to the required full study.

[[REFERENCES]]
