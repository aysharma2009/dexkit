"""Extra R12 diagnostic totals and search incompleteness check."""
from analyze import *
vs=read('isolation_cells.csv')
vsd=read('isolation_seeds.csv')
assert len(vs)==4320 and len(vsd)==25920
seed_groups=collections.defaultdict(list)
for t in vsd:seed_groups[t['config'],t['letter'],t['E'],t['palm']].append(t)
for t in vs:
 assert float(t['u0'])==float(t['u2'])==0 and passed(t)==(float(t['worst_mm_eq'])<=0)
 if t['policy']=='retuned':
  v=seed_groups[t['config'],t['letter'],t['E'],t['palm']]
  assert sorted(int(r['seed']) for r in v)==list(range(101,113))
  best=min(v,key=lambda r:(max(0,float(r['worst_mm_eq'])),-int(r['support_if_nominal']),float(r['worst_mm_eq']),int(r['seed'])))
  assert t['seed']==best['seed'] and t['worst_mm_eq']==best['worst_mm_eq']
print('Isolation checked',len(seed_groups),'groups',len(vsd),'starts',len(vs),'assessments',sum(not passed(x) for x in vs),'failed')
sc=[]
for c in ['OLD10','ID4','ID8','ID4_8','ID1_3','ID11','ID1_3_4_8','NEW10']:
 source=rs if c in ('OLD10','NEW10') else vs
 rows=[r for r in source if r['config']==c and r['policy']=='frozen']
 h={r['letter']:r for r in rows if float(r['E'])==float(r['palm'])==1}
 assert len(rows)==360 and len(h)==24
 for r in rows:
  assert float(r['u0'])==float(r['u2'])==0
  assert all(r['u'+str(i)]==h[r['letter']]['u'+str(i)] for i in range(12))
  assert passed(r)==(float(r['worst_mm_eq'])<=0)
 tuned=[r for r in source if r['config']==c and r['policy']=='retuned']
 assert len(tuned)==360
 def excl(l):
  hq=lambda r:[float(r[i+j]) for i in 'TIMRP' for j in 'xyz']
  return passed(h[l]) and not h[l]['other_static'] and min(math.dist(hq(h[l]),hq(h[m]))/math.sqrt(5) for m in h if l!=m)>5
 passed_l=''.join(l for l in AZ if passed(h[l]))
 old=s[0]['passed']
 sc.append(dict(changes_from_old10=c,nominal24=len(passed_l),passed=passed_l,gained=''.join(l for l in passed_l if l not in old),lost=''.join(l for l in old if l not in passed_l),exclusive_static24=sum(excl(l) for l in h),frozen360=sum(map(passed,rows)),retuned360=sum(map(passed,tuned)),**{l+'_retuned15':sum(passed(r) for r in tuned if r['letter']==l) for l in 'DORKMNTIYVFS'},**{l+'_frozen15':sum(passed(r) for r in rows if r['letter']==l) for l in 'DORKMNTIYVFS'}))
save('isolation_summary.csv',sc)
# 10-driver solutions have u0 = u2 = 0. The equations for 12 drivers are otherwise identical.
cover=[]
for tag in ['OLD','NEW']:
 for l in AZ:
  u={k[2:]:passed(g[l]) for k,g in b.items() if k[:2]==(tag+'10','retuned')}
  v={k[2:]:passed(g[l]) for k,g in b.items() if k[:2]==(tag+'12','retuned')}
  assert len(u)==len(v)==15
  ext=[k for k in u if u[k] and not v[k]]
  cover.append(dict(routing=tag,letter=l,retuned10=sum(u.values()),retuned12=sum(v.values()),with_zero_input_fallback12=sum(v.values())+len(ext),added_E_palm=' '.join('%g/%g'%k for k in ext)))
 print(tag,sum(x['with_zero_input_fallback12'] for x in cover if x['routing']==tag))
save('transfer.csv',cover)
# Full separation and contact residuals of nominal D and O.
out=[]
for c in cc[:4]:
 for l in 'DO':
  r=b[c,'frozen',1.,1.][l]
  for digit in 'IMRP':
   v=[float(r[digit+j])-float(r['T'+j]) for j in 'xyz']
   dist=math.hypot(*v);gap=dist-18
   assert abs(gap-float(r['gap_'+digit]))<1e-9
   out.append(dict(config=c,letter=l,seed=r['seed'],digit=digit,required=l=='O' or digit!='I',dx=v[0],dy=v[1],dz=v[2],distance_mm=dist,gap_minus_18_mm=gap,band_violation_mm=abs(gap)-.5 if l=='O' or digit!='I' else '',shaft_pair=r['pair'],shaft_violation_mm=13-float(r['clearance_mm']),pose_result=r['pass']))
save('DO_contacts.csv',out)
