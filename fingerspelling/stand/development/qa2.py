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
   d=np.linalg.norm(a+u*np.clip(-(a*u).sum(1)/((u*u).sum(1)+1e-12),0,1)[:,None],axis=1)
   assert d.min()>3.38,(k,d.min())
assert (out/'Stand-S02.step').read_text().count('FACETED_BREP(')==7
(out/'geometry.txt').write_text(f"""All 7 stand meshes passed opposite edge pairing, positive signed volume and nonzero triangle checks.
Tie rod bores: minimum projected edge radius above 3.38 along all through paths.
Maximum original shell radius across collar height: {max(r):.4f} mm.
Minimum nominal faceted collar radial gap: {49.2*m.cos(m.pi/40)-max(r):.3f} mm.
Inside faces of towers at 52 mm from center vs 47.95 maximum shell half width.
Deck top z=10, rear rotor z=34.2. Gap 24.2. Lower yoke opening 68 wide at rear.
Bench bolt spacing 242 x 176. No physical or strength test performed.""")
with zipfile.ZipFile('DexKit-Stand-S02.zip','w',8) as f:
 for p in out.iterdir():f.write(p,p.name)
with zipfile.ZipFile('DexKit-Stand-S02.zip') as f:print(f.testzip(),len(f.namelist()))
