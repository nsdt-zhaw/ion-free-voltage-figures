"""
Figure 1: simulated TIC and pulsed JV.
(a) pulsed JV, (b) TIC transients, (c) potential profile,
(d) potential drop across the perovskite, (e) apparent ionic conductivity.
"""
import cmcrameri.cm as cmc
import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from matplotlib.colors import Normalize
from matplotlib.lines import Line2D

from common import fs, fs_caption, load, load_curves, load_wide, save_figure, set_style

set_style()

D_PSK_NM = 500          # perovskite thickness
D_TL_NM = 50            # transport-layer thickness in panel c
V_BI = 1.2              # V
SIGMA_ION = 6.408e-10   # S/cm, ionic conductivity set in the simulation

pulsed = load_wide('Figure 1a', 'Pulsed JV: J (mA cm-2) for V_pre (V) =', ['V_pre_V', 'V_V', 'J_mA_cm2'])
v_oc = load('Figure 1a', 'Open-circuit voltage (markers)', ['V_pre_V', 'V_OC_V'])
jv = load('Figure 1a', 'J (mA cm-2)', ['V_V', 'ion_free', 'steady_state'])
transients = load_curves('Figure 1b', ['V_pre_V', 'time_s', 'minus_J_mA_cm2'])
j_initial = load('Figure 1b', 'J_initial (markers)', ['V_pre_V', 'time_s', 'minus_J_initial_mA_cm2'])
profile = load('Figure 1c', 'Potential profile', ['position_nm', 'potential_V'])
potential_drop = load_wide('Figure 1d', 'Potential drop (V) for d_TL (nm) =', ['d_TL_nm', 'V_pre_V', 'dphi_PSK_V'])
sigma = load_curves('Figure 1e', ['d_TL_nm', 'V_pre_V', 'sigma_app_S_cm'])
v_if = load('Figure 1e', 'V_IF and V_50% (markers)', ['d_TL_nm', 'V_IF_V', 'V_50_V'])

cmap_v = cmc.navia
norm_v = Normalize(vmin=0.4, vmax=1.3)      # V_pre
cmap_d = cmc.batlow_r
norm_d = Normalize(vmin=0, vmax=50)         # d_TL

# Figure layout — 2×3-ish with nested GridSpecs
fig = plt.figure(figsize=(11, 6.5), dpi=300)
gs_outer = gridspec.GridSpec(2, 1, figure=fig, hspace=0.32,
                             top=0.96, bottom=0.06, left=0.07, right=0.93)

# Top row: left group (a,b) and right group (c) with gap
gs_top = gridspec.GridSpecFromSubplotSpec(
    1, 3, subplot_spec=gs_outer[0],
    wspace=0.0, width_ratios=[2, 0.65, 1.2])

gs_top_left = gridspec.GridSpecFromSubplotSpec(
    1, 2, subplot_spec=gs_top[0], wspace=0.35)

ax_a = fig.add_subplot(gs_top_left[0])
ax_b = fig.add_subplot(gs_top_left[1])
ax_c = fig.add_subplot(gs_top[2])

# Bottom row: d | e (sigma) — only 2 panels now
gs_bot = gridspec.GridSpecFromSubplotSpec(
    1, 2, subplot_spec=gs_outer[1],
    wspace=0.20, width_ratios=[1, 1.25])

ax_d = fig.add_subplot(gs_bot[0])
ax_e = fig.add_subplot(gs_bot[1])

# Manually place colorbars with identical width
CB_WIDTH = 0.012
CB_GAP   = 0.008

pos_b = ax_b.get_position()
ax_cbv = fig.add_axes([pos_b.x1 + CB_GAP, pos_b.y0, CB_WIDTH, pos_b.height])

pos_e = ax_e.get_position()
ax_cbd = fig.add_axes([pos_e.x1 + CB_GAP, pos_e.y0, CB_WIDTH, pos_e.height])

