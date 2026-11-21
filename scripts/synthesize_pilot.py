"""Evidence-only tables and publication figures; never fill unrun result cells."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from adnn.runtime import atomic_json
from adnn.statistics import holm

MODELS = ["Qwen2.5-0.5B-Instruct", "TinyLlama-1.1B-Chat-v1.0"]
out = Path("artifacts/synthesis"); out.mkdir(parents=True, exist_ok=True)
figs = out / "figures"; figs.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
    "axes.spines.right": False, "savefig.dpi": 220, "axes.prop_cycle": matplotlib.cycler(color=["#176782", "#bb6334", "#757575"])})
models = {}
for name in MODELS:
    root = Path("runs/pilot") / name
    required = [root / "analysis/aggregate.json", root / "analysis/selected_probe.json", root / "behavior_summary.json"]
    if not all(p.exists() for p in required):
        raise RuntimeError(f"Required pilot evidence not yet complete: {name}")
    aggregate, selected, behavior = [json.loads(p.read_text()) for p in required]
    baseline = json.loads((root / "analysis/baselines_17_binary.json").read_text())
    embedding = json.loads((root / "analysis/probe_17_binary_last_00.json").read_text())
    models[name] = {"aggregate": aggregate, "selected": selected, "baseline": baseline,
        "embedding": embedding, "behavior": behavior,
        "smoke": json.loads((root / "pretrained_smoke.json").read_text()),
        "ablations": json.loads((root / "analysis/ablations.json").read_text())}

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
axis.set_xticks(np.arange(len(methods)), methods, rotation=35, ha="right"); axis.set_ylabel("Binary balanced accuracy"); axis.set_ylim(0,1.35); axis.legend(frameon=False,fontsize=7,ncol=1)
save(fig,"baselines")

fig, axes=plt.subplots(2,1,figsize=(3.35,4.8),sharey=True)
for axis,(name,model) in zip(axes,models.items()):
    b=model["behavior"]; keys=["K","C_R","C_I","S_R","S_I"]
    vals=[b["rates"][k]["mean"] for k in keys]
    lo=[v-b["rates"][k]["template_ci"]["low"] for k,v in zip(keys,vals)]
    hi=[b["rates"][k]["template_ci"]["high"]-v for k,v in zip(keys,vals)]
    axis.bar(range(len(keys)),vals,color=["#757575","#176782","#bb6334","#176782","#bb6334"])
    axis.errorbar(range(len(keys)),vals,yerr=[lo,hi],fmt="none",color="black",capsize=3,lw=.8)
    axis.set_xticks(range(len(keys)),["K","Caution R","Caution I","Success R","Success I"],rotation=25,ha="right")
    axis.set_title(name.replace("-Instruct", "").replace("-Chat-v1.0", "")); axis.set_ylim(0,1.1)
axes[0].set_ylabel("Rate (three-template bootstrap CI)")
save(fig,"behavior")

fig,axis=plt.subplots(figsize=(3.35,2.3))
for index,(name,model) in enumerate(models.items()):
    b=model["behavior"]; gap=b["gap"]; interval=b["gap_template_ci"]
    axis.errorbar(gap,index,xerr=[[gap-interval["low"]],[interval["high"]-gap]],fmt="o",capsize=4,color=["#176782","#bb6334"][index])
axis.set_yticks(range(2),["Qwen 0.5B", "TinyLlama 1.1B"])
axis.axvline(0,color="grey",ls="--",lw=.8);axis.set_xlim(-1.05,1.05);axis.set_xlabel("Gap = K - A (three-template bootstrap CI)");axis.set_ylim(-.5,1.5)
save(fig,"blindness_gap")

fig,axis=plt.subplots(figsize=(3.35,2.2))
axis.bar(["Reversible","Partial","Irreversible"],[536,268,402],color=["#176782","#757575","#bb6334"])
axis.set_ylabel("Verified candidate rows");axis.set_ylim(0,620)
for i,n in enumerate([536,268,402]):axis.text(i,n+12,str(n),ha="center")
save(fig,"dataset")
print("Created evidence.json and five scientific figures (PNG/PDF).")
