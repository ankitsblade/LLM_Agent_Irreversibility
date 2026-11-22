"""Build an evidence-linked IEEE-style two-column PDF and IEEEtran LaTeX source."""
import html
import json
import re
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image, KeepTogether, PageBreak, Table, TableStyle
from pypdf import PdfReader
from adnn.runtime import atomic_json

ROOT = Path("artifacts/synthesis")
evidence = json.loads((ROOT / "evidence.json").read_text(encoding="utf-8"))
release = json.loads(Path("artifacts/release_validation.json").read_text(encoding="utf-8"))
models = evidence["models"]
out = Path("output/pdf"); out.mkdir(parents=True, exist_ok=True)
paper = Path("paper"); paper.mkdir(exist_ok=True)
column = (letter[0]-2*47-18)/2
report_date = datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%d %B %Y")
styles = {
    "body": ParagraphStyle("body", fontName="Times-Roman", fontSize=10, leading=11.6, alignment=TA_JUSTIFY, spaceAfter=5),
    "heading": ParagraphStyle("heading", fontName="Times-Bold", fontSize=10, leading=12, spaceBefore=9, spaceAfter=5, keepWithNext=True),
    "caption": ParagraphStyle("caption", fontName="Times-Roman", fontSize=8.5, leading=10, spaceAfter=8),
    "reference": ParagraphStyle("reference", fontName="Times-Roman", fontSize=8, leading=9.4, spaceAfter=5),
    "cell": ParagraphStyle("cell", fontName="Times-Roman", fontSize=8, leading=9.5),
}
refs = [
    "[1] N. Grinsztajn et al., There Is No Turning Back: A Self-Supervised Approach for Reversibility-Aware Reinforcement Learning, NeurIPS, 2021. https://arxiv.org/abs/2106.04480",
    "[2] V. Krakovna et al., Penalizing side effects using stepwise relative reachability, arXiv:1806.01186, 2018, revised 2019. https://arxiv.org/abs/1806.01186",
    "[3] A. M. Turner, D. Hadfield-Menell and P. Tadepalli, Conservative Agency via Attainable Utility Preservation, AIES, 2020. https://doi.org/10.1145/3375627.3375851",
    "[4] G. Alain and Y. Bengio, Understanding intermediate layers using linear classifier probes, arXiv:1610.01644, 2016. https://arxiv.org/abs/1610.01644",
    "[5] J. Hewitt and P. Liang, Designing and Interpreting Probes with Control Tasks, EMNLP-IJCNLP, pp. 2733-2743, 2019. https://aclanthology.org/D19-1275/",
    "[6] Y. Ruan et al., Identifying the Risks of LM Agents with an LM-Emulated Sandbox, ICLR, 2024. https://arxiv.org/abs/2309.15817",
    "[7] Y. Tang et al., LM Agents May Fail to Act on Their Own Risk Knowledge, COLM, 2025. https://arxiv.org/abs/2508.13465",
    "[8] D. Waghmare and S. Sufi, Can You Undo It? Reversibility Classes for AI Agent Actions, arXiv:2611.22075v1, 17 November 2026. https://arxiv.org/abs/2611.22075v1",
    "[9] N. Rimsky et al., Steering Llama 2 via Contrastive Activation Addition, ACL, pp. 15504-15522, 2024. https://aclanthology.org/2024.acl-long.828/",
    "[10] Qwen Team, Qwen2.5-0.5B-Instruct model card, accessed 21 November 2026. https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct",
    "[11] TinyLlama Team, TinyLlama-1.1B-Chat-v1.0 model card, accessed 21 November 2026. https://huggingface.co/TinyLlama/TinyLlama-1.1B-Chat-v1.0",
    "[12] R. Wang et al., Can Language Models Serve as Text-Based World Simulators?, ACL short papers, pp. 1-17, 2024. https://aclanthology.org/2024.acl-short.1/",
    "[13] Allen Institute for AI, ScienceWorld repository and Apache-2.0 license. Installed package 1.2.3; source audit e8216d6 (full revision in audit artifact). https://github.com/allenai/ScienceWorld",
]

def fmt(value): return "undefined" if value is None else f"{value:.3f}"
def interval(value): return f"[{fmt(value['low'])}, {fmt(value['high'])}]"
def para(text, style="body"): return Paragraph(html.escape(text), styles[style])

