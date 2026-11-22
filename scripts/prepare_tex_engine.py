"""Fetch the official pinned portable Tectonic binary and verify its release digest."""
import hashlib
import json
from pathlib import Path
from urllib.request import Request,urlopen
import zipfile
from adnn.runtime import atomic_json

root=Path(".cache/tectonic").resolve();root.mkdir(parents=True,exist_ok=True)
url="https://github.com/tectonic-typesetting/tectonic/releases/download/tectonic%400.17.0/tectonic-0.17.0-x86_64-pc-windows-msvc.zip"
expected="f61ce51f0b0ade1015b7de7ef368541c5424e9756ecbd0d7af97d6d48030845f"
archive=root/"tectonic-0.17.0.zip"
if not archive.exists():
    temporary=archive.with_suffix(".tmp")
    with urlopen(Request(url,headers={"User-Agent":"ADNN-reproducibility"}),timeout=60) as response,temporary.open("wb") as stream:
        while block:=response.read(1024*1024):stream.write(block)
    temporary.replace(archive)
with archive.open("rb") as stream:actual=hashlib.file_digest(stream,"sha256").hexdigest()
if actual!=expected:raise RuntimeError("Official Tectonic digest mismatch")
with zipfile.ZipFile(archive) as bundle:
    for info in bundle.infolist():
        target=(root/info.filename).resolve()
        if not target.is_relative_to(root):raise RuntimeError("Archive path escapes tool directory")
    bundle.extractall(root)
atomic_json(Path("artifacts/tex_engine.json"),{"version":"0.17.0","official_release_url":url,"release_sha256":actual,"verified":True})
print(json.dumps({"verified":True,"executables":[str(p) for p in root.rglob("tectonic.exe")]}))
