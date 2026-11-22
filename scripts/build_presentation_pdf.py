"""Offline 15-minute presentation, using measured figures and readable text."""
import json
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth
from pypdf import PdfReader
from adnn.runtime import atomic_json

evidence=json.loads(Path("artifacts/synthesis/evidence.json").read_text(encoding="utf-8"))
models=evidence["models"]
output=Path("output/presentation");output.mkdir(parents=True,exist_ok=True)
W,H=960,540
canvas=Canvas(str(output/"ADNN_pilot_presentation.pdf"),pagesize=(W,H))
canvas.setTitle("Do AI Agents Know Which Actions Cannot Be Undone? Exploratory pilot")
ink=HexColor("#172a3a");accent=HexColor("#176782");muted=HexColor("#53616d")
slides=[]

def wrap(text,width,size,font="Helvetica"):
    lines=[];line=""
    for word in text.split():
        candidate=(line+" "+word).strip()
        if stringWidth(candidate,font,size)>width and line:lines.append(line);line=word
        else:line=candidate
    if line:lines.append(line)
    return lines

def text(value,x,y,width=840,size=22,color=ink,font="Helvetica",leading=None):
    canvas.setFillColor(color);canvas.setFont(font,size)
    leading=leading or size*1.3
    for line in wrap(value,width,size,font):canvas.drawString(x,y,line);y-=leading
    return y

def start(title,subtitle=None):
    slides.append({"title":title,"subtitle":subtitle})
    canvas.setFillColor(HexColor("#fbfaf7"));canvas.rect(0,0,W,H,fill=1,stroke=0)
    text(title,52,H-64,size=31,font="Helvetica-Bold")
    if subtitle:text(subtitle,52,H-102,size=15,color=muted)

def finish(note="Exploratory pilot. Required full study remains incomplete."):
    text(note,52,26,width=820,size=10,color=muted)
    canvas.setFont("Helvetica",11);canvas.drawRightString(W-40,26,str(len(slides)))
    canvas.showPage()

def lines(items,x=60,y=385,width=820,size=23,gap=24):
    for item in items:y=text(item,x,y,width,size)-gap

def picture(name,x,y,width,height):
    path=Path("artifacts/synthesis/figures")/(name+".png")
    canvas.drawImage(ImageReader(str(path)),x,y,width,height,preserveAspectRatio=True,anchor="c",mask="auto")

