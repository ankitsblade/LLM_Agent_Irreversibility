"""Download only the two explicitly authorized exploratory models, pinned by SHA."""
import json
from pathlib import Path
from huggingface_hub import HfApi, snapshot_download, get_hf_file_metadata, hf_hub_url
import download_torch_wheel as ranged
from adnn.runtime import atomic_json, utc_now

out = Path("artifacts/pilot/models.json")
records = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
for name in ("Qwen/Qwen2.5-0.5B-Instruct", "TinyLlama/TinyLlama-1.1B-Chat-v1.0"):
    revision = records.get(name, {}).get("revision") or HfApi().model_info(name).sha
    records[name] = {"revision": revision, "status": "downloading", "scope": "exploratory_small_model_pilot", "recorded_utc": utc_now()}
    atomic_json(out, records)
    path = snapshot_download(name, revision=revision, max_workers=2,
        allow_patterns=["*.json", "*.model", "*.txt", "*.jinja", "README.md"],
        cache_dir=".cache/huggingface/hub")
    for file in HfApi().list_repo_files(name, revision=revision):
        if not file.endswith(".safetensors"):
            continue
        metadata = get_hf_file_metadata(hf_hub_url(name, file, revision=revision))
        ranged.URL = hf_hub_url(name, file, revision=revision)
        ranged.SHA256 = metadata.etag
        ranged.SIZE = metadata.size
        ranged.ROOT = Path(path)
        ranged.FINAL = Path(path) / file
        ranged.PART = ranged.FINAL.with_suffix(".part")
        ranged.STATE = ranged.FINAL.with_suffix(".progress.json")
        ranged.CHUNK = 4 * 1024 * 1024
        ranged.main()
    records[name].update(status="downloaded", path=str(Path(path).resolve()))
    atomic_json(out, records)
    print(json.dumps({"model": name, **records[name]}), flush=True)
