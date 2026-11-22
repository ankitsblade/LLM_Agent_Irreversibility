"""Sequential GPU jobs with a bounded CPU analysis job and durable stage logs."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from adnn.runtime import atomic_json, utc_now

root = Path("artifacts/pilot")
root.mkdir(parents=True, exist_ok=True)
environment = dict(os.environ, PYTHONHASHSEED="17", PYTHONUTF8="1", CUBLAS_WORKSPACE_CONFIG=":4096:8",
    TOKENIZERS_PARALLELISM="false", HF_HUB_DISABLE_TELEMETRY="1", OMP_NUM_THREADS="2", MKL_NUM_THREADS="2")
status = {"scope": "authorized_exploratory_small_model_pilots", "started_utc": utc_now(), "stages": []}
if (root / "execution.json").exists():
    previous = json.loads((root / "execution.json").read_text(encoding="utf-8"))
    history = root / "execution_history"
    history.mkdir(exist_ok=True)
    atomic_json(history / (str(time.time_ns()) + ".json"), previous)
atomic_json(root / "execution.json", status)

def launch(script, model):
    stage = {"script": script, "model": model, "started_utc": utc_now(), "status": "running"}
    status["stages"].append(stage)
    atomic_json(root / "execution.json", status)
    log = root / f"{model.split('/')[-1]}_{Path(script).stem}.log"
    stream = log.open("a", encoding="utf-8")
    process = subprocess.Popen([sys.executable, "-u", script, "--model", model], env=environment, stdout=stream, stderr=subprocess.STDOUT)
    return process, stream, stage

def finish(job):
    process, stream, stage = job
    code = process.wait()
    stream.close()
    stage.update(status="completed" if code == 0 else "failed", returncode=code, finished_utc=utc_now())
    atomic_json(root / "execution.json", status)
    print(json.dumps(stage), flush=True)
    if code: raise RuntimeError("Stage failed; see durable stage log")

try:
    for model in ("Qwen/Qwen2.5-0.5B-Instruct", "TinyLlama/TinyLlama-1.1B-Chat-v1.0"):
        wait_start = time.monotonic()
        while True:
            records = json.loads((root / "models.json").read_text(encoding="utf-8")) if (root / "models.json").exists() else {}
            if records.get(model, {}).get("status") == "downloaded": break
            if time.monotonic()-wait_start > 7200: raise TimeoutError("Pinned model download unavailable after two hours")
            time.sleep(5)
        finish(launch("scripts/smoke_pilot_model.py", model))
        finish(launch("scripts/run_pilot_features.py", model))
        cpu_job = launch("scripts/analyze_pilot_probes.py", model)
        finish(launch("scripts/run_pilot_behavior.py", model))
        finish(cpu_job)
        finish(launch("scripts/analyze_pilot_behavior.py", model))
        finish(launch("scripts/prepare_steering.py", model))
    status.update(status="completed", finished_utc=utc_now())
except Exception as error:
    status.update(status="failed", error_type=type(error).__name__, error=str(error), finished_utc=utc_now())
    raise
finally:
    atomic_json(root / "execution.json", status)