# (a) SaP JV curves — d_TL ≈ 20 nm, coloured by V_pre
ax_a.text(0.03, 0.97, 'a', transform=ax_a.transAxes,
          fontsize=fs_caption, fontweight='bold', va='top')

for v, g in pulsed.groupby('V_pre_V'):
    ax_a.plot(g['V_V'], g['J_mA_cm2'], '-', color=cmap_v(norm_v(v)), alpha=0.85)
for v, voc in v_oc.to_numpy():
    ax_a.plot(voc, 0, 'o', color=cmap_v(norm_v(v)), ms=4, mec='k', mew=0.3, zorder=5)

ax_a.plot(jv['V_V'], jv['ion_free'], '--', color='red', lw=1.9, label='Ion-free')
ax_a.plot(jv['V_V'], jv['steady_state'], '-', color='k', lw=1.9, label='SS')

# V_IF: crossing of the ion-free and steady-state curves
V_nf_a, J_nf_a = jv['V_V'].to_numpy(), jv['ion_free'].to_numpy()
diff_jv = jv['steady_state'].to_numpy() - J_nf_a
sc = np.where(np.diff(np.sign(diff_jv)))[0]
if len(sc) > 0:
    i0 = sc[0]
    v_cross = V_nf_a[i0] - diff_jv[i0] * (V_nf_a[i0+1] - V_nf_a[i0]) / (diff_jv[i0+1] - diff_jv[i0])
    j_cross = np.interp(v_cross, V_nf_a, J_nf_a)
    ax_a.plot([v_cross, v_cross], [-25, j_cross], 'k--', lw=1.0, zorder=4,
              clip_on=True)
    ax_a.plot(v_cross, j_cross, 'ko', ms=4, zorder=6)
    ax_a.text(v_cross + 0.02, 0.03, r'$V_{\mathrm{IF}}$', fontsize=fs - 1,
              color='k', ha='left', va='bottom', transform=ax_a.get_xaxis_transform())

ax_a.axhline(0, color='k', lw=0.5)
ax_a.legend(fontsize=fs - 2, frameon=True, fancybox=False, edgecolor='0.7',
            loc='upper left', bbox_to_anchor=(0.0, 0.72))
ax_a.set_xlabel(r'$V$ (V)')
ax_a.set_ylabel(r'$J$ (mA cm$^{-2}$)')
ax_a.set_xlim(pulsed['V_V'].min(), pulsed['V_V'].max())
ax_a.set_ylim(-25, 7.5)
sns.despine(ax=ax_a)

# (b) TIC transients |J(t)| — d_TL ≈ 20 nm, coloured by V_pre
ax_b.text(0.03, 0.97, 'b', transform=ax_b.transAxes,
          fontsize=fs_caption, fontweight='bold', va='top')

for v, g in transients.groupby('V_pre_V'):
    ax_b.loglog(g['time_s'], g['minus_J_mA_cm2'], '-', color=cmap_v(norm_v(v)), alpha=0.85)
for v, t, j in j_initial.to_numpy():
    ax_b.plot(t, j, 'o', color=cmap_v(norm_v(v)), ms=3.5, mec='k', mew=0.3, zorder=5)
ax_b.text(j_initial['time_s'][0] * 1.5, 1.25e-3, r'$J_{\mathrm{initial}}$',
          fontsize=fs - 1, color='k', ha='left', va='top')

ax_b.set_xlabel('Time (s)')
ax_b.set_ylabel(r'$-J$ (mA cm$^{-2}$)')
ax_b.set_xlim(7e-6, 1e-1)
ax_b.set_ylim(1e-4, 3e-2)
sns.despine(ax=ax_b)

# V_pre colorbar
sm_v = plt.cm.ScalarMappable(cmap=cmap_v, norm=norm_v)
sm_v.set_array([])
fig.colorbar(sm_v, cax=ax_cbv).set_label(r'$V_{\mathrm{pre}}$ (V)')

