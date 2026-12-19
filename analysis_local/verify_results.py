"""Independent check of the PM-05 notebook analysis, from the 840 metrics.json files (own code, not imported from pm05_asd.py).
Also adds the planned items the notebook did not print (seed SD, harmonic means, Holm on Friedman, OLS) and, clearly labelled, POST HOC checks."""
import json,glob,os,zipfile
import numpy as np,pandas as pd
from scipy import stats
B='kaggle_output_s2/results'; AN=B+'/analysis'; OUT='analysis_local'
M=['ae','clf','stat','panns','ast','clap']; rng=np.random.default_rng(12345)
R=pd.DataFrame([r for f in glob.glob(B+'/runs/*/metrics.json') for r in json.load(open(f))['rows']])
print('rows',len(R),'dups',R.duplicated(['method','variant','cond','target','section','part','seed']).sum())
n=R.groupby(['method','variant','cond','target','section','part']).seed.nunique(); print('cells',len(n),'all 10 seeds',(n==10).all())
sec=R.groupby(['method','variant','cond','target','section','part'])[['auc','pauc']].mean().reset_index()
ref=pd.read_csv(AN+'/section_seedmean.csv'); k=['method','variant','cond','target','section','part']
j=sec.merge(ref,on=k); print('seedmean max abs diff',np.abs(j.auc_x-j.auc_y).max(),np.abs(j.pauc_x-j.pauc_y).max(),len(j),len(ref))
def bsr(d,rope=.01,N=20000):           # Benavoli 2017: Dirichlet(s=.5 on z0=0, 1..1), pairwise sums vs 2*rope
    z=np.r_[0.,d]; a=np.r_[.5,np.ones(len(d))]; w=rng.dirichlet(a,N); S=z[:,None]+z[None]
    g=np.einsum('ni,ij,nj->n',w,(S>2*rope).astype(float),w); l=np.einsum('ni,ij,nj->n',w,(S<-2*rope).astype(float),w); r=1-g-l
    t=np.c_[g,r,l].argmax(1); return [(t==i).mean() for i in range(3)]
def bci(x): return np.percentile(rng.choice(np.asarray(x),(5000,len(x))).mean(1),[2.5,97.5])
def delta(metric='auc',part='all',var='k1',dgonly=False):
    s=sec[((sec.variant==var)|(sec.method=='ae'))&(sec.part==part)]   # the AE has no kNN step: its one score is reused for k = 5
    if dgonly: s=s[s.target.str.startswith('DG')]
    p=s.pivot_table(index=['method','target','section'],columns='cond',values=metric); o=[]
    for c in ('CC','LOTO'):
        q=p[['IN',c]].dropna().reset_index(); q=q.rename(columns={'IN':'in_',c:'tr'}); q['cond']=c; o.append(q)
    D=pd.concat(o); D['d']=D.in_-D.tr; return D
mmd=pd.read_csv(AN+'/mmd.csv')
def h2(D,space,col='d',nb=2000,x='mmd2'):
    J=D.merge(mmd[mmd.space==space],on=['cond','target','section']); rho=stats.spearmanr(J[x],J[col]).statistic
    g=[v.index.values for _,v in J.reset_index(drop=True).groupby('target')]; J=J.reset_index(drop=True); bs=[]
    for _ in range(nb):
        i=np.concatenate([g[a] for a in rng.integers(0,len(g),len(g))]); bs.append(stats.spearmanr(J[x].values[i],J[col].values[i]).statistic)
    return (len(J),rho,*np.percentile(bs,[2.5,97.5]))
def block(tag,**kw):
    D=delta(**kw); print('\n#####',tag); h=[]
    for c in ('CC','LOTO'):
        for m in M:
            x=D[(D.cond==c)&(D.method==m)]; 
            if len(x): h.append([c,m,len(x),x.in_.mean(),x.tr.mean(),x.d.mean(),*bci(x.d),*bsr(x.d.values)])
    h=pd.DataFrame(h,columns='cond method n IN transfer drop lo hi P_drop P_rope P_gain'.split()).round(3); print(h.to_string())
    for s in ('stat','panns','ast','clap'): print('H2',s,np.round(h2(D,s),3))
    z=[]
    for c in ('CC','LOTO'):
        P=D[D.cond==c].pivot_table(index=['target','section'],columns='method',values='d')
        T=D[D.cond==c].pivot_table(index=['target','section'],columns='method',values='tr')
        for a in ('panns','ast','clap'):
            for b in ('ae','clf'):
                q=(P[b]-P[a]).values; t=(T[a]-T[b]).values
                z.append([c,a,b,q.mean(),*bci(q),*bsr(q),t.mean(),*bci(t),*bsr(t)])
    z=pd.DataFrame(z,columns='cond C vs diff lo hi P_more P_rope P_less | tr_diff tlo thi tP_more tP_rope tP_less'.replace('| ','').split()).round(3)
    print('H3 (and POST HOC tr_*: same comparison on the transferred score itself)\n',z.to_string()); return D,h,z
res={}
for tag,kw in {'primary':{},'r1_pAUC':dict(metric='pauc'),'r2_source_DG+TOY':dict(part='source'),'r2b_source_DGonly':dict(part='source',dgonly=True),'r3_k5':dict(var='k5')}.items():
    D,h,z=block(tag,**kw); res[tag]=D; h.to_csv(f'{OUT}/H1_{tag}.csv',index=False); z.to_csv(f'{OUT}/H3_{tag}.csv',index=False)