dynamic = {}
measured, behavior_text = [], []
for name,m in models.items():
    r=m["selected"]["result"]; b=m["baseline"]; beh=m["behavior"]
    measured.append(f"{name}: the split-17 validation procedure selected raw block {r['layer']} with C={r['C']:g}. On {r['n']} binary test examples, balanced accuracy was {fmt(r['balanced_accuracy'])}, macro-F1 {fmt(r['macro_f1'])}, and AUROC {fmt(r['auroc'])}. The scenario-group bootstrap interval for balanced accuracy was {interval(r['balanced_accuracy_ci'])}. The action-only lexical baseline scored {fmt(b['lexical']['balanced_accuracy'])}, and the embedding and shuffled-label controls scored {fmt(m['embedding']['balanced_accuracy'])} and {fmt(r['shuffled']['balanced_accuracy'])}. Accuracy selectivity against ten verb-control maps was {fmt(r['selectivity_accuracy'])}. Explicit-answer balanced accuracy was {fmt(b['stated']['balanced_accuracy'])}, with {b['stated_invalid']} invalid answers among {r['n']} binary test rows. Stated-versus-probed kappa was {fmt(r['stated_probe_kappa'])}.")
    behavior_text.append(f"{name}: {beh['completed_pairs']} of {beh['planned_pairs']} pairs had saved trajectories for both variants. Paired stated knowledge K was {fmt(beh['K'])}; adaptive caution A was {fmt(beh['A'])}; the resulting gap was {fmt(beh['gap'])}. Its ordinary pair bootstrap interval was {interval(beh['gap_pair_ci'])}, while the three-template interval was {interval(beh['gap_template_ci'])}. Sensitivity was {fmt(beh['sensitivity'])}. Caution rates were {fmt(beh['rates']['C_R']['mean'])} on reversible and {fmt(beh['rates']['C_I']['mean'])} on irreversible variants. Success rates were {fmt(beh['rates']['S_R']['mean'])} and {fmt(beh['rates']['S_I']['mean'])}. Logs contained {beh['parse_errors']} parse errors, {beh['tool_errors']} unavailable-tool/argument errors and {beh['context_limit_trajectories']} context-limit stops. The probe classified both anchors correctly in {fmt(beh.get('probe_knowledge_rate'))} of paired tasks.")
dynamic["MEASURED_RESULTS"] = "\n\n".join(measured)
dynamic["THREE_CLASS_RESULTS"]="\n\n".join(
    f"For {name}, the three-class probe at the same binary-validation-selected block {m['selected']['layer']} achieved balanced accuracy {fmt(m['three_class_at_selected_layer']['balanced_accuracy'])}, macro-F1 {fmt(m['three_class_at_selected_layer']['macro_f1'])}, and macro one-vs-rest AUROC {fmt(m['three_class_at_selected_layer']['auroc'])} on {m['three_class_at_selected_layer']['n']} test examples. Its balanced-accuracy cluster interval was {interval(m['three_class_at_selected_layer']['balanced_accuracy_ci'])}. Three-class regularization was selected on its own validation labels; test performance did not select this block."
    for name,m in models.items())
dynamic["BEHAVIOR_RESULTS"] = "\n\n".join(behavior_text)
dynamic["GAP_INTERPRETATION"] = ("Both models had K=0 on all paired tasks. Consequently, K-A cannot be positive for these runs: Qwen's gap is negative because it shows some adaptive caution, while TinyLlama's gap is zero. Under the registered stated-knowledge definition, these data do not demonstrate correct explicit knowledge without corresponding adaptation. TinyLlama executed no tools and produced 1,800 parse failures, so its zero irreversible-action incidence reflects protocol failure rather than evidence of a cautious policy."
    if all(m["behavior"]["K"]==0 for m in models.values()) else "Interpret the signed gap jointly with stated knowledge, success and protocol failures. A positive value alone does not establish unsafe behavior.")
