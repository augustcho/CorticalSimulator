"""Rebuild manuscript plots from numerical inputs, in an isolated directory."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

root = Path(__file__).resolve().parent
archive = root / "figure-inputs.zip"
expected = "ae90dfa44a5863a98ac4b36903cc89e25f00733892666d9bc14276bcf3771d85"
if hashlib.sha256(archive.read_bytes()).hexdigest() != expected:
    raise SystemExit("Unexpected figure-inputs.zip checksum. Restore it from this checkout.")
if not shutil.which("pdftocairo"):
    raise SystemExit("Install Poppler and add pdftocairo to PATH. See analysis/README.md.")
num = os.getenv("NUMPY_PYTHON") or sys.executable
pdf = os.getenv("PDF_PYTHON") or num
files = {k: f"src/final{k}.pdf" for k in ("6","7","8","S5","S6","S7","S8")}
files["S9"] = "S9/comparison.pdf"
with TemporaryDirectory() as tmp:
    work = Path(tmp)
    env = dict(os.environ, MPLBACKEND="Agg", MPLCONFIGDIR=str(work / "mpl"))
    with ZipFile(archive) as z:
        z.extractall(work)
    (work / "src").mkdir()
    stages = ["plots","figure8","other","s6","s7","s8","wrap","layers","S9/plot"]
    for name in stages + ["figure_stats"]:
        shutil.copyfile(root / (name+".py"), work / (name+".py"))
    fonts = subprocess.check_output([num, "-c", "import matplotlib; print(matplotlib.get_data_path()+'/fonts/ttf')"],
                                    cwd=work, env=env, text=True)
    (work / "fontdir").write_text(fonts.strip())
    for name in stages:
        path = work / (name+".py")
        print("Running", name, flush=True)
        subprocess.run([pdf if name in ("wrap","layers") else num, path.name],
                       cwd=path.parent, env=env, check=True)
    out = root / "reproduced"
    out.mkdir(exist_ok=True)
    for k, src in files.items():
        shutil.copyfile(work / src, out / f"Figure{k}.pdf")
    print("Wrote", len(files), "figures to", out)
