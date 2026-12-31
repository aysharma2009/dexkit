from s02 import *
from collections import defaultdict
import base64,json
scene=[]
def add(name,col,t):
 t=np.array(t,dtype='f')
 print(name,len(t),t.min((0,1)).round(2),t.max((0,1)).round(2))
 scene.append((name,col,t))
for k,t in parts.items():add(k,'1b8586' if k in ['Yoke','Collar'] else '456076' if k=='Deck' else '98b3c0',t)
def mesh(k):
 a=np.load('inputs/'+k+'.npz');return a['v'],a['t']
for k,y,z in [('B1',-12.025,59.9490662),('B0',4.35,295.7-89.9009247)]:
 v,t=mesh(k);v=v*[-1,1,-1]+[0,y,z+seat]
 if k=='B1':
  for x,y,r in pilot:
   p=v[(abs(v[:,2]-seat)<.001)&(np.linalg.norm(v[:,:2]-[x,y],axis=1)<1)]
   assert len(p)>80 and np.max(abs((p.min(0)+p.max(0))[:2]/2-[x,y]))<.002
 add(k,'b2c1cf' if k=='B1' else 'd2dce4',v[t])
bottom=seat-14.8
for k,shift,s in [('I1',83.615,[1,1,1]),('I0',240.115,[-1,1,-1])]:
 v,t=mesh(k);v=v*s+[0,0,bottom+shift]
 if k=='I1':
  a=v[v[:,2]<=seat+.01];assert np.linalg.norm(a[:,:2],axis=1).max()<41
  print('radius',np.linalg.norm(a[:,:2],axis=1).max(),'gap',a[:,2].min()-base)
  mask=np.max(v[t,2],axis=1)<seat+1
  add('Roll','e47b31',v[t[mask]])
  t=t[~mask]
 # lightweight preview for internal geometry
 _,ix,idx=np.unique(np.rint(v/.72).astype(int),axis=0,return_index=True,return_inverse=True)
 t=idx.ravel()[t];t=t[(np.diff(np.sort(t),axis=1)>0).all(1)]
 add(k,'395269',v[ix][t])
p=[];f=defaultdict(list)
for l in open('inputs/Surface.obj'):
 if l.startswith('o '):k=l.split()[1].split('_')[0]
 if l.startswith('v '):p.append(list(map(float,l.split()[1:])))
 if l.startswith('f '):f[k].append([int(a)-1 for a in l.split()[1:]])
p=np.array(p)[:,[0,2,1]]+[0,0,bottom+317]
for k,c in [('foam','e4b993'),('servo','233749'),('pulley','db8b3a'),('rail','809496')]:add(k,c,p[f[k]])
for j,x in enumerate([-107,107]):add('Foot'+str(j),'263b47',plate(rr(x,0,14,218,6),[],-10,10))
for i,z in enumerate([seat+3.5,seat+285.85]):
 ring=plate(arc(0,0,44.45,0,360,100)[:-1],[(0,0,38.1)],z,6.35)
 add('Bearing'+str(i),'71909a',ring)
# Both pilots and through bolts shown without their thread detail
for j,(x,y,r) in enumerate(bolts+pilot):
 h=330 if j<4 else 9
 z=0 if j<4 else seat-thick
 def cyl(radius,b,hh):return plate(arc(x,y,radius,0,360,32)[:-1],[],b,hh)
 add('Bolt'+str(j),'283e51',np.concatenate([cyl(3 if j<4 else 1,z,h),np.concatenate([cyl(6,330,6),cyl(6,-6,6)]) if j<4 else cyl(2.1,z-1.6,1.6)]))
add('Liner','233749',plate(arc(0,0,49.2,0,360,120)[:-1],[(0,0,47.95)],310,20))
with open('scene2.bin','wb') as b:
 meta=[]
 for name,col,t in scene:
  meta.append([name,col,len(t)])
  b.write(t.tobytes())
Path('meta2.json').write_text(json.dumps(meta))

