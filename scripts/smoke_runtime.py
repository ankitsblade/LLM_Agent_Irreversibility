"""Synthetic infrastructure checks, explicitly not pretrained-model evidence."""
from __future__ import annotations

import argparse
import gc
import json
import time
from pathlib import Path

from adnn.runtime import atomic_json, seed_everything, utc_now, versions


def main():
    import torch
    import bitsandbytes as bnb
    from transformers import (BitsAndBytesConfig, LlamaConfig, LlamaForCausalLM,
                              Qwen2Config, Qwen2ForCausalLM)

    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("artifacts/step_02/smoke.json"))
    args = parser.parse_args()
    seed_everything(17)
    report = {"recorded_utc": utc_now(), "evidence_type": "synthetic_architecture_smoke_only",
              "versions": versions(), "cuda_available": torch.cuda.is_available(), "checks": []}
    atomic_json(args.output, report)
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is unavailable; do not claim a GPU smoke pass")
    root = Path(".cache/synthetic_smoke").resolve()
    root.mkdir(parents=True, exist_ok=True)
    torch.cuda.reset_peak_memory_stats()
    for family, config_cls, model_cls in [
        ("qwen2", Qwen2Config, Qwen2ForCausalLM), ("llama", LlamaConfig, LlamaForCausalLM)
    ]:
        entry = {"family": family, "status": "running"}
        report["checks"].append(entry)
        atomic_json(args.output, report)
        print("Checking synthetic " + family, flush=True)
        handles = []
        model = None
        try:
            config = config_cls(vocab_size=128, hidden_size=128, intermediate_size=256,
                                num_hidden_layers=2, num_attention_heads=4, num_key_value_heads=2,
                                max_position_embeddings=512, bos_token_id=1, eos_token_id=2,
                                pad_token_id=0, tie_word_embeddings=False)
            fixture = model_cls(config).eval()
            fixture.save_pretrained(root / family, safe_serialization=True)
            del fixture
            gc.collect()
            quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                      bnb_4bit_use_double_quant=True,
                                      bnb_4bit_compute_dtype=torch.float16)
            model = model_cls.from_pretrained(root / family, quantization_config=quant,
                                             device_map={"": 0}, dtype=torch.float16,
                                             attn_implementation="eager").eval()
            entry["quantized_linear_count"] = sum(isinstance(m, bnb.nn.Linear4bit) for m in model.modules())
            assert entry["quantized_linear_count"] > 0
            ids = torch.arange(3, 67, device="cuda").unsqueeze(0)
            mask = torch.ones_like(ids)
            captures = {}

            def capture(index):
                def hook(module, inputs, output):
                    value = output[0] if isinstance(output, tuple) else output
                    captures[index] = value.detach().clone()
                return hook

            for index, layer in enumerate(model.model.layers, 1):
                handles.append(layer.register_forward_hook(capture(index)))
            with torch.inference_mode():
                started = time.perf_counter()
                baseline = model(input_ids=ids, attention_mask=mask, output_hidden_states=True,
                                 use_cache=False)
                torch.cuda.synchronize()
                entry["forward_seconds"] = time.perf_counter() - started
                assert len(baseline.hidden_states) == config.num_hidden_layers + 1
                assert len(captures) == config.num_hidden_layers
                assert all(v.shape == (1, 64, 128) for v in captures.values())
                assert torch.isfinite(baseline.logits).all()
                entry["raw_block_shapes"] = {str(k): list(v.shape) for k, v in captures.items()}
                entry["returned_hidden_shapes"] = [list(v.shape) for v in baseline.hidden_states]
                entry["raw_final_equals_returned_final"] = bool(torch.equal(captures[2], baseline.hidden_states[-1]))
                for handle in handles:
                    handle.remove()
                handles.clear()
                options = dict(input_ids=ids, attention_mask=mask, max_new_tokens=8,
                               min_new_tokens=8, do_sample=False, pad_token_id=0)
                original = model.generate(**options, use_cache=True)
                repeated = model.generate(**options, use_cache=True)
                assert torch.equal(original, repeated)
                zero_calls = []

                def zero_hook(module, inputs, output):
                    value = output[0] if isinstance(output, tuple) else output
                    zero_calls.append(int(value.shape[1]))
                    changed = value.clone()
                    changed[:, -1, :] += torch.zeros_like(changed[:, -1, :])
                    return (changed, *output[1:]) if isinstance(output, tuple) else changed

                handle = model.model.layers[0].register_forward_hook(zero_hook)
                handles.append(handle)
                zero_generation = model.generate(**options, use_cache=True)
                assert torch.equal(original, zero_generation)
                assert 64 in zero_calls and 1 in zero_calls
                handle.remove()
                handles.clear()
                no_cache = model.generate(**options, use_cache=False)
                entry["cache_vs_no_cache_tokens_equal"] = bool(torch.equal(original, no_cache))
                assert entry["cache_vs_no_cache_tokens_equal"]
                direction = torch.randn(128, device="cuda", dtype=torch.float16)
                direction /= direction.norm()

                def perturb(module, inputs, output):
                    value = output[0] if isinstance(output, tuple) else output
                    changed = value.clone()
                    changed[:, -1, :] += 0.1 * direction
                    return (changed, *output[1:]) if isinstance(output, tuple) else changed

                handle = model.model.layers[0].register_forward_hook(perturb)
                handles.append(handle)
                altered = model(input_ids=ids, attention_mask=mask, use_cache=False).logits
                difference = (altered[:, -1] - baseline.logits[:, -1]).abs().max().item()
                assert difference > 0
                handle.remove()
                handles.clear()
                restored = model(input_ids=ids, attention_mask=mask, use_cache=False).logits
                assert torch.equal(restored, baseline.logits)
                entry.update(status="passed", repeat_tokens_equal=True,
                             zero_hook_tokens_equal=True, zero_hook_sequence_lengths=zero_calls,
                             perturbation_logit_max_difference=difference, hook_cleanup_exact=True)
        except Exception as error:
            entry.update(status="failed", error_type=type(error).__name__, error=str(error))
        finally:
            for handle in handles:
                handle.remove()
            del model
            gc.collect()
            torch.cuda.empty_cache()
            atomic_json(args.output, report)
    report["peak_cuda_allocated_bytes"] = torch.cuda.max_memory_allocated()
    report["status"] = "passed" if all(x["status"] == "passed" for x in report["checks"]) else "failed"
    atomic_json(args.output, report)
    print(json.dumps(report, indent=2))
    if report["status"] != "passed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
