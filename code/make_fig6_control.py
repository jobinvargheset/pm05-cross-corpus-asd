"""Figure 6 of the PM-05 manuscript (Draft 3): machine-unit control, post hoc. Same style as make_figures.py.
Reads kaggle_output_s2 (IN, CC) and kaggle_output_control (UNIT) only. Run: python code/make_fig6_control.py"""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = H + '/manuscript/figures/'
INK, INK2, GRID = '#1a1a1a', '#5f5f5f', '#e4e4e4'
DET = ['ae', 'clf', 'stat', 'panns', 'ast', 'clap']; NAME = dict(ae='AE', clf='CLF-OE', stat='STAT-kNN', panns='PANNs-kNN', ast='AST-kNN', clap='CLAP-kNN')
plt.rcParams.update({'font.family': 'Arial', 'font.size': 9, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2, 'ytick.color': INK2,
                     'text.color': INK, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': .7, 'axes.titlesize': 9.5,
                     'axes.titleweight': 'bold', 'axes.titlelocation': 'left', 'pdf.fonttype': 42})
TG = ['MIMII-fan', 'MIMII-slider', 'MIMII-valve']
M = pd.read_csv(H + '/kaggle_output_s2/results/analysis/runs_long.csv.gz')
M = M[(M.variant == 'k1') & (M.part == 'all') & M.target.isin(TG) & M.cond.isin(['IN', 'CC'])]
M = M[(M.method != 'clf') | (M.seed < 5)]                       # CLF-OE: seeds 0-4, as in the control
S = M.groupby(['method', 'target', 'section', 'cond']).auc.mean().unstack()
U = pd.read_csv(H + '/kaggle_output_control/results/analysis/control_unit_sections.csv')
inv = {v: k for k, v in NAME.items()}; U['method'] = U.method.map(inv); U = U.dropna()
S = S.join(U[U.target.isin(TG)].set_index(['method', 'target', 'section']).auc.rename('UNIT'), how='inner')[['IN', 'UNIT', 'CC']]
assert len(S) == 72, len(S)
f, ax = plt.subplots(1, 6, figsize=(7.4, 2.7), sharey=True)
for x, d in zip(ax, DET):
    z = S.loc[d]
    x.axhspan(.42, .58, color='#ececec', lw=0, zorder=0); x.axhline(.5, color=INK2, lw=.8, zorder=1)
    for _, r in z.iterrows():
        x.plot(range(3), r.values, color='#9a9a9a', lw=.8, alpha=.8, marker='o', ms=2.6, mew=0, zorder=2)
    x.plot(range(3), z.mean().values, color=INK, lw=1.8, marker='D', ms=4.5, zorder=4)
    x.set_xticks(range(3), ['IN', 'UNIT', 'CC'], fontsize=8); x.set_xlim(-.3, 2.3); x.set_ylim(-.02, 1.02)
    x.set_title(NAME[d].replace('-kNN', ''), fontsize=9); x.grid(axis='y', color=GRID, lw=.6); x.set_axisbelow(True)
ax[0].set_ylabel('AUC (12 MIMII sections)')
f.tight_layout(w_pad=.5)
f.savefig(F + 'fig6_control.png', dpi=300, bbox_inches='tight'); f.savefig(F + 'fig6_control.pdf', bbox_inches='tight')
print(S.groupby(level=0).mean().round(3))
