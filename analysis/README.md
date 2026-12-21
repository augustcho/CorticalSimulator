# Cortical Simulator analysis code

The repository root contains the MATLAB model. This directory contains analysis source code only. It does not include the manuscript, saved trials, digitized data, or rendered figures.

- Set the environment variable CS_MODEL_ROOT to the absolute path of the MATLAB model root. For the archived version used by these scripts, see [v1.0.0](https://doi.org/10.5281/zenodo.17361796).
- The jne_batch.m, jne_fast.m and jne_run.m scripts document the MATLAB analyses. Some conditions require saved inputs from earlier runs and their original directory layout. Use a separate working copy for generated files.
- fullcheck/generate.m reconstructs input schedules in MATLAB. The Python comparison scripts in fullcheck/ and replay/ require the corresponding reference outputs.
- S9/ contains the Wilson–Cowan and HNN comparison code. HNN runs require HNN-Core and NEURON. Upstream notices are in licenses/.
- run.sh is the figure and table rebuild entry point for the complete analysis supplement. It cannot run from this code-only checkout without the supplementary inputs. It uses Python 3.11+, NumPy, SciPy, Matplotlib, pypdf, ReportLab and Poppler (pdftocairo).
- provenance/ contains upstream analysis and plotting scripts, some of which assume historical paths and additional assets.
