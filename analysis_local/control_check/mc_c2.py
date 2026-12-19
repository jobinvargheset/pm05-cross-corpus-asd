import sys, numpy as np, pandas as pd, baycomp
sys.path.insert(0, sys.argv[1]); import pm05_control as C
R, _ = C.read_runs(); M = C.main_results()
for m in C.A.METHODS + ["statln"]:
    seeds = C.SEEDS_CLF if m == "clf" else C.SEEDS_FULL
    for metric in ("auc",):
        u = C.section_means(R, M, m, "UNIT", seeds, metric); u = u[[i[0].split("-")[1] in C.MAIN_TYPES for i in u.index]]
        cc = C.section_means(R, M, m, "CC", seeds, metric)
        x = pd.concat([u.rename("a"), cc.rename("b")], axis=1, join="inner")
        ps = [baycomp.SignedRankTest.probs(x.a.values, x.b.values, rope=0.01, nsamples=200000, random_state=s)[0] for s in range(20)]
        print(f"{m:7s} C2 P_higher mean {np.mean(ps):.4f}  sd {np.std(ps):.4f}  min {min(ps):.4f} max {max(ps):.4f}")
