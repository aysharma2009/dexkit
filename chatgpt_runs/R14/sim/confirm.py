from pathlib import Path
import subprocess,os,json
os.chdir(Path(__file__).parent)
name=json.loads(Path('../winner.json').read_text())['config']
rows={s.split()[0]:s for f in ['core','geometry','combined'] for s in Path(f+'.txt').read_text().splitlines()}
Path('pair.txt').write_text(rows['N08_37']+'\n'+rows[name]+'\n')
s=Path('final.cpp').read_text()
# Change random streams only. Preserve original seed-dependent search branch via multiple of six.
for base in (23103,33105,43107):
 source=s.replace('mt19937 rng(seed);','mt19937 rng(seed+'+str(base-13101)+');')
 Path('check.cpp').write_text(source)
 subprocess.run('clang++ -O3 -std=c++17 -pthread check.cpp -o confirm'.split(),check=True)
 subprocess.run(['./confirm','pair.txt','post'+str(base),'3','110'],check=True)
