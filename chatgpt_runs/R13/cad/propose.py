"""R13 candidate generator. Identical 36 distinct physically screened design trials per count."""
from bank import *
import random,collections,json
az='ABCDEFGHIKLMNOPQRSTUVWXY'
shapes="1111 0000 2222 0111 1111 1000 0111 0011 1110 1110 0011 0111 1111 1111 1111 0011 0111 0011 1111 1111 0011 0011 0001 3111 1110 0111".split()
def possible(m):
 return ''.join(l for l in az if all(x=='0' or j in m for j,x in zip([7,5,3,1],shapes[ord(l)-65])))
def preference(m):
 s=set(m); est=len(possible(m))
 return est+sum({9:7,11:6,0:1,4:3,8:2.6,10:1.9,6:1.5,2:.4,3:.2,7:.22,5:.27,1:.3}.get(i,0) for i in s)+(.6 if 4 in s and 8 in s else 0)
def join(m):return ' '.join(str(i) for i in sorted(m))
def line(key,v):
 pars=[]
 for i in range(12):pars.extend(gains(i,v[i]) if i in v else (0.,)*4)
 return ' '.join(map(str,[key,len(v),*sorted(v),*pars]))+'\n'
def go():
 rng=random.Random(130013)
 valid=bank();out=[];masks=[];lines=[];fail=[]
 for n in range(12,0,-1):
  ms=sorted(itertools.combinations(range(12),n),key=lambda m:-preference(m))
  for m in ms:masks.append(dict(n=n,active_ids=join(m),curl_upper_bound=len(possible(m)),prior=preference(m)))
  # Reuse R08 and R12 hypotheses as proposals. Each n has equal budget.
  priors=[[1,3,5,7,9,11,4,8,10,6,2,0],[1,3,5,7,9,11,4,8,6,10,0,2],[1,3,5,7,9,11,4,8,0,2,6,10],[1,3,5,7,9,11,4,8,2,10,6,0],[1,3,5,7,9,11,4,10,8,6,2,0],[1,3,5,7,9,11,8,4,6,0,2,10],[1,3,5,7,9,11,6,4,8,10,0,2]]
  base=[tuple(sorted(x[:n])) for x in priors] if n>=5 else ms[:min(7,len(ms))]
  keep=[];proposals=[]
  for ix in range(7):
   m=base[ix%len(base)]
   for y in range(3):
    v={i:0 for i in m}
    if y:v.update({i:j for i,j in [(1,1),(3,1 if y==1 else 5),(4,2 if y==1 else 0),(11,0 if y==1 else 1)] if i in m})
    proposals.append(v)
  # Cover as many masks as feasible before further continuous-geometry sampling.
  for m in ms[:min(13,len(ms))]:proposals.append({i:rng.choice(valid[i]) for i in m})
  def attempt(v):
   if v in keep:return
   low=1000.
   for i,h in itertools.combinations(sorted(v),2):
    if i%2!=h%2:continue # opposite faces checked in 3D at export
    d,x=pair(i,v[i],h,v[h]);low=min(low,d)
    if d<=3.60 or x:
     fail.append(dict(n=n,i=i,vi=v[i],h=h,vh=v[h],min_mm=d,cross=x));return
   keep.append(v)
  for v in proposals:
   if len(keep)<36:attempt(v)
  it=0
  while len(keep)<36:
   it+=1
   if it>5000:raise RuntimeError((n,len(keep)))
   if n==1:m=rng.choice(ms)
   elif rng.random()<.62:m=rng.choice(base)
   else:m=rng.choice(ms[:max(1,min(18,len(ms)))])
   v={i:rng.choice(valid[i]) for i in m}
   if n>=5 and rng.random()<.7:
    for i in (5,7,9,10,11,6,8,2,0):
     if i in v and rng.random()<.8:v[i]=0
    if 1 in v:v[1]=rng.choice([1,1,2,3,5])
    if 3 in v:v[3]=rng.choice([1,2,5,0])
   attempt(v)
  for ix,v in enumerate(keep,1):
   key=f'N{n:02}_{ix:02}';lines.append(line(key,v))
   out.append(dict(config=key,n=n,active_ids=join(v),**{'variant_'+str(i):v.get(i,'') for i in range(12)}))
  print('accepted',n,len(keep),len(set(join(v) for v in keep)),flush=True)
 write(ROOT/'sim/designs.csv',out);write(ROOT/'sim/mask_screen.csv',masks)
 if fail:write(ROOT/'audit/rejected_geometry.csv',fail)
 (ROOT/'sim/trials.txt').write_text(''.join(lines))
 # R12 OLD12. Motor 8 acts on ring instead of middle, motor 0 returns thumb.
 a={0:(0,0,1,0),1:(0,1,0,0),2:(0,0,1,0),3:(0,1,0,0),4:(0,0,.3,0),5:(0,1,0,0),6:(.636875,0,.15,0),7:(0,1,0,0),8:(.45,0,.15,0),9:(1.28,0,0,0),10:(0,0,1,0),11:(0,1,0,0)}
 (ROOT/'sim/baseline.txt').write_text(' '.join(map(str,['OLD12',12,*range(12),*sum([list(v) for v in a.values()],[])]))+'\n')
if __name__=='__main__':go()
