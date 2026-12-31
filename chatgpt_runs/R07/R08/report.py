import csv,collections,json,math,string,itertools
from pathlib import Path
abc=string.ascii_uppercase
static=''.join(x for x in abc if x not in 'JZ')
rows=list(csv.DictReader(open('runs.csv')))
assert len(rows)==106*78
rows+=list(csv.DictReader(open('subset.csv')))
assert len(rows)==136*78
rows+=list(csv.DictReader(open("recheck.csv")))+list(csv.DictReader(open("drop.csv")))
assert len(rows)==13728
best={}
for r in rows:
 k=int(r['n']),int(r['layout']),r['letter']
 key=lambda x:(float(x['violation']),-int(x['robust']),float(x['strain']))
 if k not in best or key(r)<key(best[k]):best[k]=r
def write(name,data):
 with open(name+'.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
write('best',list(best.values()))
stats=[];pairs=[];contacts=[]
for n,h in sorted(set(k[:2] for k in best)):
 b={l:best[n,h,l] for l in abc}
 hit=''.join(l for l in static if float(b[l]['violation'])==0)
 fixed=''.join(l for l in hit if l not in 'GHPQ')
 robust=sum(int(b[l]['robust']) for l in fixed)
 groups=['MNST','UVR','GQ','KP','IY','DO']
 stats.append(dict(n=n,layout=h,active=' '.join(str(i) for i,c in enumerate(b['A']['mask']) if c=='1'),shape24=len(hit),fixed24=len(fixed),fixed26=len(fixed),robust360=robust,worst=min(sum(c in fixed for c in g)/len(g) for g in groups),shapes=hit,fixed=fixed,missing=''.join(l for l in abc if l not in fixed)))
 def xyz(l,j):return [float(b[l][j+c]) for c in 'xyz']
 for l in 'DO':
  t=xyz(l,'T')
  for j in ('MRP' if l=='D' else 'IMRP'):
   v=xyz(l,j);d=math.dist(t,v)
   contacts.append(dict(n=n,h=h,letter=l,tip=j,gap=d-18,dx=(t[0]-v[0])*(1-18/d),dy=(t[1]-v[1])*(1-18/d),dz=(t[2]-v[2])*(1-18/d)))
 for l in abc:
  pairs.append(dict(n=n,h=h,letter=l,**{m:round(math.sqrt(sum(math.dist(xyz(l,j),xyz(m,j))**2 for j in 'TIMRP')/5),3) if m in hit and l in hit else '' for m in abc}))
for a in stats:
 a['pareto']=int(not any(z!=a and z['n']<=a['n'] and all(z[k]>=a[k] for k in ('shape24','fixed24','robust360','worst')) and any(z[k]!=a[k] for k in ('n','shape24','fixed24','robust360','worst')) for z in stats))
write('layouts',stats);write('distances',pairs);write('contacts',contacts)
top=[]
for n in range(1,13):
 a=max((x for x in stats if x['n']==n),key=lambda r:(r['fixed24'],r['shape24'],r['robust360']))
 top.append(a);print(n,a['layout'],a['shape24'],a['fixed24'],a['robust360'],a['shapes'])
write('leaders',top)
