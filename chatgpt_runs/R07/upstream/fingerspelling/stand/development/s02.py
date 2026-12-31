"""DexKit open stand, millimetres. Python 3 + numpy. Rebuild from the project directory."""
import math as m, numpy as np,struct,os,collections
from pathlib import Path
out=Path('S02');out.mkdir(exist_ok=True)
base=10
rise=34
thick=5
seat=base+rise+thick
pitch=68
bolts=[(s*pitch,y,3.4) for s in [-1,1] for y in [-23,23]]
pilot=[(s*39.360855,-22.725,1.2) for s in [-1,1]]+[(0,45.45,1.2)]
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
# Rear belt opening between x +/- 34. Radius 42.25 clears the rotating envelope.
rim=rr(0,0,216,150,20)
theta=m.degrees(m.acos(34/42.25))
rim=rim[:39]+[(-34,-75)]+arc(0,0,42.25,180+theta,-theta,120)+[(34,-75)]+rim[39:]
parts={'Deck':plate(rr(0,0,278,244,33),bolts+[(x,y,4.5) for x in [-121,121] for y in [-88,88]],0,base),
       'Yoke':plate(rim,bolts+pilot,base+rise,thick)}
for s,name in [(-1,'Left'),(1,'Right')]:
 holes=[p for p in bolts if p[0]*s>0]
 parts[name+'Shoe']=plate(rr(s*80,0,56,146,14),holes,base,rise)
 parts[name]=plate(rr(s*67,0,30,38*2,9),holes,seat,261,True)
parts['Collar']=plate(rr(0,0,168,124,30),bolts+[(0,0,49.2)],310,20)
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
