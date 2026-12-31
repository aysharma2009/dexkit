#!/bin/sh
set -eu
python3 - <<'PY'
from pathlib import Path
s=Path('R13_viewer.html').read_text()
for i in [8,6,1]:
 Path('audit/view%d.html'%i).write_text(s.replace('size();select(null,false)','size();select(null,false);el("b%d").click()'%i))
PY
check_page(){
 '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' --headless --disable-background-networking --disable-sync --no-first-run --disable-extensions --disable-gpu --user-data-dir="$PWD/audit/local-view-test" --window-size=1060,970 --screenshot="$PWD/audit/$2.png" "$(python3 -c 'import pathlib,sys;print(pathlib.Path(sys.argv[1]).resolve().as_uri())' "$1")" 2>>audit/render.log
}
check_page R13_viewer.html front
check_page audit/view8.html back
check_page audit/view6.html blank
check_page audit/view1.html detail
python3 - <<'PY'
import shutil
from pathlib import Path
for i in [8,6,1]:Path('audit/view%d.html'%i).unlink()
shutil.rmtree('audit/local-view-test',ignore_errors=True)
PY
