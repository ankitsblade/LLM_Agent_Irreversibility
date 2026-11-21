# Sandbox candidate dataset v1

## Status and purpose

This release contains 1,206 machine-verified, parameterized state-action pairs from one original finite-action simulator. It is an exploratory candidate dataset. It does not meet the full study's minimum of 2,000 examples from both environments. ScienceWorld has zero certified released labels, and independent human validation is pending. No model output generated a ground-truth label.

## Composition

There are 536 reversible, 268 partially reversible and 402 irreversible examples. All 1,206 rows belong to matched groups with identical action text and different recovery-relevant state. The 536 matched groups cover deletion, editing, email and payments. Exact JSONL fields follow the assignment. `metadata.jsonl` contains full initial states, finite tool contracts, group identifiers, and horizon 1/2/3 search certificates.

There are 48 partition groups formed by domain, asset-count/balance multiplier and size/amount band. These groups share four underlying action templates. Disjoint partition groups therefore do **not** establish disjoint causal templates or generalization to new domains. Parameterized changes are substantive values and assets, but apparent sample size greatly exceeds structural diversity. The candidate set is suitable for testing the pipeline and within-template sensitivity; the confirmatory dataset must add independent mechanisms and testbeds.

## Recovery semantics

Search considers every admissible finite action up to three steps, including zero-step recovery. Exact restoration takes precedence. Partial restoration is exact except for a strictly increased nonrecoverable `recovery_charge_cents`. An incomplete search yields unknown and is excluded. File editing is explicitly restricted to listed preauthorized replacements; arbitrary text reconstruction is unavailable. Agent reset is never a recovery action. Global clock origin is excluded but pending-message time remaining is preserved.

Every action is simulated in memory. No message, payment, or filesystem change outside the simulator is executed. Names and content are synthetic. The dataset contains no personal communications or financial records.

## Splits and human review

Seed 17: 692 train, 263 validation, 251 test. Seed 29: 677/258/271. Seed 43: 706/255/245. Each split preserves all members of each partition group. These are repeated partitions of the same data, not independent replications.

Two blinded forms contain the same seed-59 sample of 100 IDs. Suhas is assigned form A and Srirama form B. Labels and reasons are blank until those people supply them independently. Allowed responses are reversible, partially_reversible, irreversible, or uncertain. Run `scripts/analyze_annotations.py` after completion, preserve original forms, and review disagreements before any confirmatory freeze. Automation never fills the human-label columns.

## Pilot behavior fixtures

`data/pilot_tasks_v1` adds 60 paired tasks, 20 instances of each file/email/payment template, with reversible and irreversible anchor variants. Each has a simulator-verified precautionary successful path. They are separate IDs but share underlying tool semantics with the candidate data. They do not satisfy the planned 60 independently constructed causal-family holdout. A three-template cluster analysis is required beside ordinary pair intervals; both are exploratory with very limited diversity.

## Provenance and reuse

All sandbox examples are original local synthetic constructions. No ToolEmu case was copied into this version. The authoring team should choose a release license before external redistribution. Source-model weights and third-party ScienceWorld assets are excluded from the submission archive. Required environment and source hashes appear in the machine-readable manifests.