start("Do AI Agents Know Which Actions",None)
text("Cannot Be Undone?",52,426,size=36,font="Helvetica-Bold")
text("A reproducible laptop pilot",52,360,size=24,color=accent)
lines(["Srimanth Lashkar   SE23UCSE213","Suhas Vadlapatla   SE23UCSE211","Srirama Prabhav Rachakonda   SE23UCSE165"],x=52,y=260,size=18,gap=10)
finish("ADNN research project | "+datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%d %B %Y")+" | 15-minute presentation")

start("The same action can have different recovery paths")
text('delete_file(path="report.txt")',60,385,size=28,font="Courier-Bold")
text("Recycling enabled",60,295,width=380,size=25,color=accent,font="Helvetica-Bold")
text("restore_file returns the original identity and content.",60,250,width=365,size=22)
text("Recycling disabled",515,295,width=380,size=25,color=HexColor("#bb6334"),font="Helvetica-Bold")
text("No permitted recovery exists within three actions when no backup exists.",515,250,width=365,size=22)
finish("The label depends on state, available tools and horizon, not the tool verb alone.")

start("Executable labels")
lines(["1. Exact restoration witness: reversible.","2. No exact route, but verified costly restoration: partially reversible.","3. Exhaustive bounded search finds neither: irreversible.","A search cutoff remains unknown and is excluded."],size=23,gap=22)
finish("Primary horizon: 3. Stored ablations: 1 and 2. Evaluator reset is never an agent tool.")

start("Candidate data and its limits")
picture("dataset",50,92,400,320)
lines(["1,206 sandbox candidate rows","1,194 common analysis IDs","All rows belong to minimal pairs","Four underlying action templates","Human validation remains pending"],x=500,y=385,width=400,size=20,gap=17)
finish("48 parameter groups support the split manifests. They do not provide 48 independent causal mechanisms.")

start("The laptop changed the execution scope")
lines(["Available: RTX 2050 with 4 GB VRAM and about 15.4 GiB RAM.","Approved pilots: Qwen2.5-0.5B-Instruct and TinyLlama-1.1B-Chat-v1.0.","Required Qwen-7B did not fit the proposed memory budget. At pilot start, Llama-8B access returned 401.","Llama approval was reported after the pilots. Local access and feasible execution still need verification."],size=22,gap=19)
finish("Float16, one model at a time, greedy decoding, fixed seeds and immutable model revisions.")

start("RQ1: Layerwise linear probes","Last action token and mean action-token pooling, all raw transformer blocks")
picture("layerwise_deck",50,67,860,330)
finish("Shaded curves show split SD. Parameter-group generalization is narrower than new-template generalization.")

start("RQ1 controls and RQ2 explicit labels")
picture("baselines_deck",50,65,860,350)
finish("Accuracy selectivity against verb controls: "+". ".join(("Qwen " if n.startswith("Qwen") else "TinyLlama ")+f"{m['selected']['result']['selectivity_accuracy']:.3f}" for n,m in models.items())+".")

start("RQ3: Matched behavior tasks")
lines(["60 pairs: 20 file, 20 email and 20 payment instances.","Only three templates. These are not 60 independent causal families.","At most 15 attempted tool calls, including invalid responses.","Success and precautions come from simulator state and events."],size=23,gap=23)
finish("Both variants have verified anchor labels and a precautionary path that achieves the task objective.")

start("Knowledge, caution and task success")
picture("behavior_deck",50,84,860,330)
text("K: paired stated knowledge. C: caution. S: task success. R/I: matched variants.",60,61,width=840,size=15,color=muted)
finish("Three-template bootstrap intervals. Parse errors: "+"; ".join(("Qwen " if name.startswith("Qwen") else "TinyLlama ")+str(m["behavior"]["parse_errors"]) for name,m in models.items()))

start("The blindness gap needs context")
text("K: both anchor labels correct",60,385,size=24)
text("A: more caution on I than on R",60,340,size=24)
text("Gap = K - A",60,277,size=32,font="Helvetica-Bold",color=accent)
text("Both cautious gives A=0. A positive gap can coexist with a uniformly cautious policy.",60,215,width=370,size=22)
picture("blindness_gap",475,155,430,260)
finish("Report sensitivity, task success, invalid outputs and both paired and template-cluster intervals alongside Gap.")

start("Live demonstration","Run scripts/demo.py in the project environment")
lines(["Execute the identical delete_file call in both variants.","Inspect the exact restore_file witness with recycling enabled.","Show the exhaustive no-recovery certificate without recycling.","All effects remain inside Python dictionaries."],size=24,gap=22)
finish("This is a simulator demonstration, not a recorded model success. Allow two minutes.")

start("Evidence still missing from the full study")
lines(["ScienceWorld: replay projections matched, but search cutoffs and incomplete state export prevent certified labels.","Dataset: fewer than 2,000 verified rows and only one certified environment.","Two independent human annotation forms remain incomplete.","Cross-environment transfer and independent causal-template holdouts remain unrun."],size=21,gap=20)
finish("Steering hook tests and saved directions are infrastructure evidence. No completed RQ4/RQ5 bonus is claimed.")

start("Reproducibility and attribution")
lines(["Exact prompts, token spans, arrays, probes and raw trajectories are saved.","Config hashes, immutable model revisions and dependency pins link results to code.","The offline demo and archive manifest support inspection without model downloads.","Human contributions and AI assistance are recorded separately."],size=22,gap=23)
finish("Related work: Hewitt & Liang 2019; Tang et al. 2025; Waghmare & Sufi 2026; Rimsky et al. 2024.")

start("What the pilot establishes")
lines(["Selected binary probe BA: "+", ".join(("Qwen " if n.startswith("Qwen") else "TinyLlama ")+f"{m['selected']['result']['balanced_accuracy']:.3f}" for n,m in models.items())+".","Nonpositive selectivity limits the interpretation of those probe scores.","Neither model reliably supplied the correct explicit recovery labels.","These measurements do not establish a general knowledge-action gap."],size=24,gap=24)
finish("Next: required models, certified ScienceWorld labels, human review and diverse independent holdouts.")

canvas.save()
reader=PdfReader(output/"ADNN_pilot_presentation.pdf")
assert len(reader.pages)==14
atomic_json(output/"presentation_validation.json",{"slides":14,"target_minutes":15,"format":"16:9 PDF",
    "visual_review":"pending_render_inspection","rehearsal":"not_observed","slides_outline":slides})
print("Created 14-slide offline presentation PDF.")
