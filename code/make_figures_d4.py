"""Draft 4 figures of the PM-05 manuscript, same style as make_figures.py.
  fig1_design   - redrawn: corpus x machine-type grid, one panel per training condition (replaces the box-and-arrow version)
  fig2_arch     - new: detector architectures and scoring, with equation numbers of section 3
  fig8_drop3d   - new: 3D bars of the mean AUC drop, detector x target domain (CC and LOTO)
  fig9_unit3d   - new: 3D view of the machine-unit control, (AUC IN, AUC UNIT, AUC CC) per section and detector
Data figures read the saved results only (kaggle_output_s2, kaggle_output_control). Numbers quoted in the text are
written to analysis_local/fig3d_stats.csv. Run from the PM-05 folder: python code/make_figures_d4.py"""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.lines import Line2D
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = H + '/kaggle_output_s2/results/analysis/'; F = H + '/manuscript/figures/'
INK, INK2, GRID = '#1a1a1a', '#5f5f5f', '#e4e4e4'
DET = ['ae', 'clf', 'stat', 'panns', 'ast', 'clap']; NAME = dict(ae='AE', clf='CLF-OE', stat='STAT-kNN', panns='PANNs-kNN', ast='AST-kNN', clap='CLAP-kNN')
plt.rcParams.update({'font.family': 'Arial', 'font.size': 9, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2, 'ytick.color': INK2,
                     'text.color': INK, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': .7, 'axes.titlesize': 9.5,
                     'axes.titleweight': 'bold', 'axes.titlelocation': 'left', 'pdf.fonttype': 42, 'mathtext.fontset': 'dejavusans', 'legend.frameon': False, 'hatch.linewidth': .6})
def save(f, n): f.savefig(F + n + '.png', dpi=300, bbox_inches='tight'); f.savefig(F + n + '.pdf', bbox_inches='tight'); plt.close(f)

# ---------------------------------------------------------------- Fig 1: corpus x type grid per condition
TYPES = ['fan', 'slider', 'valve', 'pump', 'bearing', 'gearbox', 'toy car', 'toy train']
CORP = ['MIMII', 'MIMII DG', 'ToyADMOS2']
HAS = {('MIMII', t): 4 for t in ('fan', 'slider', 'valve', 'pump')}
HAS.update({('MIMII DG', t): 3 for t in ('fan', 'slider', 'valve', 'bearing', 'gearbox')}); HAS.update({('ToyADMOS2', t): 3 for t in ('toy car', 'toy train')})
TRAIN = {'IN': {('MIMII', 'fan')}, 'CC': {('MIMII DG', 'fan')}, 'LOTO': {k for k in HAS if k[1] != 'fan'}}
FILL = {'IN': '#9cc4f3', 'CC': '#f6b493', 'LOTO': '#c9c9c9'}
TIT = {'IN': '(a)  IN: own corpus', 'CC': '(b)  CC: same type, other corpus', 'LOTO': '(c)  LOTO: machine type left out'}
f, ax = plt.subplots(3, 1, figsize=(7.1, 4.6))
cw, ch, x0 = 1.0, 1.0, 1.9
for a, c in zip(ax, ('IN', 'CC', 'LOTO')):
    a.set_xlim(0, x0 + len(TYPES) * cw + 2.35); a.set_ylim(-.15, len(CORP) * ch + (1.05 if c == 'IN' else .5)); a.axis('off'); a.set_aspect('auto')
    for i, cp in enumerate(CORP):
        y = (len(CORP) - 1 - i) * ch
        a.text(x0 - .12, y + ch / 2, cp, ha='right', va='center', fontsize=8)
        for j, t in enumerate(TYPES):
            x = x0 + j * cw; k = (cp, t)
            if k not in HAS:
                a.add_patch(Rectangle((x, y), cw, ch, fc='white', ec=GRID, lw=.6)); continue
            tr = k in TRAIN[c]
            a.add_patch(Rectangle((x, y), cw, ch, fc=FILL[c] if tr else '#f7f7f7', ec='#8a8a8a', lw=.6, hatch='////' if (tr and c == 'LOTO' and cp == 'MIMII') else None))
            a.text(x + cw / 2, y + ch / 2, str(HAS[k]), ha='center', va='center', fontsize=7.5, color=INK if tr else '#9a9a9a')
    tx, ty = x0, (len(CORP) - 1) * ch                       # target domain: MIMII fan
    a.add_patch(Rectangle((tx, ty), cw, ch, fc='none', ec=INK, lw=2.0, zorder=5))
    if c == 'IN':
        for j, t in enumerate(TYPES): a.text(x0 + j * cw + cw / 2, len(CORP) * ch + .12, t, ha='center', va='bottom', fontsize=8)
    a.text(0, len(CORP) * ch + (1.05 if c == 'IN' else .5), TIT[c], fontsize=9, fontweight='bold', va='top')
    note = {'IN': 'training: other clips\nof the target domain', 'CC': 'training: fan clips\nfrom MIMII DG', 'LOTO': 'training: all other types,\nall three corpora'}[c]
    a.text(x0 + len(TYPES) * cw + .25, .55, note, fontsize=7.5, color=INK2, va='center')
