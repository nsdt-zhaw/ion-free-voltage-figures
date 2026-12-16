"""
Figure 2: simulated effect of the energy-level alignment on J_initial(V_pre).
(a) energy-level schematic, (b) TL/perovskite offset, (c) built-in voltage,
(d) V_50% versus V_IF for 182 devices with random parameters.
"""
import cmcrameri.cm as cmc
import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from matplotlib.colors import Normalize
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from scipy.stats import gaussian_kde

from common import fs, fs_caption, load, load_wide, save_figure, set_style

set_style()

# Figure
fig = plt.figure(figsize=(11.0, 8.5), dpi=300)
gs_outer = gridspec.GridSpec(2, 1, figure=fig,
                             hspace=0.32,
                             top=0.96, bottom=0.07, left=0.075, right=0.92)
gs_row1 = gridspec.GridSpecFromSubplotSpec(
    1, 2, subplot_spec=gs_outer[0], wspace=0.30)
gs_row2 = gridspec.GridSpecFromSubplotSpec(
    1, 2, subplot_spec=gs_outer[1], wspace=0.20)

ax_a = fig.add_subplot(gs_row1[0])
ax_b = fig.add_subplot(gs_row1[1])
ax_c = fig.add_subplot(gs_row2[0])
ax_d = fig.add_subplot(gs_row2[1])

MK_IF  = dict(marker='D', color='red',        ms=5, mec='k', mew=0.3, ls='')
MK_50  = dict(marker='o', color='dodgerblue', ms=5, mec='k', mew=0.3, ls='')

# (a) Schematic energy-level diagram
E_CBM_PSK = 3.0
E_VBM_PSK = 0.0
DELTA_TL_SCH = 0.35
DELTA_WF_SCH = 0.30

X_LE_L, X_LE_R  = 0.0,  0.9
X_HTL_L, X_HTL_R = 0.9,  2.2
X_PSK_L, X_PSK_R = 2.2,  4.4
X_ETL_L, X_ETL_R = 4.4,  5.7
X_RE_L, X_RE_R  = 5.7,  6.6

y_h_mid = E_VBM_PSK + DELTA_TL_SCH
y_e_mid = E_CBM_PSK - DELTA_TL_SCH
E_WF_L  = y_h_mid + DELTA_WF_SCH
E_WF_R  = y_e_mid - DELTA_WF_SCH
E_YLIM  = (-0.6, 3.6)

ax_a.add_patch(Rectangle((X_HTL_L, y_h_mid), X_HTL_R - X_HTL_L,
                         E_YLIM[1] - y_h_mid, color='0.88', zorder=0))
ax_a.add_patch(Rectangle((X_PSK_L, E_VBM_PSK), X_PSK_R - X_PSK_L,
                         E_CBM_PSK - E_VBM_PSK, color='0.94', zorder=0))
ax_a.add_patch(Rectangle((X_ETL_L, E_YLIM[0]), X_ETL_R - X_ETL_L,
                         y_e_mid - E_YLIM[0], color='0.88', zorder=0))

LW_LEVEL = 1.5
ax_a.hlines(E_CBM_PSK, X_PSK_L, X_PSK_R, color='k', lw=LW_LEVEL, zorder=3)
ax_a.hlines(E_VBM_PSK, X_PSK_L, X_PSK_R, color='k', lw=LW_LEVEL, zorder=3)
ax_a.hlines(y_h_mid,   X_HTL_L, X_HTL_R, color='k', lw=LW_LEVEL, zorder=4)
ax_a.hlines(y_e_mid,   X_ETL_L, X_ETL_R, color='k', lw=LW_LEVEL, zorder=4)
ax_a.hlines(E_WF_L,    X_LE_L,  X_LE_R,  color='k', lw=LW_LEVEL, zorder=4)
ax_a.hlines(E_WF_R,    X_RE_L,  X_RE_R,  color='k', lw=LW_LEVEL, zorder=4)

label_fs = fs - 1
ax_a.text(0.5*(X_HTL_L + X_HTL_R), 0.5*(y_h_mid + E_YLIM[1]),
          'HTL', fontsize=label_fs, ha='center', va='center', color='k')
ax_a.text(0.5*(X_PSK_L + X_PSK_R), 0.5*(E_VBM_PSK + E_CBM_PSK),
          'PSK', fontsize=label_fs, ha='center', va='center', color='k')
