"""
Figure S2: effect of the precondition time t_pre on the TIC of a reference device (C336 P3).
(a) schematic of the voltage pulse, (b) transients, (c) J_initial versus t_pre.
"""
import cmcrameri.cm as cmc
import matplotlib.pyplot as plt
import numpy as np

from common import fs, fs_caption, load, load_curves, save_figure, set_style

set_style()

transients = load_curves('Figure S2b', ['t_pre_s', 'time_s', 'minus_J_mA_cm2'])
j_initial = load('Figure S2c', 'J_initial', ['t_pre_s', 'minus_J_initial_mA_cm2'])

LABELS = ['0.1 ms', '1 ms', '10 ms', '100 ms', '1 s', '10 s', '100 s']
COLORS = cmc.batlow_r(np.linspace(0.08, 0.92, len(LABELS)))

fig = plt.figure(figsize=(11.0, 6.0), dpi=300)
gs = fig.add_gridspec(2, 2, height_ratios=[0.275, 1.0],
                      hspace=0.55, wspace=0.28,
                      top=0.95, bottom=0.10, left=0.08, right=0.96)
ax_sch = fig.add_subplot(gs[0, :])
ax_t = fig.add_subplot(gs[1, 0])
ax_s = fig.add_subplot(gs[1, 1])

# Top schematic: V_bias pulse (1 V pre, drop to 0 V at t=0)
W = 6.0                            # arbitrary width of the 1 V "hold" region
t_pulse = np.array([-2, 0, 0, W, W, W + 3])
v_pulse = np.array([ 0, 0, 1, 1, 0,     0])
ax_sch.plot(t_pulse, v_pulse, color="k", lw=2.2)

# dimension arrow spanning the 1 V hold (from -t_pre to t=0)
ax_sch.annotate("", xy=(W - 0.05, 0.5), xytext=(0.05, 0.5),
                arrowprops=dict(arrowstyle="<->", color="k", lw=1.2))

# extraction-window label to the right of the falling edge
ax_sch.text(W + 0.35, 0.30, "Transient Ion Current",
            fontsize=fs - 1, ha="left", va="center")

ax_sch.set_xlim(-2.5, W + 3.5)
ax_sch.set_ylim(-0.15, 1.35)
ax_sch.set_yticks([0, 1])
ax_sch.set_yticklabels(["0 V", "1 V"])
ax_sch.set_xticks([0, W])
ax_sch.set_xticklabels([r"$-t_\mathrm{pre}$", r"$t = 0$"])
ax_sch.set_xlabel("Time (s)")
ax_sch.tick_params(axis="y", length=3)
for side in ("top", "right"):
    ax_sch.spines[side].set_visible(False)
ax_sch.text(-0.07, 1.0, 'a', transform=ax_sch.transAxes,
            fontsize=fs_caption, fontweight='bold', va='bottom', ha='right')

# (b) transients, up to the first change of sign
for (t_pre, j0), label, col in zip(j_initial.to_numpy(), LABELS, COLORS):
    g = transients[transients['t_pre_s'] == t_pre]
    ax_t.plot(g['time_s'], g['minus_J_mA_cm2'], color=col, lw=1.35, label=label)
    ax_t.plot(g['time_s'].iloc[0], j0, 'o', ms=7, color=col, markeredgecolor='k',
              markeredgewidth=0.7, zorder=5)

ax_t.set_xscale("log")
ax_t.set_yscale("log")
ax_t.set_xlim(3e-5, 1.0)
ax_t.set_ylim(bottom=1e-3)
ax_t.set_xlabel("Time (s)")
ax_t.set_ylabel(r"$-J$ (mA cm$^{-2}$)")
ax_t.legend(title=r"$t_\mathrm{pre}$", loc="upper right", title_fontsize=fs)
ax_t.text(-0.14, 1.03, 'b', transform=ax_t.transAxes,
          fontsize=fs_caption, fontweight='bold', va='bottom', ha='right')

# (c) J_initial
ax_s.axvspan(0.085, 0.118, color="#ffe066", alpha=0.45, lw=0, zorder=0)
ax_s.plot(j_initial['t_pre_s'], j_initial['minus_J_initial_mA_cm2'], 'o-', color='k', mfc='white', lw=1.75, ms=7)
ax_s.set_xscale("log")
ax_s.set_xlabel("Precondition time (s)")
ax_s.set_ylabel(r"$-J_\mathrm{initial}$ (mA cm$^{-2}$)")
ax_s.text(-0.14, 1.03, 'c', transform=ax_s.transAxes,
          fontsize=fs_caption, fontweight='bold', va='bottom', ha='right')

save_figure(fig, 'figureS2')
