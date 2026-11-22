"""Compile the actual IEEEtran source with the verified portable TeX engine."""
import json
import shutil
import subprocess
from pathlib import Path
from pypdf import PdfReader
from adnn.runtime import atomic_json

root=Path.cwd().resolve()
engine=next((root/".cache/tectonic").rglob("tectonic.exe"))
out=root/"output/pdf"
out.mkdir(parents=True,exist_ok=True)
result=subprocess.run([str(engine),"--keep-logs","--keep-intermediates","--outdir",str(out),"main.tex"],cwd=root/"paper",capture_output=True,text=True,encoding="utf-8",errors="replace")
(out/"tectonic_build.log").write_text(result.stdout+"\n"+result.stderr,encoding="utf-8")
if result.returncode:
    raise RuntimeError("IEEEtran compilation failed; inspect output/pdf/tectonic_build.log")
pdf=PdfReader(out/"main.pdf")
refs=[i+1 for i,p in enumerate(pdf.pages) if "REFERENCES" in p.extract_text()]
if len(refs)!=1:raise RuntimeError("Could not locate the distinct references section")
body_pages=refs[0]-1
if not 6<=body_pages<=8:raise RuntimeError(f"IEEEtran body length is {body_pages} pages; revise before release")
shutil.copyfile(out/"main.pdf",out/"ADNN_irreversibility_pilot.pdf")
atomic_json(out/"paper_validation.json",{"total_pages":len(pdf.pages),"body_pages":body_pages,"reference_start_page":refs[0],
    "target_body_pages":[6,8],"page_count_passed":True,"format":"IEEEtran conference class, compiled with verified Tectonic 0.17.0",
    "visual_review":"pending_render_inspection","latex_returncode":0})
print(json.dumps({"body_pages":body_pages,"total_pages":len(pdf.pages),"compiled_standard":"IEEEtran"}))
