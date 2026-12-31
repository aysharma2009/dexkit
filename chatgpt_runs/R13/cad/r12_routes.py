"""R12 nominal curves. All offsets in mm are design parameters, not measurements."""
from base import *
from scipy.interpolate import make_interp_spline
from scipy.spatial import cKDTree
from scipy.signal import savgol_filter
import csv,json, itertools
CAD=ROOT/'cad'
U='[UNKNOWN / VERIFY ON HAND]'
# Physical notation. Count ports on each bank from pinky edge towards thumb.
order=[1,3,5,7,9,11,10,2,6,8,4,0]
names=['Pinky inward','Ring inward','Middle curl','Index curl','Thumb sweep','Thumb deep curl',
       'Pinky return','Ring return','V spread','Middle return','Index cross','Thumb tuck']
names=dict(zip(order,names))
# Parameter table. X distal, Z toward pinky. Tip point is a surface proxy for the cot top.
# Stations after the first are (X,Z). First integer is desired entrance X.
spec={
1:[144,(60,13),(90,23),(116,35),(140,39),(155,40),(173,43),(184,45),(195,49)],
3:[148,(60,7),(90,10),(116,15),(140,18),(155,19),(185,23),(208,25),(223,27)],
5:[153,(60,1),(90,0),(115,-2),(145,-3),(175,-3),(205,-3),(234,-3)],
7:[150,(60,-5),(90,-14),(116,-24),(145,-27),(175,-30),(200,-31.5),(216,-32)],
9:[110,(60,-10),(80,-16),(95,-23),(107,-33),(120,-42),(140,-49),(157,-55),(171,-63)],
11:[112,(60,-16),(80,-27),(100,-40),(120,-52),(142,-58),(158,-62),(171,-64)],
10:[145,(60,15),(90,27),(118,37),(145,44),(160,46),(180,49),(195,50)],
2:[149,(60,8),(90,14),(117,19),(146,21),(160,22),(190,25),(223,27)],
6:[154,(60,3),(90,5),(120,6),(146,4),(165,3),(195,3),(218,2),(234,-3)],
8:[151,(60,-3),(90,-5),(124,-8),(147,-10),(165,-9),(190,-6),(212,-3),(234,-3)],
4:[149,(60,-9),(90,-15),(116,-18),(137,-20),(155,-22),(180,-25),(200,-28),(216,-32)],
0:[110,(60,-16),(85,-28),(103,-41),(120,-49),(144,-53),(158,-58),(171,-63)]}
base_centres={1:[(145,44),(165,46.5),(185,49.7)],3:[(148,21),(175,24),(207,26.8)],4:[(150,-27),(180,-30.4),(205,-31.7)],8:[(151,-3),(184,-3.2),(219,-3.3)],6:[(151,-3),(184,-3.2),(219,-3.3)]}
# datum registration hypotheses editable upon measurement
mouth_x=25.;row_y=17.;first_open_x=45.;tube_lift=1.;pitch=6.35; setback=19.05
def write(path,rr):
 with open(path,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rr[0]);w.writeheader();w.writerows(rr)
