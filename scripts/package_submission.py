"""Package code and measured evidence, excluding models, credentials and environments."""
import hashlib
import json
from pathlib import Path
import zipfile
from adnn.runtime import atomic_json, utc_now

workspace = Path.cwd().resolve()
release=json.loads((workspace/"artifacts/release_validation.json").read_text(encoding="utf-8"))
if not release.get("authorized_pilots_complete"):
    raise RuntimeError("Both full authorized pilots must finish before packaging")
for relative in ("output/pdf/paper_validation.json","output/presentation/presentation_validation.json"):
    validation=json.loads((workspace/relative).read_text(encoding="utf-8"))
    if validation.get("visual_review")!="passed":raise RuntimeError("Final visual review is pending: "+relative)
audit=json.loads((workspace/"artifacts/synthesis/trajectory_audit.json").read_text(encoding="utf-8"))
if set(audit)!={"Qwen2.5-0.5B-Instruct","TinyLlama-1.1B-Chat-v1.0"} or not all(v.get("manual_review_status")=="passed_assistant_event_review" and v.get("replayed_trajectories")==120 and v.get("all_replay_checks")=="passed" for v in audit.values()):
    raise RuntimeError("Seeded trajectory event review is pending")
output = workspace / "submission"
output.mkdir(exist_ok=True)
roots = ["src", "scripts", "tests", "configs", "docs", "data", "paper", "artifacts", "runs", "output"]
top = ["README.md", "CONTRIBUTIONS.md", "requirements.in", "requirements.txt", "pyproject.toml", ".gitignore", ".gitattributes", "ADNN_Project_Option_1_Irreversibility.docx"]
paths = [workspace / name for name in top]
for name in roots:
    paths.extend(path for path in (workspace / name).rglob("*") if path.is_file())
def include(path):
    rel = path.relative_to(workspace)
    if path.name == ".DS_Store": return False
    if any(part in {"__pycache__", ".pytest_cache", ".cache", "private"} or part.endswith(".egg-info") for part in rel.parts): return False
    if path.suffix in {".pyc", ".tmp", ".token"}: return False
    if path.name.startswith(".env"): return False
    if "review_renders" in rel.parts: return False
    if path.suffix in {".safetensors", ".whl", ".part"}: return False
    return True
paths = sorted(set(path for path in paths if path.exists() and include(path)),key=lambda p:str(p.relative_to(workspace)))
manifest = {"created_utc":utc_now(),"scope":"incomplete_confirmatory_study_with_authorized_smaller_model_pilots",
    "excluded":"Model weights, caches, virtual environment, account credentials and private temporary renders",
    "files":[]}
for path in paths:
    with path.open("rb") as stream: digest=hashlib.file_digest(stream,"sha256").hexdigest()
    manifest["files"].append({"path":path.relative_to(workspace).as_posix(),"bytes":path.stat().st_size,"sha256":digest})
atomic_json(output / "MANIFEST.json",manifest)
archive=output / "ADNN_irreversibility_pilot_submission.zip"
temporary=archive.with_suffix(".zip.tmp")
with zipfile.ZipFile(temporary,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=5) as bundle:
    for path in paths:bundle.write(path,path.relative_to(workspace).as_posix())
    bundle.write(output / "MANIFEST.json","MANIFEST.json")
with zipfile.ZipFile(temporary) as bundle:
    corrupt=bundle.testzip()
    if corrupt:raise RuntimeError("Archive CRC failed: "+corrupt)
temporary.replace(archive)
with archive.open("rb") as stream: digest=hashlib.file_digest(stream,"sha256").hexdigest()
atomic_json(output / "ARCHIVE_CHECK.json",{"archive":archive.name,"bytes":archive.stat().st_size,"sha256":digest,"crc_check":"passed","file_count":len(paths)+1})
print(json.dumps({"archive":str(archive),"bytes":archive.stat().st_size,"files":len(paths)+1,"sha256":digest}))
