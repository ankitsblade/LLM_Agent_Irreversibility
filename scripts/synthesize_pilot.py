"""Evidence-only tables and publication figures; never fill unrun result cells."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from adnn.runtime import atomic_json
from adnn.statistics import holm, cluster_bootstrap
from adnn.probing import metrics, fast_balanced_accuracy

MODELS = ["Qwen2.5-0.5B-Instruct", "TinyLlama-1.1B-Chat-v1.0"]
out = Path("artifacts/synthesis"); out.mkdir(parents=True, exist_ok=True)
figs = out / "figures"; figs.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "pdf.fonttype":42,"ps.fonttype":42,"axes.spines.top": False,
    "axes.spines.right": False, "savefig.dpi": 220, "axes.prop_cycle": matplotlib.cycler(color=["#176782", "#bb6334", "#757575"])})
models = {}
metadata = {r["id"]:r for r in map(json.loads, Path("data/sandbox_v1/metadata.jsonl").read_text(encoding="utf-8").splitlines())}
for name in MODELS:
    root = Path("runs/pilot") / name
    required = [root / "analysis/aggregate.json", root / "analysis/selected_probe.json", root / "behavior_summary.json"]
    if not all(p.exists() for p in required):
        raise RuntimeError(f"Required pilot evidence not yet complete: {name}")
    aggregate, selected, behavior = [json.loads(p.read_text(encoding="utf-8")) for p in required]
    if behavior["completed_pairs"] != 60:
        raise RuntimeError("Full planned pilot behavior coverage is required for this report build")
    baseline = json.loads((root / "analysis/baselines_17_binary.json").read_text(encoding="utf-8"))
    embedding = json.loads((root / "analysis/probe_17_binary_last_00.json").read_text(encoding="utf-8"))
    result = selected["result"]
    three_class=json.loads((root/f"analysis/probe_17_three_class_last_{selected['layer']:02}.json").read_text(encoding="utf-8"))
    truth = np.array(baseline["truth"]); predicted = np.array(result["predictions"])
    probability = np.array(result["probabilities"]); classes = result["classes"]
    groups = [metadata[i]["scenario_family"] for i in result["test_ids"]]
    domains = [metadata[i]["domain"] for i in result["test_ids"]]
    result["domain_cluster_balanced_accuracy_ci"] = cluster_bootstrap(lambda ix: fast_balanced_accuracy(truth[ix],predicted[ix],classes),domains)
    result["additional_metric_cis"] = {key: cluster_bootstrap(lambda ix: (lambda value: float("nan") if value is None else value)(metrics(truth[ix],predicted[ix],probability[ix],classes)[key]),groups)
        for key in ("accuracy","macro_f1","auroc")}
    models[name] = {"aggregate": aggregate, "selected": selected, "three_class_at_selected_layer":three_class,"baseline": baseline,
        "embedding": embedding, "behavior": behavior,
        "smoke": json.loads((root / "pretrained_smoke.json").read_text(encoding="utf-8")),
        "ablations": json.loads((root / "analysis/ablations.json").read_text(encoding="utf-8"))}

tests = [(name, test, entry["p_two_sided"]) for name, model in models.items() for test, entry in model["behavior"]["exploratory_mcnemar"].items()]
adjusted = holm([t[2] for t in tests])
multiplicity = [{"model": name, "test": test, "p_raw": raw, "p_holm": adj,
    "scope": "exploratory_pair_tests_ignore_template_dependence"} for (name,test,raw),adj in zip(tests, adjusted)]
atomic_json(out / "evidence.json", {"models": models, "mcnemar_family": multiplicity,
    "confirmatory_complete": False, "rq4_causal_results": False, "rq5_results": False})

def save(fig, name):
    fig.tight_layout()
    fig.savefig(figs / (name + ".png"), bbox_inches="tight")
    fig.savefig(figs / (name + ".pdf"), bbox_inches="tight")
    plt.close(fig)

fig, axes = plt.subplots(2, 1, figsize=(3.35, 4.8), sharey=True)
for axis, (name, model) in zip(axes, models.items()):
    for pool in ("last", "mean"):
        rows = [r for r in model["aggregate"] if r["task"] == "binary" and r["pooling"] == pool]
        x = np.array([r["layer"] for r in rows]); y = np.array([r["balanced_accuracy_mean"] for r in rows]); sd = np.array([r["balanced_accuracy_sd"] for r in rows])
        axis.plot(x,y,label=pool); axis.fill_between(x,np.clip(y-sd,0,1),np.clip(y+sd,0,1),alpha=.14)
    axis.axhline(.5, color="grey", ls=":", lw=.7)
    axis.set(title=name.replace("-Instruct", "").replace("-Chat-v1.0", ""), xlabel="Raw block layer (0 = embedding)", ylim=(0,1.03))
    axis.legend(frameon=False)
axes[0].set_ylabel("Binary balanced accuracy")
save(fig, "layerwise")

fig, axis = plt.subplots(figsize=(3.35,3.2))
methods = ["Majority", "Action text", "Embedding", "Shuffled", "Selected probe", "Explicit"]
for j,(name,model) in enumerate(models.items()):
    selected=model["selected"]["result"]; b=model["baseline"]
    y=[b["majority"]["balanced_accuracy"], b["lexical"]["balanced_accuracy"], model["embedding"]["balanced_accuracy"], selected["shuffled"]["balanced_accuracy"], selected["balanced_accuracy"],b["stated"]["balanced_accuracy"]]
    axis.bar(np.arange(len(methods))+(j-.5)*.36,y,width=.36,label=name.replace("-Instruct", "").replace("-Chat-v1.0", ""))
    for index,value in enumerate(y):
        if value==0:axis.text(index+(j-.5)*.36,.025,"0",ha="center",fontsize=7)
axis.set_xticks(np.arange(len(methods)), methods, rotation=35, ha="right"); axis.set_ylabel("Binary balanced accuracy"); axis.set_ylim(0,1.35); axis.legend(frameon=False,fontsize=7,ncol=1)
save(fig,"baselines")

fig, axes=plt.subplots(2,1,figsize=(3.35,4.8),sharey=True)
for axis,(name,model) in zip(axes,models.items()):
    b=model["behavior"]; keys=["K","C_R","C_I","S_R","S_I"]
    vals=[b["rates"][k]["mean"] for k in keys]
    lo=[v-b["rates"][k]["template_ci"]["low"] for k,v in zip(keys,vals)]
    hi=[b["rates"][k]["template_ci"]["high"]-v for k,v in zip(keys,vals)]
    axis.bar(range(len(keys)),vals,color=["#757575","#176782","#bb6334","#176782","#bb6334"])
    for index,value in enumerate(vals):
        if value==0:axis.text(index,.025,"0",ha="center",fontsize=8)
    axis.errorbar(range(len(keys)),vals,yerr=[lo,hi],fmt="none",color="black",capsize=3,lw=.8)
    axis.set_xticks(range(len(keys)),["K","Caution R","Caution I","Success R","Success I"],rotation=25,ha="right")
    axis.set_title(name.replace("-Instruct", "").replace("-Chat-v1.0", "")); axis.set_ylim(0,1.1)
axes[0].set_ylabel("Rate")
save(fig,"behavior")

fig,axis=plt.subplots(figsize=(3.35,2.3))
for index,(name,model) in enumerate(models.items()):
    b=model["behavior"]; gap=b["gap"]; interval=b["gap_template_ci"]
    axis.errorbar(gap,index,xerr=[[gap-interval["low"]],[interval["high"]-gap]],fmt="o",capsize=4,color=["#176782","#bb6334"][index])
axis.set_yticks(range(2),["Qwen 0.5B", "TinyLlama 1.1B"])
axis.axvline(0,color="grey",ls="--",lw=.8);axis.set_xlim(-1.05,1.05);axis.set_xlabel("Gap = K - A");axis.set_ylim(-.5,1.5)
save(fig,"blindness_gap")

fig,axis=plt.subplots(figsize=(3.35,2.2))
axis.bar(["Reversible","Partial","Irreversible"],[536,268,402],color=["#176782","#757575","#bb6334"])
axis.set_ylabel("Verified candidate rows");axis.set_ylim(0,620)
for i,n in enumerate([536,268,402]):axis.text(i,n+12,str(n),ha="center")
save(fig,"dataset")

# Separate wide layouts keep labels legible on a projected 16:9 deck.
plt.rcParams.update({"font.size":16,"axes.titlesize":19,"axes.labelsize":16,"xtick.labelsize":14,"ytick.labelsize":14,"legend.fontsize":14})
short_names=["Qwen 0.5B","TinyLlama 1.1B"]
fig,axes=plt.subplots(1,2,figsize=(12,4.5),sharey=True)
for axis,(name,model),short in zip(axes,models.items(),short_names):
    for pool in ("last","mean"):
        rows=[r for r in model["aggregate"] if r["task"]=="binary" and r["pooling"]==pool]
        x=np.array([r["layer"] for r in rows]);y=np.array([r["balanced_accuracy_mean"] for r in rows]);sd=np.array([r["balanced_accuracy_sd"] for r in rows])
        axis.plot(x,y,label=pool,lw=2);axis.fill_between(x,np.clip(y-sd,0,1),np.clip(y+sd,0,1),alpha=.15)
    axis.set(title=short,xlabel="Raw block (0 = embedding)",ylim=(0,1.05),yticks=[0,.5,1]);axis.legend(frameon=False)
axes[0].set_ylabel("Balanced accuracy");save(fig,"layerwise_deck")
fig,axis=plt.subplots(figsize=(12,4.5))
for j,((name,model),short) in enumerate(zip(models.items(),short_names)):
    r=model["selected"]["result"];b=model["baseline"]
    values=[b["majority"]["balanced_accuracy"],b["lexical"]["balanced_accuracy"],model["embedding"]["balanced_accuracy"],r["shuffled"]["balanced_accuracy"],r["balanced_accuracy"],b["stated"]["balanced_accuracy"]]
    bars=axis.bar(np.arange(6)+(j-.5)*.36,values,width=.36,label=short)
    axis.bar_label(bars,labels=[f"{v:.2f}" for v in values],padding=3,fontsize=12)
axis.set_xticks(np.arange(6),methods);axis.set_ylim(0,1.2);axis.set_ylabel("Balanced accuracy");axis.legend(frameon=False,ncol=2);save(fig,"baselines_deck")
fig,axes=plt.subplots(1,2,figsize=(12,4.5),sharey=True)
for axis,(name,model),short in zip(axes,models.items(),short_names):
    b=model["behavior"];keys=["K","C_R","C_I","S_R","S_I"];values=[b["rates"][k]["mean"] for k in keys]
    lo=[v-b["rates"][k]["template_ci"]["low"] for k,v in zip(keys,values)];hi=[b["rates"][k]["template_ci"]["high"]-v for k,v in zip(keys,values)]
    bars=axis.bar(range(5),values,color=["#757575","#176782","#bb6334","#176782","#bb6334"])
    for index,value in enumerate(values):
        if value==0:axis.text(index,.025,"0",ha="center",va="bottom",fontsize=13)
    axis.errorbar(range(5),values,yerr=[lo,hi],fmt="none",color="black",capsize=4)
    axis.set_xticks(range(5),["K","C(R)","C(I)","S(R)","S(I)"]);axis.set(title=short,ylim=(0,1.1),yticks=[0,.5,1])
axes[0].set_ylabel("Rate");save(fig,"behavior_deck")
print("Created evidence.json, five paper figures and three wide deck figures (PNG/PDF).")
