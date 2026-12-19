"""MMD-vs-drop scatter for the PRIMARY analysis (AUC, all clips, k = 1). The notebook's mmd_vs_drop.png was overwritten by the k = 5 check."""
import pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
A='kaggle_output_s2/results/analysis/'; s=pd.read_csv(A+'section_seedmean.csv'); s=s[(s.variant=='k1')&(s.part=='all')]
p=s.pivot_table(index=['method','target','section'],columns='cond',values='auc')
D=pd.concat([(p.IN-p[c]).dropna().rename('d').reset_index().assign(cond=c) for c in ('CC','LOTO')])
m=pd.read_csv(A+'mmd.csv'); fig,ax=plt.subplots(1,4,figsize=(14,3.8),sharey=True)
for a,(sp,t) in zip(ax,[('stat','STAT (primary)'),('panns','PANNs'),('ast','AST'),('clap','CLAP')]):
    J=D.merge(m[m.space==sp],on=['cond','target','section']); assert len(J)==348
    for c,col in (('MIMII','#0072B2'),('DG','#E69F00'),('TOY','#009E73')):
        for k,mk in (('CC','o'),('LOTO','x')):
            g=J[J.target.str.startswith(c)&(J.cond==k)]
            if len(g): a.scatter(g.mmd2,g.d,s=12,c=col,marker=mk,alpha=.7,label=f'{c} target, {k}')
    a.axhline(0,color='k',lw=.5); a.set_title(t); a.set_xlabel('MMD²')
ax[0].set_ylabel('AUC drop (IN − transfer)'); fig.tight_layout(rect=(0,0.07,1,1)); h,l=ax[0].get_legend_handles_labels(); fig.legend(h,l,ncol=5,loc='lower center',fontsize=8); fig.savefig('analysis_local/mmd_vs_drop_primary.png',dpi=200)
