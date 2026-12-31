from OCP.STEPControl import STEPControl_Reader
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.GeomAbs import GeomAbs_Cylinder
from pathlib import Path
from collections import Counter
import numpy as np, csv,ast,zipfile
for f in [next(Path('../R07/inputs').glob('*.step')), Path.home()/'Downloads/DexHand XArm/Wrist.STEP']:
 r=STEPControl_Reader();r.ReadFile(str(f));r.TransferRoots();e=TopExp_Explorer(r.OneShape(),TopAbs_FACE)
 cyl=set()
 while e.More():
  a=BRepAdaptor_Surface(TopoDS.Face(e.Current()))
  if a.GetType()==GeomAbs_Cylinder:
   c=a.Cylinder();cyl.add(tuple(round(x,3) for x in (c.Radius(),*c.Location().Coord(),*c.Axis().Direction().Coord())))
  e.Next()
 print(f,len(cyl),sorted(cyl)[:35])
z=zipfile.ZipFile(next(Path('../R07/inputs').glob('Batch*')))
print(z.namelist()[:25])
for l in z.read('Metadata/Slic3r_PE_model.config').decode().splitlines():
 if 'name"' in l:print(l[:92])
f=Path.home()/'.gemini/antigravity/scratch/dexkit-bench/results/TRUE_MAP_ablation_10to1.csv'
r=list(csv.DictReader(f.open()));print(len(r),Counter(i['status'] for i in r),sorted(int(x['max_drift']) for x in r))
for L in sorted(set(x['letter'] for x in r)):
 g=[x for x in r if x['letter']==L]
 print(L,len([i for i in g if int(i['max_drift'])>50]),[(i['stage_n'],list(ast.literal_eval(i['cmd_offsets']))) for i in g if i['stage_n'] in ['10','7','6','5','4']])
