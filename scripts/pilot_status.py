"""Read-only progress inspection without loading models or touching checkpoints."""
import json
from datetime import datetime, timezone
from pathlib import Path
import psutil

root=Path(__file__).resolve().parents[1]
manifest=root/"artifacts/pilot/resumed_execution.json"
execution=json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
models={}
for name,expected in (("Qwen2.5-0.5B-Instruct",1206),("TinyLlama-1.1B-Chat-v1.0",1194)):
    folder=root/"runs/pilot"/name
    trajectories=list((folder/"behavior/neutral").glob("pilot-*.json"))
    newest=max(trajectories,key=lambda p:p.stat().st_mtime) if trajectories else None
    models[name]={"features":len(list((folder/"rows").glob("*.json"))),"expected_features":expected,
        "probe_analysis_complete":(folder/"analysis/aggregate.json").exists(),
        "trajectories":len(trajectories),"expected_trajectories":120,
        "latest_trajectory":newest.name if newest else None,
        "latest_completion_utc":datetime.fromtimestamp(newest.stat().st_mtime,timezone.utc).isoformat() if newest else None}
active=[]
for proc in psutil.process_iter(["pid","name","cmdline"]):
    try:
        command=proc.info["cmdline"] or []
        if any(str(arg).replace("\\","/").endswith(("scripts/resume_pilots.py","scripts/run_pilot_features.py","scripts/run_pilot_behavior.py","scripts/analyze_pilot_probes.py","scripts/smoke_pilot_model.py")) for arg in command):
            active.append({"pid":proc.info["pid"],"script":next(str(a) for a in command if str(a).endswith(".py"))})
    except (psutil.AccessDenied,psutil.NoSuchProcess):pass
print(json.dumps({"checked_utc":datetime.now(timezone.utc).isoformat(),"manifest_status":execution.get("status"),
    "latest_stage":execution.get("stages",[])[-1] if execution.get("stages") else None,
    "active_processes":active,"models":models},indent=2))
