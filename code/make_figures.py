"""Figures 1-5 of the PM-05 manuscript, drawn from the saved results only. Output: manuscript/figures/ (png 300 dpi + pdf).
Run: python code/make_figures.py"""
import os,numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.colors import LinearSegmentedColormap
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=H+'/kaggle_output_s2/results/analysis/';F=H+'/manuscript/figures/'
INK,INK2,GRID='#1a1a1a','#5f5f5f','#e4e4e4'
COL={'MIMII':'#257de0','DG':'#f47230','TOY':'#00b894'};MK={'MIMII':'o','DG':'s','TOY':'^'};CN={'MIMII':'MIMII','DG':'MIMII DG','TOY':'ToyADMOS2'}
DET=['ae','clf','stat','panns','ast','clap'];NAME=dict(ae='AE',clf='CLF-OE',stat='STAT-kNN',panns='PANNs-kNN',ast='AST-kNN',clap='CLAP-kNN')
plt.rcParams.update({'font.family':'Arial','font.size':9,'axes.edgecolor':INK2,'axes.labelcolor':INK,'xtick.color':INK2,'ytick.color':INK2,'text.color':INK,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.7,'axes.titlesize':9.5,'axes.titleweight':'bold','axes.titlelocation':'left','pdf.fonttype':42,'legend.frameon':False})
def save(f,n): f.savefig(F+n+'.png',dpi=300,bbox_inches='tight');f.savefig(F+n+'.pdf',bbox_inches='tight');plt.close(f)
s=pd.read_csv(A+'section_seedmean.csv');s=s[(s.variant=='k1')&(s.part=='all')]
p=s.pivot_table(index=['method','target','section'],columns='cond',values='auc')

# Fig 1: the three training conditions, for one example target (MIMII fan)
f,a=plt.subplots(figsize=(7.1,2.9));a.set_xlim(0,100);a.set_ylim(0,40);a.axis('off')
def box(x,y,w,h,t,fc='white',ec=INK2,b=False): a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0,rounding_size=1',fc=fc,ec=ec,lw=1));a.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=8.3,fontweight='bold' if b else 'normal',linespacing=1.35)
def arr(q,r): a.annotate('',r,q,arrowprops=dict(arrowstyle='-|>',color=INK2,lw=1.1,shrinkA=0,shrinkB=0))
for y,n,t,c in((29,'IN','MIMII fan\n(same corpus, same type)','#dcebfd'),(16,'CC','MIMII DG fan\n(other corpus, same type)','#fde5d8'),(3,'LOTO','All non-fan types in\nMIMII, MIMII DG, ToyADMOS2','#f0f0f0')):
    a.text(1,y+4,n,fontsize=10,fontweight='bold',va='center');box(10,y,31,8,t,fc=c);arr((41,y+4),(50,20))
a.text(25.5,39,'Normal clips used for training',ha='center',fontsize=8.5,color=INK2)
box(50,15,17,10,'Detector\n(1 of 6)',b=True);arr((67,20),(73,20));box(73,12,27,16,'Same MIMII fan test clips\nin all three conditions\n(normal and anomalous)',fc='#dcebfd');a.text(86.5,30,'AUC per section',ha='center',fontsize=8.5,color=INK2)
save(f,'fig1_design_draft3')  # Draft 4: Figure 1 is drawn by make_figures_d4.py

# Fig 2: map of AUC, domain x detector, one panel per condition
m=p.groupby(['target','method']).mean();T=['MIMII-fan','MIMII-pump','MIMII-slider','MIMII-valve','DG-fan','DG-slider','DG-valve','DG-bearing','DG-gearbox','TOY-ToyCar','TOY-ToyTrain']
lab=lambda t:CN[t.split('-')[0]]+' '+{'ToyCar':'toy car','ToyTrain':'toy train'}.get(t.split('-')[1],t.split('-')[1])
cm=LinearSegmentedColormap.from_list('d',['#b5400a','#f6b493','#f0f0f0','#9cc4f3','#0f56ab'])
f,ax=plt.subplots(1,3,figsize=(7.1,4.1),sharey=True)
for x,c,n in zip(ax,('IN','CC','LOTO'),('IN: own corpus','CC: other corpus','LOTO: type left out')):
    Z=m[c].unstack('method').reindex(T)[DET].values;im=x.imshow(np.ma.masked_invalid(Z),cmap=cm,vmin=0,vmax=1,aspect='auto')
    for i in range(len(T)):
        for j in range(6):
            if np.isfinite(Z[i,j]): x.text(j,i,f'{Z[i,j]:.2f}'.lstrip('0'),ha='center',va='center',fontsize=7,color='white' if abs(Z[i,j]-.5)>.36 else INK)
        if not np.isfinite(Z[i]).any(): x.text(2.5,i,'no counterpart',ha='center',va='center',fontsize=7,color=INK2)
    x.set_xticks(range(6),[NAME[d].replace('-kNN','') for d in DET],rotation=60,ha='right',rotation_mode='anchor',fontsize=8);x.set_yticks(range(len(T)),[lab(t) for t in T],fontsize=8);x.set_title(n);x.tick_params(length=0)
    for q in x.spines.values(): q.set_visible(False)
    for q in (3.5,8.5): x.axhline(q,color='white',lw=3)
    x.set_xticks(np.arange(-.5,6),minor=True);x.set_yticks(np.arange(-.5,11),minor=True);x.grid(which='minor',color='white',lw=1);x.tick_params(which='minor',length=0)