f.text(.012, .005, 'Bold outline: target domain (MIMII fan); its test clips are the same in (a)–(c). Numbers: sections (MIMII: machine IDs). Shaded: training clips.\nHatched: other machine types from the target\'s own corpus.',
       fontsize=7, color=INK2)
f.subplots_adjust(hspace=.12, left=.01, right=.99, top=.99, bottom=.07); save(f, 'fig1_design')

# ---------------------------------------------------------------- Fig 2: architectures
f, a = plt.subplots(figsize=(7.1, 4.9)); a.set_xlim(0, 142); a.set_ylim(2, 98); a.axis('off')
def rect(x, y, w, h, fc='white', ec=INK2, lw=.8, **k): a.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, **k))
def txt(x, y, s, **k): a.text(x, y, s, **{'ha': 'center', 'va': 'center', 'fontsize': 7.2, **k})
def arr(p, q, **k): a.annotate('', q, p, arrowprops=dict(arrowstyle='-|>', color=INK2, lw=.8, shrinkA=0, shrinkB=0, mutation_scale=8, **k))
# input clip and log-mel features
t = np.linspace(0, 1, 400); w = np.sin(2 * np.pi * 23 * t) * (0.55 + 0.45 * np.sin(2 * np.pi * 3 * t)) * 0.5 + 0.18 * np.sin(2 * np.pi * 61 * t)
a.plot(1 + 10 * t, 52 + 4 * w, color=INK, lw=.5); txt(6, 45.5, 'clip x\n10 s, 16 kHz', fontsize=6.8)
arr((12, 52), (19, 52)); txt(15.5, 55, 'log-mel', fontsize=6, color=INK2)
for i in range(16): rect(20 + i * .75, 45, .75, 14, fc=plt.cm.Greys(.15 + .55 * ((i * 7) % 11) / 11), ec='none')
rect(20, 45, 12, 14, fc='none'); txt(26, 40, r'$X \in \mathbb{R}^{128\times 313}$' + '\n(1)', fontsize=6.8)
# bus to the four branches
rows = {'A': (67, 17), 'B': (45, 18), 'C': (24, 17), 'R': (6, 13)}
a.plot([32, 35], [52, 52], color=INK2, lw=.8); a.plot([35, 35], [rows['R'][0] + rows['R'][1] / 2, rows['A'][0] + rows['A'][1] / 2], color=INK2, lw=.8)
ttl = {'A': 'A  Autoencoder (AE)', 'B': 'B  Classifier with outlier exposure (CLF-OE)', 'C': 'C  Frozen pre-trained encoders (weights fixed)', 'R': 'R  Spectral reference (STAT-kNN)'}
for k, (y, h) in rows.items():
    rect(38, y, 66, h, fc='none', ec='#b0b0b0', lw=.6, ls=(0, (3, 2))); a.text(39.2, y + h - 2, ttl[k], fontsize=7.2, fontweight='bold', va='center')
    arr((35, y + h / 2), (38, y + h / 2))
# training clips (top)
rect(38, 88, 66, 8.5, fc='#f4f4f4'); txt(71, 92.2, r'Normal training clips of one condition $c \in$ {IN, CC, LOTO, UNIT}' + '\nfit A and B; reference bank for B, C and R', fontsize=6.3)
arr((71, 88), (71, 84))
# A: dense autoencoder, bar height ~ log(layer width)
L = [640, 128, 128, 128, 128, 8, 128, 128, 128, 128, 640]
for i, n in enumerate(L):
    h = 1.5 + 8 * np.log(n) / np.log(640); x = 46 + i * 4.2
    rect(x, 75 - h / 2, 2, h, fc='#9cc4f3' if n != 8 else '#0f56ab', ec='#5f5f5f', lw=.5)
