"""DexKit open stand, millimetres. Python 3 + numpy. Rebuild from the project directory."""
import math as m, numpy as np,struct,os,collections
from pathlib import Path
out=Path('S03');out.mkdir(exist_ok=True)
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
# Profile in height and depth. Two identical pieces, rotated 180 degrees.
profile=[(0,-91),(8,-91),(17,-87),(62,-32),(72,-19),(82,-14),(125,-14),(131,-12),(134,-6),(134,6),(131,12),(125,14),(82,14),(72,19),(62,32),(17,87),(8,91),(0,91),(0,57),(8,55),(40,16),(45,8),(46,0),(45,-8),(40,-16),(8,-55),(0,-57)]
holes=[(83,0,1.75),(122,0,1.75)]
def side(t):
 z,y,x=t.transpose(2,0,1)
 return np.stack([x,y,z],axis=2)[:,::-1].copy()
leg=side(plate(profile,holes,54,10))
leg[:,:,0]+=np.maximum(0,72-leg[:,:,2])*.5
parts={'Right':leg,'Left':(leg*[-1,-1,1]).astype('f')}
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
if __name__=='__main__':
 for name,t in parts.items():stl(name,t)