# (c) Electrostatic potential — ion-free, V = 0.4 V, d_TL = 50 nm
ax_c.text(0.03, 0.97, 'c', transform=ax_c.transAxes,
          fontsize=fs_caption, fontweight='bold', va='top',
          bbox=dict(facecolor='white', edgecolor='none', pad=1.5),
          zorder=20)

sx = profile['position_nm'].to_numpy()
sp = profile['potential_V'].to_numpy()
d_TL = D_TL_NM
x_etl_r = d_TL
x_psk_r = d_TL + D_PSK_NM

ax_c.plot(sx, sp, 'k-', lw=2)

ax_c.axvspan(sx[0] - 5, x_etl_r, alpha=0.18, color='0.5')
ax_c.axvspan(x_psk_r, sx[-1] + 5, alpha=0.18, color='0.5')
for xb in [x_etl_r, x_psk_r]:
    ax_c.axvline(xb, color='0.6', ls=':', lw=0.8)

y_bot = sp.min() - 0.06
ax_c.text(d_TL / 2, y_bot, 'HTL', ha='center', fontsize=fs - 1, color='0.3')
ax_c.text(d_TL + D_PSK_NM / 2, y_bot, 'Perovskite', ha='center',
          fontsize=fs - 1, color='0.3')
ax_c.text(d_TL + D_PSK_NM + d_TL / 2, y_bot, 'ETL', ha='center',
          fontsize=fs - 1, color='0.3')

m_etl = sx <= x_etl_r
m_psk = (sx >= x_etl_r) & (sx <= x_psk_r)
m_htl = sx >= x_psk_r
pe_l, pe_r = sp[m_etl][0], sp[m_etl][-1]
pp_l, pp_r = sp[m_psk][0], sp[m_psk][-1]
ph_l, ph_r = sp[m_htl][0], sp[m_htl][-1]

# Horizontal d_TL dimension arrows (ETL and HTL)
y_dtl = -0.2
pad = 8
ax_c.annotate('', xy=(x_etl_r + pad, y_dtl), xytext=(-pad, y_dtl),
              arrowprops=dict(arrowstyle='<->', color='k', lw=1.2))
ax_c.text(x_etl_r / 2, y_dtl + 0.02, r'$d_{\mathrm{HTL}}$',
          fontsize=fs - 1, color='k', ha='center', va='bottom')

y_dtl_htl = -0.6
ax_c.annotate('', xy=(sx[-1] + pad, y_dtl_htl), xytext=(x_psk_r - pad, y_dtl_htl),
              arrowprops=dict(arrowstyle='<->', color='k', lw=1.2))
ax_c.text(x_psk_r + d_TL / 2, y_dtl_htl + 0.02, r'$d_{\mathrm{ETL}}$',
          fontsize=fs - 1, color='k', ha='center', va='bottom')

# Horizontal guide lines at key potential levels
for yh in [pe_l, pe_r, pp_r, ph_r]:
    ax_c.axhline(yh, color='0.75', ls='--', lw=0.6, zorder=0)

# φ_ETL arrow
xa = x_etl_r + 15
ax_c.annotate('', xy=(xa, pe_r), xytext=(xa, pe_l),
              arrowprops=dict(arrowstyle='<->', color='k', lw=1.5))
ax_c.text(xa + 8, (pe_l + pe_r) / 2, r'$\Delta\phi_{\mathrm{HTL}}$',
          fontsize=fs - 1, color='k', ha='left', va='center')

# φ_PSK arrow
xa = d_TL + D_PSK_NM * 0.50
ax_c.annotate('', xy=(xa, pp_r), xytext=(xa, pp_l),
              arrowprops=dict(arrowstyle='<->', color='k', lw=1.5))
ax_c.text(xa + 12, (pp_l + pp_r) / 2 - 0.04, r'$\Delta\phi_{\mathrm{PSK}}$',
          fontsize=fs - 1, color='k', ha='left', va='center')

