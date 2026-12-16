"""
Figure S3: TIC of a reference device (C336 P2) for forward and reverse V_pre sweeps.
(a) transients, (b) J_initial versus V_pre.
"""
import cmcrameri.cm as cmc
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter

from common import fs_caption, load, load_curves, save_figure, set_style

set_style()

transients = load_curves('Figure S3a', ['V_pre_V', 'time_s', 'minus_J_mA_cm2'])

fig, (ax, ax2) = plt.subplots(1, 2, figsize=(11.0, 5.0), dpi=300)

# Panel a: TIC transient, colored by V_pre
norm = mpl.colors.Normalize(vmin=-0.4, vmax=1.5)
cmap = cmc.navia
for (title, v_pre), g in transients.groupby(['title', 'V_pre_V'], sort=False):
    ax.plot(g['time_s'], g['minus_J_mA_cm2'], color=cmap(norm(v_pre)), lw=1.1,
            ls='-' if title.startswith('Forward') else '--', alpha=0.9)

ax.set_xscale("log")
ax.set_yscale("symlog", linthresh=1e-3, linscale=0.1)
ax.set_xlim(transients.loc[transients['time_s'] > 0, 'time_s'].min(), 3e-1)
ax.set_xlabel("Time (s)")
ax.set_ylabel(r"$-J$ (mA cm$^{-2}$)")

# grey y=0 line (matches panel b) and hide the "0" tick label so it doesn't
# clash with ±1e-3 in the compressed linear stripe
ax.axhline(0, color="#9a9a9a", lw=0.8, zorder=5)

def _symlog_fmt(v, _pos):
    if abs(v) < 1e-12:
        return ""
    a = abs(v)
    exp = np.log10(a)
    if abs(exp - round(exp)) < 1e-6:
        return rf"$-10^{{{int(round(exp))}}}$" if v < 0 else rf"$10^{{{int(round(exp))}}}$"
    return f"{v:g}"
ax.yaxis.set_major_formatter(FuncFormatter(_symlog_fmt))

sm = mpl.cm.ScalarMappable(norm=norm, cmap=cmap)
sm.set_array([])
cbar = fig.colorbar(sm, ax=ax, pad=0.015)
cbar.set_label(r"$V_\mathrm{pre}$ (V)")

style_handles = [Line2D([0], [0], color="#333333", lw=1.6, ls="-",  label="Forward"),
                 Line2D([0], [0], color="#333333", lw=1.6, ls="--", label="Reverse")]
ax.legend(handles=style_handles, loc="lower right")
ax.text(-0.14, 1.03, 'a', transform=ax.transAxes,
        fontsize=fs_caption, fontweight='bold', va='bottom', ha='right')

# Panel b: -J_initial vs V_pre
for sweep, ls, marker, mfc in [('Forward', '-', 'o', 'k'), ('Reverse', '--', 's', 'white')]:
    g = load('Figure S3b', sweep, ['V_pre_V', 'minus_J_initial_mA_cm2'])
    ax2.plot(g['V_pre_V'], g['minus_J_initial_mA_cm2'], color='k', marker=marker, mfc=mfc, ls=ls,
             lw=1.75, ms=6, label=sweep)

ax2.axhline(0, color="#9a9a9a", lw=0.8, zorder=0)
ax2.set_xlabel(r"$V_\mathrm{pre}$ (V)")
ax2.set_ylabel(r"$-J_\mathrm{initial}$ (mA cm$^{-2}$)")
ax2.legend()
ax2.text(-0.20, 1.03, 'b', transform=ax2.transAxes,
         fontsize=fs_caption, fontweight='bold', va='bottom', ha='right')

plt.tight_layout()
save_figure(fig, 'figureS3')
