#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
../R07/.env/bin/python cad/transfer.py >audit/transfer.log
cd sim/transfer
../bounded/r13 trials.txt screen 2 90 2>screen.log
python3 advance.py > ranking.log
../bounded/finalist shortlist.txt grid 3 110 2>grid.log
