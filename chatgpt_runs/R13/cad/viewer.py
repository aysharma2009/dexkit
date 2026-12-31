"""Offline viewer with depth-tested triangulated reference and selectable design curves."""
from base import *
import base64,csv,json
from collections import defaultdict
D=ROOT/'cad'
mesh=[]
for n in (0,1):
 t=np.load(IN/f'solid{n}.npy')
 mesh.append(t.astype('<f4').tobytes())
read=lambda f:list(csv.DictReader(open(D/f)))
rows=read('routes.csv')
samples=defaultdict(list);points=defaultdict(list)
for r in read('centerlines.csv'):samples[r['id']].append([float(r[k]) for k in ['x_mm','y_mm','z_mm','arc_mm']])
for r in read('stations.csv'):points[r['id']].append([float(r[k]) for k in ['x_mm','y_mm','z_mm','from_wrist_mm']]+[r['event'],float(r['from_first_hole_mm'])])
for a in rows:
 i=a['id'];a['path']=samples[i][::5]+samples[i][-1:];a['pts']=points[i]
t=(D/'viewer.html.in').read_text()
for k,v in enumerate(mesh): t=t.replace('SURFACE'+str(k),base64.b64encode(v).decode())
t=t.replace('DECISIONS',json.dumps(read('wrist_ports.csv'))).replace('ROUTEDATA',json.dumps(rows,separators=(',',':')))
(ROOT/'R13_viewer.html').write_text(t)
