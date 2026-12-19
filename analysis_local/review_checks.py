"""POST HOC checks for the review of Draft 1 (13 Dec 2026). Saved results only."""
import pandas as pd,numpy as np
from scipy import stats
A='kaggle_output_s2/results/analysis/';s=pd.read_csv(A+'section_seedmean.csv');s=s[(s.variant=='k1')&(s.part=='all')]
w=s.pivot_table(index=['target','section','method'],columns='cond',values='auc').reset_index();n=100
se=np.sqrt((2*n+1)/(12*n*n));z=1.96*se;print('null SE of one AUC with 100+100 clips',round(se,4),'95% band 0.5 +/-',round(z,3))
print('expected mean |AUC-.5| under chance',round(se*np.sqrt(2/np.pi),3))
for c in('IN','CC','LOTO'):
    for m,g in w.dropna(subset=[c]).groupby('method'):
        x=g[c];print(c,m,'n',len(x),'above',(x>.5+z).sum(),'inside',((x-.5).abs()<=z).sum(),'below',(x<.5-z).sum(),'mean|d|',round((x-.5).abs().mean(),3),'range',x.min().round(2),x.max().round(2))
for c in('CC','LOTO'):
    x=w.dropna(subset=[c]);print(c,'all cells: above',(x[c]>.5+z).mean().round(3),'inside',((x[c]-.5).abs()<=z).mean().round(3),'below',(x[c]<.5-z).mean().round(3),len(x))
    P=x.pivot_table(index=['target','section'],columns='method',values=c);print(c,'between-detector Spearman of transfer AUC, mean off-diagonal',round(P.corr('spearman').values[np.triu_indices(6,1)].mean(),2));print(P.corr('spearman').round(2).to_string())
    for k in('MIMII','DG'):
        y=x[x.target.str.startswith(k)];print(c,k,'above',(y[c]>.5+z).mean().round(2),'below',(y[c]<.5-z).mean().round(2),'mean|d|',(y[c]-.5).abs().mean().round(3))
# worst and best sections, mean over detectors
for c in('CC','LOTO'): print(w.dropna(subset=[c]).groupby(['target','section'])[c].agg(['mean','min','max']).round(2).sort_values('mean').iloc[[0,1,2,3,-4,-3,-2,-1]])
# is drop determined by IN? variance decomposition
for c in('CC','LOTO'):
    x=w.dropna(subset=[c]);print(c,'var IN',x.IN.var().round(4),'var transfer',x[c].var().round(4),'corr IN-transfer',round(stats.spearmanr(x.IN,x[c]).statistic,2))
# seed consistency of below-chance cells
r=pd.read_csv(A+'runs_long.csv.gz');r=r[(r.variant=='k1')&(r.part=='all')&(r.cond!='IN')];g=r.groupby(['cond','method','target','section']).auc.agg(['mean','std']);print(g.groupby(['cond','method'])['std'].agg(['median','max']).round(3))