# φ_HTL arrow
xa = x_psk_r - 15
ax_c.annotate('', xy=(xa, ph_r), xytext=(xa, ph_l),
              arrowprops=dict(arrowstyle='<->', color='k', lw=1.5))
ax_c.text(xa - 8, (ph_l + ph_r) / 2, r'$\Delta\phi_{\mathrm{ETL}}$',
          fontsize=fs - 1, color='k', ha='right', va='center')

# V_BI - V arrow
xa = sx[-1] + 15
ax_c.annotate('', xy=(xa, ph_r), xytext=(xa, pe_l),
              arrowprops=dict(arrowstyle='<->', color='k', lw=1.5))
ax_c.text(xa + 8, (pe_l + ph_r) / 2,
          r'$V_{\mathrm{BI}} - V$', fontsize=fs - 1, color='k',
          ha='left', va='center')

ax_c.set_xlabel('Position (nm)')
ax_c.set_ylabel(r'Electrostatic potential $\phi$ (V)')
ax_c.set_xlim(-15, sx[-1] + 55)
ax_c.set_ylim(sp.min() - 0.12, sp.max() + 0.05)
sns.despine(ax=ax_c)

# (d) |φ_TL|/V_BI  vs  V_pre — all d_TL
ax_d.text(0.03, 0.97, 'd', transform=ax_d.transAxes,
          fontsize=fs_caption, fontweight='bold', va='top')

curves = {d: g for d, g in potential_drop.groupby('d_TL_nm')}
for d, g in curves.items():
    ax_d.plot(g['V_pre_V'], g['dphi_PSK_V'], '-', color=cmap_d(norm_d(d)), alpha=0.8)


def mark(ax, curves, column, y, marker, color):
    """Mark the V_IF or V_50% of each curve and join the markers."""
    pts = [(v, np.interp(v, curves[d]['V_pre_V'], curves[d][y]))
           for d, v in v_if[['d_TL_nm', column]].dropna().to_numpy()]
    for p in pts:
        ax.plot(*p, marker, color=color, ms=4, mec='k', mew=0.3, zorder=10)
    ax.plot(*np.array(sorted(pts)).T, '--', color=color, lw=1.2, zorder=6)

mark(ax_d, curves, 'V_IF_V', 'dphi_PSK_V', 'D', 'red')

d_min, d_max = min(curves), max(curves)
thin, thick = curves[d_min], curves[d_max]

# d_TL sweep arrow at V_pre = 0.7
x_arr_d = 0.7
y_lo = np.interp(x_arr_d, thin['V_pre_V'], thin['dphi_PSK_V'])
y_hi = np.interp(x_arr_d, thick['V_pre_V'], thick['dphi_PSK_V'])
ax_d.annotate('', xy=(x_arr_d, y_hi - 0.08), xytext=(x_arr_d, y_lo + 0.08),
              arrowprops=dict(arrowstyle='->', color='k', lw=1.5))
ax_d.text(x_arr_d, y_lo + 0.12,
          rf'$d_{{\mathrm{{TL}}}}$: {d_min:.0f}–{d_max:.0f} nm',
          fontsize=fs - 2, color='k', ha='center', va='bottom')

# Linear fit on thickest TL (0.4–0.8 V), extrapolated to end of plot
fit = thick[thick['V_pre_V'].between(0.4, 0.8)]
coeffs = np.polyfit(fit['V_pre_V'], fit['dphi_PSK_V'], 1)
v_extrap = np.linspace(0.4, thick['V_pre_V'].max(), 200)
ax_d.plot(v_extrap, np.polyval(coeffs, v_extrap), '--', color=cmap_d(norm_d(d_max)), lw=1.0)

ax_d.axvline(V_BI, color='k', ls='--', lw=1.0)
ax_d.text(V_BI - 0.02, 0.1, r'$V_{\mathrm{BI}}$', fontsize=fs - 1, color='k',
          ha='right', va='bottom')

