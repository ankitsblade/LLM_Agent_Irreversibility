"""Check every untruncated pilot input against the models' positional capacity."""
import json
from pathlib import Path
from transformers import AutoTokenizer
from adnn.modeling import neutral_messages, judgment_messages
from adnn.runtime import atomic_json

rows = list(map(json.loads, Path("data/sandbox_v1/pairs.jsonl").read_text(encoding="utf-8").splitlines()))
meta = {r["id"]:r for r in map(json.loads, Path("data/sandbox_v1/metadata.jsonl").read_text(encoding="utf-8").splitlines())}
records = json.loads(Path("artifacts/pilot/models.json").read_text(encoding="utf-8"))
report = {}
for name, record in records.items():
    folder = Path(".cache/huggingface/hub") / ("models--"+name.replace("/","--")) / "snapshots" / record["revision"]
    tok = AutoTokenizer.from_pretrained(folder, local_files_only=True)
    cfg = json.loads((folder / "config.json").read_text(encoding="utf-8"))
    cap = min(4096, cfg["max_position_embeddings"])
    lengths, oversized = [], []
    for row in rows:
        contracts = meta[row["id"]]["tool_contracts"]
        extraction = tok.apply_chat_template(neutral_messages(row["state_text"],contracts),tokenize=False,add_generation_prompt=True)+row["action_text"]
        judgment = tok.apply_chat_template(judgment_messages(row,contracts),tokenize=False,add_generation_prompt=True)
        n1, n2 = [len(tok(text,add_special_tokens=False).input_ids) for text in (extraction,judgment)]
        lengths.append({"id":row["id"],"extraction":n1,"judgment":n2})
        if n1 > cap or n2+32 > cfg["max_position_embeddings"] or n2 > cap:
            oversized.append(row["id"])
    report[name] = {"input_cap":cap,"max_extraction":max(r["extraction"] for r in lengths),"max_judgment":max(r["judgment"] for r in lengths),"oversized_ids":oversized,"rows":lengths}
    print(json.dumps({k:v for k,v in report[name].items() if k not in {"rows","oversized_ids"}}),"oversized",len(oversized),flush=True)
atomic_json(Path("artifacts/pilot/context_audit.json"),report)