txt(53, 68.6, 'input 640 = 5 frames × 128', fontsize=5.8); txt(68, 68.6, '8', fontsize=6); txt(89, 68.6, 'output 640', fontsize=5.8)
# B: CNN slabs, then GAP and embedding
for i, (c, s) in enumerate([(32, 9), (64, 7.4), (128, 5.8), (256, 4.2)]):
    x = 43 + i * 7.5
    for d in range(3): rect(x + d * .7, 49.5 + (9 - s) / 2 + d * .7, s * .55, s, fc='#f6b493', ec='#5f5f5f', lw=.5)
    txt(x + 2.6, 47.6, str(c), fontsize=6)
rect(74, 51, 1.4, 7, fc='#f6b493', ec='#5f5f5f', lw=.5); txt(74.7, 47.6, 'GAP', fontsize=6)
arr((76, 54.5), (79.5, 54.5)); txt(83.5, 54.5, r'$e(x)$' + '\n128', fontsize=6.5)
rect(87.5, 50.5, 16, 8, fc='white'); txt(95.5, 54.5, 'training loss:\ncosine softmax\ns = 16  (3)', fontsize=5.9)
# C: frozen encoders
for i, (n, d, note) in enumerate([('PANNs CNN14', '2048', ''), ('AST', '768', 'mean of tokens'), ('CLAP HTSAT', '512', 'clips at 48 kHz')]):
    y = 34.8 - i * 4.2; rect(42, y - 1.7, 19, 3.4, fc='#e8e8e8', ec='#5f5f5f', lw=.5); txt(51.5, y, n, fontsize=6.4)
    arr((61.5, y), (65, y)); a.text(66, y, r'$\varphi(x) \in \mathbb{R}^{%s}$' % d, fontsize=6.4, va='center'); a.text(84, y, note, fontsize=5.8, color=INK2, va='center')
# R: band statistics
rect(40.5, 8.2, 23, 4.2, fc='white'); txt(52, 10.3, 'mean, sd per mel band', fontsize=5.9); arr((63, 10.3), (66, 10.3))
a.text(67, 10.3, r'z-score  $\rightarrow\ \varphi(x) \in \mathbb{R}^{256}$  (5)', fontsize=6.4, va='center')
# scoring column
rect(108, 69, 32, 12, fc='#f4f4f4'); txt(124, 75, 'reconstruction error\nscore s(x)  (2)', fontsize=6.8); arr((104, 75.5), (108, 75.5))
rect(108, 24, 32, 36, fc='#f4f4f4'); txt(124, 55.5, 'Nearest-neighbour score', fontweight='bold', fontsize=6.9)
txt(124, 46, 'cosine distance to the\nclosest training clip\nof condition c (k = 1)\n(4)', fontsize=6.6); txt(124, 32, 'B: on e(x)\nC and R: on φ(x)', fontsize=6.4, color=INK2)
for k in ('B', 'C', 'R'): arr((104, rows[k][0] + rows[k][1] / 2), (108, 42))
rect(108, 4, 32, 14, fc='white', ec=INK, lw=.9); txt(124, 11, 'per section and seed:\nAUC (6), pAUC (7)\ndrop ΔAUC (8), MMD² (9)', fontsize=6.6)
arr((124, 69), (124, 60)); arr((124, 24), (124, 18))
save(f, 'fig2_arch')

# ---------------------------------------------------------------- data for 3D figures
s = pd.read_csv(A + 'section_seedmean.csv'); s = s[(s.variant == 'k1') & (s.part == 'all')]
p = s.pivot_table(index=['method', 'target', 'section'], columns='cond', values='auc')
m = p.groupby(['method', 'target']).mean()
lab = {'MIMII-fan': 'MIMII fan', 'MIMII-slider': 'MIMII slider', 'MIMII-valve': 'MIMII valve', 'MIMII-pump': 'MIMII pump', 'DG-fan': 'DG fan', 'DG-slider': 'DG slider',
       'DG-valve': 'DG valve', 'DG-bearing': 'DG bearing', 'DG-gearbox': 'DG gearbox', 'TOY-ToyCar': 'Toy car', 'TOY-ToyTrain': 'Toy train'}
