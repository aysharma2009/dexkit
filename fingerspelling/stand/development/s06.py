"""DexKit open stand, millimetres. Python 3 + numpy. Rebuild from the project directory."""
import math as m, numpy as np,struct,os,collections
from pathlib import Path
out=Path('S06');out.mkdir(exist_ok=True)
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
def refine(v,f):
 # Catmull-Clark on the control cage, leaving circular machining details for last
 n=len(v);m=len(f)
 fc=v[f].mean(1)
 edges=np.stack((f,np.roll(f,-1,1)),2).reshape(-1,2)
 e,i,c=np.unique(np.sort(edges,axis=1),axis=0,return_inverse=True,return_counts=True)
 i=i.ravel();assert c.max()==2
 mid=v[e].mean(1);ep=mid*2
 np.add.at(ep,i,np.repeat(fc,4,0));ep/=4
 ep[c==1]=mid[c==1]
 d=np.bincount(f.ravel())[:,None]
 s=np.zeros_like(v)
 np.add.at(s,f.ravel(),np.repeat(fc,4,0))
 np.add.at(s,e.ravel(),np.repeat(2*mid,2,0))
 vp=(s/d+(d-3)*v)/d
 b=e[c==1];idx=np.unique(b)
 vp[idx]=v[idx]*.75
 np.add.at(vp,b.ravel(),v[b[:,::-1].ravel()]/8)
 edgeid=i.reshape(-1,4)+n
 nf=np.stack((f,edgeid,np.broadcast_to((n+len(e)+np.arange(m))[:,None],f.shape),np.roll(edgeid,1,1)),2)
 return np.vstack((vp,ep,fc)),nf.reshape(-1,4)

def cage():
 faces=[]
 def quad(*p):faces.append(p)
 def surface(p,q,reverse=False,exclude=()):
  for j in range(len(p)-1):
   if j not in exclude:
    face=[p[j],p[j+1],q[j+1],q[j]]
    quad(*(face[::-1] if reverse else face))
 def rail(x,z):
  r=m.hypot(x,14);a=m.atan2(14,x);b=m.acos(46/r)
  p=[];tabs=[]
  for j,(start,end,num) in enumerate([(-b,-a,6),(a,m.pi/2-a,7),(m.pi/2+a,m.pi-a,7),(m.pi+a,m.pi+b,6)]):
   ang=np.linspace(start,end,num+1)
   if j==0:ang[1]=start+.046
   if j==3:ang[-2]=end-.046
   p.extend([[r*m.cos(t),r*m.sin(t),z] for t in ang])
   if j<3:
    tabs.append(len(p)-1)
    for y in [-10,-5,5,10]:p.append([[x,y,z],[-y,x,z],[-x,-y,z]][j])
  return np.round(p,7),tabs
 def sheet(xs,z):
  return [rail(x,z)[0] for x in xs]
 def ends(p,q):
  for ix,rev in [(0,False),(-1,True)]:surface([r[ix] for r in p],[r[ix] for r in q],rev)
 bottom=sheet([54.3,55.8,75,103.5,105],0)
 upper=sheet([54.3,57.3,59.3,61.3,64.3],58)
 for l,r in zip(bottom,bottom[1:]):surface(l,r)
 tabs=rail(54.3,58)[1]
 for l,r in zip(upper,upper[1:]):surface(l,r,True,[i+j for i in tabs for j in range(5)])
 prev=bottom
 for z in [1.4,4.9,8,45,58]:
  w=105-40.7*max(0,z-5)/53
  cur=upper if z==58 else sheet([54.3,55.8,(54.3+w)/2,w-1.5,w],z)
  surface(prev[0],cur[0],True);surface(prev[-1],cur[-1]);ends(prev,cur)
  prev=cur
 for i in tabs:
  prev=[p[i:i+6] for p in upper]
  for z in [68,78,91,103,113,118,122]:
   cur=np.array(prev).copy();cur[:,:,2]=z
   if z==118:cur[:,[0,-1],:2]*=1
   if z==122:
    tangent=(cur[0,-1]-cur[0,0])/28
    cur+=np.array([6,3,0,0,-3,-6])[None,:,None]*tangent
   elif z==118:
    tangent=(cur[0,-1]-cur[0,0])/28
    cur+=np.array([1.5,.5,0,0,-.5,-1.5])[None,:,None]*tangent
   for ix,rev in [(0,True),(-1,False)]:surface(prev[ix],cur[ix],rev,[2] if z in (78,113) else [])
   ends(prev,cur);prev=cur
  for l,r in zip(prev,prev[1:]):surface(l,r,True)
 v,f=np.unique(np.array(faces).reshape(-1,3),axis=0,return_inverse=True)
 return v,f.reshape(-1,4)

def wrap():
 v,f=cage()
 for _ in range(3):v,f=refine(v,f)
 edge=np.stack((f,np.roll(f,-1,1)),2).reshape(-1,2)
 _,i,c=np.unique(np.sort(edge,axis=1),axis=0,return_index=True,return_counts=True)
 boundary=edge[i[c==1]]
 assert len(boundary)==384
 ts=list(v[f[:,[0,1,2]]])+list(v[f[:,[0,2,3]]])
 for u in [np.array([1,0,0]),np.array([-1,0,0]),np.array([0,1,0])]:
  w=np.array([-u[1],u[0],0]);vertical=np.array([0,0,1])
  for z in heights:
   def loop(x):
    ids=np.unique(boundary)
    p=v[ids];p=p[(abs(p@u-x)<.01)&(abs(p[:,2]-z)<7)]
    assert len(p)==32,(len(p),x,u,z)
    return p[np.argsort(np.arctan2(p@w,p[:,2]-z))]
   start=loop(64.3);end=loop(54.3)
   theta=np.arctan2(start@w,start[:,2]-z)
   unit=np.sin(theta)[:,None]*w+np.cos(theta)[:,None]*vertical
   for target in [x*u+z*vertical+r*unit for x,r in [(64.3,3.15),(62.85,1.7),(54.3,1.7)]]+[end]:
    for j in range(len(start)):
     k=(j+1)%len(start)
     ts.extend([[start[k],start[j],target[j]],[start[k],target[j],target[k]]])
    start=target
 return np.asarray(ts,dtype='f')


parts={'Wrap':wrap()}
if __name__=='__main__':
 t=parts['Wrap']
 stl('Wrap-S06',t)
 a=t[(t[:,:,2]==0).all(1)]
 print('Flat contact mm2',abs(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])[:,2].sum())/2)

