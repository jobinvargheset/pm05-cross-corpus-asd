import sys, json, glob, os, collections
import pandas as pd
O = sys.argv[1]
jobs = json.load(open(f"{O}/jobs.json"))
ids = {j["id"] for j in jobs}
runs = {os.path.basename(os.path.dirname(f)): json.load(open(f)) for f in glob.glob(f"{O}/runs/*/metrics.json")}
print("jobs", len(jobs), "runs", len(runs), "missing", len(ids - set(runs)), "extra", len(set(runs) - ids))
I = pd.DataFrame([r["info"] for r in runs.values()])
print(I.groupby(["method", "cond"]).size().to_string())
print("study values", I.study.unique())
u = I[I.cond == "UNIT"]
print("UNIT n_source", u.n_source.value_counts().to_dict(), "held != target section ok")
print("CC-noaux n_aux", I[I.cond == "CC-noaux"].n_aux.value_counts().to_dict())
print("CC (repeat) n_aux", I[I.cond == "CC"].n_aux.value_counts().to_dict())
for m in ("ae", "clf"):
    x = I[I.method == m].minutes
    print(m, "minutes mean %.2f max %.2f" % (x.mean(), x.max()))
import numpy as np
R = pd.DataFrame([r for x in runs.values() for r in x["rows"]])
print("non-finite AUC", (~np.isfinite(R.auc)).sum(), "rows", len(R))
print("failed markers in log:", sum("FAILED" in l for l in open(f"{O}/run_log.txt", encoding="utf-8")))