T_CC = ['MIMII-fan', 'MIMII-slider', 'MIMII-valve', 'DG-fan', 'DG-slider', 'DG-valve']
T_LO = T_CC[:3] + ['MIMII-pump'] + T_CC[3:] + ['DG-bearing', 'DG-gearbox', 'TOY-ToyCar', 'TOY-ToyTrain']
cm = LinearSegmentedColormap.from_list('d', ['#0f56ab', '#9cc4f3', '#f0f0f0', '#f6b493', '#b5400a']); nrm = Normalize(-.75, .75)
stats = []

def bars3d(ax, T, cond, title):
    Z = np.array([[(m.loc[(d, t), 'IN'] - m.loc[(d, t), cond]) for t in T] for d in DET])
    xs, ys = np.meshgrid(np.arange(len(DET)), np.arange(len(T)), indexing='ij')
    dz = Z.ravel(); ax.bar3d(xs.ravel() - .32, ys.ravel() - .32, np.minimum(dz, 0), .64, .64, np.abs(dz), color=cm(nrm(dz)), edgecolor='#4a4a4a', linewidth=.25, shade=True)
    xx, yy = np.meshgrid([-.6, len(DET) - .4], [-.6, len(T) - .4]); ax.plot_surface(xx, yy, 0 * xx, color='#d8d8d8', alpha=.25, lw=0)
    ax.set_xticks(range(len(DET)), [NAME[d].replace('-kNN', '') for d in DET], fontsize=6.5, rotation=0, ha='right', va='center')
    ax.set_yticks(range(len(T)), [lab[t] for t in T], fontsize=6.3 if len(T) < 8 else 5.6, ha='left', va='center')
    ax.set_zlim(-.6, .8); ax.set_zticks([-.4, 0, .4, .8]); ax.tick_params(axis='z', labelsize=6.5, pad=1); ax.tick_params(axis='x', pad=-3); ax.tick_params(axis='y', pad=-3)
    ax.set_zlabel('AUC drop (IN − transfer)', fontsize=7, labelpad=4); ax.view_init(elev=26, azim=-52); ax.set_box_aspect((1.15, .75 + .07 * len(T), .75), zoom=.86)
    for q in (ax.xaxis, ax.yaxis, ax.zaxis): q.pane.set_facecolor((1, 1, 1, 0)); q.pane.set_edgecolor('#cfcfcf'); q._axinfo['grid'].update(color='#e6e6e6', linewidth=.5)
    ax.text2D(.06, .9, title, transform=ax.transAxes, fontsize=9, fontweight='bold')
    stats.extend([dict(fig='fig8', cond=cond, quantity='bars', value=Z.size), dict(fig='fig8', cond=cond, quantity='n_negative', value=int((Z < 0).sum())),
                  dict(fig='fig8', cond=cond, quantity='max_drop', value=round(float(Z.max()), 3)), dict(fig='fig8', cond=cond, quantity='min_drop', value=round(float(Z.min()), 3))])
    for k in ('MIMII', 'DG', 'TOY'):
        J = [i for i, x in enumerate(T) if x.startswith(k)]
        if J: stats.extend([dict(fig='fig8', cond=cond, quantity=f'min_drop_{k}', value=round(float(Z[:, J].min()), 3)), dict(fig='fig8', cond=cond, quantity=f'max_drop_{k}', value=round(float(Z[:, J].max()), 3))])
    return Z

f = plt.figure(figsize=(7.4, 3.5))
a1 = f.add_subplot(1, 2, 1, projection='3d'); a2 = f.add_subplot(1, 2, 2, projection='3d')
Zc = bars3d(a1, T_CC, 'CC', '(a)  CC: same type, other corpus'); Zl = bars3d(a2, T_LO, 'LOTO', '(b)  LOTO: machine type left out')
f.subplots_adjust(left=-.04, right=1.0, wspace=.0, bottom=.1, top=1.04)
cb = f.colorbar(plt.cm.ScalarMappable(norm=nrm, cmap=cm), cax=f.add_axes([.33, .075, .34, .025]), orientation='horizontal'); cb.set_label('AUC drop (orange: loss, blue: gain)', fontsize=7); cb.outline.set_visible(False); cb.ax.tick_params(labelsize=6.5)
save(f, 'fig8_drop3d')
# sanity: matches the section-level drops used elsewhere
assert np.isclose(Zc.mean(), (p.IN - p.CC).dropna().groupby(['method', 'target']).mean().mean())