def xyz(p):return dict(zip(['x_mm','y_mm','z_mm'],p.round(4)))
def length(p):return np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()]
def pos(p,s,d):return np.array([np.interp(d,s,v) for v in p.T]).T
def route(i):
 sign=-1 if i%2 else 1
 z0=10-4*(order.index(i)%6)
 entry,*ctrl=spec[i];xf=ctrl[-1][0]
 zcurve=CubicSpline(*np.array([(mouth_x,z0),(40,z0)]+ctrl).T,bc_type=((1,0.),'natural'))
 X=np.linspace(mouth_x,xf,(xf-25)*10+1);Z=zcurve(X)
 h=surface()[int(sign>0)]
 line=ndi.map_coordinates(h,[X*5,Z*5+425],order=1)
 if np.any(np.isnan(line)):
  raise ValueError((i,list(zip(X[np.isnan(line)][::6],Z[np.isnan(line)][::6]))[:8]))
 # Smooth the projected envelope in the axial direction, ending on the tip.
 skin=savgol_filter(line,51,3)
 pts=np.c_[X,skin,Z];arc=length(pts)
 knot=arc[-1]-setback
 count=int(max(1,round(((knot-np.interp(entry,X,arc))/pitch-1)/2)*2+1))
 begin=knot-count*pitch
 xentry=np.interp(begin,arc,X)
 # Port to emergence spans are conceptual because the supplied solid is blank.
 def centerline(xe):
  w=np.clip((xe-X)/17,0,1);w=w*w*(3-2*w)
  y=skin+sign*tube_lift*w
  t=np.clip((X-mouth_x)/(first_open_x-mouth_x),0,1);t=t*t*(3-2*t)
  Y=sign*row_y*(1-t)+t*y
  sample=np.r_[0:len(X):25,len(X)-1]
  spline=make_interp_spline(X[np.unique(sample)],np.c_[X,Y,Z][np.unique(sample)],k=3)
  P=spline(X)
  return spline,P,length(P)
 for _ in range(3):
  spl,Q,S=centerline(xentry);end=S[-1]-setback;start=end-count*pitch;xentry=np.interp(start,S,X)
 # Trim cubic spline exactly at anchor by resampling with final knot as endpoint.
 T=np.unique(np.r_[np.arange(mouth_x,np.interp(end,S,X),1.),np.interp(end,S,X)])
 spl=make_interp_spline(T,spl(T),k=3)
 X=np.linspace(mouth_x,T[-1],int((T[-1]-mouth_x)*20)+1)
 P=spl(X);S=length(P);end=S[-1];start=end-count*pitch
 emer=np.interp(first_open_x,X,S)
 # Three equally spaced proposed bridge stations inside exposed zone. Mouth gap is zero.
 bridges=emer+(start-emer)*np.array([.83,.50,.17])
 A=np.arange(count+1)*pitch+start
 stations=[]
 for typ,vals in [('port',[0]),('exit',[emer]),('bridge',bridges),('stitch',A)]:
  for j,s in enumerate(vals):
   label=typ
   if typ=='bridge':label='G'+str(j+1)
   if typ=='stitch':label=('IN' if j%2==0 else 'OUT')+str(1+j//2)+(' KNOT' if j==count else '')
   stations.append(dict(id=i,port=('P' if i%2 else 'D')+str(order.index(i)%6+1),event=label,from_wrist_mm=round(s,4),from_first_hole_mm=round(s-start,4),**xyz(pos(P,S,s))))
 # Numerical screening only. Estimated actual minimum permitted radius is unknown.
 d=spl(X,1);dd=spl(X,2);k=np.linalg.norm(np.cross(d,dd),axis=1)/np.linalg.norm(d,axis=1)**3
 exposed=(S>=emer)&(S<=start)
 j=np.argmax(k*exposed);rad=1/k[j];turn=np.trapezoid(k[exposed],S[exposed])
 q=P[exposed];surf=ndi.map_coordinates(h,[q[:,0]*5,q[:,2]*5+425],order=1)
 offset=sign*(q[:,1]-surf)
 ss=P[S>=start];g=0.;progress=0.
 if i in base_centres:
  x,z=np.array(base_centres[i]).T
  deviation=ss[:,2]-np.interp(ss[:,0],x,z)
  g=deviation.mean()
  progress=np.mean(abs(deviation[:len(ss)//3]))-np.mean(abs(deviation[-len(ss)//3:]))
 a=dict(id=i,port=stations[0]['port'],role=names[i],state='LOCKED' if i in [0,2] else 'proposal',
   tube_interface_to_IN1_mm=round(start,2),exposed_mm=round(start-emer,2),inferred_channel_mm=round(emer,2),
   stitch_run_mm=round(end-start,2),bites=(count+1)//2,anchor_setback_mm=setback,nominal_gap_mm=0,
   G1_G2_G3_from_IN1_wristward_mm=' '.join('%.2f'%(start-bb) for bb in bridges),
   min_exposed_radius_mm=round(rad,2),radius_at_from_IN1_mm=round(start-S[j],2),turn_rad=round(turn,4),
   normal_Y_offset_range_mm='%.3f to %.3f'%(min(offset),max(offset)),mean_lateral_mm=round(g,3),progressive_shift_mm=round(progress,3),
   actual_cut_length=U,actual_first_gap=U,permitted_radius=U,safe_spool_travel=U)
 return dict(spl=spl,P=P,S=S,stations=stations,row=a,entry=start,emer=emer)
def main():
 routes={i:route(i) for i in order};rows=[r['row'] for r in routes.values()]
 write(CAD/'stations.csv',sum([r['stations'] for r in routes.values()],[]))
 write(CAD/'routes.csv',rows)
 pairs=[]
 for i,j in itertools.combinations(order,2):
  r,q=routes[i],routes[j];p=r['P'];v=q['P']
  D,J=cKDTree(v).query(p,workers=2);a=D.argmin();b=J[a]
  dg,jg=cKDTree(v[:,[0,2]]).query(p[:,[0,2]])
  def seg(r,k):return 'inferred' if r['S'][k]<r['emer'] else ('tube' if r['S'][k]<r['entry'] else 'sewn')
  iu=np.where((r['S']>=r['emer'])&(r['S']<=r['entry']))[0];ju=np.where((q['S']>=q['emer'])&(q['S']<=q['entry']))[0]
  dd,idx=cKDTree(v[ju]).query(p[iu]);m=dd.argmin()
  pairs.append(dict(a=i,b=j,face='same' if i%2==j%2 else 'opposite',min_3D_mm=round(D[a],4),region_a=seg(r,a),region_b=seg(q,b),
    close_a_xyz=' '.join('%.2f'%n for n in p[a]),close_b_xyz=' '.join('%.2f'%n for n in v[b]),
    xz_projection_min_mm=round(min(dg),4),exposed_tubes_min_mm=round(dd[m],4),
    review='PRIORITY' if (i%2==j%2 and (dd[m]<4 or D[a]<3 or min(dg)<.1)) else 'VERIFY',actual_clearance=U))
 write(CAD/'pair_clearance.csv',pairs)
 write(CAD/'centerlines.csv',[dict(id=i,arc_mm=round(s,5),**xyz(p)) for i,r in routes.items() for s,p in zip(r['S'],r['P'])])
 for a in rows:print(*list(a.values())[:17])
 print('urgent',[(r['a'],r['b'],r['min_3D_mm'],r['exposed_tubes_min_mm']) for r in pairs if r['review']=='PRIORITY'])
if __name__=='__main__':main()
