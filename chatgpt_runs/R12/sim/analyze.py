from pathlib import Path
import csv,math,collections,statistics
C=Path(__file__).resolve().parent
read=lambda s:list(csv.DictReader((C/s).open()))
def save(s,data):
 with (C/s).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
def passed(r):return r['pass']=='PASS'
AZ='ABCDEFGHIKLMNOPQRSTUVWXY'
rs=read('cells.csv')
assert len(rs)==3600,len(rs)
b=collections.defaultdict(dict)
for r in rs:
 k=(r['config'],r['policy'],float(r['E']),float(r['palm']))
 b[k][r['letter']]=r
 assert (float(r['worst_mm_eq'])<=0)==passed(r)
 assert abs(max(float(r['spatial_mm']),math.radians(float(r['bend_deg']))*15,50*float(r['strain_margin']))-float(r['worst_mm_eq']))<1.e-9
 u=[float(r['u'+str(i)]) for i in range(12)]
 assert all(0<=v<=1 for v in u)
 if r['n']=='10':assert u[0]==u[2]==0
for k,group in b.items():
 assert set(group)==set(AZ)
 tip=lambda r:[float(r[i+j]) for i in 'TIMRP' for j in 'xyz']
 pts={l:tip(r) for l,r in group.items()}
 for l,r in group.items():
  d,L=min((math.dist(pts[l],p)/math.sqrt(5),q) for q,p in pts.items() if l!=q)
  r.update(nearest_static=L,rms_mm=d,exclusive_separated_static=int(passed(r) and not r['other_static'] and d>5))
save('detail.csv',rs);save('failures.csv',[r for r in rs if not passed(r)])
seeds=read('seeds.csv')
assert len(seeds)==17856,len(seeds)
g=collections.defaultdict(list)
for r in seeds:
 g[(r['config'],r['letter'],float(r['E']),float(r['palm']))].append(r)
for (c,l,E,p),v in g.items():
 assert sorted(int(r['seed']) for r in v)==list(range(101,113))
 winner=min(v,key=lambda r:(max(0,float(r['worst_mm_eq'])),-int(r['support_if_nominal']),float(r['worst_mm_eq']),int(r['seed'])))
 match=b[c,('frozen' if 'CUP' in c else 'retuned'),E,p][l]
 assert winner['seed']==match['seed'] and winner['worst_mm_eq']==match['worst_mm_eq']
for r in rs:
 if r['policy']=='frozen':
  nom=b[r['config'],'frozen',1.,1.][r['letter']]
  assert all(r['u'+str(i)]==nom['u'+str(i)] for i in range(12))
cc=['OLD10','NEW10','OLD12','NEW12','NO_CUP10','HIGH_CUP10'];s=[];a=[]
for c in cc:
 h=b[c,'frozen',1.,1.]
 raw=''.join(l for l in AZ if passed(h[l]))
 unique=''.join(l for l in AZ if h[l]['exclusive_separated_static'])
 for l in AZ:
  r=h[l]
  a.append(dict(config=c,letter=l,nominal=r['pass'],exclusive_static=r['exclusive_separated_static'],
     frozen15=sum(passed(x) for x in rs if x['config']==c and x['policy']=='frozen' and x['letter']==l),
     retuned15=sum(passed(x) for x in rs if x['config']==c and x['policy']=='retuned' and x['letter']==l) if 'CUP' not in c else '',
     spatial_mm=r['spatial_mm'],bend_deg=r['bend_deg'],strain_margin=r['strain_margin'],nominal_binding=r['binding'],nominal_overlap=r['other_static']))
 w=[x for x in a if x['config']==c]
 s.append(dict(config=c,nominal24=len(raw),passed=raw,failed=''.join(l for l in AZ if l not in raw),exclusive_static24=len(unique),separated=unique,frozen360=sum(x['frozen15'] for x in w),retuned360=sum(x['retuned15'] for x in w) if 'CUP' not in c else ''))
 print(s[-1])
save('letters.csv',a);save('summary.csv',s)
by={(r['config'],r['letter']):r for r in a}
out=[]
for l in 'DORKMNTIYVFS'+''.join(k for k in AZ if k not in 'DORKMNTIYVFS'):
 r=dict(letter=l)
 for c in cc[:4]:
  for f in ['nominal','frozen15','retuned15','spatial_mm','nominal_binding']:r[c+'_'+f]=by[c,l][f]
 print(l,*[c+':'+r[c+'_nominal'][0]+' '+str(r[c+'_frozen15'])+'/'+str(r[c+'_retuned15']) for c in cc[:4]])
 out.append(r)
save('comparison.csv',out)
print('PASS',len(g),'seed groups',len(seeds),'restarts',len(rs),'pose assessments,',sum(not passed(r) for r in rs),'failed')