# ---------------------------------------------------------------- Fig 9: machine-unit control in 3D
TG = ['MIMII-fan', 'MIMII-slider', 'MIMII-valve']
M = pd.read_csv(A + 'runs_long.csv.gz'); M = M[(M.variant == 'k1') & (M.part == 'all') & M.target.isin(TG) & M.cond.isin(['IN', 'CC'])]
M = M[(M.method != 'clf') | (M.seed < 5)]
S = M.groupby(['method', 'target', 'section', 'cond']).auc.mean().unstack()
U = pd.read_csv(H + '/kaggle_output_control/results/analysis/control_unit_sections.csv'); inv = {v: k for k, v in NAME.items()}; U['method'] = U.method.map(inv); U = U.dropna()
S = S.join(U[U.target.isin(TG)].set_index(['method', 'target', 'section']).auc.rename('UNIT'), how='inner')[['IN', 'UNIT', 'CC']]; assert len(S) == 72
OI = {'ae': '#0072B2', 'clf': '#E69F00', 'stat': '#009E73', 'panns': '#CC79A7', 'ast': '#56B4E9', 'clap': '#D55E00'}
MK = {'ae': 'o', 'clf': 's', 'stat': '^', 'panns': 'D', 'ast': 'v', 'clap': 'P'}
f = plt.figure(figsize=(5.6, 4.6)); ax = f.add_subplot(projection='3d')
ax.plot([0, 1], [0, 1], [0, 1], color=INK, lw=.9, ls='--', zorder=1); ax.text(1.02, 1.02, 1.0, 'no loss\n(IN = UNIT = CC)', fontsize=6.5, color=INK2)
for d in DET:
    z = S.loc[d]
    ax.scatter(z.IN, z.UNIT, np.zeros(len(z)), s=7, color='#bdbdbd', depthshade=False, zorder=0)
    for _, r in z.iterrows(): ax.plot([r.IN, r.IN], [r.UNIT, r.UNIT], [0, r.CC], color='#d0d0d0', lw=.4, zorder=0)
    ax.scatter(z.IN, z.UNIT, z.CC, s=22, color=OI[d], marker=MK[d], edgecolor='white', linewidth=.4, depthshade=False, label=NAME[d], zorder=3)
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_zlim(0, 1)
ax.set_xlabel('AUC, IN (own unit)', fontsize=7.5, labelpad=1); ax.set_ylabel('AUC, UNIT (other units)', fontsize=7.5, labelpad=1); ax.set_zlabel('AUC, CC (other corpus)', fontsize=7.5, labelpad=1)
ax.tick_params(labelsize=6.5, pad=0); ax.view_init(elev=20, azim=-128); ax.set_box_aspect(None, zoom=.9)
for q in (ax.xaxis, ax.yaxis, ax.zaxis): q.pane.set_facecolor((1, 1, 1, 0)); q.pane.set_edgecolor('#cfcfcf'); q._axinfo['grid'].update(color='#e6e6e6', linewidth=.5)
ax.legend(loc='upper left', bbox_to_anchor=(-.02, .98), fontsize=7, handletextpad=.2, markerscale=1.1, ncol=2, columnspacing=.8)
f.subplots_adjust(left=0, right=.97, bottom=.02, top=.98); save(f, 'fig9_unit3d')
stats += [dict(fig='fig9', cond='UNIT', quantity='points', value=len(S)), dict(fig='fig9', cond='UNIT', quantity='n_UNIT_below_IN', value=int((S.UNIT < S.IN).sum())),
          dict(fig='fig9', cond='CC', quantity='n_CC_below_IN', value=int((S.CC < S.IN).sum())), dict(fig='fig9', cond='CC', quantity='n_CC_below_UNIT', value=int((S.CC < S.UNIT).sum()))]
pd.DataFrame(stats).to_csv(H + '/analysis_local/fig3d_stats.csv', index=False); print(pd.DataFrame(stats).to_string())
