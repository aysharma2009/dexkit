#!/bin/sh
# Rebuild in a copy. R13 is offline and uses no hardware interface.
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
p=${CAD_PYTHON:-../R07/.env/bin/python}
# Tested Python 3.11.9, numpy 2.4.6 scipy 1.17.1 cadquery-ocp-novtk 8.0.1.1.0.
# Print pipeline uses system Python, PyMuPDF 1.24.11 ReportLab 5.1 and macOS Arial.
# The optional audit/sources.py requires the original project tree.
"$p" cad/propose.py >audit/propose.log
"$p" cad/screen.py >audit/geometry.log
(
 cd sim
 python3 generate.py
 python3 finalist.py
 clang++ -O3 -std=c++17 -pthread run.cpp -o r13
 clang++ -O3 -std=c++17 -pthread final.cpp -o finalist
 ./r13 trials.txt screen 2 90 2>screen.log
 python3 rank.py > ranking.log
 ./finalist shortlist.txt grid 3 110 2>grid.log
)
python3 sim/report.py . >audit/legacy.log
sh sim/bounded/run.sh
"$p" cad/transfer.py >audit/transfer.log
(
 cd sim/transfer
 ../bounded/r13 trials.txt screen 2 90 2>screen.log
 python3 advance.py >ranking.log
 ../bounded/finalist shortlist.txt grid 3 110 2>grid.log
)
"$p" cad/transfer_check.py >audit/extra.log
python3 sim/report.py bounded >audit/primary.log
(
 cd sim/controls
 python3 build.py
 clang++ -O3 -std=c++17 -pthread -I../bounded controls.cpp -o controls
 ./controls inputs.txt controls 3 110 2>controls.log
)
python3 sim/controls/report_controls.py >audit/controls.log
"$p" cad/routes.py >audit/cad.log
"$p" cad/export_step.py >audit/export.log
"$p" cad/name_steps.py >audit/step_read.log
"$p" cad/viewer.py
python3 print/build.py >audit/print.log
python3 audit/verify.py
