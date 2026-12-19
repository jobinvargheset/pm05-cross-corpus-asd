"""POST HOC checks of the referee's points M1-M6 (13 Dec 2026). Saved results only."""
import pandas as pd,numpy as np,glob,os
from scipy import stats
A='kaggle_output_s2/results/analysis/';s=pd.read_csv(A+'section_seedmean.csv');s=s[(s.variant=='k1')&(s.part=='all')]
w=s.pivot_table(index=['target','section','method'],columns='cond',values='auc').reset_index();rng=np.random.default_rng(0)
for c in('CC','LOTO'):
    x=w.dropna(subset=[c]);print('M3',c,'n',len(x),'outside .42-.58',((x[c]<.42)|(x[c]>.58)).sum(),'<.42',(x[c]<.42).sum(),'<.30',(x[c]<.3).sum(),'>.70',(x[c]>.7).sum())
for c in('CC','LOTO'):
    for m,g in w.dropna(subset=[c]).groupby('method'):
        g=g.assign(d=g.IN-g[c]);k=g.target.str.startswith('MIMII');dg=g.target.str.startswith('DG')
        D=g.groupby('target').d.mean();n=len(D);b=[]
        dom=[v.d.values for _,v in g.groupby('target')]
        for _ in range(5000): b.append(np.concatenate([dom[i] for i in rng.integers(0,n,n)]).mean())
        gap=g.d[k].mean()-g.d[dg].mean();post=(g[c][dg].mean()-g[c][k].mean())/gap
        print(c,m,'rho(IN,drop)',round(stats.spearmanr(g.IN,g.d).statistic,2),'rho(IN,transfer)',round(stats.spearmanr(g.IN,g[c]).statistic,2),'| share of MIMII-DG gap from transfer AUC',round(post,2),'| domains with drop>0:',(D>0).sum(),'/',n,'lowest',D.idxmin(),round(D.min(),3),'| domain boot',np.percentile(b,[2.5,97.5]).round(3))
# M1: CLF vs others, worst cell by seed
r=pd.read_csv(A+'runs_long.csv.gz');r=r[(r.variant=='k1')&(r.part=='all')&(r.cond=='CC')&(r.method=='clf')]
print(r[(r.target=='MIMII-slider')].pivot_table(index='section',columns='seed',values='auc').round(2))
h=pd.read_csv(A+'h_primary_H3.csv');print(h.to_string())
h=pd.read_csv('analysis_local/H3_primary.csv');print(h.to_string())
i=pd.read_csv(A+'runs_info.csv');print([c for c in i.columns]);print(i[[c for c in i.columns if c in('cond','method','target','n_aux','n_train','n_src')]].drop_duplicates().query("method=='clf'").to_string() if 'n_aux' in i else '')
c=pd.read_csv('kaggle_output_s2/results/cache/clips.csv');print(c.groupby('corpus' if 'corpus' in c else c.domain.str.split('-').str[0]).section.nunique())