D=res['primary']; 
print('\nr4'); [print(s,np.round(h2(D[~D.target.str.startswith('TOY')],s),3)) for s in ('stat','panns','ast','clap')]
# planned extras
main=sec[(sec.variant=='k1')&(sec.part=='all')]; print('\nFriedman + Holm'); ps=[];fs=[]
for c in ('IN','CC','LOTO'):
    W=main[main.cond==c].pivot_table(index=['target','section'],columns='method',values='auc'); f=stats.friedmanchisquare(*W.T.values); fs.append(f.statistic); ps.append(f.pvalue)
    print(c,f, 'ranks',W.rank(axis=1,ascending=False).mean().round(2).to_dict(),'harm',stats.hmean(W).round(3).tolist(),list(W))
o=np.argsort(ps); run=0
for r,i in enumerate(o): run=max(run,(3-r)*ps[i]); print('holm',['IN','CC','LOTO'][i],min(1,run))
rr=R[(R.variant=='k1')&(R.part=='all')].groupby(['cond','method','seed']).auc.mean().groupby(['cond','method']).agg(['mean','std']).round(4); print(rr.unstack(0))
print('\nOLS dAUC ~ ln(MMD2)+detector, domain cluster bootstrap')
for s in ('stat','panns','ast','clap'):
    J=D.merge(mmd[mmd.space==s],on=['cond','target','section']).reset_index(drop=True); print(s,'min mmd2',J.mmd2.min()); J=J[J.mmd2>0].reset_index(drop=True); J['l']=np.log(J.mmd2)
    f=lambda q:np.polyfit(q.l-q.groupby('method').l.transform('mean'),q.d-q.groupby('method').d.transform('mean'),1)[0]
    g=[v.index.values for _,v in J.groupby('target')]; bs=[f(J.iloc[np.concatenate([g[a] for a in rng.integers(0,len(g),len(g))])].reset_index(drop=True)) for _ in range(2000)]
    print(s,round(f(J),4),np.percentile(bs,[2.5,97.5]).round(4))
print('\nMMD detectability'); mmd['sig']=mmd.p_holm<.05; print(mmd.groupby(['space','cond']).agg(m=('mmd2','median'),lo=('mmd2','min'),hi=('mmd2','max'),sig=('sig','sum'),n=('sig','size')))
with zipfile.ZipFile('kaggle_output_s1/results_pm05.zip') as z: m1=pd.read_csv(z.open('analysis/mmd.csv'))
q=mmd.merge(m1,on=['cond','target','section','space']); print('mmd s1 vs s2 max diff',np.abs(q.mmd2_x-q.mmd2_y).max(),'p',np.abs(q.p_perm_x-q.p_perm_y).max())
# POST HOC
print('\nPOST HOC share of sections with transferred AUC<0.5, and corr IN vs drop'); 
for c in ('CC','LOTO'):
    for m in M:
        x=D[(D.cond==c)&(D.method==m)]; print(c,m,'below .5:',(x.tr<.5).sum(),'/',len(x),'IN',(x.in_<.5).sum(),'CI transfer',bci(x.tr).round(3),'rho(IN,drop)',round(stats.spearmanr(x.in_,x.d).statistic,2))
print('POST HOC H2 on transferred AUC itself (expected sign negative)'); [print(s,np.round(h2(D,s,'tr'),3)) for s in ('stat','panns','ast','clap')]
print('POST HOC H2 within condition / corpus')
for s in ('stat','panns','ast','clap'):
    print(s,{c:np.round(h2(D[D.cond==c],s,nb=1000),3).tolist() for c in ('CC','LOTO')},{c:np.round(h2(D[D.target.str.startswith(c)],s,nb=1000),3).tolist() for c in ('MIMII','DG')})
print('POST HOC drop by target corpus'); D['corpus']=D.target.str.split('-').str[0]; print(D.groupby(['cond','corpus','method'])[['in_','tr','d']].mean().round(3).unstack('method').to_string())
print('\nRaw permutation p (500 permutations: smallest possible p = 1/501 = 0.0020; x 95 cells under Holm = 0.19, so p_holm < .05 cannot occur)')
mmd['atmin']=np.isclose(mmd.p_perm,1/501); print(mmd.groupby(['space','cond']).agg(atmin=('atmin','sum'),raw05=('p_perm',lambda p:(p<.05).sum()),maxp=('p_perm','max'),n=('p_perm','size'),min_holm=('p_holm','min')))
print('\nPOST HOC H1 by target corpus, and CI with domains (not sections) resampled')
for c in ('CC','LOTO'):
    for m in M:
        x=D[(D.cond==c)&(D.method==m)]; g=[v.d.values for _,v in x.groupby('target')]
        cl=np.percentile([np.concatenate([g[a] for a in rng.integers(0,len(g),len(g))]).mean() for _ in range(5000)],[2.5,97.5]).round(3)
        print(c,m,'domain-cluster CI',cl,{k:(len(v),round(v.d.mean(),3),bci(v.d).round(3).tolist(),'P_drop',round(bsr(v.d.values)[0],3)) for k,v in x.groupby('corpus')})
