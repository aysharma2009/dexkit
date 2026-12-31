import sys
from pathlib import Path
from collections import defaultdict
sys.path.insert(0,'..')
import rank as rk
s=Path('.');rk.ids.update({q['config']:q['active_ids'] for q in rk.read('transfer/designs.csv')})
d=defaultdict(list)
for r in rk.read('transfer/screen.csv'):d[r['config']].append(r)
z=[rk.stats(v) for v in d.values()];assert len(z)==96
lookup={r.split()[0]:r for r in Path('trials.txt').read_text().splitlines()}
rows=[];lines=[]
for n in range(12,0,-1):
 a=sorted([r for r in z if r['n']==n],key=lambda r:(*rk.rank(r),r['frozen360'],-r['sum_positive_mm_eq']),reverse=True)
 for i,r in enumerate(a):r.update(rank=i+1,shortlist=int(i==0))
 print(n,a[0]['config'],rk.rank(a[0]),a[0]['failed'])
 lines.append(lookup[a[0]['config']]);rows+=a
rk.save('transfer/screen_summary.csv',rows)
Path('shortlist.txt').write_text('\n'.join(lines)+'\n')
