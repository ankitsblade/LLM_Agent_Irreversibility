"""Resume durable checkpoints after an interrupted host session, then build artifacts."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from adnn.runtime import atomic_json, utc_now, content_hash

root=Path.cwd()
audit=root/"artifacts/pilot"
environment=dict(os.environ,PYTHONHASHSEED="17",PYTHONUTF8="1",CUBLAS_WORKSPACE_CONFIG=":4096:8",
    TOKENIZERS_PARALLELISM="false",HF_HUB_DISABLE_TELEMETRY="1",OMP_NUM_THREADS="2",MKL_NUM_THREADS="2")
status={"started_utc":utc_now(),"status":"running","stages":[],"scope":"resumed_authorized_exploratory_pilots"}
target=audit/"resumed_execution.json"
if target.exists():
    atomic_json(audit/"execution_history"/(str(time.time_ns())+".json"),json.loads(target.read_text(encoding="utf-8")))

def execute(script,model=None):
    item={"script":script,"model":model,"started_utc":utc_now(),"status":"running"}
    status["stages"].append(item);atomic_json(target,status)
    prefix=model.split("/")[-1] if model else "release"
    command=[sys.executable,"-u",script]+(["--model",model] if model else [])
    with (audit/f"{prefix}_{Path(script).stem}.log").open("a",encoding="utf-8") as stream:
        code=subprocess.call(command,env=environment,stdout=stream,stderr=subprocess.STDOUT)
    item.update(status="completed" if code==0 else "failed",returncode=code,finished_utc=utc_now());atomic_json(target,status)
    print(json.dumps(item),flush=True)
    if code:raise RuntimeError(f"Stage failed: {script}; see durable log")

try:
    for model in ("Qwen/Qwen2.5-0.5B-Instruct","TinyLlama/TinyLlama-1.1B-Chat-v1.0"):
        output=root/"runs/pilot"/model.split("/")[-1]
        if not (output/"pretrained_smoke.json").exists():execute("scripts/smoke_pilot_model.py",model)
        expected=1206 if model.startswith("Qwen/") else 1194
        feature_rows=list((output/"rows").glob("*.json"))
        if len(feature_rows)==expected:
            config=json.loads((output/"config.json").read_text(encoding="utf-8"));identity=content_hash(config)
            for path in feature_rows:
                if not path.with_suffix(".npz").exists() or json.loads(path.read_text(encoding="utf-8"))["config_hash"]!=identity:
                    raise RuntimeError("Completed feature checkpoint is inconsistent")
            status["stages"].append({"script":"scripts/run_pilot_features.py","model":model,"status":"reused_verified_complete_checkpoint","rows":expected})
        else:execute("scripts/run_pilot_features.py",model)
        if not (output/"analysis/aggregate.json").exists():execute("scripts/analyze_pilot_probes.py",model)
        if len(list((output/"behavior/neutral").glob("pilot-*.json")))<120:execute("scripts/run_pilot_behavior.py",model)
        execute("scripts/analyze_pilot_behavior.py",model)
        execute("scripts/prepare_steering.py",model)
    for script in ("analyze_annotations","validate_release","audit_trajectories","synthesize_pilot","build_paper","compile_paper","build_presentation_pdf"):
        execute(f"scripts/{script}.py")
    status.update(status="awaiting_visual_review_and_packaging",finished_utc=utc_now())
except Exception as error:
    status.update(status="failed",error_type=type(error).__name__,error=str(error),finished_utc=utc_now())
    raise
finally:
    atomic_json(target,status)
