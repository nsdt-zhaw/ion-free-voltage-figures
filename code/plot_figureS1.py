"""
Figure S1: V_IF from the intersection of two linear fits, for 182 simulated devices
with random parameters.
(a) J_initial(V_pre) with the fits, sorted by V_IF. (b) intersection versus V_IF.
"""
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from matplotlib.gridspec import GridSpec
from matplotlib.lines import Line2D

from common import fs, fs_caption, load, load_wide, save_figure, set_style

set_style()

COL_S1, COL_S2 = '#5b8db8', '#e07b39'

j_initial = load_wide('Figure S1a', '-J_initial (mA cm-2) for sample =', ['sample', 'V_pre_V', 'minus_J_initial_mA_cm2'])
fits = load('Figure S1a', 'Linear fits', [
    'sample', 'fit1_from_V', 'fit1_to_V', 'fit2_from_V', 'fit2_to_V', 'fit1_slope_m1', 'fit1_offset',
    'fit2_slope_m2', 'fit2_offset', 'intersection_V', 'V_IF_V']).sort_values('V_IF_V', kind='stable')
intersections = load('Figure S1b', 'Samples', ['sample', 'V_IF_V', 'intersection_V', 'slope_ratio'])
curves = {i: g for i, g in j_initial.groupby('sample')}
N = len(fits)

# layout: separate GridSpecs for wider gap between 3×3 and scatter
fig = plt.figure(figsize=(11.0, 9.5), dpi=300)

# 3×3 left block
gs_left = GridSpec(3, 3, figure=fig,
                   hspace=0.08, wspace=0.08,
                   left=0.10, right=0.68, top=0.94, bottom=0.13)
# scatter panel right block (wider gap to left block)
gs_right = GridSpec(3, 1, figure=fig,
                    left=0.76, right=0.97, top=0.94, bottom=0.13)

ax0  = fig.add_subplot(gs_left[0, 0])
axs  = [ax0]
for r in range(3):
    for c in range(3):
        if r == 0 and c == 0:
            continue
        axs.append(fig.add_subplot(gs_left[r, c], sharex=ax0, sharey=ax0))

ax_sc = fig.add_subplot(gs_right[:, 0])

# fill the 9 J panels
for idx, (ax, rows) in enumerate(zip(axs, np.array_split(np.arange(N), 9))):
    r, c = divmod(idx, 3)
    grp = fits.iloc[rows]

    for s in grp.itertuples():
        g = curves[s.sample]
        ax.plot(g['V_pre_V'], g['minus_J_initial_mA_cm2'], 'o',
                color='#555555', ms=0.9, alpha=0.18, zorder=1, rasterized=True)
        # both fits are drawn up to their intersection
        x = s.intersection_V
        y = s.fit1_slope_m1 * x + s.fit1_offset
        ax.plot([s.fit1_from_V, x], [s.fit1_slope_m1 * s.fit1_from_V + s.fit1_offset, y],
                '-', color=COL_S1, lw=0.9, alpha=0.60, zorder=3)
        ax.plot([x, s.fit2_to_V], [y, s.fit2_slope_m2 * s.fit2_to_V + s.fit2_offset],
                '-', color=COL_S2, lw=0.9, alpha=0.60, zorder=3)
        ax.plot(x, y, 'D', color=COL_S2, ms=3.5, mec='k', mew=0.3, alpha=0.80, zorder=5)

    ax.axvline(0, color='0.82', lw=0.5, zorder=0)

    vt_lo, vt_hi = 1e3 * grp['V_IF_V'].min(), 1e3 * grp['V_IF_V'].max()
    ax.text(0.04, 0.97,
            f'$V_{{\\rm IF}}$: {vt_lo:.0f}–{vt_hi:.0f} mV  (n={len(grp)})',
            transform=ax.transAxes, fontsize=fs - 3, va='top', color='0.35')

    sns.despine(ax=ax)
    if c > 0:
        plt.setp(ax.get_yticklabels(), visible=False)
    if r < 2:
        plt.setp(ax.get_xticklabels(), visible=False)

