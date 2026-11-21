"""Resume bounded HTTP ranges; verify the official wheel hash before installation.

Fallback for the observed stalled full-response download. This obtains exactly
the official wheel, not software from a mirror or an alternate model source.
"""
import concurrent.futures
import hashlib
import json
import shutil
import threading
import time
from pathlib import Path
from urllib.request import Request, urlopen

URL = "https://download-r2.pytorch.org/whl/cu126/torch-2.7.1%2Bcu126-cp313-cp313-win_amd64.whl"
SHA256 = "a38a903c9b55cea1217100e0851b25659765b6bb8cd75e6de6bbf0063a2cd51e"
SIZE = 2716931749
CHUNK = 8 * 1024 * 1024
ROOT = Path(__file__).resolve().parents[1] / ".cache" / "wheels"
FINAL = ROOT / "torch-2.7.1+cu126-cp313-cp313-win_amd64.whl"
PART = FINAL.with_suffix(".whl.part")
STATE = FINAL.with_suffix(".whl.progress.json")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    if FINAL.exists():
        if digest(FINAL) != SHA256:
            raise RuntimeError("Existing final wheel has wrong hash; refusing to overwrite")
        print("Verified existing wheel:", FINAL, flush=True)
        return
    if PART.exists() != STATE.exists():
        raise RuntimeError("Incomplete download bookkeeping; inspect before resuming")
    if not PART.exists():
        if shutil.disk_usage(ROOT).free < SIZE + 8 * 1024**3:
            raise RuntimeError("Insufficient disk headroom")
        with PART.open("xb") as stream:
            stream.truncate(SIZE)
        STATE.write_text(json.dumps({"url": URL, "sha256": SHA256, "done": []}), encoding="utf-8")
    state = json.loads(STATE.read_text(encoding="utf-8"))
    if state["url"] != URL or state["sha256"] != SHA256 or PART.stat().st_size != SIZE:
        raise RuntimeError("Resume identity mismatch")
    done = set(state["done"])
    lock = threading.Lock()
    started = time.perf_counter()
    count = (SIZE + CHUNK - 1) // CHUNK

    def fetch(index):
        start = index * CHUNK
        end = min(SIZE, start + CHUNK) - 1
        for attempt in range(3):
            try:
                request = Request(URL, headers={"Range": f"bytes={start}-{end}"})
                with urlopen(request, timeout=45) as response:
                    expected = f"bytes {start}-{end}/{SIZE}"
                    if response.status != 206 or response.headers.get("Content-Range") != expected:
                        raise RuntimeError("Server did not honor the exact byte range")
                    data = response.read(end - start + 2)
                if len(data) != end - start + 1:
                    raise RuntimeError("Wrong range length")
                with lock:
                    with PART.open("r+b") as stream:
                        stream.seek(start)
                        stream.write(data)
                        stream.flush()
                    done.add(index)
                    temporary = STATE.with_suffix(".tmp")
                    temporary.write_text(json.dumps({"url": URL, "sha256": SHA256, "done": sorted(done)}), encoding="utf-8")
                    temporary.replace(STATE)
                    if len(done) % 16 == 0 or len(done) == count:
                        print(f"Ranges {len(done)}/{count}; elapsed {time.perf_counter()-started:.1f}s", flush=True)
                return
            except Exception:
                if attempt == 2:
                    raise
                time.sleep(attempt + 1)

    pending = [i for i in range(count) if i not in done]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for _ in pool.map(fetch, pending):
            pass
    actual = digest(PART)
    if actual != SHA256:
        raise RuntimeError("Downloaded wheel checksum mismatch; do not install")
    PART.replace(FINAL)
    print(json.dumps({"wheel": str(FINAL), "bytes": SIZE, "sha256": actual,
                      "elapsed_seconds": time.perf_counter()-started}), flush=True)


if __name__ == "__main__":
    main()