f.tight_layout(w_pad=.6);b=f.colorbar(im,ax=ax,fraction=.025,pad=.015);b.set_label('Mean AUC (0.5 = chance)');b.outline.set_visible(False);save(f,'fig2_map')

# Fig 3: AUC drop by detector and target corpus
rng=np.random.default_rng(1);D=pd.concat([(p.IN-p[c]).dropna().rename('d').reset_index().assign(cond=c) for c in('CC','LOTO')]);D['corp']=D.target.str.split('-').str[0]
f,ax=plt.subplots(1,2,figsize=(7.1,3.2),sharey=True)
for x,c,n in zip(ax,('CC','LOTO'),('Other corpus (CC)','Type left out (LOTO)')):
    K=[k for k in COL if ((D.corp==k)&(D.cond==c)).any()]
    for o,k in zip(np.linspace(-.24,.24,len(K)),K):
        for j,d in enumerate(DET):
            v=D[(D.cond==c)&(D.method==d)&(D.corp==k)].d.values;lo,hi=np.percentile(rng.choice(v,(5000,len(v))).mean(1),[2.5,97.5])
            x.plot([j+o]*2,[lo,hi],color=COL[k],lw=2,solid_capstyle='round');x.plot(j+o,v.mean(),MK[k],color=COL[k],ms=6.5,mec='white',mew=.8,label=CN[k]+' target' if j==0 else None)
    x.axhline(0,color=INK2,lw=.8);x.grid(axis='y',color=GRID,lw=.7);x.set_axisbelow(True);x.set_xticks(range(6),[NAME[d].replace('-kNN','') for d in DET],fontsize=8);x.set_title(n)
ax[0].set_ylabel('AUC drop (IN − transfer)');h,l=ax[1].get_legend_handles_labels();f.tight_layout(rect=(0,.08,1,1));f.legend(h,l,ncol=3,loc='lower center');save(f,'fig4_drop_by_corpus')

# Fig 4: MMD vs drop
M=pd.read_csv(A+'mmd.csv');f,ax=plt.subplots(1,4,figsize=(7.1,2.75),sharey=True);R=pd.read_csv(A+'h_primary_H2.csv');R=R[R.method=='pooled'].set_index('space')
for x,(sp,t) in zip(ax,[('stat','STAT (primary)'),('panns','PANNs'),('ast','AST'),('clap','CLAP')]):
    J=D.merge(M[M.space==sp],on=['cond','target','section']);assert len(J)==348
    for k in COL: g=J[J.corp==k];x.plot(g.mmd2,g.d,MK[k],color=COL[k],ms=3.2,alpha=.65,mew=0,label=CN[k]+' target')
    x.axhline(0,color=INK2,lw=.8);x.grid(color=GRID,lw=.6);x.set_axisbelow(True);x.set_xlabel('MMD²');r=R.loc[sp];x.set_title(t+'\n',fontsize=9);x.text(0,1.02,f'ρ = {r.rho:.3f} [{r.ci_lo:.3f}, {r.ci_hi:.3f}]'.replace('-','−'),transform=x.transAxes,fontsize=6.9,color=INK2)
ax[0].set_ylabel('AUC drop (IN − transfer)');h,l=ax[0].get_legend_handles_labels();f.tight_layout(rect=(0,.08,1,1),w_pad=.5);f.legend(h,l,ncol=3,loc='lower center',markerscale=1.8);save(f,'fig5_mmd')

# Draft 2: AUC of every section, detector and condition (section-level spread)
rg=np.random.default_rng(2);f,ax=plt.subplots(1,3,figsize=(7.1,3.4),sharey=True);q=p.reset_index();q['corp']=q.target.str.split('-').str[0]
for x,c,n in zip(ax,('IN','CC','LOTO'),('IN: own corpus','CC: other corpus','LOTO: type left out')):
    x.axhspan(.42,.58,color='#ececec',lw=0,zorder=0);x.axhline(.5,color=INK2,lw=.8,zorder=1)
    for j,d in enumerate(DET):
        for o,k in zip((-.22,0,.22),COL):
            v=q[(q.method==d)&(q.corp==k)][c].dropna().values
            if len(v): x.plot(j+o+rg.uniform(-.07,.07,len(v)),v,MK[k],color=COL[k],ms=3.4,mew=.3,mec='white',alpha=.9,zorder=3)
        x.plot([j-.36,j+.36],[q[q.method==d][c].mean()]*2,color=INK,lw=1.6,zorder=4)
    x.set_xticks(range(6),[NAME[d].replace('-kNN','') for d in DET],rotation=60,ha='right',rotation_mode='anchor',fontsize=8);x.set_title(n);x.set_ylim(-.02,1.02);x.grid(axis='y',color=GRID,lw=.6);x.set_axisbelow(True)
ax[0].set_ylabel('AUC of one section (mean of ten seeds)');from matplotlib.lines import Line2D
f.tight_layout(rect=(0,.07,1,1),w_pad=.6);f.legend([Line2D([],[],marker=MK[k],color=COL[k],ls='',ms=5) for k in COL]+[Line2D([],[],color=INK,lw=1.6)],[CN[k]+' target' for k in COL]+['Mean'],ncol=4,loc='lower center');save(f,'fig3_sections')