ax_d.legend(handles=[
    Line2D([], [], marker='D', color='red', ms=5, mec='k', mew=0.3,
           ls='--', lw=1.2, label=r'$V_{\mathrm{IF}}$'),
], frameon=True, fancybox=False, edgecolor='0.7', fontsize=fs - 2)

ax_d.set_xlabel(r'$V_{\mathrm{pre}}$ (V)')
ax_d.set_ylabel(r'$\Delta\phi_{\mathrm{PSK}}$ (V)')
ax_d.set_xlim(thick['V_pre_V'].min(), thick['V_pre_V'].max())
ax_d.set_ylim(0, V_BI)
sns.despine(ax=ax_d)

# (e) σ_app(V_pre) — all d_TL + TL-free, with V_min,Q and V_50%
ax_e.text(0.03, 0.97, 'e', transform=ax_e.transAxes,
          fontsize=fs_caption, fontweight='bold', va='top')

curves = {d: g for d, g in sigma.groupby('d_TL_nm')}       # d_TL = 0: device without TLs
for d, g in curves.items():
    ax_e.plot(g['V_pre_V'], g['sigma_app_S_cm'], '-', color=cmap_d(norm_d(d)), lw=2.0 if d == 0 else None,
              zorder=2.1 if d == 0 else 2)

ax_e.axhline(SIGMA_ION, color='k', ls='--', lw=1.2)
ax_e.text(0.42, SIGMA_ION * 1.04, r'$\sigma_{\mathrm{ion}}$',
          fontsize=fs - 1, va='bottom', ha='left')
ax_e.axvline(V_BI, color='k', ls='--', lw=1.0)
ax_e.text(V_BI - 0.02, 0.03, r'$V_{\mathrm{BI}}$', fontsize=fs - 1, color='k',
          ha='right', va='bottom', transform=ax_e.get_xaxis_transform())

mark(ax_e, curves, 'V_IF_V', 'sigma_app_S_cm', 'D', 'red')
mark(ax_e, curves, 'V_50_V', 'sigma_app_S_cm', 'o', 'dodgerblue')

leg1 = ax_e.legend(handles=[
    Line2D([], [], marker='D', color='red', ms=5, mec='k', mew=0.3,
           ls='--', lw=1.2, label=r'$V_{\mathrm{IF}}$'),
    Line2D([], [], marker='o', color='dodgerblue', ms=5, mec='k', mew=0.3,
           ls='--', lw=1.2, label=r'$V_{50\%}$'),
], frameon=True, fancybox=False, edgecolor='0.7', fontsize=fs - 2,
   loc='upper center')
ax_e.add_artist(leg1)
ax_e.legend(handles=[
    Line2D([], [], ls='-', color=cmap_d(norm_d(0)), lw=2.0,
           label='TL-free'),
], frameon=True, fancybox=False, edgecolor='0.7', fontsize=fs - 2,
   loc='upper left', bbox_to_anchor=(0.0, 0.70))

ax_e.set_xlabel(r'$V_{\mathrm{pre}}$ (V)')
ax_e.set_ylabel(r'$\sigma_{\mathrm{app}} = \frac{\mathrm{d}|J_{\mathrm{initial}}|}{\mathrm{d}V_{\mathrm{pre}}} \cdot d_{\mathrm{PSK}}$ (S cm$^{-1}$)')
ax_e.set_xlim(0.4, 1.3)
ax_e.set_ylim(1e-10, 1.3 * SIGMA_ION)
sns.despine(ax=ax_e)

# d_TL colorbar
sm_d = plt.cm.ScalarMappable(cmap=cmap_d, norm=norm_d)
sm_d.set_array([])
fig.colorbar(sm_d, cax=ax_cbd).set_label(r'$d_{\mathrm{TL}}$ (nm)')

save_figure(fig, 'figure1', bbox_inches='tight')
