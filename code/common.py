"""Shared by all plot scripts: reading Source_Data.xlsx, figure style and saving."""
import functools
import os
import re

import cmcrameri.cm as cmc
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.colors import to_rgba

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FONT = ['Arial', 'Liberation Sans', 'DejaVu Sans']
fs = 13             # font size
fs_caption = 16     # font size of the panel letters

# Device types in the order of the panels, with their colours
TYPES = ['Reference', 'Without SAM', 'Without BCP', 'Without SAM & BCP']
TYPE_COLORS = {t: cmc.batlow_r(p) for t, p in zip(TYPES, np.linspace(0.10, 0.80, len(TYPES)))}
LINESTYLES = ['-', '--', ':', '-.']


@functools.cache
def tables(sheet):
    """All tables of one sheet of Source_Data.xlsx, as {title: table}.

    Tables stand side by side, separated by an empty column, with the title in
    row 3, the column names in row 4 and the data from row 5.
    """
    raw = pd.read_excel(os.path.join(ROOT, 'Source_Data.xlsx'), sheet_name=sheet, header=None)
    titles, names = raw.iloc[2], raw.iloc[3]
    starts = [c for c in raw if pd.notna(titles[c])]
    out = {}
    for start, end in zip(starts, starts[1:] + [raw.shape[1]]):
        cols = [c for c in range(start, end) if pd.notna(names[c])]
        out[titles[start]] = raw.loc[4:, cols].set_axis(names[cols].tolist(), axis=1).dropna(how='all').reset_index(drop=True).infer_objects()
    return out


def load(sheet, title, columns):
    """One table, with new column names."""
    return tables(sheet)[title].set_axis(columns, axis=1)


def load_wide(sheet, title, columns):
    """Table with x in the first column and one column per curve, as a long table (parameter, x, y)."""
    parameter, x, y = columns
    t = tables(sheet)[title]
    t = t.rename(columns={t.columns[0]: x}).melt(id_vars=x, var_name=parameter, value_name=y).dropna()
    return t.astype({parameter: float})


def load_curves(sheet, columns):
    """Tables titled '... = number ...' (one per curve) as one long table with that number in the first column."""
    curves = []
    for title, t in tables(sheet).items():
        number = re.search(r'= (-?[\d.]+(e-?\d+)?)', title)
        if number:
            curves.append(t.set_axis(columns[1:], axis=1).assign(**{columns[0]: float(number[1]), 'title': title}))
    return pd.concat(curves, ignore_index=True)


def load_devices(figure, columns):
    """Curves of all devices in panels a-d, as one long table."""
    curves = []
    for panel, device_type in zip('abcd', TYPES):
        for title, t in tables(f'Figure {figure}{panel}').items():
            if re.fullmatch(r'C\d+ P\d', title):
                curves.append(t.set_axis(columns, axis=1).assign(device_type=device_type, device=title))
    return pd.concat(curves, ignore_index=True)


def devices(df, device_type):
    """One table per device of the given type."""
    return [g for _, g in df[df['device_type'] == device_type].groupby('device', sort=False)]


def value(df, device, column):
    """Value of a column for the device that the table `device` belongs to."""
    return df.loc[df['device'] == device['device'].iloc[0], column].item()


def set_style(linewidth=1.35):
    sns.set_style('ticks')
    sns.set_context('paper', font_scale=1.0, rc={
        'font.size': fs, 'axes.labelsize': fs, 'legend.fontsize': fs, 'axes.titlesize': fs,
        'xtick.labelsize': fs, 'ytick.labelsize': fs, 'axes.linewidth': 1.25,
        'xtick.major.width': 1.75, 'ytick.major.width': 1.75, 'lines.linewidth': linewidth,
        'legend.handlelength': 1.2, 'legend.handletextpad': 0.4})
    plt.rcParams.update({'font.family': FONT, 'pdf.fonttype': 42, 'ps.fonttype': 42})


def box_with_points(ax, groups):
    """Box plot with all devices (circles, spread sideways) and the mean (diamond) per device type."""
    for x, (dtype, vals) in enumerate(groups.items()):
        col = TYPE_COLORS[dtype]
        line = dict(color=col, linewidth=1.3)
        ax.boxplot(vals, positions=[x], widths=0.55, patch_artist=True, showfliers=False,
                   boxprops=dict(facecolor=to_rgba(col, 0.18), edgecolor=col, linewidth=1.6),
                   medianprops=dict(color=col, linewidth=2.2), whiskerprops=line, capprops=line, zorder=2)
        spread = np.random.RandomState(x).uniform(-0.14, 0.14, len(vals))
        ax.plot(x + spread, vals, 'o', color=col, ms=6, alpha=0.9, mec='k', mew=0.4, zorder=4)
        ax.plot(x, vals.mean(), 'D', color='white', ms=8, mec=col, mew=1.6, zorder=5)
    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels([t.replace(' ', '\n', 1) for t in groups], fontsize=fs - 2)
    ax.set_xlim(-0.6, len(groups) - 0.4)


def save_figure(fig, name, **kw):
    os.makedirs(os.path.join(ROOT, 'figures'), exist_ok=True)
    fig.savefig(os.path.join(ROOT, 'figures', name + '.pdf'), **kw)
    print(f'figures/{name}.pdf')
