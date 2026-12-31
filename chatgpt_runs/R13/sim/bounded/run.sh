#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 build.py
clang++ -O3 -std=c++17 -pthread run.cpp -o r13
clang++ -O3 -std=c++17 -pthread final.cpp -o finalist
./r13 trials.txt screen 2 90 2>screen.log
python3 rank.py > ranking.log
./finalist shortlist.txt grid 3 110 2>grid.log
