from card import *
CAD=R/'cad'
route=lambda i:b.curve(i,v[i])
port={i:route(i)['stations'][0]['port'] for i in v}
names={i:b.R.names[i] for i in v}
action=lambda i:'R14 PINK' 
from OCP.STEPControl import STEPControl_Reader,STEPControl_Writer,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Compound
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge,BRepBuilderAPI_MakeVertex
from OCP.Geom import Geom_BSplineCurve
from OCP.collections import Array1_gp_Pnt as TColgp_Array1OfPnt
from OCP.collections import Array1_double as TColStd_Array1OfReal,Array1_int as TColStd_Array1OfInteger
from OCP.gp import gp_Pnt
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID,TopAbs_EDGE,TopAbs_VERTEX
from OCP.BRepCheck import BRepCheck_Analyzer
def read(f):
 r=STEPControl_Reader();assert r.ReadFile(str(f))==IFSelect_RetDone;r.TransferRoots();return r.OneShape()
def count(s,t):
 e=TopExp_Explorer(s,t);k=0
 while e.More():k+=1;e.Next()
 return k
def add_curve(r):
 spl=r['spl'];t,n=np.unique(spl.t,return_counts=True)
 pts=TColgp_Array1OfPnt(1,len(spl.c));kn=TColStd_Array1OfReal(1,len(t));mult=TColStd_Array1OfInteger(1,len(t))
 for i,p in enumerate(spl.c):pts.SetValue(i+1,gp_Pnt(*p))
 for i,k in enumerate(t):kn.SetValue(i+1,k);mult.SetValue(i+1,int(n[i]))
 curve=Geom_BSplineCurve(pts,kn,mult,spl.k,False)
 return BRepBuilderAPI_MakeEdge(curve).Edge()
def save(name,items,ns,ne):
 w=STEPControl_Writer()
 for label,item in items:
  assert w.Transfer(item,STEPControl_AsIs)==IFSelect_RetDone
 f=CAD/name
 assert w.Write(str(f))==IFSelect_RetDone
 s=read(f); n=count(s,TopAbs_SOLID);e=count(s,TopAbs_EDGE)
 print('CHECK',name,n,'solids',e,'edges',count(s,TopAbs_VERTEX),'vertex uses',flush=True)
 assert n==ns and e==ne
if __name__=='__main__':
 raw=read(next((old/'cad/reference').glob('*.step')));n=count(raw,TopAbs_SOLID);e=count(raw,TopAbs_EDGE)
 print('SOURCE',n,e)
 lines=[];dots=[];bb=BRep_Builder()
 for i in order:
  r=route(i);edge=add_curve(r)
  assert BRepCheck_Analyzer(edge).IsValid()
  lines.append((str(i),edge))
  pts=TopoDS_Compound();bb.MakeCompound(pts)
  for a in r['stations']:
   bb.Add(pts,BRepBuilderAPI_MakeVertex(gp_Pnt(*[a[k] for k in ['x_mm','y_mm','z_mm']])).Vertex())
  dots.append((str(i),pts))
 save('R14_paths.step',lines,0,len(order))
 save('R14_stations.step',dots,0,0)
 save('R14_hand_routes.step',[('reference',raw)]+lines+dots,n,e+len(order))


import re
for filename in ['R14_hand_routes','R14_stations','R14_paths']:
 f=CAD/(filename+'.step')
 s=f.read_text()
 labels=['ID%02d %s %s %s'%(i,port[i],names[i],action(i)) for i in order]
 dots=['Stations '+x for x in labels]
 ids=(['Reference ONLY','Reference foam','Reference wrist']+labels+dots if 'hand' in filename else dots if 'stations' in filename else labels)
 vals=re.findall(r"PRODUCT\('([^']+)'",s)
 if vals!=ids:
  assert len(vals)==len(ids)
  for old,new in zip(vals,ids):s=s.replace("'"+old+"'","'"+new+"'")
  if dots[0] in s:
   r=list(csv.DictReader(open(CAD/'stations.csv')));j=iter(r)
   def fix(m):
    text=m[0]
    if text.endswith('(0.,0.,0.))'):return text
    if 'CARTESIAN_POINT' not in text:return text
    a=next(j)
    return text.replace("''","'"+a['port']+' '+a['event']+"'")
   start=s.index("PRODUCT('Stations")
   tail=re.sub(r"CARTESIAN_POINT\('',\([^)]*?\)\)",fix,s[start:])
   assert next(j,None) is None
   s=s[:start]+tail
  f.write_text(s)
 raw=read(f)
 print(filename,count(raw,TopAbs_SOLID),count(raw,TopAbs_EDGE),count(raw,TopAbs_VERTEX),flush=True)
