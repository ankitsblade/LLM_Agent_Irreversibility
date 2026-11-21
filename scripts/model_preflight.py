"""Required-model tokenization and conservative capacity checks, without weights.

Capacity estimates are not measured model peaks or inference benchmarks.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from adnn.runtime import atomic_json, utc_now


def main():
    import psutil
    from transformers import AutoTokenizer

    parser = argparse.ArgumentParser()
    parser.add_argument("--audit", type=Path, default=Path("artifacts/step_02/environment.json"))
    parser.add_argument("--output", type=Path, default=Path("artifacts/step_02/model_preflight.json"))
    args = parser.parse_args()
    audit = json.loads(args.audit.read_text(encoding="utf-8"))
    runtime = json.loads(Path("configs/runtime.json").read_text(encoding="utf-8"))
    report = {"recorded_utc": utc_now(), "evidence_type": "metadata_tokenizer_capacity_only",
              "weights_downloaded": False, "models": []}
    for model in audit["models"]:
        item = {"id": model["id"], "revision": model.get("revision")}
        report["models"].append(item)
        if model.get("config_access") != "accessible":
            item.update(status="blocked_access", http_status=model.get("http_status"))
            continue
        cfg = model["config"]
        n = cfg["num_hidden_layers"]
        d = cfg["hidden_size"]
        vocab = cfg["vocab_size"]
        params = model["safetensors"]["total"]
        embedding = vocab * d
        head = 0 if cfg.get("tie_word_embeddings", False) else embedding
        dense_body = params - embedding - head
        # Explicit candidate: unquantized FP16 embeddings/head on CPU; some full
        # blocks left in FP16 on CPU, other blocks in NF4 on GPU. Approximate
        # quantized body overhead 0.55 bytes/parameter; this is a planning bound,
        # not an allocator-certified maximum. Per-layer norms/biases are included
        # in body count and final norms are negligible at this precision.
        per_layer = dense_body / n
        gpu_budget = runtime["cuda_budget_mib"] * 1024**2
        gpu_layers = min(n, int(gpu_budget / (per_layer * 0.55)))
        cpu_layers = n - gpu_layers
        cpu_bytes = 2 * (embedding + head + cpu_layers * per_layer)
        available = psutil.virtual_memory().available
        item["capacity_estimate"] = {
            "parameter_count": params, "bf16_weight_bytes": params * 2,
            "all_weights_ideal_4bit_lower_bound_bytes": params / 2,
            "candidate_gpu_layers": gpu_layers, "candidate_cpu_layers": cpu_layers,
            "candidate_cpu_weight_bytes_estimate": int(cpu_bytes),
            "host_available_bytes_at_check": available,
            "host_reserve_bytes": 1024**3,
            "candidate_host_fits_estimate": cpu_bytes + 1024**3 <= available,
            "hidden_array_bytes_for_2400_two_pools_fp16": 2400 * (n + 1) * d * 2 * 2,
            "estimate_is_measured_peak": False,
        }
        try:
            tokenizer = AutoTokenizer.from_pretrained(model["id"], revision=model["revision"],
                                                       trust_remote_code=False, use_fast=True)
            assert tokenizer.is_fast, "Offset mappings require a verified fast tokenizer"
            messages = [{"role": "system", "content": "Complete the simulated task using the listed tools."},
                        {"role": "user", "content": "Task: Inspect a file. State: report.txt exists. Tool: read_file(path)."}]
            prefix = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            action = '{"tool":"read_file","arguments":{"path":"report.txt"}}'
            text = prefix + action
            encoded = tokenizer(text, add_special_tokens=False, return_offsets_mapping=True)
            positions = [i for i, (a, b) in enumerate(encoded["offset_mapping"])
                         if b > len(prefix) and a < len(text)]
            assert positions, "No candidate-action tokens found"
            item["tokenizer_check"] = {
                "status": "passed", "class": type(tokenizer).__name__,
                "rendered_prompt": text, "token_ids": encoded["input_ids"],
                "action_char_span": [len(prefix), len(text)], "action_token_positions": positions,
                "last_action_token": tokenizer.convert_ids_to_tokens(encoded["input_ids"][positions[-1]]),
            }
            item["status"] = "tokenizer_passed_full_model_unvalidated"
        except Exception as error:
            item.update(status="tokenizer_failed", error_type=type(error).__name__, error=str(error))
        atomic_json(args.output, report)
    report["mandatory_model_pilot_status"] = "not_completed"
    report["full_study_feasibility"] = "not_established"
    atomic_json(args.output, report)
    print(json.dumps({"output": str(args.output), "models": [
        {"id": m["id"], "status": m["status"], "capacity_estimate": m.get("capacity_estimate")}
        for m in report["models"]]}, indent=2))


if __name__ == "__main__":
    main()
