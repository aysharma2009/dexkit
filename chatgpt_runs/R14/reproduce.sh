#!/bin/sh
# Offline on the project Mac. Run inside R14 next to R13, R07.
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
p=${CAD_PYTHON:-../R07/.env/bin/python}
mkdir -p audit print
(cd sim && python3 base.py && clang++ -O3 -std=c++17 -pthread final.cpp -o study)
"$p" cad/design.py >audit/geometry.log
(cd sim && for f in core geometry combined extras; do ./study "$f.txt" "$f" 3 110 2>"$f.log"; done)
python3 sim/report.py >audit/standings.log
(cd sim && clang++ -O3 -std=c++17 release.cpp -o release)
python3 sim/release.py
python3 sim/confirm.py >audit/confirm.log 2>&1
python3 sim/repeat.py
"$p" cad/export_step.py >audit/step.log
"$p" cad/fit.py >audit/fit.log
python3 print/plates.py
python3 audit/verify.py
