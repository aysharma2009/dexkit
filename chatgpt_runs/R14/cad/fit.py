"""Geometric limits for existing tubes on the unstrained hand. No actuators."""
from pathlib import Path
import csv,numpy as np,itertools
from scipy.spatial import cKDTree
root=Path(__file__).resolve().parent
def records(f):return list(csv.DictReader(open(root/f)))
def save(f,g):
 with open(root/f,'w',newline='') as h:
  w=csv.DictWriter(h,list(g[0]));w.writeheader();w.writerows(g)
sel=records('routes.csv')
st=records('stations.csv')
paths=records('centerlines.csv')
def xyz(r):return np.array([float(r[k+'_mm']) for k in 'xyz'])
ports={r['id']:r['port'] for r in sel}
exposed={};tubes={};bridges={}
for i in ports:
 q={a['event']:a for a in st if a['id']==i}
 t=[r for r in paths if r['id']==i and float(r['arc_mm'])<float(q['IN1']['from_wrist_mm'])]
 tubes[i]=np.array([xyz(a) for a in t]+[xyz(q['IN1'])])
 exposed[i]=np.array([xyz(a) for a in t if float(a['x_mm'])>=45]+[xyz(q['IN1'])])
 bridges[i]=np.array([xyz(q['G'+str(k)]) for k in (1,2,3)])
def dist(a,b):
 return round(cKDTree(a).query(b)[0].min(),5)
g=[]
for i,j in itertools.combinations(ports,2):
 g.append(dict(id_a=i,id_b=j,face_pair=ports[i][0]+ports[j][0],tube_center_mm=dist(tubes[i],tubes[j]),exposed_center_mm=dist(exposed[i],exposed[j]),bridge_centers_mm=dist(bridges[i],bridges[j]),bridge_to_other_center_mm=min(dist(bridges[i],exposed[j]),dist(bridges[j],exposed[i]))))
save('tube_fit.csv',g)
for k in list(g[0])[3:]:
 a=min(g,key=lambda x:x[k]);print(k,a['id_a'],a['id_b'],a[k])