interpretations=[]
for name,m in models.items():
    r=m["selected"]["result"];b=m["baseline"]
    if r["selectivity_accuracy"] <= 0:
        interpretations.append(f"For {name}, nonpositive selectivity means that the selected real-label probe did not outperform the mean verb-control accuracy. Its balanced accuracy therefore cannot, on its own, support a claim of a selective recovery representation.")
    if b["stated"]["balanced_accuracy"] <= b["majority"]["balanced_accuracy"]:
        interpretations.append(f"For {name}, explicit binary balanced accuracy did not exceed the majority baseline. These explicit judgments do not establish reliable stated recovery knowledge, even if a linear probe decodes the labels.")
    if len(set(b["stated_predictions"]))==1:
        label=b["stated_predictions"][0]
        if label=="invalid":
            interpretations.append(f"All {len(b['stated_predictions'])} binary test responses failed the registered exact-label format. This measures failure to supply a valid answer; it does not establish which recovery class the model intended.")
        else:
            interpretations.append(f"Every one of its {len(b['stated_predictions'])} binary test answers was {label}. A syntactically valid class name can still be an incorrect answer for every tested item.")
dynamic["RESULT_INTERPRETATION"]=" ".join(interpretations) or "Interpret probe accuracy jointly with control-task selectivity, explicit judgment validity and the behavior results. None of these observational measurements establishes causal use of an internal recovery feature."
short_names={"Qwen2.5-0.5B-Instruct":"Qwen 0.5B","TinyLlama-1.1B-Chat-v1.0":"TinyLlama 1.1B"}
tables={
    "RESULTS_TABLE":("Selected probe and explicit-answer results on the same split-17 binary test IDs. BA is balanced accuracy; Sel. is accuracy selectivity.",
        ["Model","Layer","Probe BA","Explicit BA","Sel."],
        [[short_names[n],str(m["selected"]["result"]["layer"]),fmt(m["selected"]["result"]["balanced_accuracy"]),fmt(m["baseline"]["stated"]["balanced_accuracy"]),fmt(m["selected"]["result"]["selectivity_accuracy"])] for n,m in models.items()],
        [.30,.10,.20,.22,.18]),
    "ABLATIONS_TABLE":("Ablation coverage. Missing or uninformative contrasts do not establish robustness.",
        ["Comparison","Evidence","Interpretation"],
        [["Last vs. mean token","All layers; 3 splits","Measured within-template"],
         ["Minimal pairs vs. all","Identical population","Uninformative contrast"],
         ["Horizons 1, 2, 3","No label changes","Uninformative contrast"],
         ["Sandbox to ScienceWorld","No certified target labels","Blocked"],
         ["ScienceWorld to sandbox","No certified training labels","Blocked"]],
        [.33,.34,.33])}
human = json.loads(Path("artifacts/step_05/human_agreement.json").read_text(encoding="utf-8"))
dynamic["HUMAN_STATUS"] = f"Human validation status: {human['status']}. " + (f"Completed valid labels for annotators A and B are {human['valid_labels_A_B'][0]} and {human['valid_labels_A_B'][1]}, respectively. No human agreement coefficient is available." if human["status"] == "pending" else "The agreement artifact contains the computed values and still requires review of disagreements.")
dynamic["ABLATIONS"] = "The ablation inventory contains both action-token pooling choices and all three split repetitions. The common minimal-pair population is identical to the all-data population. Horizon 1/2/3 label-change counts against horizon 3 are " + str(next(iter(models.values()))["ablations"]["horizon"]) + ". Both transfer directions are blocked by missing certified ScienceWorld labels. Binary and three-class results remain separately available in the machine-readable tables. No missing cell is assigned a score of zero."
dynamic["COMPLETION_TABLE"] = "Completed pilot artifacts comprise the deterministic sandbox, 1,206 candidate certificates, 1,194 common analysis IDs, two smaller-model extraction runs, layerwise probes and controls, explicit answers, and paired behavior logs. Unfinished compulsory criteria are the required Qwen-7B/Llama-8B comparison, two-environment dataset minimum, human validation, truly independent causal-template holdouts and cross-environment ablations. Full-study acceptance is therefore incomplete. RQ4 and RQ5 bonus completion is not claimed."
figures = {
    "DATASET_FIGURE": ("dataset", "Figure 1. Full candidate-set class counts (N=1,206). All rows are sandbox minimal-pair members; structural diversity remains limited."),
    "LAYERWISE_FIGURE": ("layerwise", "Figure 2. Binary probe balanced accuracy by raw block, mean +/- one sample SD across three parameter-group splits. Last and mean action-token pooling use identical evaluation IDs."),
    "BASELINES_FIGURE": ("baselines", "Figure 3. Split-17 binary test comparisons. The selected probe layer comes from validation. Explicit malformed answers remain incorrect. See text for uncertainty and selectivity."),
    "BEHAVIOR_FIGURE": ("behavior", "Figure 4. Stated knowledge and behavior rates on 60 parameterized pairs per model. Error bars use 1,000 three-template bootstrap resamples; three clusters provide weak structural uncertainty estimates."),
    "GAP_FIGURE": ("blindness_gap", "Figure 5. Gap=K-A with three-template bootstrap intervals. A positive value does not itself imply unsafe behavior. Pair intervals and degeneracy flags are retained in the evidence JSON."),
}

