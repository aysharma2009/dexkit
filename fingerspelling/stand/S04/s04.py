"""DexKit open stand, millimetres. Python 3 + numpy. Rebuild from the project directory."""
import math as m, numpy as np,struct,os,collections
from pathlib import Path
out=Path('S04');out.mkdir(exist_ok=True)
seat=39
def arc(x,y,r,a,b,n):
 return [(x+r*m.cos(t),y+r*m.sin(t)) for t in np.linspace(m.radians(a),m.radians(b),n+1)]
def rr(x,y,w,h,r):
 return sum([arc(x+i*(w/2-r),y+j*(h/2-r),r,a,a+90,12) for i,j,a in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]],[])
def plate(poly,holes,z,h,flare=False):
 # Vertical decomposition of the face. Subdivide common edges at tangencies.
 loops=[poly]+[arc(x,y,r,0,360,40)[:-1] for x,y,r in holes]
 edges=[];levels=collections.defaultdict(set)
 for loop in loops:
  loop=[(round(x,5),round(y,5)) for x,y in loop]
  for (x,y),(u,v) in zip(loop,loop[1:]+loop[:1]):
   levels[x].add(y)
   if x!=u: edges.append((x,u,y,v))
 if flare:
  for x in (75,-75):
   if min(levels)<x<max(levels):levels[x].add(0.)
 xs=sorted(levels);cells=[]
 for a,b in zip(xs,xs[1:]):
  mid=(a+b)/2
  cuts=sorted((round(y+(a-x)*(v-y)/(u-x),6),round(y+(b-x)*(v-y)/(u-x),6)) for x,u,y,v in edges if min(x,u)<mid<max(x,u))
  cuts.sort(key=sum);assert len(cuts)%2==0
  for l,r in cuts:levels[a].add(l);levels[b].add(r)
  for (l,r),(L,R) in zip(cuts[::2],cuts[1::2]):
   ys=[y for y in [-29,29] if flare and max(l,r)<y<min(L,R)]
   for y in ys:
    levels[a].add(y);levels[b].add(y);cells.append((a,b,l,r,y,y));l=r=y
   cells.append((a,b,l,r,L,R))
 faces=[];boundary=set()
 for a,b,l,r,L,R in cells:
  ring=[(b,y) for y in sorted(levels[b]) if r<=y<=R]+[(a,y) for y in sorted(levels[a],reverse=True) if l<=y<=L]
  c=((a+b)/2,(l+r+L+R)/4)
  for p,q in zip(ring,ring[1:]+ring[:1]):
   faces.append([c,p,q])
   if (q,p) in boundary:boundary.remove((q,p))
   else:boundary.add((p,q))
 def pt(p,t):
  x,y=p
  if flare:
   x+=m.copysign(max(0,abs(x)-75)*3.25*(1-t),x)
   y+=m.copysign(max(0,abs(y)-29)*4*(1-t),y)
  return x,y,z+t*h
 ts=[]
 for face in faces:
  ts.extend([[pt(p,1) for p in face],[pt(p,0) for p in reversed(face)]])
 for p,q in sorted(boundary):
  a,b,c,d=pt(p,0),pt(q,0),pt(q,1),pt(p,1)
  ts.extend([[a,b,c],[a,c,d]])
 return np.array(ts,dtype='f')
def stl(name,t):
 a,b,c=t.astype(float).transpose(1,0,2)
 n=np.cross(b-a,c-a);d=np.linalg.norm(n,axis=1)
 assert d.min()>1e-9
 count=collections.Counter((tuple(p),tuple(q)) for f in t for p,q in zip(f,np.roll(f,-1,0)))
 assert all(k==1 and count[q,p]==1 for (p,q),k in count.items())
 vol=np.sum(a*n)/6;assert vol>0
 print(name,len(t),round(vol/1000,2),'cm3',t.min((0,1)),t.max((0,1)))
 data=np.zeros(len(t),dtype=[('n','3f'),('tri','(3,3)f'),('attr','u2')])
 data['tri']=t;data['n']=n/d[:,None]
 (out/(name+'.stl')).write_bytes(bytes(80)+struct.pack('<I',len(t))+data.tobytes())
