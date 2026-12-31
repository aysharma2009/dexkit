import csv,json,ast,hashlib
from pathlib import Path
base=Path.home()/'.gemini/antigravity/scratch'
a=base/'dexkit-bench'
docs=base/'dexkit-docs'
refs=[a/'verified_motor_map.json',a/'results/TRUE_MAP_ablation_10to1.csv',docs/'inventory.csv',docs/'Hand_Front.png',docs/'Hand_Back.png',docs/'DexKit_1.1_Hand_Fab.pdf',docs/'DexKit_1.4_Inner_Forearm.pdf']
refs+=list(map(Path,['../RESEARCH-LOG.md','../R07/refine.csv','../R07/R08/README.md','../R09/RESULTS.md','../R10/RESULTS.md','../R11_HW10/README.md','../R12/cad/routes.py','../R12/sim/model.hpp','../R12/sim/summary.csv','../R12/sim/isolation_summary.csv',str(next(Path('cad/reference').glob('*.step')))]))
r=list(csv.DictReader(refs[1].open()))
p=json.loads(refs[0].read_text())
out=dict(sha256={str(f.name if f.is_absolute() else f):hashlib.sha256(f.read_bytes()).hexdigest() for f in refs},bench_only=dict(rows=len(r),status_OK=sum(a['status']=='OK' for a in r),letters=sorted(set(a['letter'] for a in r)),max_abs_raw_load=max(abs(int(a['peak_signed_load'])) for a in r),historical_bans=p['banned_ids'],over50ticks=sum(int(a['max_drift'])>50 for a in r),commanded={str(i):sum(i in ast.literal_eval(a['cmd_offsets']) for a in r) for i in range(12)},S_ids_6_5=[list(ast.literal_eval(a['cmd_offsets'])) for a in r if a['letter']=='S' and a['stage_n'] in ['6','5']]))
print(out['bench_only'])
json.dump(out,open('audit/sources.json','w'),indent=2)