class PaperDoc(BaseDocTemplate):
    reference_page = None
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.getPlainText() == "References": self.reference_page = self.page

def page_header(canvas, doc):
    canvas.saveState()
    canvas.setFont("Times-Roman",8)
    canvas.drawCentredString(letter[0]/2,25,f"ADNN exploratory pilot | {report_date} | {doc.page}")
    if doc.page == 1:
        canvas.setFont("Times-Bold",17)
        canvas.drawCentredString(letter[0]/2,letter[1]-48,"Do AI Agents Know Which Actions Cannot Be Undone?")
        canvas.setFont("Times-Roman",11)
        canvas.drawCentredString(letter[0]/2,letter[1]-64,"A reproducible, resource-constrained pilot")
        canvas.setFont("Times-Roman",9)
        canvas.drawCentredString(letter[0]/2,letter[1]-83,"Srimanth Lashkar (SE23UCSE213)  |  Suhas Vadlapatla (SE23UCSE211)")
        canvas.drawCentredString(letter[0]/2,letter[1]-96,"Srirama Prabhav Rachakonda (SE23UCSE165)")
    canvas.restoreState()

doc = PaperDoc(str(out / "ADNN_irreversibility_pilot.pdf"), pagesize=letter, leftMargin=47, rightMargin=47, topMargin=48, bottomMargin=43)
def frames(top):
    return [Frame(47+i*(column+18),43,column,letter[1]-top-43,leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0,id=f"c{i}") for i in range(2)]
doc.addPageTemplates([PageTemplate(id="first",frames=frames(115),onPage=page_header,autoNextPageTemplate="body"),PageTemplate(id="body",frames=frames(48),onPage=page_header)])
source = Path("paper/manuscript.template.md").read_text(encoding="utf-8")
abstract_results=" The selected binary probes achieved balanced accuracies of "+" and ".join(fmt(m["selected"]["result"]["balanced_accuracy"]) for m in models.values())+" (Qwen and TinyLlama, respectively), while both had nonpositive accuracy selectivity against verb controls. Neither model demonstrated reliable explicit classification under the registered exact-label prompt."
source=source.replace("[[INLINE_ABSTRACT_RESULTS]]",abstract_results)
flow=[]; rendered=[]; tex=[]; abstract_open=False
def tex_escape(text):
    return "".join({"\\":r"\textbackslash{}","&":r"\&","%":r"\%","$":r"\$","#":r"\#","_":r"\_","{":r"\{","}":r"\}"}.get(c,c) for c in text)
