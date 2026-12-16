"""
Figure S5: V_IF from the intersection of two linear fits to the measured
J_initial(V_pre), for one device of each type, compared with V_50%.
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.lines import Line2D

from common import TYPES, fs, fs_caption, load, load_devices, save_figure, set_style

set_style()

COL_S1, COL_S2, COL_V50 = '#5b8db8', '#e07b39', '#2d6a9f'

j_initial = load_devices('S5', ['V_pre_V', 'minus_J_initial_mA_cm2', 'minus_J_initial_smoothed_mA_cm2'])
fits = pd.concat([load(f'Figure S5{p}', 'Linear fits', [
    'device', 'fit1_from_V', 'fit1_to_V', 'fit2_from_V', 'fit2_to_V', 'fit1_slope_m1', 'fit1_offset',
    'fit2_slope_m2', 'fit2_offset', 'intersection_V', 'V_50_V']).assign(device_type=t) for p, t in zip('abcd', TYPES)])

fig, axs = plt.subplots(2, 2, figsize=(11.0, 7.5), dpi=300,
                        gridspec_kw=dict(wspace=0.28, hspace=0.38, left=0.09, right=0.97,
                                         top=0.90, bottom=0.10))

for idx, (ax, f) in enumerate(zip(axs.flat, fits.itertuples())):
    d = j_initial[j_initial['device'] == f.device]
    ax.plot(d['V_pre_V'], d['minus_J_initial_mA_cm2'], 'o', color='k', ms=2.5, alpha=0.55,
            zorder=2, rasterized=True)

    for x1, x2, slope, offset, col in [
            (f.fit1_from_V, f.fit1_to_V, f.fit1_slope_m1, f.fit1_offset, COL_S1),
            (f.fit2_from_V, f.fit2_to_V, f.fit2_slope_m2, f.fit2_offset, COL_S2)]:
        ax.plot([x1, x2], [slope * x1 + offset, slope * x2 + offset], '-', color=col, lw=1.2, zorder=4)
    x = f.intersection_V
    ax.axvline(x, color=COL_S2, ls=':', lw=0.9, alpha=0.7, zorder=3)
    ax.plot(x, f.fit1_slope_m1 * x + f.fit1_offset, 'D', color=COL_S2, ms=6, mec='k', mew=0.4, zorder=6)

    ax.axvline(f.V_50_V, color=COL_V50, ls='--', lw=0.9, alpha=0.7, zorder=3)
    ax.plot(f.V_50_V, np.interp(f.V_50_V, d['V_pre_V'], d['minus_J_initial_smoothed_mA_cm2']),
            '^', color=COL_V50, ms=5, mec='k', mew=0.4, zorder=6)

    ax.text(-0.10, 1.04, 'abcd'[idx], transform=ax.transAxes,
            fontsize=fs_caption, fontweight='bold', va='bottom', ha='left')
    ax.set_title(f.device_type, fontsize=fs - 1, pad=4)
    ax.text(0.03, 0.97, f.device, transform=ax.transAxes, fontsize=fs - 3, va='top', color='0.5')
    if idx >= 2:
        ax.set_xlabel(r'$V_{\rm pre}$ (V)')
    if idx % 2 == 0:
        ax.set_ylabel(r'$-J_{\rm initial}$ (mA cm$^{-2}$)')
    sns.despine(ax=ax)

leg = axs[0, 0].legend(handles=[
    Line2D([], [], color=COL_S1, lw=1.35, label=r'$m_1$'),
    Line2D([], [], color=COL_S2, lw=1.35, label=r'$m_2$'),
    Line2D([], [], marker='D', color=COL_S2, ms=5, mec='k', mew=0.4, ls='None', label=r'Intersection $V_{\rm pre}$'),
    Line2D([], [], marker='^', color=COL_V50, ms=5, mec='k', mew=0.4, ls='--', lw=0.9, label=r'$V_{50\%}$'),
], loc='upper left', bbox_to_anchor=(0.0, 0.88), ncol=2, frameon=True, fancybox=False, edgecolor='0.7',
    fontsize=fs - 2, handlelength=2.0, columnspacing=0.9)
leg.get_frame().set_linewidth(1.25)

save_figure(fig, 'figureS5')

