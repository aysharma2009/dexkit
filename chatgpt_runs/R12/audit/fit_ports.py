"""Independent cross-section fit to the inner forearm mesh. This is NOT the wrist drawing."""
from pathlib import Path
import numpy as np,re,zipfile,csv
root=Path(__file__).resolve().parents[1]
f=next((root.parent/'R07/inputs').glob('Inner*.3mf'))
with zipfile.ZipFile(f) as z:
 s=z.read('3D/3dmodel.model')
v=re.findall(rb'<object id="(\d+)"[^>]*>(.*?)</object>',s,re.S)[0][1]
a=np.array(re.findall(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',v),float)
with (root/'audit/forearm_fit.csv').open('w',newline='') as out:
 w=csv.writer(out)
 w.writerow(['section_native_Z','center_native_X','center_native_Y','radius_mm','rms_fit_mm','vertices'])
 for y in [-17,17]:
  for x in [10,6,2,-2,-6,-10]:
   b=a[(abs(a[:,2]+76.885)<.0001)&(np.hypot(a[:,0]-x,a[:,1]-y)<2),:2]
   m=np.linalg.lstsq(np.c_[2*b,np.ones(len(b))],(b*b).sum(1),rcond=None)[0]
   c=m[:2];r=np.sqrt(m[2]+c@c)
   assert len(b)>100 and abs(r-1.675)<.002
   w.writerow([-76.885,*c,r,np.sqrt(np.mean((np.linalg.norm(b-c,axis=1)-r)**2)),len(b)])