ax0.set_xlim(j_initial['V_pre_V'].min() - 0.05, 1.65)
ax0.set_ylim(np.percentile(j_initial['minus_J_initial_mA_cm2'], [0.5, 99.5]))

_leg_handles = [
    Line2D([0], [0], color=COL_S1, lw=1.2, label=r'$m_1$'),
    Line2D([0], [0], color=COL_S2, lw=1.2, label=r'$m_2$'),
    Line2D([0], [0], marker='D', color=COL_S2, ms=4, mec='k', mew=0.4,
           linestyle='None', label=r'Intersection $V_{\rm pre}$'),
]
axs[3].legend(handles=_leg_handles, fontsize=fs - 3, loc='upper right',
              bbox_to_anchor=(0.98, 0.88),
              frameon=True, framealpha=0.9, edgecolor='0.75',
              handlelength=1.0, handletextpad=0.4)

for c in range(3):
    axs[6 + c].set_xlabel(r'$V_{\rm pre}$ (V)', fontsize=fs)
for r in range(3):
    axs[r * 3].set_ylabel(r'$-J_{\rm initial}$ (mA cm$^{-2}$)', fontsize=fs)

# caption letter a — top-left of 3×3 group
ax0.text(-0.08, 1.04, 'a', transform=ax0.transAxes,
         fontsize=fs_caption, fontweight='bold', va='bottom', ha='left')

# scatter panel
v_pw_arr = 1e3 * intersections['intersection_V']
v_if_arr = 1e3 * intersections['V_IF_V']
delta_arr = v_pw_arr - v_if_arr
log_ratio = np.log10(np.abs(intersections['slope_ratio']))

sc = ax_sc.scatter(v_if_arr, v_pw_arr, c=log_ratio,
                   cmap='PiYG', vmin=0, vmax=1,
                   s=22, alpha=0.85, linewidths=0.3, edgecolors='0.4', zorder=3)

# 1:1 line and ±100 mV bands
edge = 25
v_line = [min(v_if_arr.min(), v_pw_arr.min()) - edge,
          max(v_if_arr.max(), v_pw_arr.max()) + edge]
ax_sc.plot(v_line, v_line, 'k--', lw=0.9, zorder=2)
ax_sc.plot(v_line, [v + 100 for v in v_line], '--', color='0.65', lw=0.7, zorder=2)
ax_sc.plot(v_line, [v - 100 for v in v_line], '--', color='0.65', lw=0.7, zorder=2)

# caption letter b — top-left of scatter panel
ax_sc.text(-0.20, 1.02, 'b', transform=ax_sc.transAxes,
           fontsize=fs_caption, fontweight='bold', va='bottom', ha='left')

ax_sc.set_xlabel(r'$V_{\rm IF}$ (mV)', fontsize=fs)
ax_sc.set_ylabel(r'Intersection $V_{\rm pre}$ (mV)', fontsize=fs, labelpad=6)

mae  = float(np.mean(np.abs(delta_arr)))
bias = float(np.mean(delta_arr))
rmse = float(np.sqrt(np.mean(delta_arr**2)))

ax_sc.text(0.06, 0.96,
           f'n = {N}\nMAE  = {mae:.0f} mV\nbias = {bias:+.0f} mV\nRMSE = {rmse:.0f} mV',
           transform=ax_sc.transAxes, fontsize=fs - 2, va='top',
           bbox=dict(boxstyle='round,pad=0.3', fc='white', ec='0.75', lw=0.8))

# inset colorbar — small, inside plot, bottom right
cax = ax_sc.inset_axes([0.50, 0.09, 0.46, 0.042])
cbar = fig.colorbar(sc, cax=cax, orientation='horizontal')
cbar.set_label(r'$m_2/m_1$', fontsize=fs - 1, labelpad=2)
cbar.set_ticks([0, np.log10(3), 1])
cbar.set_ticklabels(['1', '3', '10'])
cbar.ax.tick_params(labelsize=fs - 2)

sns.despine(ax=ax_sc)

save_figure(fig, 'figureS1')
