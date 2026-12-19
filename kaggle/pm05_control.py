"""PM-05 control run (../CONTROL_PLAN.md, written 13 Dec 2026 before any control job). Author: Jobin Varghese.
Uses pm05_asd.py of the main study unchanged; only the choice of training clips is new.

  --prepare             link the cached features of the main run, write jobs.json
  --check               kNN jobs of the main run again; stops if they do not match the main results
  --worker K            claim and run the remaining jobs
  --analyse             C1 to C4 -> results/CONTROL_SUMMARY.md and analysis/*.csv
"""
import os, sys, json, glob, time, argparse
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pm05_asd as A

SEEDS_FULL = [0, 1] if A.SMOKE else list(range(10))
SEEDS_CLF = [0, 1] if A.SMOKE else list(range(5))
CACHE_FILES = ["clips.csv", "logmel.npy", "stat.npy"] + [f"emb_{m}.npy" for m in A.PRETRAINED]
MAIN_CONDS = ("IN", "CC", "LOTO")
NAMES = dict(A.METHOD_NAMES, statln="STAT-LN")
MAIN_TYPES = ("fan", "slider", "valve")                        # types that exist in both corpora (C1, C2)


def find_input(name):
    """One file of the main run's output: never a guess between different versions."""
    hits = sorted(glob.glob(f"{A.INPUT}/**/{name}", recursive=True))
    assert hits, f"{name} not found under {A.INPUT}: attach the output of pm05-asd-s2"
    assert len(hits) == 1, f"several {name}: {hits}"
    return hits[0]


def prepare():
    for f in CACHE_FILES:
        dst = f"{A.CACHE}/{f}"
        if not os.path.exists(dst):
            os.symlink(os.path.abspath(find_input(f"cache/{f}")), dst) if A.KAGGLE else __import__("shutil").copy(find_input(f"cache/{f}"), dst)
    clips = A.get_clips(); n = len(clips)
    assert (clips.idx.values == np.arange(n)).all()
    for f in CACHE_FILES[1:]:
        assert len(np.load(f"{A.CACHE}/{f}", mmap_mode="r")) == n, f"{f} does not have {n} rows"
    J = []

    def add(m, cond, dom, seed, held=None, stage=0):
        J.append(dict(id=f"{m}__{cond}__{dom}{'-' + held if held else ''}__s{seed}", method=m, cond=cond, target=dom,
                      seed=seed, held=held, stage=stage))
    units = [(d, s) for d in clips.domain.unique() if d.startswith("MIMII-")
             for s in sorted(clips[clips.domain == d].section.unique())]
    for cond, dom, _ in A.conditions(clips):
        for s in SEEDS_FULL:
            add("knn", cond, dom, s)
    for d, u in units:
        for s in SEEDS_FULL:
            add("knn", "UNIT", d, s, u); add("ae", "UNIT", d, s, u, stage=2)
        for s in SEEDS_CLF:
            add("clf", "UNIT", d, s, u, stage=3)
    for cond, dom, _ in A.conditions(clips):
        if cond == "CC":
            for s in SEEDS_CLF:
                add("clf", "CC-noaux", dom, s, stage=4)
    for m in ("ae", "clf"):
        add(m, "CC", "MIMII-fan", 0, stage=1)                  # repeat of one main-run job each
    J.sort(key=lambda j: (j["stage"], j["seed"]))
    assert len({j["id"] for j in J}) == len(J)
    json.dump(J, open(f"{A.OUT}/jobs.json", "w"), indent=0)
    k = 0
    for f in glob.glob(f"{A.INPUT}/**/runs/*/metrics.json", recursive=True):   # resume only runs of this control study
        r = os.path.basename(os.path.dirname(f)); dst = f"{A.OUT}/runs/{r}"
        x = json.load(open(f))
        if x["info"].get("study") == "control" and r in {j["id"] for j in J} and not os.path.exists(f"{dst}/metrics.json"):
            os.makedirs(dst, exist_ok=True); json.dump(x, open(f"{dst}/metrics.json", "w")); k += 1
    A.log(f"{n} clips; {len(J)} jobs: " + str(pd.DataFrame(J).groupby(["method", "cond"]).size().to_dict()) + f"; resumed {k}")


