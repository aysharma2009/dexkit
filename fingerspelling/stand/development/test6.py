from s06 import *
import shutil
a=np.load('rear4.npy')
t=parts['Wrap']
def clip(tri,j,h,s):
 p=[]
 for u,v in zip(tri,tri[1:]+tri[:1]):
  x=(u[j]-h)*s;y=(v[j]-h)*s
  if x>=0:p.append(u)
  if x*y<0:p.append(u+(v-u)*(x/(x-y)))
 return p
def candidates(planes):
 k=np.ones(len(a),bool)
 for j,h,s in planes:k &= ((a[:,:,j]-h)*s).max(1)>=0
 for tri in a[k]:
  p=list(tri.astype(float))
  for j,h,s in planes:p=clip(p,j,h,s)
  yield from p
for planes in [[(1,0,1)],[(0,-46,-1)],[(0,46,1)]]:
 p=np.array(list(candidates([(2,58,-1)]+planes)))
 r=np.hypot(p[:,0],p[:,1]).max()
 print('Lower shell maximum radius outside channel',r)
 assert r<54.3
for axis,sign in [(0,1),(0,-1),(1,1)]:
 p=np.array(list(candidates([(2,122,-1),(1-axis,-14,1),(1-axis,14,-1)])))
 assert abs((sign*p[:,axis]).max()-54)<.001
 print('Tab radial allowance',54.3-(sign*p[:,axis]).max())
 for z in heights:
  for mesh,x,d in [(t,54.3,3.4),(t,62.85,3.4),(t,64.3,6.3),(a,54,4.65),(a,53.75,4.15),(a,48.5,4.15)]:
   q=mesh.reshape(-1,3);k=(abs(q[:,axis]*sign-x)<.001)&(abs(np.hypot(q[:,1-axis],q[:,2]-z)-d/2)<.001)
   assert k.sum()>=40
# single component by shared edges
parent=list(range(len(t)))
def root(x):
 while parent[x]!=x:
  parent[x]=parent[parent[x]];x=parent[x]
 return x
edges={}
for i,tri in enumerate(t):
 for v,w in zip(tri,np.roll(tri,1,0)):
  key=tuple(sorted([tuple(v),tuple(w)]))
  parent[root(i)]=root(edges.setdefault(key,i))
assert len({root(i) for i in range(len(t))})==1
print('1 connected mesh. Six screw pairs checked.')
b=np.load('inputs/B5.npz')['v'];print('Loose timing pulley OD',np.ptp(b[:,:2],axis=0))
flat=t[(t[:,:,2]==0).all(1)]
base=set()
for tri in flat:
 for a,b in zip(tri,np.roll(tri,1,0)):
  x,y=tuple(a[:2]),tuple(b[:2])
  if (y,x) in base:base.remove((y,x))
  else:base.add((x,y))
links=dict(base);p=[min(links)]
while len(p)<len(links):p.append(links[p[-1]])
assert links[p[-1]]==p[0] and len(set(p))==len(links)
points=' '.join('%.4f,%.4f'%(110+x,111-y) for x,y in p)
(out/'Grip-S06.svg').write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" width="220mm" height="236mm" viewBox="0 0 220 236"><polygon points="{points}" fill="none" stroke="black" stroke-width=".22"/><path d="M85 218v4m0-2h50m0-2v4" stroke="black" stroke-width=".25"/><text x="110" y="229" text-anchor="middle" font-size="4">50 mm check / print at 100%</text></svg>""")
for file in ['Rear-S04.stl','Fit-test.stl']:shutil.copy(Path('S04')/file,out/file)

