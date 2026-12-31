from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy import ndimage as ndi
ROOT=Path(__file__).resolve().parents[1]
IN=ROOT/'cad/reference'
from functools import lru_cache
@lru_cache(None)
def surface():
 # Rasterize both solids along Y at 0.2 mm. Table indices are [X, Z+85].
 path=ROOT/'audit'/'depth.npz'
 if path.exists():
  o=np.load(path);return o['lo'],o['hi']
 low=np.ones((1251,851))*np.inf;high=-low
 for obj in [0,1]:
  for tri in np.load(IN/f'solid{obj}.npy'):
   a,b,c=tri[:,[0,2]]*5+[0,425];u=b-a;v=c-a;det=u[0]*v[1]-u[1]*v[0]
   if abs(det)<1.e-8:continue
   x,z=np.ceil(np.minimum(np.minimum(a,b),c)).astype(int)
   X,Z=np.floor(np.maximum(np.maximum(a,b),c)).astype(int)+1
   if x>=X or z>=Z:continue
   i,j=np.ogrid[x:X,z:Z];i=i-a[0];j=j-a[1]
   s=(i*v[1]-j*v[0])/det;t=(j*u[0]-i*u[1])/det
   valid=(s>=-1.e-8)&(t>=-1.e-8)&(s+t<=1+1.e-8)
   y=tri[0,1]+s*(tri[1,1]-tri[0,1])+t*(tri[2,1]-tri[0,1])
   for A,f in [(low,np.minimum),(high,np.maximum)]:
    sub=A[x:X,z:Z];f(sub,y,out=sub,where=valid)
 low[~np.isfinite(low)]=np.nan;high[~np.isfinite(high)]=np.nan
 np.savez_compressed(path,lo=low,hi=high)
 return low,high
if __name__=='__main__':
 a,b=surface()
 for x in [25,30,40,50,65,80,90,100,110,118,125,130,135,140,145,150,155,160,165,170,175,180,185,190,193,195,200,205,210,215,220,225,230,235]:
  print(x,[(round(j[0].start/5-85,1),round(j[0].stop/5-85,1)) for j in ndi.find_objects(ndi.label(np.isfinite(a[x*5]))[0])],np.round([a[x*5,425],b[x*5,425]],2))
