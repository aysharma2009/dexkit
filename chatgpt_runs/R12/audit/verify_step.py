from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'cad'))
from export_step import *
import re
for file,expected in [('reference/Hand Surface with Wrist Mount v2 v2.step',(2,398,796)),('R12_paths.step',(0,12,24)),('R12_stations.step',(0,0,178)),('R12_hand_routes.step',(2,410,998))]:
 solid=read(CAD/file)
 actual=tuple(count(solid,k) for k in [TopAbs_SOLID,TopAbs_EDGE,TopAbs_VERTEX])
 print(file,actual,flush=True)
 assert actual==expected
 if 'stations.' in file or 'hand_routes' in file:
  s=(CAD/file).read_text()
  for a in csv.DictReader((CAD/'stations.csv').open()):
   assert s.count("CARTESIAN_POINT('"+a['port']+" "+a['event']+"'")==1,(file,a)
 if 'paths.' in file or 'hand_routes' in file:
  assert len(re.findall("PRODUCT\\('ID", (CAD/file).read_text()))==12
