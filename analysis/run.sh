#!/bin/sh
set -eu
cd "$(dirname "$0")"
export MPLBACKEND=Agg
N=${NUMPY_PYTHON:-python3}
B=${PDF_PYTHON:-python3}
mkdir -p src
"$N" -c "import matplotlib;print(matplotlib.get_data_path()+'/fonts/ttf')" >fontdir
for f in audit plots figure8 other s6 s7 s8; do "$N" "$f.py" >"$f.log"; done
"$B" wrap.py
"$B" layers.py
"$N" haegens_alignment_check.py >alignment.log

(cd S9 && "$N" analyze.py >summary.txt && "$N" plot.py)
cp S9/comparison.pdf src/comparison.pdf
