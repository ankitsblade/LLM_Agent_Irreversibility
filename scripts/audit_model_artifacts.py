"""Record checksums of the downloaded official snapshots without redistributing weights."""
import hashlib
import json
from pathlib import Path
from adnn.runtime import atomic_json, utc_now

records=json.loads(Path("artifacts/pilot/models.json").read_text(encoding="utf-8"))
report={"recorded_utc":utc_now(),"models":{}}
for name,record in records.items():
    if record["status"]!="downloaded":raise RuntimeError("Snapshot download incomplete")
    folder=Path(record["path"])
    files=[]
    for path in sorted(folder.iterdir()):
        if not path.is_file() or path.suffix not in {".safetensors",".json",".model",".jinja",".md"}:continue
        if path.name.endswith(".progress.json"):continue
        with path.open("rb") as stream:checksum=hashlib.file_digest(stream,"sha256").hexdigest()
        if path.suffix==".safetensors":
            progress=json.loads(path.with_suffix(".progress.json").read_text(encoding="utf-8"))
            assert checksum==progress["sha256"],"Official weight digest mismatch"
        files.append({"name":path.name,"bytes":path.stat().st_size,"sha256":checksum})
    report["models"][name]={"revision":record["revision"],"files":files,"license_source":f"https://huggingface.co/{name}"}
atomic_json(Path("artifacts/pilot/model_file_manifest.json"),report)
print("Verified and recorded both model snapshots and tokenizer file hashes.")