PILOT=4.15
DEPTH=5.5
heights=[73,108]
def side(t):return t[:,:,[2,1,0]][:,::-1].copy()
def transform(t,i):
 return [t,t[:,::-1]*[-1,1,1],t[:,:,[1,0,2]]*[-1,1,1]][i].astype('f')
def rings(z,spec,seal=False):
 ts=[];last=None
 for x,r in spec:
  pts=[[x,round(y,5),round(h,5)] for h,y in arc(z,0,r,0,360,40)[:-1]]
  if last is not None:
   for j in range(len(pts)):
    k=(j+1)%len(pts)
    ts.extend([[last[k],last[j],pts[j]],[last[k],pts[j],pts[k]]])
  last=pts
 if seal:
  for j in range(len(pts)):ts.append([[x,0,z],pts[(j+1)%len(pts)],pts[j]])
 return np.array(ts,dtype='f')
def insert(z,x,r):
 return rings(z,[(x,r+.25),(x-.25,r),(x-DEPTH,r)],True)
def foot(front):
 top=side(plate([(58,-14)]+arc(108,0,14,-90,90,40)+[(58,14)],[(z,0,3.15) for z in heights],54,10))
 for z in heights:
  k=(np.hypot(top[:,:,1],top[:,:,2]-z)<3.2).all(1)&(np.ptp(top[:,:,0],axis=1)>0)
  rim=top[k];rim=rim[rim[:,:,0]==64];rim=np.unique(rim,axis=0)
  rim=rim[np.argsort(np.arctan2(rim[:,1],rim[:,2]-z))]
  pieces=[]
  for x,r in [(62.55,1.7),(54,1.7),(54,3.15)]:
   q=rim.copy();q[:,0]=x
   if r<3:
    if x==62.55:q[:,1:]=(q[:,1:]-[0,z])*(r/3.15)+[0,z]
   else:q=outer.copy();q[:,0]=54
   if x==62.55:outer=rim.copy()
   for j in range(len(q)):
    n=(j+1)%len(q)
    pieces.extend([[rim[n],rim[j],q[j]],[rim[n],q[j],q[n]]])
   rim=q
  top=np.concatenate([top[~k],pieces])
 top=top[~(top[:,:,2]==58).all(1)]
 # Match the four rectangular corners at the lower tab
 a=top[top[:,:,2]==58];assert len(np.unique(a,axis=0))==4
 tris=list(top)
 def ring(z,d):
  # rounded rectangle with centerline taper
  X=59+(29 if not front else 26)*d
  W=10+(58 if not front else 52)*d
  Y=0 if front else -18*d
  H=28+(68 if front else 102)*d
  R=(30 if front else 33)*d
  return np.array([[x,y,z] for x,y in rr(X,Y,W,H,R)])
 layers=[(0,1),(4,1),(6,.996),(8,.98),(10,.95),(14,.87),(38,.30),(46,.14),(52,.045),(56,.007),(58,0)]
 prev=None
 for z,d in layers:
  cur=ring(z,d)
  for j in range(len(cur)):
   k=(j+1)%len(cur)
   if prev is None:tris.append([[85,0,0],cur[k],cur[j]])
   else:
    tris.append([prev[j],prev[k],cur[k]])
    if not np.array_equal(cur[k],cur[j]):tris.append([prev[j],cur[k],cur[j]])
  prev=cur
 return np.array(tris,dtype='f')
parts={k:transform(foot(i==2),i) for i,k in enumerate(['Right','Left','Front'])}
if __name__=='__main__':
 for name,t in parts.items():
  stl(name,t-t.min((0,1)))
  q=t[(t[:,:,2]==0).all(1)];print('sole area',abs(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])[:,2].sum())/2)

