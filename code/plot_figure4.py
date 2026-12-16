"""
Figure 4: measured pulsed JV for one device of each type (a-d) and the PCE
difference between quasi-steady state (QSS) and V_pre = V_IF for all devices (e).
"""
import cmcrameri.cm as cmc
import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from matplotlib.colors import Normalize
from matplotlib.lines import Line2D

from common import TYPES, box_with_points, fs, fs_caption, load, load_curves, save_figure, set_style

set_style(linewidth=1.75)

pulsed = {t: load_curves(f'Figure 4{p}', ['V_pre_V', 'V_V', 'J_mA_cm2']) for p, t in zip('abcd', TYPES)}
qss = {t: load(f'Figure 4{p}', 'QSS', ['V_V', 'J_mA_cm2']) for p, t in zip('abcd', TYPES)}
pce = {t: load('Figure 4e', t, ['device', 'QSS', 'V_IF', 'difference']) for t in TYPES}

cmap_v = cmc.navia
v_pres = np.concatenate([p['V_pre_V'] for p in pulsed.values()])
norm_v = Normalize(vmin=v_pres.min(), vmax=v_pres.max())

fig = plt.figure(figsize=(11.5, 6.5), dpi=300)
# Match figure 3 outer layout — [2x2 grid | stats]
gs_outer = gridspec.GridSpec(
    1, 2, figure=fig, width_ratios=[2, 1], wspace=0.45,
    top=0.96, bottom=0.09, left=0.07, right=0.97)
gs_grid = gridspec.GridSpecFromSubplotSpec(
    2, 2, subplot_spec=gs_outer[0], wspace=0.08, hspace=0.15)

axs = []
for i in range(4):
    r, c = divmod(i, 2)
    sharex = axs[0] if i > 0 else None
    sharey = axs[0] if i > 0 else None
    axs.append(fig.add_subplot(gs_grid[r, c], sharex=sharex, sharey=sharey))
ax_e = fig.add_subplot(gs_outer[1])

for i, dtype in enumerate(TYPES):
    ax = axs[i]
    ax.text(0.03, 0.97, 'abcd'[i], transform=ax.transAxes,
            fontsize=fs_caption, fontweight='bold', va='top', zorder=30)
    x, ha = (0.97, 'right') if i in (1, 3) else (0.5, 'center')
    ax.text(x, 0.97, dtype, transform=ax.transAxes,
            fontsize=fs - 2, color='k', va='top', ha=ha, zorder=30,
            bbox=dict(facecolor='white', edgecolor='0.7', boxstyle='round,pad=0.3'))

    for (v_pre, title), g in pulsed[dtype].groupby(['V_pre_V', 'title']):
        if title.endswith('(= V_IF)'):
            ax.plot(g['V_V'], g['J_mA_cm2'], color='red', ls='--', lw=1.9, zorder=4)
        else:
            ax.plot(g['V_V'], g['J_mA_cm2'], color=cmap_v(norm_v(v_pre)), lw=0.9, alpha=0.55, zorder=2)
    g = qss[dtype]
    ax.plot(g['V_V'], g['J_mA_cm2'], 'o-', color='k', lw=1.9, ms=4.0, mec='k', mew=0.4, zorder=5)

    ax.axhline(0, color='k', lw=0.5)
    sns.despine(ax=ax)

# Outer labels only
for i in [0, 2]:
    axs[i].set_ylabel(r'$J$ (mA cm$^{-2}$)')
for i in [2, 3]:
    axs[i].set_xlabel(r'$V$ (V)')
for i in [0, 1]:
    plt.setp(axs[i].get_xticklabels(), visible=False)
for i in [1, 3]:
    plt.setp(axs[i].get_yticklabels(), visible=False)

axs[0].set_xlim(0, 1.075)
axs[0].set_ylim(-27, 5)

# Legend on panel a — centred vertically around y = -10 mA/cm²
y_leg_axes = (-10 - (-27)) / (5 - (-27))       # 0.531
axs[0].legend(handles=[
    Line2D([], [], color='0.4', ls='-', lw=0.9, label=r'Pulsed $JV$'),
    Line2D([], [], color='red', ls='--', lw=1.9,
           label=r'$V_{\mathrm{pre}} = V_{\mathrm{IF}}$'),
    Line2D([], [], marker='o', color='k', ls='-', lw=1.9,
           mec='k', mew=0.4, ms=4, label='QSS'),
], loc='center left', bbox_to_anchor=(0.02, y_leg_axes),
   frameon=True, fancybox=False, edgecolor='0.85',
   fontsize=fs - 3)

# V_pre colorbar — manually placed between the 2x2 grid and panel e
fig.canvas.draw()
pos_tr = axs[1].get_position()   # top-right JV panel
pos_br = axs[3].get_position()   # bottom-right JV panel
CB_GAP, CB_WIDTH = 0.015, 0.012
cax = fig.add_axes([pos_tr.x1 + CB_GAP, pos_br.y0,
                    CB_WIDTH, pos_tr.y1 - pos_br.y0])
sm = plt.cm.ScalarMappable(cmap=cmap_v, norm=norm_v)
sm.set_array([])
fig.colorbar(sm, cax=cax).set_label(r'$V_{\mathrm{pre}}$ (V)')

# Panel e: ΔPCE = PCE_QSS − PCE_V_IF (pooled, both batches)
ax_e.text(0.03, 0.97, 'e', transform=ax_e.transAxes,
          fontsize=fs_caption, fontweight='bold', va='top')

box_with_points(ax_e, {t: pce[t]['difference'] for t in TYPES})
ax_e.set_ylabel(r'PCE$_{\mathrm{QSS}}$ - PCE$_{V_{\mathrm{IF}}}$ (%)')

# Shade "ionic loss" region below the 0 line
y_lo, y_hi = ax_e.get_ylim()
ax_e.axhspan(y_lo, 0, facecolor='0.90', edgecolor='none', zorder=0)
ax_e.axhline(0, color='0.55', lw=0.8, zorder=1)
ax_e.text(1.5, -0.03 * (y_hi - y_lo),
          'Ionic loss', ha='center', va='top',
          fontsize=fs - 2, color='0.35', style='italic', zorder=1)
ax_e.text(1.5, 0.03 * (y_hi - y_lo),
          'Ionic gain', ha='center', va='bottom',
          fontsize=fs - 2, color='k', style='italic', zorder=1)
ax_e.set_ylim(y_lo, y_hi)   # lock the range so axhspan stays

ax_e.legend(handles=[
    Line2D([], [], marker='D', color='white', ls='', ms=7,
           mec='0.4', mew=1.4, label='mean'),
], loc='upper right', fontsize=fs - 3, frameon=True, fancybox=False,
   edgecolor='0.85')
sns.despine(ax=ax_e)

save_figure(fig, 'figure4')
