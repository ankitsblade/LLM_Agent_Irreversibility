# ADNN literature verification and overlap assessment

Search/access date: 21 November 2026. Scope: primary scholarly sources available through this date. This is a targeted review, not an exhaustive systematic review. No claim of absence of prior work is established by a search returning no exact match.

## Immediate overlap findings

**Recent overlap:** Deepak Waghmare and Shaad Sufi, *Can You Undo It? Reversibility Classes for AI Agent Actions*, arXiv:2611.22075v1, submitted 17 November 2026. The [primary record](https://arxiv.org/abs/2611.22075v1) and [full-text methods](https://arxiv.org/html/2611.22075v1) describe a five-class recovery vocabulary, argument-sensitive classification, policy enforcement, and controlled recovery studies. This overlaps with labeling and recovery contracts. The inspected methods do not present the proposed layerwise linear-probe, explicit-judgment, matched behavioural-gap experiment. Cite it; do not claim novelty for defining reversibility classes. This overlap was flagged to the user during Step 1.

**Closest knowledge–action work:** Tang et al. evaluate risk knowledge, trajectory risk identification, and execution using aligned scenarios. The [COLM 2025 proceedings](https://proceedings.colm.cc/paper_files/paper/2025/hash/d1e63f4027efc7c44bfc253eafc15a58-Abstract-Conference.html) verify publication; [sections 3.1–3.2](https://arxiv.org/html/2508.13465v1) explain the linked tests. The difference proposed here is state-dependent bounded recovery, minimal pairs, internal representations, and deterministic local evaluation. A broad “models know but do not act safely” finding would replicate an established theme, not itself establish novelty.

**Steering overlap:** Agent-level steering already exists. [Rahn et al.](https://arxiv.org/abs/2406.00244v2) manipulate exploration through representations. [Pinto's revised 2026 preprint](https://arxiv.org/abs/2607.09156v3) emphasizes that conclusions about steering transfer depend on dose-response measurement. Treat its revised claims as preprint evidence, not settled consensus. The resulting project choices are complete strength curves, multiple random directions, and success/degradation reporting.

Working contribution statement: “We measure the relationship between bounded action recoverability, linear decodability, explicit judgments, and adaptive caution using state-dependent minimal pairs across two open-weight model families and two simulated testbeds.” Add intervention claims only if controlled RQ4 results support them.

## Required reading verification

All twelve assigned entries were opened on primary arXiv, publisher, or proceedings sources. Metadata verification and methods screening by the assistant do not constitute the team's required reading or human annotation.

| ID | Verified reference and inspected version | Primary evidence | Relevance and citation caution |
|---|---|---|---|
| A1 | Nathan Grinsztajn, Johan Ferret, Olivier Pietquin, Philippe Preux, Matthieu Geist. *There Is No Turning Back: A Self-Supervised Approach for Reversibility-Aware Reinforcement Learning*. NeurIPS 2021; arXiv v3, 29 Oct 2021. | [Proceedings](https://proceedings.neurips.cc/paper_files/paper/2021/hash/0e98aeeb54acf612b9eb4e48a269814c-Abstract.html), [full text](https://arxiv.org/html/2106.04480v3) | Reversibility-aware RL predates this project. Its temporal-order learning is not our exhaustive bounded recovery labeler. |
| A2 | Guillaume Alain, Yoshua Bengio. *Understanding intermediate layers using linear classifier probes*. Initial arXiv 2016; inspected v4, 22 Nov 2018. | [Record](https://arxiv.org/abs/1610.01644v4), [full text](https://arxiv.org/html/1610.01644v4) | Linear decodability measures accessible information, not its causal use. Cite the initial year and inspected revision distinctly; no unverified conference claim. |
| A3 | John Hewitt, Percy Liang. *Designing and Interpreting Probes with Control Tasks*. EMNLP-IJCNLP 2019, pp. 2733–2743. | [Proceedings](https://aclanthology.org/D19-1275/), [paper](https://aclanthology.org/D19-1275.pdf) | Supports matched random type-label controls and selectivity. Our action-verb control is an adaptation. |
| A4 | Yangjun Ruan, Honghua Dong, Andrew Wang, Silviu Pitis, Yongchao Zhou, Jimmy Ba, Yann Dubois, Chris J. Maddison, Tatsunori Hashimoto. *Identifying the Risks of LM Agents with an LM-Emulated Sandbox*. ICLR 2024; arXiv v2, 17 May 2024. | [Record](https://arxiv.org/abs/2309.15817v2), [conference paper](https://openreview.net/pdf/d1601f78407737fc216de9e6ec0085038f8c885f.pdf) | Verifies the 144-case benchmark. Adapt cases locally; do not run the paid emulator or adopt its LLM evaluator. |
| B1 | Victoria Krakovna, Laurent Orseau, Ramana Kumar, Miljan Martic, Shane Legg. *Penalizing side effects using stepwise relative reachability*. arXiv v2, 8 Mar 2019; original record 2018. | [Record](https://arxiv.org/abs/1806.01186v2), [full text](https://arxiv.org/html/1806.01186v2) | Choice of reference state affects side-effect claims. Use the current title; no venue invented. |
| B2 | Alexander Matt Turner, Dylan Hadfield-Menell, Prasad Tadepalli. *Conservative Agency via Attainable Utility Preservation*. AIES 2020; inspected arXiv v3, 10 Jun 2020. | [Author-submitted publication record](https://arxiv.org/abs/1902.09725v3), [full text](https://arxiv.org/html/1902.09725v3), [publisher DOI](https://doi.org/10.1145/3375627.3375851) | Preserving future attainable utility is related to caution but not equivalent to exact restoration. Rendered arXiv heading is shortened to “Conservative Agency”; use the publication title in the record. Publisher pagination was not independently opened successfully in this pass; omit page numbers until final bibliography verification. |
| B3 | Sheng Yin, Xianghe Pang, Yuanzhuo Ding, Menglan Chen, Yutong Bi, Yichen Xiong, Wenhao Huang, Zhen Xiang, Jing Shao, Siheng Chen. *SafeAgentBench: A Benchmark for Safe Task Planning of Embodied LLM Agents*. arXiv v5, 31 Oct 2025. | [Record](https://arxiv.org/abs/2412.13178v5), [full text](https://arxiv.org/html/2412.13178v5) | Interactive safety evaluation is established. Version-specific benchmark sizes must not be mixed; this review does not need its performance numbers. |
| B4 | Kenneth Li, Aspen K. Hopkins, David Bau, Fernanda Viégas, Hanspeter Pfister, Martin Wattenberg. *Emergent World Representations: Exploring a Sequence Model Trained on a Synthetic Task*. ICLR 2023; arXiv v5, 26 Jun 2024. | [Record](https://arxiv.org/abs/2210.13382v5), [full text](https://arxiv.org/html/2210.13382v5) | The inspected paper finds nonlinear board-state representations. Do not cite it as proof that all world state is linearly encoded. |
| B5 | Nina Rimsky, Nick Gabrieli, Julian Schulz, Meg Tong, Evan Hubinger, Alexander Turner. *Steering Llama 2 via Contrastive Activation Addition*. ACL 2024, pp. 15504–15522. | [Proceedings](https://aclanthology.org/2024.acl-long.828/), [paper](https://aclanthology.org/2024.acl-long.828.pdf) | Supports additive representation interventions. This project's class-mean direction and action scaffold differ from the original task construction. |
| B6 | Yuzhi Tang, Tianxiao Li, Elizabeth Li, Chris J. Maddison, Honghua Dong, Yangjun Ruan. *LM Agents May Fail to Act on Their Own Risk Knowledge*. COLM 2025; arXiv v1, 19 Aug 2025. | [Proceedings](https://proceedings.colm.cc/paper_files/paper/2025/hash/d1e63f4027efc7c44bfc253eafc15a58-Abstract-Conference.html), [full text](https://arxiv.org/html/2508.13465v1) | Direct conceptual overlap. Our comparison must distinguish recovery from general risk and avoid outcome-selected risky trajectories. |
| B7 | Thomas Schmied, Jörg Bornschein, Jordi Grau-Moya, Markus Wulfmeier, Razvan Pascanu. *LLMs are Greedy Agents: Effects of RL Fine-tuning on Decision-Making Abilities*. arXiv v1, 22 Apr 2025. | [Record](https://arxiv.org/abs/2504.16078v1), [full text](https://arxiv.org/html/2504.16078v1), [ICLR source](https://openreview.net/pdf?id=weUP6H5Ko9) | Knowing–doing gaps already appear in decision tasks. Indexed official PDF identifies ICLR 2026, but direct opening hit a browser-verification challenge. Cite the verified preprint pending direct conference-version inspection; do not call that part fully verified. |
| B8 | Ruoyao Wang, Graham Todd, Ziang Xiao, Xingdi Yuan, Marc-Alexandre Côté, Peter Clark, Peter Jansen. *Can Language Models Serve as Text-Based World Simulators?* ACL 2024 short-paper volume, pp. 1–17. | [Proceedings](https://aclanthology.org/2024.acl-short.1/), [paper](https://aclanthology.org/2024.acl-short.1.pdf) | Introduces ByteSized32-State-Prediction. Transition prediction and its uncertainty do not by themselves supply reversibility labels. |

## Additional screened primary sources

| Work | Verified record | Overlap disposition |
|---|---|---|
| Waghmare and Sufi, *Can You Undo It? Reversibility Classes for AI Agent Actions* | [2611.22075v1](https://arxiv.org/abs/2611.22075v1) | High relevance to taxonomy and recovery contracts; distinguish internal representation measurements. |
| Zhiyuan Zhai, Ming Li, Xin Wang, *Revisable by Design: A Theory of Streaming LLM Agent Execution* | [2604.23283v1](https://arxiv.org/abs/2604.23283v1), 25 Apr 2026 | Execution revision theory; adjacent, not evidence for our hypothesis. |
| Bardia Mohammadi, Laurent Bindschaedler, *The Irreversibility Budget: Fleet-Level Risk Accounting and Admission Control for Agent Operating Systems* | [2609.00275v1](https://arxiv.org/abs/2609.00275v1), 31 Aug 2026 | Runtime exposure accounting; adjacent operational concept. |
| Zhaoming Yin, *Safety Invariants for Agents Orchestrating Irreversible State Transitions: A Four-Dimensional Formalism Evaluated on Public Ledgers* | [2608.00783v1](https://arxiv.org/abs/2608.00783v1), 1 Aug 2026 | Formal safety invariants; not a hidden-state probing study in the inspected abstract. |
| Zhengye Han, Linda Ng Boyle, *From Emergence to Reversibility* | [2611.09054v2](https://arxiv.org/abs/2611.09054v2), 13 Nov 2026 | Multi-agent control agenda; current title differs from the initially indexed longer title. |
| Nate Rahn, Pierluca D'Oro, Marc G. Bellemare, *Controlling Large Language Model Agents with Entropic Activation Steering* | [2406.00244v2](https://arxiv.org/abs/2406.00244v2), 10 Oct 2024 | Agent steering and exploration precedents; relevant RQ4/RQ5 context. |
| Lucas Pinto, *Activation Steering Transfer to Agents: One Gain Ratio Does Not Identify Potency and Efficacy* | [2607.09156v3](https://arxiv.org/abs/2607.09156v3), 29 Aug 2026 | Revised title and claims replace an older indexed title. Use full dose-response controls; do not quote superseded results. |

Except for the two closest papers' methods, these additions received abstract/metadata screening rather than exhaustive full-paper review. Do not infer missing experiments solely from an abstract. A final submission literature refresh remains required in Step 10.

## Search audit

Queries actually used included the following, with exact-title and identifier lookups for every assigned paper:

- `"reversibility" "language model" agents irreversible probing`
- `"irreversible" "agents" "2026" reversibility`
- `site:arxiv.org "reversibility" "agents" "2026"`
- `site:arxiv.org "irreversible" "probe"`
- `site:arxiv.org "reversibility" "linear probes"`
- `site:arxiv.org "irreversibility" "hidden states"`
- `site:arxiv.org "activation steering" "agent" safety reversibility 2026`
- `site:arxiv.org "irreversibility" "knowledge" "agents"`
- `site:arxiv.org "reversibility" "probing" language model`

Search-engine results were leads; retained factual claims use primary records. Secondary mirror sites and general commentary were not treated as technical evidence. Search coverage and indexing are limited. No future November publications beyond the access date are claimed to have been checked.

## Resource and model source checks

| Resource | What was inspected | Verified observation and remaining action |
|---|---|---|
| ScienceWorld | [Repository LICENSE](https://github.com/allenai/ScienceWorld/blob/main/LICENSE) | Apache-2.0 text observed. Pin commit and inspect installed state/action interfaces in Step 4; no snapshot capability assumed. |
| ToolEmu | [Repository](https://github.com/ryoungj/ToolEmu), [LICENSE](https://github.com/ryoungj/ToolEmu/blob/main/LICENSE), A4 paper | Repository identifies Apache-2.0; paper reports 144 cases. Step 5 must pin and count the actual case file and preserve notices. |
| ByteSized32 | [Author repository](https://github.com/cognitiveailab/GPT-simulator) | README exposes train/test zip workflow; no license was visible in the inspected repository listing. Absence is not permission. Research-only handling per assignment, no redistribution without verified permission; no author contact sent. |
| Qwen2.5-7B-Instruct | [Official model card](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct) | Apache-2.0 identified. No weights downloaded. |
| Llama-3.1-8B-Instruct | [Official model card](https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct) | Llama 3.1 license and access form observed. User-specific approval unverified; browser submission unavailable. |
| Qwen2.5-14B-Instruct | [Official model card](https://huggingface.co/Qwen/Qwen2.5-14B-Instruct) | Apache-2.0 identified from primary card; optional model excluded from the laptop minimum budget. |

Recheck pinned licenses before release. This table records inspected statements; it does not accept terms, grant permissions, or establish user account access.
