"""Cross-check saved study tables, card dimensions, image sizes and source integrity."""
import csv,collections,math,hashlib,struct,json,fitz,os
from pathlib import Path
R=Path(__file__).resolve().parents[1];os.chdir(R)
old=R.parent/'R13'
read=lambda f:list(csv.DictReader(open(f)))
hashfile=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
orig=json.load(open(old/'SHA256.json'))
mismatch=[k for k,h in orig.items() if not (old/k).exists() or hashfile(old/k)!=h]
print('R13 archive hashes checked',len(orig),'discrepancies',mismatch[:4])
metrics={a['config']:a for a in read('r14_comparison.csv')}
assert len(metrics)==48
assert collections.Counter(r['category'] for r in metrics.values())=={'independent':30,'coupling_sensitivity':12,'reset_control':6}
assert len(read('r14_letters.csv'))==48*24 and len(read('r14_repeats.csv'))==8
assert len(read('r14_release.csv'))==420
seen=set();scored=0;attempts=0
for f in ['core','geometry','combined','extras']:
 data=read('sim/'+f+'.csv');attempts+=len(read('sim/'+f+'_attempts.csv'))
 for a in data:
  k=tuple(a[x] for x in ['config','policy','letter','E','palm'])
  assert k not in seen;seen.add(k);scored+=1
  assert int(a['pass'])==(float(a['worst_mm_eq'])<=0)
 for n in {a['config'] for a in data}:
  m=metrics[n]
  for pol in ['frozen','retuned']:
   h=[a for a in data if a['config']==n and a['policy']==pol]
   assert len(h)==360
   assert sum(int(x['pass']) for x in h)==int(m[pol+'360'])
   assert len({(x['letter'],x['E'],x['palm']) for x in h})==360
assert scored==34560 and attempts==62208
assert len(read('cad/clearances.csv'))==30
assert sum(int(a['passes_order']) for a in read('cad/port_order.csv'))==1
assert metrics['PINK']['rank_independent']=='1'
assert {k for k,x in metrics.items() if x['passes_CAD']=='1' and int(x['n'])==7 and x['raw24']=='24'}==set()
assert max(max(int(a['D_frozen']),int(a['O_frozen'])) for a in metrics.values() if a['category']=='independent')==1
print('primary scored cells',scored,'attempts',attempts)
marks=read('cad/stitch_sequence.csv');assert len(marks)==80 and len(read('cad/stations.csv'))==120
for r in read('cad/routes.csv'):
 a=[p for p in marks if p['id']==r['id']]
 assert len(a)==2*int(r['bites']) and 'KNOT' in a[-1]['event']
 for j,p in enumerate(a):
  assert abs(float(p['from_first_hole_mm'])-6.35*j)<.0001
  assert p['next']==('tie' if j+1==len(a) else 'above textile' if j%2 else 'under textile')
 assert abs(float(a[-1]['from_first_hole_mm'])-float(r['stitch_run_mm']))<.001
 for pt,k in [(a[0],'offset_IN1_mm'),(a[-1],'offset_knot_mm')]:
  assert abs(float(pt['nominal_side_offset_mm'])-float(r[k]))<.0001
assert len(read('cad/pair_clearance.csv'))==28 and len(read('cad/tube_fit.csv'))==28
pdf=fitz.open('print/R14_stitch_card.pdf');assert len(pdf)==3
for i,k in enumerate(['zoomed_diff','stitch_card','route_map']):
 a=Path('print/R14_'+k+'.png').read_bytes()
 assert struct.unpack('>II',a[16:24])==(3300,2550)
 page=pdf[i]
 for f in page.get_text('blocks'):
  assert f[0]>=5 and f[1]>=5 and f[2]<=787 and f[3]<=607
for name in ('CCENTER','CBACK4','CRING8'):
 a=next(a for a in read(old/'r13_controls.csv') if a['config']==name)
 assert ', '.join(a['failed']) in pdf[0].get_text()
assert 'R14_hand_routes 2 406' in Path('audit/step.log').read_text()
print('80 hole positions, 120 stations, 28 pairs, 3 printed plates checked')
assert not mismatch
