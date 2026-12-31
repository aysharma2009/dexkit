"""Check exact piecewise-cubic X-Z projections plus the sampled 3D proximity table."""
import math
from routes import *
from scipy.interpolate import PPoly
from collections import defaultdict
read=lambda f:list(csv.DictReader((CAD/f).open()))
rr=read('routes.csv');pairs=read('pair_clearance.csv')
sts=defaultdict(list)
for z in read('stations.csv'):sts[int(z['id'])].append(z)
assert len(pairs)==66 and len(rr)==12 and sum(map(len,sts.values()))==178
ports=[];checks=[];sewing=[]
paths={i:route(i)['spl'] for i in order}
crossings=defaultdict(set)
for r in pairs:
 i,j=map(int,[r['a'],r['b']])
 if i%2!=j%2:
  r['same_face_XZ_intersection']='other face'
  continue
 a,b=paths[i],paths[j]
 # Both x parameters are the identity. The difference is cubic on each shared interval.
 t=np.union1d(a.t,b.t);t=t[t<=min(a.t[-1],b.t[-1])]
 f=lambda t,k:a(t,k)[:,2]-b(t,k)[:,2]
 z=PPoly(np.vstack([f(t[:-1],n)/math.factorial(n) for n in (3,2,1,0)]),t,extrapolate=False)
 x=z.roots(extrapolate=False)
 r['same_face_XZ_intersection']=' '.join(str(u) for u in x) if len(x) else 'none'
 if len(x):crossings[i].add(j);crossings[j].add(i)
write(CAD/'pair_clearance.csv',pairs)
for r in rr:
 i=int(r['id']);q=sts[i];p=q[0]
 assert [z['event'] for z in q[:6]]==['port','exit','G1','G2','G3','IN1']
 assert 'KNOT' in q[-1]['event']
 assert np.allclose(np.diff([float(z['from_first_hole_mm']) for z in q[5:]]),pitch)
 ports.append(dict(face='palm' if i%2 else 'dorsal',proposed_port=p['port'],count_from_pinky=p['port'][1],controller_ID=i,proposed_role=r['role'],state=r['state'],**{k:p[k] for k in ('x_mm','y_mm','z_mm')},manual_slot=U,actual_bore=U,actual_bore_to_pulley=U))
 close=min([k for k in pairs if k['face']=='same' and str(i) in [k['a'],k['b']]],key=lambda k:float(k['exposed_tubes_min_mm']))
 neighbor=close['a'] if close['b']==str(i) else close['b']
 flags=['trace port and check both ends','inspect in flat and curved positions']
 if i in [0,2]:flags.append('LOCKED')
 if i in [1,3,4,9]:flags.append('diagonal: inspect lateral shift')
 if i in [0,10]:flags.append('tightest two bends')
 if i in [4,8,6]:flags.append('keep finger web free')
 if i in [7,9,11]:flags.append('inspect near thumb')
 if i in [6,2]:flags.append('closest exposed pair')
 checks.append(dict(id=i,port=r['port'],nearest_same_face_id=neighbor,exposed_center_distance_mm=close['exposed_tubes_min_mm'],crossing_in_flat_projection=sorted(crossings[i]) or 'none',**{k:r[k] for k in ('min_exposed_radius_mm','radius_at_from_IN1_mm','turn_rad','nominal_gap_mm','actual_first_gap','permitted_radius','safe_spool_travel')},outside_diameter=U,measured_edge_clearance=U,friction_force=U,installed_tube_length=U,review=' / '.join(flags)))
 for a in q[5:]:
  side=U;offset=U
  if i in base_centres:
   x,z=np.array(base_centres[i]).T
   bias=float(a['z_mm'])-np.interp(float(a['x_mm']),x,z)
   offset=round(bias,3);side='pinkyward' if offset>0 else 'thumbward'
  sewing.append({**a,'projected_offset_from_design_axis_mm':offset,'toward':side,'next_interval':('tie to textile fibers' if 'KNOT' in a['event'] else 'under textile' if a['event'].startswith('IN') else 'above textile'),'state':r['state']})
write(CAD/'wrist_ports.csv',ports);write(CAD/'clearance_friction.csv',checks);write(CAD/'stitch_sequence.csv',sewing)
print('Projection crossings',dict(crossings),'holes',len(sewing),'ports',len(ports))
for r in sewing:
 if r['id'] in ('1','3','4','6','8') and ('KNOT' in r['event'] or r['event']=='IN1'):print(r['id'],r['event'],r['projected_offset_from_design_axis_mm'])
for k in ['min_3D_mm','exposed_tubes_min_mm']:
 print(k,sorted((float(p[k]),p['a'],p['b']) for p in pairs)[:6])
