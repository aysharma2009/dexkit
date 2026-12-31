from design import *
from PIL import Image
import numpy as np
import hashlib
layout=build()
name=json.loads((R/'winner.json').read_text())['config'];v=layout[name]
order=[i for i in b.order if i in v]
routes=[];stations=[];marks=[];splines=[];axes=[]
for i in order:
 c=b.curve(i,v[i]);s=c['stations']
 a=c['row'].copy();a.update(state='route from scratch',config=name,min_full_tube_radius_mm=screen.radius(i,v[i])[0])
 if i==4:a['role']='Index diagonal'
 routes.append(a);stations.extend(s)
 for item in s[5:]:
  f=b.off(i,item)
  marks.append({**item,'nominal_side_offset_mm':round(f,4),'toward':'pinky' if f>0 else 'thumb','next':('tie' if 'KNOT' in item['event'] else 'under textile' if 'IN' in item['event'] else 'above textile')})
 for q,h in zip(c['P'],c['S']):
  splines.append(dict(id=i,arc_mm=round(h,4),**b.R.xyz(q)))
 for x in range(90,227):
  axes.append(dict(id=i,x_mm=x,z_mm=b.axis(i,x)))
pairs=[screen.precise(i,v[i],j,v[j]) for i,j in itertools.combinations(sorted(v),2)]
assert all(p['distance_mm']>3.5 and not p['projection_cross'] for p in pairs)
assert min(t['min_full_tube_radius_mm'] for t in routes)>=6.5
for fn,q in [('routes',routes),('stations',stations),('stitch_sequence',marks),('centerlines',splines),('axes',axes),('pair_clearance',pairs)]:b.write(R/'cad'/(fn+'.csv'),q)
# Sample green uppermost line on the supplied front orthographic screenshot.
# Register using wrist X=25, middle tip X=236.6 and wrist row midpoint.
source=Path.home()/'.gemini/antigravity/scratch/dexkit-docs/Hand_Front.png'
assert hashlib.sha256(source.read_bytes()).hexdigest()==json.loads((old/'audit/sources.json').read_text())['sha256']['Hand_Front.png']
pix=np.asarray(Image.open(source).convert('RGB')).astype(float)
assert pix.shape[:2]==(692,1472)
trace=[]
for u in range(359,848):
 col=pix[:,u];ys=np.where((col[:,1]-col[:,0]>23)&(col[:,1]-col[:,2]>23))[0]
 if not len(ys) or ys[0]>385:continue  # Reject columns where only the lower routes are visible.
 yy=np.mean(ys[ys<ys[0]+5]);scale=(1021-313)/(236.6-25)
 trace.append(dict(u_px=u,v_px=yy,x_mm=25+(u-313)/scale,z_mm=(413-yy)/scale))
assert len(trace)>450 and max(abs(np.diff([x['v_px'] for x in trace])))<5
b.write(R/'cad/king_palm_trace.csv',trace)
print('winner',name,len(marks),'holes',len(trace),'pixels')
for d in routes:print(d['id'],d['port'],d['offset_IN1_mm'],d['offset_knot_mm'],d['bites'],d['exposed_mm'],d['G1_G2_G3_from_IN1_wristward_mm'])