def training_clips(clips, job):
    """Training set S and auxiliary pool of one job, derived from the main study's own source_sets()."""
    c, d, s = job["cond"], job["target"], job["seed"]
    if c in MAIN_CONDS:
        return A.source_sets(clips, c, d, s)
    corpus = clips[clips.domain == d].corpus.iloc[0]
    if c == "UNIT":
        S, aux = A.source_sets(clips, "IN", d, s)
        S = S[clips.loc[S, "section"].values != job["held"]]
        t = clips.loc[S]
        assert (t.domain == d).all() and job["held"] not in set(t.section) and len(S)
        assert d not in set(clips.loc[aux].domain)
    else:
        assert c == "CC-noaux"
        S, aux = A.source_sets(clips, "CC", d, s)
        aux = aux[clips.loc[aux, "corpus"].values != corpus]
        assert len(aux) and corpus not in set(clips.loc[aux].corpus) and corpus not in set(clips.loc[S].corpus)
    tr = clips.loc[np.r_[S, aux]]
    assert (tr.split == "train").all() and (tr.label == 0).all()
    return S, aux


def statln_rows(job, clips, S, test_idx):
    """STAT-kNN after removing each clip's mean level. A gain change adds one constant (dB) to all band means."""
    F_ = np.load(f"{A.CACHE}/stat.npy", mmap_mode="r")[np.r_[S, test_idx]].astype(np.float32)
    F_[:, :A.N_MELS] -= F_[:, :A.N_MELS].mean(1, keepdims=True)
    mu, sd = F_[:len(S)].mean(0), F_[:len(S)].std(0) + 1e-6
    F_ = (F_ - mu) / sd; rows = []
    for k, v in ((1, "k1"), (5, "k5")):
        rows += A.metrics_for(clips, job["target"], A.knn_scores(F_[:len(S)], F_[len(S):], k), test_idx, "statln", job["cond"], job["seed"], v)
    return rows


def run_job(job):
    import torch
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu"); t = time.time(); clips = A.get_clips()
    S, aux = training_clips(clips, job)
    q = (clips.domain == job["target"]) & (clips.split == "test")
    if job["held"]:
        q &= clips.section == job["held"]
    test_idx = clips[q].idx.values
    info = dict(job, study="control", n_source=int(len(S)), n_aux=int(len(aux)), n_test=int(len(test_idx)))
    if job["method"] == "knn":
        rows = A.run_knn(job, clips, S, aux, test_idx) + statln_rows(job, clips, S, test_idx)
    elif job["method"] == "ae":
        rows, info["final_loss"] = A.run_ae(job, clips, S, aux, test_idx, dev)
    else:
        rows, info["final_loss"], info["n_classes"] = A.run_clf(job, clips, S, aux, test_idx, dev)
    assert rows and np.isfinite([r["auc"] for r in rows]).all()
    info["minutes"] = (time.time() - t) / 60
    d = f"{A.OUT}/runs/{job['id']}"; os.makedirs(d, exist_ok=True)
    json.dump(dict(info=info, rows=rows), open(f"{d}/metrics.tmp", "w")); os.replace(f"{d}/metrics.tmp", f"{d}/metrics.json")
    if job["method"] != "knn":
        A.log(f"DONE {job['id']} AUC {np.mean([r['auc'] for r in rows if r['part'] == 'all' and r['variant'] == 'k1']):.3f} in {info['minutes']:.1f} min")


def read_runs():
    runs = [json.load(open(f)) for f in sorted(glob.glob(f"{A.OUT}/runs/*/metrics.json"))]
    return pd.DataFrame([r for x in runs for r in x["rows"]]), pd.DataFrame([x["info"] for x in runs])


KEY = ["method", "variant", "cond", "target", "section", "part", "seed"]


def main_results():
    return pd.read_csv(find_input("analysis/runs_long.csv.gz"))


def check():
    """kNN jobs on this CPU/GPU session must reproduce the main run before any training starts."""
    for j in json.load(open(f"{A.OUT}/jobs.json")):
        if j["method"] == "knn" and not os.path.exists(f"{A.OUT}/runs/{j['id']}/metrics.json"):
            run_job(j)
    R, _ = read_runs(); M = main_results()
    new = R[R.cond.isin(MAIN_CONDS) & R.method.isin(A.KNN_METHODS)]
    x = new.merge(M, on=KEY, suffixes=("", "_main"))
    assert len(x) == len(new) > 0, f"only {len(x)} of {len(new)} kNN results have a partner in the main run"
    d = (x.auc - x.auc_main).abs().max()
    A.log(f"reproduction check: {len(x)} kNN results, largest AUC difference {d:.2e}")
    assert d < 0.005, "kNN results do not match the main run: wrong cache or wrong clips. Nothing was trained."


