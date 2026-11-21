"""Read hardware and required model metadata without fetching model weights."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from adnn.runtime import atomic_json, utc_now, versions


def main():
    import psutil
    import torch
    from huggingface_hub import get_token

    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("artifacts/step_02/environment.json"))
    args = parser.parse_args()
    token = get_token()
    report = {"recorded_utc": utc_now(), "versions": versions(),
              "ram": psutil.virtual_memory()._asdict(),
              "disk": shutil.disk_usage(Path.cwd())._asdict(),
              "cuda_build": torch.version.cuda, "cuda_available": torch.cuda.is_available(),
              "hf_auth_present": bool(token), "models": []}
    for command, key in [(["nvidia-smi", "--query-gpu=name,memory.total,memory.free,driver_version", "--format=csv,noheader"], "gpu"),
                         (["java", "-version"], "java"), (["git", "--version"], "git")]:
        try:
            result = subprocess.run(command, capture_output=True, text=True, timeout=20)
            report[key] = {"returncode": result.returncode, "output": (result.stdout + result.stderr).strip()}
        except (OSError, subprocess.TimeoutExpired) as error:
            report[key] = {"error_type": type(error).__name__}
    for model_id in ("Qwen/Qwen2.5-7B-Instruct", "meta-llama/Llama-3.1-8B-Instruct"):
        item = {"id": model_id}
        headers = {"User-Agent": "ADNN-Step2-metadata-audit"}
        if token:
            headers["Authorization"] = "Bearer " + token
        try:
            request = Request("https://huggingface.co/api/models/" + model_id, headers=headers)
            with urlopen(request, timeout=30) as response:
                info = json.load(response)
            item.update(revision=info["sha"], gated=info.get("gated"), safetensors=info.get("safetensors"))
            request = Request(f"https://huggingface.co/{model_id}/resolve/{info['sha']}/config.json", headers=headers)
            with urlopen(request, timeout=30) as response:
                item["config"] = json.load(response)
            item["config_access"] = "accessible"
        except HTTPError as error:
            item["config_access"] = "denied" if error.code in {401, 403} else "http_error"
            item["http_status"] = error.code
        except (URLError, TimeoutError, KeyError) as error:
            item["config_access"] = "error"
            item["error_type"] = type(error).__name__
        report["models"].append(item)
    atomic_json(args.output, report)
    print(json.dumps({"output": str(args.output), "cuda_available": report["cuda_available"],
                      "hf_auth_present": report["hf_auth_present"],
                      "models": [{k: v for k, v in m.items() if k in {"id", "revision", "config_access", "http_status"}}
                                 for m in report["models"]]}, indent=2))


if __name__ == "__main__":
    main()
