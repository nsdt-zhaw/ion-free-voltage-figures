# Source data: Quantification of ionic losses in perovskite solar cells by experimentally determining the "ion-free" voltage

The data shown in every figure of the paper and its Supplementary Information,
and the Python scripts that draw the figures.

M. Torre Cachafeiro, S. P. Shaji, H. Lai, F. Ji, M. Diethelm, W. Tress.
Preprint: [arXiv:2612.16765](https://arxiv.org/abs/2612.16765)

| | |
|---|---|
| `Source_Data.xlsx` | The data of all figures, one sheet per panel |
| `code/` | One plot script per figure, reading `Source_Data.xlsx` |
| `figures/` | The figures drawn by the scripts (PDF) |

## Draw the figures

```bash
pip install -r requirements.txt
python code/plot_all.py          # or one figure: python code/plot_figure1.py
```

The figures are written to `figures/`.

## Data

Each sheet holds the data of one panel, for example `Figure 1a`. Its tables stand
side by side, with the title in row 3, the column names and units in row 4 and the
data from row 5. `Contents` lists all sheets. Figures 2a and S2a are schematics
drawn by the scripts and have no data.

| Term | Meaning |
|---|---|
| V_pre | Precondition voltage |
| J_initial | Initial current density of the transient ion current (TIC) at 0 V |
| sigma_app | Apparent ionic conductivity, dJ_initial/dV_pre times the perovskite thickness (500 nm in experiment) |
| V_IF | Ion-free voltage. Simulations: V_pre with the least net ionic charge. Experiments: V_50% |
| V_50% | V_pre at which sigma_app has risen to 50% of its peak value above the baseline |
| QSS | Quasi-steady state |
| d_TL, Delta E_TL, V_BI | Transport-layer thickness, transport-layer/perovskite energy offset, built-in voltage |

Measured devices are identified by substrate and pixel (e.g. C336, P1):

| Device type | Batch 1 | Batch 2 |
|---|---|---|
| Reference | C336 | C337 |
| Without SAM | C325 | C324 |
| Without BCP | C338 | C339 |
| Without SAM & BCP | C327 | C326 |

- Current densities use a device area of 0.1 cm2 for TIC and 0.07 cm2 (active
  area under illumination) for pulsed JV.
- Smoothed curves: Savitzky-Golay filter (9 points, third order).
- Figure 4a-d: single readings that dropped to zero current at low voltage are
  left out, as in the figure.
- Figures 2d and S1: simulations with random parameters. The sample number is the
  same in both.
- Figures S1 and S5: fit 1 and fit 2 are the two linear fits, with the voltage
  range used for each.

## Licence

Data, figures and scripts: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
