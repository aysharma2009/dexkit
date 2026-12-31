"""Second block, 8 new patterns per count using combinations of strong high-N layouts."""
from screen import *
from propose import line,join
import random
S=ROOT/'sim';T=S/'transfer';T.mkdir(exist_ok=True)
main=read(S/'designs.csv');designs={r['config']:code(r) for r in main}
prior=['N12_04','N11_21','N10_28','N11_29','N09_35','N12_08','N09_02','N10_25']
order1=[9,1,3,5,7,11,4,8,10,6,2,0]
rng=random.Random(130044)
out=[];rows=[];geo=[]
for n in range(12,0,-1):
 old=[v for v in designs.values() if len(v)==n]
 target=[]
 def add(v):
  global target
  if len(target)==8 or v in old+target:return
  if any((lambda d,x:d<=3.60 or x)(*pair(i,v[i],h,v[h])) for i,h in itertools.combinations(sorted(v),2) if i%2==h%2):return
  target.append(v)
 if n==1:
  for i in order1:
   for j in range(len(variants[i])):add({i:j})
 for a,key in enumerate(prior):
  if len(target)==8:break
  m=order1[:n]
  if n<=5:m=list(map(int,read(S/'bounded/screen_summary.csv')[(12-n)*36+a%3]['active_ids'].split()))
  if n==9 and a%2:m=m[:-1]+[6]
  src=designs[key]
  for t in range(12):
   v={i:src.get(i,0) for i in m}
   if t:
    if n>=7:
     i=[3,1,5,7,4,9,11][(t-1)%7]
     if t==1:v[3]=rng.choice([1,2,5])
     else:v[i]=rng.randrange(len(variants[i]))
    else:
     i=rng.choice(m);v[i]=rng.randrange(len(variants[i]))
   many=len(target);add(v)
   if len(target)>many:break
 while len(target)<8:
  m=order1[:n];add({i:rng.randrange(len(variants[i])) for i in m})
 for j,v in enumerate(target,37):
  label=f'N{n:02}_{j:02}';r=dict(config=label,n=n,active_ids=join(v),**{'variant_'+str(i):v.get(i,'') for i in range(12)})
  out.append(r);rows.append(line(label,v))
 print(n,flush=True)
write(T/'designs.csv',out);(T/'trials.txt').write_text(''.join(rows))
