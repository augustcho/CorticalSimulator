# Reproduce the quantitative figures

Run the following from the repository root. Python 3.13 and Poppler (pdftocairo on PATH) are recommended. Install Poppler with `brew install poppler` on macOS or `sudo apt install poppler-utils` on Debian/Ubuntu.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r analysis/requirements.txt
python analysis/reproduce.py
```

On Windows use `py -3.13 -m venv .venv` and activate with `.venv\Scripts\Activate.ps1` in PowerShell. Ensure that pdftocairo.exe is on PATH.

The eight PDFs appear in **analysis/reproduced/**. Repeating the command replaces those eight files. The script checks the input archive, builds in a temporary directory and requires no network access after setup. No MATLAB or NEURON installation is required for plotting.

| Output | Script | Numerical sources in figure-inputs.zip |
| --- | --- | --- |
| Figure6.pdf | plots.py | Single-patch summaries and published amplitude/phase profiles |
| Figure7.pdf | plots.py | task3, model, phase counts and published comparisons |
| Figure8.pdf | figure8.py | task7, task11, model, events and published comparisons |
| FigureS5.pdf | other.py | Weak-input sweep |
| FigureS6.pdf | s6.py | Controlled phase trials |
| FigureS7.pdf, FigureS8.pdf | s7.py, s8.py | Delay studies, sweep arrays and comparison curves |
| FigureS9.pdf | S9/plot.py | Model curves summarized by S9/analyze.py |

This workflow plots saved simulation outputs and digitized comparison points. It recomputes the statistics used by the plotting scripts. It does not rerun all simulations or regenerate schematic illustrations, pathway examples or supplementary S1–S4. The input archive contains no manuscript or pre-rendered figures. Literature labels identify the sources of comparison curves. No rights in third-party work are granted.

The reference build used the versions in requirements.txt and Poppler 26.11.0. PDF metadata, fonts and rendering can vary across systems. If needed, NUMPY_PYTHON and PDF_PYTHON select separate interpreters for the numerical and PDF stages.

## Additional code

The MATLAB model is in the repository root. Set CS_MODEL_ROOT to its absolute path for MATLAB wrappers. The archived model is [v1.0.0](https://doi.org/10.5281/zenodo.17361796). The batch, replay, audit and provenance scripts document upstream analyses and may require additional saved trials, reference tables or original directory layouts. S9 simulation code requires HNN-Core and NEURON for HNN runs. These optional scripts are outside the figure rebuild. See licenses/ for upstream notices.
