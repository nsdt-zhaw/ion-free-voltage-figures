"""Draw all figures. Run `python code/plot_all.py`; the figures are written to figures/."""
import os
import subprocess
import sys

here = os.path.dirname(os.path.abspath(__file__))
for name in ['1', '2', '3', '4', 'S1', 'S2', 'S3', 'S4', 'S5']:
    subprocess.run([sys.executable, os.path.join(here, f'plot_figure{name}.py')], check=True)