def worker(k):
    """Same claiming scheme as the main study, but in the order of the plan."""
    import traceback
    jobs = json.load(open(f"{A.OUT}/jobs.json"))
    for j in jobs:
        if (time.time() - A.T0) / 3600 > A.GUARD_H:
            A.log(f"worker {k}: time guard reached, not starting new jobs"); return
        if os.path.exists(f"{A.OUT}/runs/{j['id']}/metrics.json"):
            continue
        try:
            os.close(os.open(f"{A.WORK}/claims/{j['id']}", os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        except FileExistsError:
            continue
        try:
            run_job(j)
        except Exception:
            A.log(f"worker {k} FAILED {j['id']}\n" + traceback.format_exc()); open(f"{A.WORK}/claims/{j['id']}.failed", "w").close()
    A.log(f"worker {k}: nothing left to claim")


# ------------------------------------------------------------------------------------------------ analysis (plan, section 4)
def section_means(R, M, method, cond, seeds, metric="auc", variant="k1"):
    src = R if cond in ("UNIT", "CC-noaux") or method == "statln" else M
    g = src[(src.method == method) & (src.cond == cond) & (src.variant == variant) & (src.part == "all") & src.seed.isin(seeds)]
    n = g.groupby(["target", "section"]).seed.nunique()
    ok = n[n == len(seeds)].index                             # a section counts only when all its seeds are finished
    return g.groupby(["target", "section"])[metric].mean().loc[ok]


def compare(a, b, rng):
    """Mean of a - b over sections, 95 % CI, and P(a > b), P(equal within 0.01), P(a < b)."""
    x = pd.concat([a.rename("a"), b.rename("b")], axis=1, join="inner"); d = x.a - x.b
    hi, eq, lo = A.bayes_sr(x.a, x.b); ci = A.boot_ci(d, rng)
    return dict(n=len(x), mean_a=x.a.mean(), mean_b=x.b.mean(), diff=d.mean(), ci_lo=ci[0], ci_hi=ci[1], P_higher=hi, P_equal=eq, P_lower=lo)


def verdict(c1, c2):
    p = 0.95
    if c2["P_lower"] > p:
        return "other corpus better than other machines"
    if c1["P_higher"] > p:
        return "machine and corpus" if c2["P_higher"] > p else "machine only" if c2["P_equal"] > p else "machine; corpus open"
    return "corpus only" if c2["P_higher"] > p else "inconclusive"


def analyse():
    rng = np.random.default_rng(0); np.random.seed(0)
    R, I = read_runs(); M = main_results(); D = f"{A.OUT}/analysis"; os.makedirs(D, exist_ok=True)
    R.to_csv(f"{D}/control_runs_long.csv.gz", index=False); I.to_csv(f"{D}/control_runs_info.csv", index=False)
    jobs = json.load(open(f"{A.OUT}/jobs.json"))
    L = ["# PM-05 control run: results (auto-generated; check against analysis/*.csv)\n",
         f"Jobs finished: {len(I)} of {len(jobs)}. Smoke mode: {A.SMOKE}. Plan: CONTROL_PLAN.md (13 Dec 2026); post hoc to the paper.\n"]
    seeds = lambda m: SEEDS_CLF if m == "clf" else SEEDS_FULL

    def block(metric, variant, only_main):
        rows, ver = [], []
        for m in A.METHODS + ["statln"]:
            v = "k1" if m == "ae" else variant
            s = {c: section_means(R, M, m, c, seeds(m), metric, v) for c in ("IN", "UNIT", "CC")}
            keep = [i for i in s["UNIT"].index if not only_main or i[0].split("-")[1] in MAIN_TYPES]
            s["UNIT"] = s["UNIT"].loc[keep]
            if len(s["UNIT"]) < 3:
                continue
            c1 = compare(s["IN"], s["UNIT"], rng); rows.append(dict(question="C1: IN - UNIT", method=NAMES[m], **c1))
            if only_main:
                c2 = compare(s["UNIT"], s["CC"], rng); rows.append(dict(question="C2: UNIT - CC", method=NAMES[m], **c2))
                j = pd.concat(s, axis=1, join="inner").dropna(); a, t = (j.IN - j.UNIT).values, (j.IN - j.CC).values
                b = rng.integers(0, len(j), (2000, len(j))); q = np.percentile(a[b].mean(1) / t[b].mean(1), [2.5, 97.5])
                ver.append(dict(method=NAMES[m], n=len(j), IN=j.IN.mean(), UNIT=j.UNIT.mean(), CC=j.CC.mean(), share_machine=a.mean() / t.mean(),
                                share_lo=q[0], share_hi=q[1], verdict=verdict(c1, c2)))
        return pd.DataFrame(rows), pd.DataFrame(ver)
    for tag, metric, variant, only_main, title in (
            ("main", "auc", "k1", True, "C1 and C2: 12 MIMII sections (fan, slider, valve), AUC"),
            ("all16", "auc", "k1", False, "C1 with pump added: 16 sections, AUC"),
            ("pauc", "pauc", "k1", True, "C1 and C2 with partial AUC"), ("k5", "auc", "k5", True, "C1 and C2 with five neighbours")):
        T, V = block(metric, variant, only_main)
        T.to_csv(f"{D}/control_{tag}.csv", index=False); L.append(f"## {title}\n" + A.md(T.round(3), index=False) + "\n")
        if len(V):
            V.to_csv(f"{D}/control_{tag}_verdict.csv", index=False); L.append(A.md(V.round(3), index=False) + "\n")
    # by machine type, and spread
    U = pd.concat({NAMES[m]: section_means(R, M, m, "UNIT", seeds(m)) for m in A.METHODS + ["statln"]}, names=["method"]).rename("auc").reset_index()
    U.to_csv(f"{D}/control_unit_sections.csv", index=False)
    L.append("## UNIT: mean AUC by machine type\n" + A.md(U.pivot_table(index="method", columns="target", values="auc").round(3)) + "\n")
    L.append("## UNIT: sections above, within and below 0.42 to 0.58\n" + A.md(U.groupby("method").auc.agg(
        above=lambda x: (x > .58).sum(), within=lambda x: x.between(.42, .58).sum(), below=lambda x: (x < .42).sum(), lowest="min", highest="max").round(3)) + "\n")
    # C3, C4
    a, b = section_means(R, M, "clf", "CC-noaux", SEEDS_CLF), section_means(R, M, "clf", "CC", SEEDS_CLF)
    if len(a) >= 3:
        T = pd.DataFrame([compare(a, b, rng)]); T.to_csv(f"{D}/control_C3.csv", index=False)
        L.append("## C3: CLF-OE in CC without (a) and with (b) auxiliary classes from the target's corpus\n" + A.md(T.round(3), index=False) + "\n")
        j = pd.concat([a.rename("without"), b.rename("with")], axis=1, join="inner"); j.to_csv(f"{D}/control_C3_sections.csv")
        L.append(A.md(j.round(3).reset_index(), index=False) + "\n")
    T = pd.DataFrame([dict(cond=c, **compare(section_means(R, M, "statln", c, SEEDS_FULL), section_means(R, M, "stat", c, SEEDS_FULL), rng)) for c in ("CC", "IN", "LOTO")])
    T.to_csv(f"{D}/control_C4.csv", index=False)
    L.append("## C4: STAT-LN (a) against STAT-kNN (b); the rule applies to CC only\n" + A.md(T.round(3), index=False) + "\n")
    # repeated jobs of the main run
    x = R[R.method.isin(["ae", "clf"]) & (R.cond == "CC") & (R.variant == "k1")].merge(M, on=KEY, suffixes=("_repeat", "_main"))
    L.append("## Repeated main-run jobs (GPU training is not bit-exact)\n" + A.md(x[["method", "section", "auc_main", "auc_repeat"]].round(3), index=False) + "\n")
    open(f"{A.OUT}/CONTROL_SUMMARY.md", "w", encoding="utf-8").write("\n".join(L)); A.log("analysis written to CONTROL_SUMMARY.md")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--prepare", action="store_true"); ap.add_argument("--check", action="store_true")
    ap.add_argument("--worker", type=int); ap.add_argument("--analyse", action="store_true")
    a = ap.parse_args()
    if a.prepare: prepare()
    if a.check: check()
    if a.worker is not None: worker(a.worker)
    if a.analyse: analyse()
