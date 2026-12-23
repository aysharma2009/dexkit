from s04 import *
def cut(poly,j,h,sign):
 a=[];b=[]
 for u,v in zip(poly,poly[1:]+poly[:1]):
  x=(u[j]-h)*sign;y=(v[j]-h)*sign
  if x>=0:a.append(u)
  if x<=0:b.append(u)
  if x*y<0:
   w=u+(v-u)*(x/(x-y));w[j]=h
   a.append(w);b.append(w)
 return a,b
def fill(poly,ts):
 if len(poly)<3:return
 if len(poly)==3:ts.append(poly);return
 c=np.mean(poly,axis=0)
 for p,q in zip(poly,poly[1:]+poly[:1]):ts.append([c,p,q])
def repair(t):
 # Reconcile edge splits only along the patched region
 edges={}
 for i,tri in enumerate(t):
  p,q,r=map(tuple,tri)
  for a,b in ((p,q),(q,r),(r,p)):
   if (b,a) in edges:del edges[b,a]
   else:edges[a,b]=i
 if not edges:return t
 points=np.array(list(set(a for a,b in edges)),float)
 extra={};ids=set()
 for (a,b),i in edges.items():
  u=np.array(a,float);v=np.array(b,float)-u
  d=((points-u)@v)/(v@v)
  ix=np.where((d>1e-7)&(d<1-1e-7)&(np.linalg.norm(points-u-d[:,None]*v,axis=1)<.00002))[0]
  if len(ix):extra[a,b]=[points[k] for k in ix[np.argsort(d[ix])]];ids.add(i)
 print('unmatched',len(edges),'split',len(ids))
 if not ids:print(list(edges)[:2]);return t
 ts=[]
 for i in ids:
  p=[]
  for a,b in zip(t[i],np.roll(t[i],-1,0)):
   p.append(a);p+=extra.get((tuple(a),tuple(b)),[])
  fill(p,ts)
 return np.concatenate((np.delete(t,list(ids),0),np.array(ts,dtype='f')))
def casing():
 a=np.load('inputs/B1.npz')
 t=(a['v']*[-1,1,-1]+[0,-12.025,98.9490662])[a['t']]
 for i in range(3):
  # rotate into radial local frame without rounding the unmodified shell
  R=[np.eye(3),np.diag([-1,-1,1]),np.array([[0,-1,0],[1,0,0],[0,0,1]])][i]
  u=t@R;lo=u.min(1);hi=u.max(1)
  k=(hi[:,0]>46)&(lo[:,1]<10)&(hi[:,1]>-10)&(hi[:,2]>61)&(lo[:,2]<120)
  assert np.max(abs(np.linalg.norm(u[k,:,:2],axis=2)-47.95))<.01
  ts=[]
  for tri in u[k]:
   p=list(tri)
   for j,h,s in [(1,-10,1),(1,10,-1),(2,61,1),(2,120,-1)]:
    p,other=cut(p,j,h,s)
    fill(other,ts)
    if not p:break
   for v,w in zip(p,p[1:]+p[:1]):
    if any(v[j]==w[j]==h for j,h in [(1,-10),(1,10),(2,61),(2,120)]):
     V=v.copy();W=w.copy();V[0]=W[0]=54
     ts.extend([[v,w,W],[v,W,V]])
  # raised pad with two blind holes
  cap=side(plate([(61,-10),(120,-10),(120,10),(61,10)],[(z,0,PILOT/2+.25) for z in heights],54-DEPTH,DEPTH))
  ts.extend(cap[(cap[:,:,0]==54).all(1)])
  for z in heights:ts.extend(insert(z,54,PILOT/2))
  t=np.concatenate([t[~k],np.array(ts)@R.T])
 t=t.astype('f')
 for j in range(2):t=repair(t)
 return t
if __name__=='__main__':
 t=casing()
 stl('Rear-S04',t-[0,0,39])
 np.save('rear4.npy',t)
