#!/bin/sh
set -eu
while ! grep -q '^grid 37 ' sim/bounded/grid.log; do sleep 3; done
python3 sim/report.py bounded >audit/primary.log
../R07/.env/bin/python cad/routes.py >audit/cad.log
python3 print/build.py >audit/print.log
cat audit/primary.log audit/cad.log audit/print.log
