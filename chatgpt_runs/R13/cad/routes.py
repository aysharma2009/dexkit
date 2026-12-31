"""Export a single selected layout. Empty ports have no spline or station set."""
from bank import *
from screen import precise,read as records,radius,code
from collections import defaultdict
full=order[:]
import json
answer=json.loads((ROOT/'winner.json').read_text())
sid=answer['config']
drafts={t['config']:t for f in [ROOT/'sim/designs.csv',ROOT/'sim/transfer/designs.csv'] for t in records(f)}
draft=drafts[sid];active=code(draft)
order=[i for i in full if i in active]
port={i:('P' if i%2 else 'D')+str(j%6+1) for j,i in enumerate(full)}
names={0:'Thumb tuck',1:'Pinky inward',2:'Ring return',3:'Ring inward',4:'Index diagonal',5:'Middle curl',6:'Spread',7:'Index curl',8:'Middle return',9:'Thumb sweep',10:'Pinky return',11:'Thumb curl'}
prior={0:'Original role unknown',1:'Pinky curl',2:'Original role unknown',3:'Ring curl',4:'Index back pull',5:'Middle curl',6:'Dorsal spread',7:'Index curl',8:'Ring side pull',9:'Second thumb line',10:'Pinky back pull',11:'Thumb curl'}
def action(i):
 if i not in active:return 'LEAVE UNSTRUNG'
 if i in [0,1,2,3,4,8] or active[i]!=0:return 'REDESIGN'
 return 'KEEP'
def route(i):return curve(i,active[i])
def side(v):
 if abs(v)<.4:return 'center'
 return '%.1f mm %s'%(abs(v),'pinkyward' if v>0 else 'thumbward')
targets={0:'Use the finger-facing side of the back of the thumb.',1:'Aim the pinky toward the ring. Start at the outer palm and finish on the ring side of the pinky.',2:'Return the ring from its back face.',3:'Follow the palm side of the ring finger toward the middle finger.',4:'Stay on the index finger. Follow its middle-facing edge and keep the web free.',5:'Follow the middle finger on the palm face.',6:'Trace the existing spread line first. The drawing places it on the ring side of the middle finger.',7:'Follow the palm side of the index.',8:'Move the ring-side pull to the back of the middle finger. Start on the index side and approach the center.',9:'Use the inner thumb pad for sweep. Turn toward the wrist before the index tube.',10:'Stay on the back of the pinky. Let the finger reopen freely.',11:'Use the outer thumb pad for curl, away from the sweep line.'}
def main():
 bankrows=[];sts=[];tips=[];coords=[];decisions=[]
 for i in full:
  row=dict(id=i,face='Palm' if i%2 else 'Back',port=port[i],action=action(i),original_function=prior[i],target=names[i] if i in active else 'Empty',variant=active.get(i,''),task=targets[i] if i in active else 'Store the original line intact and leave this channel empty.',manual_slot=R.U,verified_port=R.U)
  if i in active:
   c=route(i);a=c['row'].copy();a['role']=names[i];a['state']=action(i)
   a.update(zip(['lateral_gain','flex_gain','return_gain','cup_gain'],gains(i,active[i])))
   a['min_full_tube_radius_mm'],a['min_radius_X_mm']=radius(i,active[i])
   bankrows.append(a);sts.extend(c['stations'])
   row.update(IN1=side(a['offset_IN1_mm']),OUT_knot=side(a['offset_knot_mm']),tube_angle_XZ_deg=a['angle_IN1_XZ_deg'],bite_count=a['bites'],IN1_to_knot_mm=a['stitch_run_mm'])
   for s in c['stations'][5:]:
    delta=off(i,s)
    tips.append({**s,'nominal_side_offset_mm':round(delta,4),'relative_to_digit_axis':side(delta),'next_interval':('double constrictor' if 'KNOT' in s['event'] else 'under textile' if 'IN' in s['event'] else 'above textile')})
   coords.extend([dict(id=i,arc_mm=round(v,5),**R.xyz(q)) for v,q in zip(c['S'],c['P'])])
  else:row.update(IN1='',OUT_knot='',tube_angle_XZ_deg='',bite_count=0,IN1_to_knot_mm='')
  decisions.append(row)
 write(CAD/'routes.csv',bankrows);write(CAD/'stations.csv',sts);write(CAD/'centerlines.csv',coords);write(CAD/'stitch_sequence.csv',tips)
 write(CAD/'wrist_ports.csv',decisions);write(ROOT/'build_decisions.csv',sorted(decisions,key=lambda a:a['id']))
 pairs=[precise(i,active[i],j,active[j]) for i,j in itertools.combinations(sorted(active),2)]
 write(CAD/'pair_clearance.csv',pairs)
 assert all(t['distance_mm']>3.5 and not t['projection_cross'] for t in pairs)
 assert min(t['min_full_tube_radius_mm'] for t in bankrows)>=6.5
 geometries=[]
 for t in records(ROOT/'r13_summary.csv'):
  if t['config']=='OLD12':continue
  for i,k in code(drafts[t['config']]).items():
   a=curve(i,k);b=a['row'].copy()
   b.update(config=t['config'],variant=k,state='modeled',**dict(zip(['lateral_gain','flex_gain','return_gain','cup_gain'],gains(i,k))))
   geometries.append(b)
 if geometries:write(CAD/'count_leader_geometry.csv',geometries)
 print(sid,order,'stations',len(sts),'stitch points',len(tips),'pairs',len(pairs))
if __name__=='__main__':main()