ax_a.text(0.5*(X_ETL_L + X_ETL_R), 0.5*(E_YLIM[0] + y_e_mid),
          'ETL', fontsize=label_fs, ha='center', va='center', color='k')
ax_a.text(0.5*(X_LE_L + X_LE_R), E_WF_L + 0.14, 'WF',
          fontsize=label_fs, ha='center', va='bottom', color='k')
ax_a.text(0.5*(X_RE_L + X_RE_R), E_WF_R + 0.14, 'WF',
          fontsize=label_fs, ha='center', va='bottom', color='k')

LW_DIM = 1.25
LABEL_PAD = 0.18
x_de_htl = X_HTL_R - 0.10
ax_a.annotate('', xy=(x_de_htl, y_h_mid), xytext=(x_de_htl, E_VBM_PSK),
              arrowprops=dict(arrowstyle='<->', color='k', lw=LW_DIM))
ax_a.text(x_de_htl + LABEL_PAD, 0.5*(E_VBM_PSK + y_h_mid),
          r'$\Delta E_\mathrm{TL}$', fontsize=label_fs,
          ha='left', va='center', color='k')
x_de_etl = X_ETL_L + 0.10
ax_a.annotate('', xy=(x_de_etl, E_CBM_PSK), xytext=(x_de_etl, y_e_mid),
              arrowprops=dict(arrowstyle='<->', color='k', lw=LW_DIM))
ax_a.text(x_de_etl + LABEL_PAD, 0.5*(y_e_mid + E_CBM_PSK),
          r'$\Delta E_\mathrm{TL}$', fontsize=label_fs,
          ha='left', va='center', color='k')

x_vbi = X_RE_R + 0.35
ax_a.hlines(E_WF_L, X_LE_R, x_vbi, color='k', ls=':', lw=LW_DIM, zorder=2)
ax_a.hlines(E_WF_R, X_RE_R, x_vbi, color='k', ls=':', lw=LW_DIM, zorder=2)
ax_a.annotate('', xy=(x_vbi, E_WF_R), xytext=(x_vbi, E_WF_L),
              arrowprops=dict(arrowstyle='<->', color='k', lw=LW_DIM))
ax_a.text(x_vbi + LABEL_PAD, 0.5*(E_WF_L + E_WF_R),
          r'$V_\mathrm{BI}$', fontsize=label_fs,
          ha='left', va='center', color='k')

ax_a.text(0.03, 0.97, 'a', transform=ax_a.transAxes,
          fontsize=fs_caption, fontweight='bold', va='top', zorder=30)
ax_a.set_xlim(X_LE_L - 0.05, x_vbi + 0.9)
ax_a.set_ylim(*E_YLIM)
ax_a.set_xticks([]);  ax_a.set_yticks([])
ax_a.set_ylabel('Energy (eV)', labelpad=6)
sns.despine(ax=ax_a, bottom=True, left=True)

# Short upward arrow indicating direction of increasing energy
ax_a.annotate('', xy=(0.0, 0.66), xytext=(0, 0.33),
              xycoords='axes fraction', textcoords='axes fraction',
              arrowprops=dict(arrowstyle='->', color='k', lw=1.3))


def plot_sweep(ax, panel, name, title, title_markers, scale, fmt, marker_legend):
    """J_initial(V_pre) for each value of the swept parameter, with V_IF and V_50%."""
    j = load_wide(f'Figure 2{panel}', f'-J_initial (mA cm-2) for {name} =', ['x', 'V_pre_V', 'minus_J_initial_mA_cm2'])
    marks = load(f'Figure 2{panel}', 'V_IF and V_50% (markers)', ['x', 'V_IF_V', 'V_50_V'])
    norm = Normalize(vmin=j['x'].min(), vmax=j['x'].max())
    handles = []
    for (x, g), (_, v_if, v_50) in zip(j.groupby('x'), marks.to_numpy()):
        style = dict(marker='o', color=cmc.batlow_r(norm(x)), lw=1.5, ms=3.5)
        v, y = g['V_pre_V'], g['minus_J_initial_mA_cm2']
        ax.plot(v, y, **style)
        ax.plot(v_if, np.interp(v_if, v, y), zorder=10, **MK_IF)
        ax.plot(v_50, np.interp(v_50, v, y), zorder=11, **MK_50)
        handles.append(Line2D([], [], label=format(x * scale, fmt), **style))
    box = dict(frameon=True, fancybox=False, edgecolor='0.7', title_fontsize=fs)
    ax.add_artist(ax.legend(handles=handles, title=title, loc='upper left', bbox_to_anchor=(0.095, 0.98),
                            ncol=2, columnspacing=0.8, **box))
    ax.legend(handles=[Line2D([], [], **MK_IF, label=r'$V_{\mathrm{IF}}$'),
                       Line2D([], [], **MK_50, label=r'$V_{50\%}$')],
              title=title_markers, **marker_legend, **box)
    ax.text(0.03, 0.97, panel, transform=ax.transAxes,
            fontsize=fs_caption, fontweight='bold', va='top', zorder=30)
    ax.set_xlabel(r'$V_{\mathrm{pre}}$ (V)')
    ax.set_ylabel(r'$-J_{\mathrm{initial}}$ (mA cm$^{-2}$)')
    ax.set_xlim(0.1, j['V_pre_V'].max())
    ax.set_ylim(0, None)
    sns.despine(ax=ax)

