"""Rank complete design trials under the fixed upright-first rule."""
import collections,math,csv
from pathlib import Path
R=Path(__file__).resolve().parents[1];S=Path(__file__).resolve().parent
read=lambda f:list(csv.DictReader((S/f).open()))
def save(f,a):
 with open(S/f,'w',newline='') as t:
  w=csv.DictWriter(t,fieldnames=a[0]);w.writeheader();w.writerows(a)
AZ="ABCDEFGHIKLMNOPQRSTUVWXY"
A=''.join(l for l in AZ if l not in 'GHPQ')
def orient(l):return (90,90) if l in 'GH' else ((135,145) if l in 'PQ' else (0,0))
ids={r['config']:r['active_ids'] for r in read('designs.csv')}
ids['OLD12']=' '.join(map(str,range(12)))
def assess(g):
 tip=lambda r:[float(r[d+x]) for d in 'TIMRP' for x in 'xyz']
 p={r['letter']:tip(r) for r in g}
 assert len(g)==len(p)==24
 for r in g:
  l=r['letter'];spin,pitch=orient(l)
  pairs=[(math.dist(p[l],v)/math.sqrt(5),m) for m,v in p.items() if l!=m]
  near,nbr=min(pairs)
  sn,sb=min((d,m) for d,m in pairs if orient(m)[0]==spin)
  passed=int(r['pass']);ok=int(passed and not r['same_orientation_overlap'] and sn>5)
  r.update(spin_target_deg=spin,pitch_target_deg=pitch,nearest_shape=nbr,rms_mm=near,nearest_same_spin=sb,rms_same_spin_mm=sn,shape_exclusive=int(passed and near>5 and not r['overlap']),A_pass=int(passed and l in A),A_distinct=int(ok and l in A),B_pass=passed,B_distinct=ok)
def stats(g):
 assess(g);c=g[0]['config']
 def count(k):return sum(int(r[k]) for r in g)
 return dict(config=c,n=len(ids[c].split()),active_ids=ids[c],raw24=count('pass'),shape_only_distinct24=count('shape_exclusive'),A_raw24=count('A_pass'),A_distinct24=count('A_distinct'),B_raw24=count('B_pass'),B_distinct24=count('B_distinct'),frozen360=count('support'),failed=''.join(r['letter'] for r in g if not int(r['pass'])),sum_positive_mm_eq=sum(max(0,float(r['worst_mm_eq'])) for r in g))
def rank(r):
 return tuple(r[k] for k in ('A_raw24','B_raw24','A_distinct24','B_distinct24'))
def screen():
 blocks=collections.defaultdict(list)
 for r in read('screen.csv'):blocks[r['config']].append(r)
 table=[];picks=[]
 for n in range(12,0,-1):
  h=[stats(g) for k,g in blocks.items() if k.startswith(f'N{n:02}') and len(g)==24]
  h.sort(key=lambda r:(*rank(r),r['frozen360'],-r['sum_positive_mm_eq']),reverse=True)
  print(n,len(h),[(r['config'],rank(r),r['failed']) for r in h[:3]],flush=True)
  picks.extend(r['config'] for r in h[:3])
  for i,r in enumerate(h):r.update(rank=i+1,shortlist=int(i<3))
  table+=h
 if len(table)!=432:return
 save('screen_summary.csv',table)
 lookup={s.split()[0]:s for s in (S/'trials.txt').read_text().splitlines()}
 (S/'shortlist.txt').write_text((S/'baseline.txt').read_text()+'\n'.join(lookup[c] for c in picks)+'\n')
if __name__=='__main__':screen()
