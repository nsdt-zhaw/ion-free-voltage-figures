"""
Figure 3: measured J_initial(V_pre) for each device type (a-d) and V_IF of all devices (e).
Points: measured. Lines: smoothed (Savitzky-Golay).
"""
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.lines import Line2D

from common import (LINESTYLES, TYPE_COLORS, TYPES, box_with_points, devices, fs, fs_caption,
                    load, load_devices, save_figure, set_style, value)

set_style(linewidth=1.75)

j_initial = load_devices('3', ['V_pre_V', 'minus_J_initial_mA_cm2', 'minus_J_initial_smoothed_mA_cm2'])
v_if = pd.concat([load('Figure 3e', t, ['device', 'V_IF_V']).assign(device_type=t) for t in TYPES])

# Figure layout
fig = plt.figure(figsize=(11, 6.5), dpi=300)
gs_outer = gridspec.GridSpec(1, 2, figure=fig, width_ratios=[2, 1],
                             wspace=0.19, top=0.96, bottom=0.09,
                             left=0.07, right=0.97)

gs_left = gridspec.GridSpecFromSubplotSpec(
    2, 2, subplot_spec=gs_outer[0], wspace=0.08, hspace=0.15)

axs = []
for i in range(4):
    r, c = divmod(i, 2)
    sharex = axs[0] if i > 0 else None
    sharey = axs[0] if i > 0 else None
    axs.append(fig.add_subplot(gs_left[r, c], sharex=sharex, sharey=sharey))
ax_e = fig.add_subplot(gs_outer[1])

# Panels a-d: J_initial(V_pre)
for i, dtype in enumerate(TYPES):
    ax = axs[i]
    grp = devices(j_initial, dtype)
    shades = sns.light_palette(TYPE_COLORS[dtype], n_colors=len(grp) + 2)[2:]

    ax.text(0.03, 0.97, 'abcd'[i], transform=ax.transAxes,
            fontsize=fs_caption, fontweight='bold', va='top')
    ax.text(0.5, 0.97, dtype, transform=ax.transAxes,
            fontsize=fs - 2, color='k', va='top', ha='center',
            bbox=dict(facecolor='white', edgecolor='0.7',
                      boxstyle='round,pad=0.3'))

    for d, col, ls in zip(grp, shades, LINESTYLES * 2):
        V, J_smooth = d['V_pre_V'], d['minus_J_initial_smoothed_mA_cm2']
        ax.plot(V, d['minus_J_initial_mA_cm2'], 'o', color=col, ms=2.5, alpha=0.35, zorder=2)
        ax.plot(V, J_smooth, ls, color=col, lw=1.6, zorder=3)
        v = value(v_if, d, 'V_IF_V')
        ax.axvline(v, color=col, ls=':', lw=0.9, alpha=0.7, zorder=1)
        ax.plot(v, np.interp(v, V, J_smooth), '^', color=col, ms=6, mec='k', mew=0.4, zorder=5)

    ax.axhline(0, color='k', lw=0.5)
    sns.despine(ax=ax)

# Single V_IF legend on panel a
axs[0].legend(handles=[
    Line2D([], [], marker='^', color='0.4', ls='', ms=7, mec='k', mew=0.4,
           label=r'$V_{\mathrm{IF}}$'),
], loc='upper left', bbox_to_anchor=(0.0, 0.88), frameon=True,
   fancybox=False, edgecolor='0.85', fontsize=fs - 2)

# Only outer labels
for i in [0, 2]:
    axs[i].set_ylabel(r'$-J_{\mathrm{initial}}$ (mA cm$^{-2}$)')
for i in [2, 3]:
    axs[i].set_xlabel(r'$V_{\mathrm{pre}}$ (V)')
for i in [0, 1]:
    plt.setp(axs[i].get_xticklabels(), visible=False)
for i in [1, 3]:
    plt.setp(axs[i].get_yticklabels(), visible=False)

for set_lim, x, pad in [(axs[0].set_xlim, j_initial['V_pre_V'], 0.02),
                        (axs[0].set_ylim, j_initial['minus_J_initial_mA_cm2'], 0.05)]:
    margin = pad * (x.max() - x.min())
    set_lim(x.min() - margin, x.max() + margin)

# Panel e: V_IF statistics
ax_e.text(0.03, 0.97, 'e', transform=ax_e.transAxes,
          fontsize=fs_caption, fontweight='bold', va='top')

box_with_points(ax_e, {t: 1e3 * v_if.loc[v_if['device_type'] == t, 'V_IF_V'] for t in TYPES})
ax_e.set_ylabel(r'$V_{\mathrm{IF}}$ (mV)')

# Legend for panel e symbols
ax_e.legend(handles=[
    Line2D([], [], marker='D', color='white', ls='', ms=7, mec='0.4', mew=1.4,
           label='mean'),
], loc='upper right', fontsize=fs - 3, frameon=True, fancybox=False,
   edgecolor='0.85')

# Device-stack schematic (bottom-left of panel e)
ax_stack = ax_e.inset_axes([0.03, 0.03, 0.42, 0.42])
ax_stack.set_xlim(0, 1)
ax_stack.set_xticks([]); ax_stack.set_yticks([])
for sp in ax_stack.spines.values():
    sp.set_edgecolor('0.7')
    sp.set_linewidth(0.8)
ax_stack.set_facecolor('white')

# bottom → top  (name, colour, thickness)
STACK = [
    ('ITO', '#b0c4de', 1.0),
    ('SAM', '#d4a373', 0.5),
    ('PSK', '#5a3a48', 1.0),
    ('C60', '#4a5a8a', 1.0),
    ('BCP', '#a3c9a8', 0.5),
    ('Cu',  '#b87333', 1.0),
]
X0, W = 0.10, 0.35
LABEL_X = X0 + W + 0.08
y = 0.0
for name, col, h in STACK:
    ax_stack.add_patch(mpatches.Rectangle(
        (X0, y), W, h,
        facecolor=col, edgecolor='k', linewidth=0.4))
    ax_stack.text(LABEL_X, y + h / 2, name,
                  va='center', ha='left', fontsize=fs - 2)
    y += h
ax_stack.set_ylim(-0.4, y + 0.4)

sns.despine(ax=ax_e)

save_figure(fig, 'figure3')
