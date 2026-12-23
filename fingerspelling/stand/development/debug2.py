from s02 import *
import ast,zipfile
ast.parse((out/'Stand-S02.FCMacro').read_text())
a=np.load('inputs/B0.npz');v=a['v']*[-1,1,-1]+[0,4.35,254.7990753];tri=v[a['t']]
q=v[(v[:,2]>=310)&(v[:,2]<=330)]
r=[np.linalg.norm(q[:,:2],axis=1).max(initial=0)]
for h in [310,330]:
 a=tri.reshape(-1,3);b=np.roll(tri,1,axis=1).reshape(-1,3);k=(a[:,2]<h)&(b[:,2]>=h);a=a[k];b=b[k];p=a+(b-a)*((h-a[:,2])/(b[:,2]-a[:,2]))[:,None];r.append(np.linalg.norm(p[:,:2],axis=1).max())
assert max(r)<48
for k,t in parts.items():
 for x,y,rad in bolts:
  if t[:,:,0].min()<x<t[:,:,0].max():
   a=t.reshape(-1,3)[:,:2]-[x,y];b=np.roll(t,1,axis=1).reshape(-1,3)[:,:2]-[x,y];u=b-a
   d=np.linalg.norm(a-u*np.clip((a*u).sum(1)/((u*u).sum(1)+1e-12),0,1)[:,None],axis=1)
   if d.min()<3.38:print(k,x,y,d.min(),a[d.argmin()],b[d.argmin()])
