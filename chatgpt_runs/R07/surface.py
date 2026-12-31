import glob,numpy as np
from OCP.STEPControl import STEPControl_Reader
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRep import BRep_Tool
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE,TopAbs_SOLID
from OCP.TopoDS import TopoDS
from OCP.TopLoc import TopLoc_Location
r=STEPControl_Reader()
r.ReadFile(glob.glob('inputs/*.step')[0]);r.TransferRoots()
e=TopExp_Explorer(r.OneShape(),TopAbs_SOLID)
n=0
while e.More():
 s=e.Current(); BRepMesh_IncrementalMesh(s,.12,False,.18,True)
 f=TopExp_Explorer(s,TopAbs_FACE); tri=[]
 while f.More():
  loc=TopLoc_Location();m=BRep_Tool.Triangulation_s(TopoDS.Face(f.Current()),loc)
  v=np.array([m.Node(i+1).Transformed(loc.Transformation()).Coord() for i in range(m.NbNodes())])
  tri.append(v[np.array([m.Triangle(i+1).Get() for i in range(m.NbTriangles())])-1]);f.Next()
 t=np.concatenate(tri);print(n,len(tri),t.shape,t.min((0,1)),t.max((0,1)));np.save('solid%d'%n,t);e.Next();n+=1
