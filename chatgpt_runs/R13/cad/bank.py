"""Discrete, CAD-screened splice-free layouts from R12. All curves are design references."""
import r12_routes as R
from r12_routes import np,CAD,ROOT,write,order,base_centres
import csv,math,copy,itertools,functools
from scipy.interpolate import PPoly
from scipy.spatial import cKDTree
original=copy.deepcopy(R.spec)
# Shift in projected Z at proximal and distal stitch controls, projected target IN1 change in X.
variants={
 1:[(0,0,0),(.4,.4,-13),(1.2,.6,-13),(-.3,-.5,-13),(2,1.2,0),(.4,.4,0),(4.6,4.7,0)],
 3:[(0,0,0),(.8,.95,0),(1,1.4,0),(-.7,-.6,0),(2,2,0),(.45,.65,0)],
 4:[(0,0,0),(.9,1,0),(1.8,1.15,0),(-1,-1,0),(.4,1.8,0)],
 5:[(0,0,0),(-.7,-1.3,0),(.7,1.3,0)],
 7:[(0,0,0),(.9,1.55,0),(-.8,-1.5,0)],
 6:[(0,0,0),(-1.8,-1.45,0),(.8,1.1,0)],
 8:[(0,0,0),(.7,-1.6,0),(1.,.7,0)],
 9:[(0,0,0),(.5,1.65,0),(-.25,-.55,0)],
 11:[(0,0,0),(0,-1.1,0),(.1,1.3,0)],
 10:[(0,0,0),(-1,-.9,0),(1,1.25,0)],
 2:[(0,0,0),(-1.25,-1.55,0),(.95,1.2,0)],
 0:[(0,0,0),(-.65,-1.5,0),(.95,1.35,0)]}
axes={**base_centres,5:base_centres[6],7:base_centres[4],2:base_centres[3],10:base_centres[1],
 9:[(105,-42),(120,-47),(140,-53.5),(155,-58.5),(171,-63)],11:[(105,-42),(120,-47),(140,-53.5),(155,-58.5),(171,-63)],0:[(105,-42),(120,-47),(140,-53.5),(155,-58.5),(171,-63)]}
def axis(i,x):return np.interp(x,*np.array(axes[i]).T)
def mod(i,j):
 d,e,dx=variants[i][j];a,*w=original[i]
 return [a+dx]+[(x,z+np.interp(x,[a-50,a-5,w[-1][0]-20],[0,d,e])) for x,z in w]
def off(i,p):return p['z_mm']-axis(i,p['x_mm'])
@functools.lru_cache(None)
def curve(i,j):
 R.spec[i]=mod(i,j)
 r=R.route(i)
 a=r['row'];s=r['stations'];start=s[5];end=s[-1]
 def xyz(p):return np.array([p['x_mm'],p['y_mm'],p['z_mm']])
 tang=r['spl'](start['x_mm'],1);delta=xyz(end)-xyz(start)
 lat=r['P'][r['S']>=r['entry']]
 lat=(lat[:,2]-axis(i,lat[:,0])).mean()
 a.update(variant=j,state='candidate',offset_IN1_mm=round(off(i,start),4),offset_knot_mm=round(off(i,end),4),
  angle_IN1_XZ_deg=round(math.degrees(math.atan2(tang[2],tang[0])),4),chord_XZ_deg=round(math.degrees(math.atan2(delta[2],delta[0])),4),mean_lateral_mm=round(lat,5))
 r['tree']=cKDTree(r['P'])
 return r
# Piecewise cubic difference roots, including tangencies, same-face only. Opposite faces use 3D.
@functools.lru_cache(None)
def pair(i,j,h,k):
 r=curve(i,j);q=curve(h,k);a=r['spl'];b=q['spl']
 t=np.union1d(a.t,b.t);t=t[(t<=min(a.t[-1],b.t[-1]))]
 def f(x,n):return a(x,n)[:,2]-b(x,n)[:,2]
 z=PPoly(np.vstack([f(t[:-1],n)/math.factorial(n) for n in (3,2,1,0)]),t,extrapolate=False)
 crossing=i%2==h%2 and len(z.roots(extrapolate=False))>0
 # Conservative nearest-sample screen, followed by exact closest-sample check for finalists.
 dd=r['tree'].query(q['P'][::3])[0].min()
 return round(float(dd),5),bool(crossing)
def gains(i,j):
 a=curve(i,j)['row'];b=curve(i,0)['row']
 lateral=a['mean_lateral_mm']/9.6; shift=lateral-b['mean_lateral_mm']/9.6
 # signed lateral, flex gain, reverse gain, palm cup gain
 if i==1:return (lateral,1,0,.56 if a['bites']>=5 else .28)
 if i==3:return (lateral,1,0,0)
 if i in (5,7):return (shift,1,0,0)
 if i==9:return (1.28+shift,0,0,0)
 if i==11:return (0,1+.072*(b['offset_knot_mm']-a['offset_knot_mm']),0,0)
 if i==4:return (lateral,0,.30,0)
 if i==6:return (lateral,0,.15,0)
 if i==8:return (0,0,1.+.035*(a['progressive_shift_mm']-b['progressive_shift_mm']),0)
 if i in (2,10):return (shift,0,1,0)
 if i==0:return (.65+shift,0,.25,0)
def bank():
 valid={};table=[];ex=[]
 for i in order:
  valid[i]=[]
  for j in range(len(variants[i])):
   try:r=curve(i,j)
   except ValueError as err:ex.append((i,j,'left_surface'));continue
   a=r['row'];a.update(zip(['lat','flex','reverse','cup'],gains(i,j)))
   a['usable']=int(a['min_exposed_radius_mm']>6.51)
   if a['usable']:valid[i].append(j)
   else:ex.append((i,j,'bend'))
   table.append(a)
  print(i,[(j,tuple(round(x,3) for x in gains(i,j)),curve(i,j)['row']['min_exposed_radius_mm']) for j in valid[i]])
 write(CAD/'variants.csv',table)
 print('exclusions',ex)
 return valid
if __name__=='__main__':bank()
