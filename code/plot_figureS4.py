"""
Figure S4: measured J_initial(V_pre) (top) and apparent ionic conductivity (bottom)
for each device type, with the baseline, the peak and V_IF = V_50%.
"""
import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.lines import Line2D

from common import (LINESTYLES, TYPE_COLORS, TYPES, devices, fs, fs_caption, load, load_devices,
                    save_figure, set_style, value)

set_style(linewidth=1.75)

curves = load_devices('S4', ['V_pre_V', 'minus_J_initial_mA_cm2', 'minus_J_initial_smoothed_mA_cm2', 'sigma_app_nS_cm'])
markers = pd.concat([load(f'Figure S4{p}', 'Markers', [
    'device', 'sigma_baseline_nS_cm', 'V_peak_V', 'sigma_peak_nS_cm', 'V_IF_V']) for p in 'abcd'])

# Figure
fig = plt.figure(figsize=(11, 6.5), dpi=300)
gs = gridspec.GridSpec(
    2, 4, figure=fig,
    hspace=0.06, wspace=0.10,
    top=0.94, bottom=0.10, left=0.07, right=0.98,
    height_ratios=[1, 1],
)

ax_top = []
ax_bot = []
for ci in range(4):
    at = fig.add_subplot(gs[0, ci],
                         sharex=ax_top[0] if ci > 0 else None,
                         sharey=ax_top[0] if ci > 0 else None)
    ab = fig.add_subplot(gs[1, ci],
                         sharex=at,
                         sharey=ax_bot[0] if ci > 0 else None)
    ax_top.append(at)
    ax_bot.append(ab)

# Plot
for at, ab, dtype, letter in zip(ax_top, ax_bot, TYPES, 'abcd'):
    grp = devices(curves, dtype)
    shades = sns.light_palette(TYPE_COLORS[dtype], n_colors=len(grp) + 2)[2:]

    at.text(0.03, 0.97, letter, transform=at.transAxes,
            fontsize=fs_caption, fontweight='bold', va='top')
    at.text(0.5, 0.98, dtype, transform=at.transAxes,
            fontsize=fs - 2, color='k', va='top', ha='center',
            bbox=dict(facecolor='white', edgecolor='0.7', boxstyle='round,pad=0.3'))

    for d, c, ls in zip(grp, shades, LINESTYLES * 2):
        v = value(markers, d, 'V_IF_V')
        marker = dict(color=c, ms=6, mec='k', mew=0.4)

        V, J_smooth = d['V_pre_V'], d['minus_J_initial_smoothed_mA_cm2']
        at.plot(V, d['minus_J_initial_mA_cm2'], 'o', color=c, ms=2.5, alpha=0.35, zorder=2)
        at.plot(V, J_smooth, ls, color=c, zorder=3)
        at.plot(v, np.interp(v, V, J_smooth), '^', zorder=5, **marker)

        sig = d['sigma_app_nS_cm']
        ab.plot(V, sig, ls, color=c, zorder=3)
        ab.plot(V.min(), value(markers, d, 'sigma_baseline_nS_cm'), 's', zorder=5, **marker)
        ab.plot(value(markers, d, 'V_peak_V'), value(markers, d, 'sigma_peak_nS_cm'), 'o', zorder=5, **marker)
        ab.plot(v, np.interp(v, V, sig), '^', zorder=6, **marker)
        for ax in (at, ab):
            ax.axvline(v, color=c, ls=':', lw=0.9, alpha=0.5, zorder=1)

    at.axhline(0, color='k', lw=0.5)
    at.ticklabel_format(style='plain', axis='y', useOffset=False)
    ab.set_ylim(bottom=0)
    sns.despine(ax=at)
    sns.despine(ax=ab)
    plt.setp(at.get_xticklabels(), visible=False)

# Axis labels
for ax in ax_bot:
    ax.set_xlabel(r'$V_{\mathrm{pre}}$ (V)')
ax_top[0].set_ylabel(r'$-J_{\mathrm{initial}}$ (mA cm$^{-2}$)')
ax_bot[0].set_ylabel(r'$\sigma_{\mathrm{app}}$ (nS cm$^{-1}$)')
for ax in ax_top:
    ax.ticklabel_format(style='plain', useOffset=False)
    ax.yaxis.get_offset_text().set_visible(False)
for ax in ax_top[1:]:
    plt.setp(ax.get_yticklabels(), visible=False)
for ax in ax_bot[1:]:
    plt.setp(ax.get_yticklabels(), visible=False)

ax_top[0].set_xlim(-0.4, 1.55)

# Legend top panel a
leg_top = ax_top[0].legend(
    handles=[Line2D([], [], marker='^', color='0.4', ms=6, mec='k', mew=0.4,
                    ls=':', lw=0.9, label=r'$V_{\mathrm{IF}}$')],
    frameon=True, fancybox=False, edgecolor='0.7', borderpad=0.4,
    loc='upper left', bbox_to_anchor=(0.0, 0.82),
    handletextpad=0.3, fontsize=fs - 2,
)
leg_top.get_frame().set_linewidth(1.25)

# Legend bottom panel a
leg_handles = [
    Line2D([], [], marker='s', color='0.4', ms=6, mec='k', mew=0.4, ls='',
           label=r'$\sigma_{\mathrm{baseline}}$'),
    Line2D([], [], marker='o', color='0.4', ms=6, mec='k', mew=0.4, ls='',
           label=r'$\sigma_{\mathrm{peak}}$'),
    Line2D([], [], marker='^', color='0.4', ms=6, mec='k', mew=0.4, ls=':',
           lw=0.9, label=r'$V_{\mathrm{IF}}$'),
]
leg = ax_bot[0].legend(handles=leg_handles, frameon=True, fancybox=False,
                        edgecolor='0.7', borderpad=0.4, loc='upper left',
                        bbox_to_anchor=(0.0, 0.98),
                        handletextpad=0.3, fontsize=fs - 2)
leg.get_frame().set_linewidth(1.25)

save_figure(fig, 'figureS4')