plot_sweep(ax_b, 'b', 'Delta E_TL (eV)', r'$\Delta E_\mathrm{TL}$ (meV)', r'$V_\mathrm{BI}$ = 1.0 V', 1000, '.0f',
           dict(loc='upper left', bbox_to_anchor=(0.095, 0.60)))
plot_sweep(ax_c, 'c', 'V_BI (V)', r'$V_\mathrm{BI}$ (V)', r'$\Delta E_\mathrm{TL}$ = 100 meV', 1, '.1f',
           dict(loc='lower right', bbox_to_anchor=(1.0, 0.02)))

# (d) V_50% versus V_IF: kernel density estimate
random = load('Figure 2d', 'Samples', ['sample', 'V_IF_V', 'V_50_V'])
x_d, y_d = random['V_IF_V'], random['V_50_V']

lims = [min(x_d.min(), y_d.min()) - 0.1,
        max(x_d.max(), y_d.max()) + 0.1]

kde = gaussian_kde(np.vstack([x_d, y_d]))
xx, yy = np.mgrid[lims[0]:lims[1]:220j, lims[0]:lims[1]:220j]
zz = kde(np.vstack([xx.ravel(), yy.ravel()])).reshape(xx.shape)

cmap_kde = cmc.oslo_r
levels = np.linspace(0.0, zz.max(), 20)
cf = ax_d.contourf(xx, yy, zz, levels=levels, cmap=cmap_kde, zorder=1)
ax_d.set_rasterization_zorder(2)  # rasterize contourf in PDF; lines/text above stay vector

diag = np.array(lims)
ax_d.plot(diag, diag - 0.1, ':', color='k', lw=1.0, alpha=0.7, zorder=4,
          label=r'$\pm$0.1 V')
ax_d.plot(diag, diag + 0.1, ':', color='k', lw=1.0, alpha=0.7, zorder=4)
ax_d.plot(lims, lims, '--', color='k', lw=1.2, alpha=0.9, zorder=5,
          label='1:1')

rmse = float(np.sqrt(np.mean((y_d - x_d) ** 2)))
corr = float(np.corrcoef(x_d, y_d)[0, 1])
ax_d.text(0.15, 0.97, f'n = {len(random)}\nRMSE = {rmse:.2f} V\nr = {corr:.2f}',
          transform=ax_d.transAxes, fontsize=fs - 1, va='top',
          bbox=dict(facecolor='white', edgecolor='0.7', alpha=0.85, pad=2.5))
ax_d.text(0.03, 0.97, 'd', transform=ax_d.transAxes,
          fontsize=fs_caption, fontweight='bold', va='top', zorder=30)

ax_d.set_xlabel(r'$V_{\mathrm{IF}}$ (V)')
ax_d.set_ylabel(r'$V_{50\%}$ (V)')
ax_d.set_xlim(lims);  ax_d.set_ylim(lims)
ax_d.set_aspect('equal', anchor='E')
ax_d.legend(frameon=True, facecolor='white', edgecolor='0.7', framealpha=1.0,
            loc='lower right')
sns.despine(ax=ax_d)

fig.canvas.draw()
pos_d = ax_d.get_position()
cb_d_ax = fig.add_axes([pos_d.x1 + 0.008, pos_d.y0, 0.012, pos_d.height])
cb_d = fig.colorbar(cf, cax=cb_d_ax)
cb_d.set_label('Sample density')
cb_d.set_ticks([])
cb_d_ax.set_rasterization_zorder(2)

save_figure(fig, 'figure2')