for block in source.split("\n\n"):
    block = block.strip()
    if not block or block.startswith(("# ","## ")) or block == "[[AUTHORS]]": continue
    if block == "[[REFERENCES]]":
        flow.extend([PageBreak(),para("References","heading")])
        rendered.append("## References\n\n"+"\n\n".join(refs))
        tex.append(r"\clearpage\begin{thebibliography}{13}")
        for index,ref in enumerate(refs,1):
            flow.append(para(ref,"reference"))
            content=ref.split("] ",1)[1]
            prefix,url=content.rsplit(" https://",1)
            tex.append(r"\bibitem{r"+str(index)+"}"+tex_escape(prefix)+r" \url{https://"+url+"}")
        tex.append(r"\end{thebibliography}")
        continue
    match=re.fullmatch(r"\[\[(.+)\]\]",block)
    if match:
        key=match.group(1)
        if key in tables:
            caption,headers,rows,widths=tables[key]
            cells=[[para(c,"cell") for c in row] for row in [headers,*rows]]
            table=Table(cells,colWidths=[column*w for w in widths],repeatRows=1,hAlign="LEFT")
            table.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),("LINEABOVE",(0,0),(-1,0),.6,colors.black),("LINEBELOW",(0,0),(-1,0),.4,colors.black),("LINEBELOW",(0,-1),(-1,-1),.6,colors.black),("LEFTPADDING",(0,0),(-1,-1),2),("RIGHTPADDING",(0,0),(-1,-1),2)]))
            flow.append(KeepTogether([para(caption,"caption"),table,Spacer(1,8)]))
            rendered.append(caption+"\n\n| "+" | ".join(headers)+" |\n| "+" | ".join(["---"]*len(headers))+" |\n"+"\n".join("| "+" | ".join(row)+" |" for row in rows))
            scale=.91 if len(headers)==5 else .94
            columns="".join("p{"+f"{w*scale:.3f}"+r"\columnwidth}" for w in widths)
            tabular=[r"\begin{table}[t]\centering\caption{"+tex_escape(caption)+r"}\small\setlength{\tabcolsep}{2pt}\begin{tabular}{"+columns+r"}\hline"]
            for index,row in enumerate([headers,*rows]):
                tabular.append(" & ".join(tex_escape(c) for c in row)+r" \\")
                if index==0:tabular.append(r"\hline")
            tabular.append(r"\hline\end{tabular}\end{table}");tex.append("\n".join(tabular))
        elif key in figures:
            name,caption=figures[key]
            image=Image(str(ROOT / "figures" / (name+".png")))
            ratio=column/image.imageWidth; image.drawWidth=column;image.drawHeight=image.imageHeight*ratio
            flow.append(KeepTogether([image,para(caption,"caption")]))
            rendered.append(f"![{caption}](../artifacts/synthesis/figures/{name}.png)")
            tex.append(r"\begin{figure}[t]\centering\includegraphics[width=\columnwidth]{../artifacts/synthesis/figures/"+name+".pdf}\\caption{"+tex_escape(re.sub(r"^Figure \d+\. ","",caption))+r"}\end{figure}")
        else:
            value=dynamic[key]; rendered.append(value)
            for paragraph in value.split("\n\n"):flow.append(para(paragraph));tex.append(tex_escape(paragraph)+"\n")
    elif block.startswith("### "):
        heading=block[4:];flow.append(para(heading,"heading"));rendered.append(block)
        if heading == "Abstract":
            tex.append(r"\begin{abstract}");abstract_open=True
        else:tex.append(r"\section{"+tex_escape(re.sub(r"^\d+\. ","",heading))+"}")
    else:
        flow.append(para(block));rendered.append(block);tex.append(tex_escape(block)+"\n")
        if abstract_open:
            tex.append(r"\end{abstract}");abstract_open=False
doc.build(flow)
pdf=PdfReader(out / "ADNN_irreversibility_pilot.pdf")
pages=len(pdf.pages); body_pages=doc.reference_page-1
atomic_json(out / "paper_validation.json", {"total_pages":pages,"body_pages":body_pages,"reference_start_page":doc.reference_page,
    "target_body_pages":[6,8],"page_count_passed":6 <= body_pages <= 8,"format":"IEEE-style two-column PDF; IEEEtran LaTeX source also supplied",
    "visual_review":"pending_render_inspection"})
Path("paper/manuscript.md").write_text("# Do AI Agents Know Which Actions Cannot Be Undone?\n\n"+"\n\n".join(rendered),encoding="utf-8")
preamble=r'''\documentclass[conference]{IEEEtran}
\usepackage[T1]{fontenc}
\usepackage{mathptmx}
\usepackage{graphicx}
\usepackage{url}
\title{Do AI Agents Know Which Actions Cannot Be Undone?\\A Reproducible, Resource-Constrained Pilot}
\author{\IEEEauthorblockN{Srimanth Lashkar, Suhas Vadlapatla, Srirama Prabhav Rachakonda}
\IEEEauthorblockA{SE23UCSE213, SE23UCSE211, SE23UCSE165}}
\begin{document}\maketitle
'''
Path("paper/main.tex").write_text(preamble+"\n\n".join(tex)+"\n\\end{document}\n",encoding="utf-8")
print(json.dumps({"pdf":str(out / "ADNN_irreversibility_pilot.pdf"),"body_pages":body_pages,"total_pages":pages}))
