"""POST HOC: same DG/toy source-domain test clips in PM-05 (IN) and PM-15 (n=512); run from the series folder."""
import pandas as pd
A='PM-05_Cross-corpus machine-sound ASD/kaggle_output_s2/results/analysis/';a=pd.read_csv(A+'section_seedmean.csv');print(a.part.unique(),a.variant.unique())
a=a[(a.variant=='k1')&(a.cond=='IN')&(a.part=='source')&a.target.str.startswith(('DG','TOY'))].copy();a['dom']=a.target.str.split('-',n=1).str[1];a['sec']=a.section.str.extract(r'(\d+)').astype(int)
p='PM-15_Clips to a reliable alarm for a new machine/results/analysis/';b=pd.read_csv(p+'curves_split.csv');b['sec']=b.sec.astype(int)
m=a.merge(b[b.n==512],left_on=['dom','sec','method'],right_on=['dom','sec','det'])
for k,g in m.groupby('method'): print(k,len(g),'PM-05 mean',round(g.auc.mean(),3),'PM-15 mean',round(g.auc_src.mean(),3),'Spearman',round(g.auc.corr(g.auc_src,method='spearman'),2),'mean |diff|',round((g.auc-g.auc_src).abs().mean(),3))
q=b[(b.n==512)&(b.role=='primary')].assign(gap=lambda d:d.far_dep-d.far_pool50);print(q.pivot_table(index='dom',columns='det',values='gap').round(3))
