"""Draw annotated vector pages over our rasterized STEP surface. No part geometry is added."""
from pathlib import Path
import csv, math,sys,fitz,os
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as col
from reportlab.lib.utils import simpleSplit
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
from collections import defaultdict
root=Path(__file__).resolve().parents[1];os.chdir(root)
docs=Path.home()/'.gemini/antigravity/scratch/dexkit-docs'
read=lambda p:list(csv.DictReader(open(p)))
for name,face in [('A','Arial'),('B','Arial Bold')]:
 fm.registerFont(TTFont(name,'/System/Library/Fonts/Supplemental/'+face+'.ttf'))
navy='#102D42';muted='#415C69';teal='#006D64';blue='#1555B2';rust='#B44912';violet='#692E82';red='#97283B'
line='#C9D8DB';ice='#F1F6F7';white='#FFFFFF'
def ink(i):return {1:blue,3:blue,5:teal,7:teal,9:teal,11:blue,10:teal,2:violet,6:teal,8:rust,4:rust,0:violet}[i]
routes={int(r['id']):r for r in read('cad/routes.csv')}
st=defaultdict(list);data=defaultdict(list)
for r in read('cad/stations.csv'):st[int(r['id'])].append(r)
for r in read('cad/centerlines.csv'):data[int(r['id'])].append(r)
order=list(routes)
c=Canvas('print/R12_field_guide.pdf',pagesize=letter);c.setTitle('DexKit R12  |  Zero-new-parts tendon routing')
def txt(x,y,s,z=10,cl=navy,b=False,align='left'):
 s=str(s);font='B' if b else 'A';c.setFont(font,z);c.setFillColor(col(cl))
 w=fm.stringWidth(s,font,z);xx=x if align=='left' else x-w/2 if align=='center' else x-w
 if c.getPageNumber()!=4 and (xx<5 or xx+w>607):print('WIDTH',c.getPageNumber(),xx,xx+w,s[:50])
 c.drawString(xx,y,s)
def wrap(x,y,s,w=532,z=10,cl=navy,b=False,step=1.34):
 for a in simpleSplit(s,'B' if b else 'A',z,w):
  txt(x,y,a,z,cl,b);y-=z*step
 return y
def box(x,y,w,h,cl):c.setFillColor(col(cl));c.rect(x,y,w,h,stroke=0,fill=1)
def path(arr,cl,width=1,dash=()):
 c.setStrokeColor(col(cl));c.setLineWidth(width);c.setDash(dash);c.setLineJoin(1);c.setLineCap(1)
 p=c.beginPath();p.moveTo(*arr[0])
 for a in arr[1:]:p.lineTo(*a)
 c.drawPath(p);c.setDash()
def circ(x,y,r,fill,edge=None,lw=1):
 c.setLineWidth(lw);c.setFillColor(col(fill));c.setStrokeColor(col(edge or fill));c.circle(x,y,r,fill=1,stroke=1)
def badge(i,x,y,r=9):
 circ(x,y,r,ink(i),white,1.25);txt(x,y-r*.36,i,r*1.04,white,True,'center')
def page(head,title,sub):
 txt(34,755,'DEXKIT     /     R12                                         '+head.upper(),9,teal,True)
 txt(578,755,'%02d'%c.getPageNumber(),10,teal,True,'right')
 path([(34,744),(578,744)],line)
 txt(34,711,title,24,navy,True)
 wrap(34,690,sub,542,10.2,muted)
def end(info='Proposed geometry   /   Dimensions in mm   /   Verify directly on the unpowered hand'):
 path([(34,45),(578,45)],line);txt(34,28,info,8.1,muted,True);c.showPage()
def warn(y,s,h=43):
 box(34,y-h,544,h,'#FFF0E9');box(34,y-h,3,h,rust)
 wrap(47,y-16,s,519,9.5,'#783416',True)
def rowheader(y,names,xs):
 box(34,y-7,544,24,navy)
 for x,v in zip(xs,names):txt(x,y+1,v,9,white,True)
def dot(x,y,n):circ(x,y,9,teal);txt(x,y-3.2,n,9,white,True,'center')
def step(n,y,title,body):
 dot(44,y+2,n);txt(62,y,title,12,navy,True)
 return wrap(62,y-17,body,507,10.4,muted)-13
def at(i,key):return next(a for a in st[i] if a['event']==key)
def drawhand(front,x0,y0,s,nums=True):
 # y0 at X=25, x0 at Z=0. Left and right are mirrored, digits always point up.
 axes=lambda x,z:(x0+s*z*(-1 if front else 1),y0+s*(x-25))
 point=lambda a:axes(float(a['x_mm']),float(a['z_mm']))
 c.drawImage('cad/'+('front' if front else 'back')+'_shade.png',x0-85.1*s,y0-25.1*s,width=170.2*s,height=250.2*s)
 for i in order[:6] if front else order[6:]:
  k=ink(i);a=st[i];E=float(a[1]['from_wrist_mm']);L=float(a[5]['from_wrist_mm'])
  p=data[i];tail=point(a[-1])
  def span(A,B,cl,w,dash=()):
   g=[point(r) for r in p if A-.03<=float(r['arc_mm'])<=B+.03]
   if len(g)>1:path(g[::6]+g[-1:],cl,w,dash)
  span(0,999,white,s*1.87)
  span(0,E,k,s*1.05,[2,2]);span(E,L,k,s*1.27)
  for b,d in zip(a[5:],a[6:]):
   span(float(b['from_wrist_mm']),float(d['from_wrist_mm']),k,s*.86,[2,1.9] if b['event'].startswith('IN') else ())
  for b in a[2:5]:
   X,Y=point(b);j=round(float(b['x_mm'])*20)-500
   v,w=point(p[j-10]);v2,w2=point(p[j+10]);norm=math.hypot(w2-w,v2-v)
   u=(w2-w)*s*1.78/norm;t=(v-v2)*s*1.78/norm
   path([(X-u,Y-t),(X+u,Y+t)],white,s*1.8);path([(X-u,Y-t),(X+u,Y+t)],navy,s*.95)
  for b in a[5:]:
   X,Y=point(b);circ(X,Y,s*.93,white if b['event'].startswith('IN') else k,k,.72)
  X,Y=tail;circ(X,Y,s*1.85,white,k,1.45);circ(X,Y,s*.75,k)
  if nums:
   dx,dy={9:(-4,24),11:(15,17),8:(-9,22),6:(10,22),0:(-14,18)}.get(i,(0,22))
   path([(X,Y+4),(X+dx,Y+dy)],k,1.1);badge(i,X+dx,Y+dy,9.8)
  else:
   badge(i,X+(7 if i in (11,6) else -7 if i in (9,8) else 0),Y+13,6.3)
def overlay(front):
 page('Route map    /    '+('P' if front else 'D'), 'Palm   /   six odd IDs' if front else 'Back   /   six even IDs',
      'Thumb on your right. Start numbering ports at the pinky edge. Solid tube runs end at the first open dot.' if front else 'Thumb on your left. Keep the same pinky-first port order after you flip the hand. Violet paths are locked.')
 drawhand(front,290 if front else 322,173,2.245)
 for j,i in enumerate(order[:6] if front else order[6:]):
  x=49+(j%3)*181;y=134-(j//3)*26
  badge(i,x,y,8.5);txt(x+14,y-3,routes[i]['port']+'   '+routes[i]['role']+('  / OFF' if i in (0,2) else ''),9.5,ink(i),True)
 path([(35,88),(577,88)],line)
 path([(40,71),(40,80)],navy,2)
 txt(49,72,'Glue bridge',9,navy,True)
 circ(126,75,2.9,white,navy);txt(134,72,'IN',9,navy,True)
 circ(166,75,2.9,navy);txt(174,72,'OUT',9,navy,True)
 circ(217,75,4.3,white,navy);circ(217,75,1.7,navy);txt(227,72,'Knot',9,navy,True)
 path([(267,75),(289,75)],navy,1.5,[3,2]);txt(297,72,'Under cloth or assumed wrist span',9,navy,True)
 txt(35,56,'Alternate STEP reference. See page 15 for first changes. Verify the ports, tube reach and cots.',8.6,muted)
 end()
overlay(True);overlay(False)
page('Interface   /   P and D','Wrist ports and controller IDs','View the hand with fingers up. P1 and D1 are both on the pinky edge. These are proposed exit names. Trace the real openings before moving a line.')
for k,bank in enumerate([order[:6],order[6:]]):
 x=35+k*277;y=610
 box(x,y-12,266,50,ice)
 txt(x+9,y+24,'PALM     pinky → thumb' if not k else 'BACK     thumb → pinky',9,navy,True)
 for j,i in enumerate(bank if k==0 else bank[::-1]):
  badge(i,x+23+j*44,y+5,8);txt(x+23+j*44,y-9,routes[i]['port'],7.8,navy,True,'center')
xs=[44,96,170,250,395,482]
rowheader(571,['Port','ID','Z axis','Assigned line','State','Actual slot'],xs)
for j,i in enumerate(order):
 y=546-j*23-(6 if j>5 else 0)
 if j%2==0:box(34,y-6,544,22,ice)
 a=st[i][0]
 for x,t in zip(xs,[a['port'],str(i),('%+.0f'%float(a['z_mm'])),routes[i]['role'],'LOCKED' if i in (0,2) else 'Trace','__________']):txt(x,y,t,10,ink(i) if x in (44,96,395) else navy,True if x in (44,96) else False)
txt(34,251,'Three labels to keep separate',13,navy,True)
y=wrap(34,231,'The controller ID comes from the bench map. The port is a hole in the wrist. The slot is the motor position on the forearm. Page 17 shows odd and even banks, but it does not establish a universal one-number shift. Trace each unpowered line to its pulley. Write the slot above.',538,10)
y=wrap(34,y-9,'The forearm mesh has two rows of six openings at 4 mm pitch. In this CAD frame the proposed interface is X = 25, with palm Y = −17 and back Y = +17. The missing wrist channels are shown as assumed spans to X = 45. Never punch a new hole to match the drawing.',538,10)
warn(119,'IDs 0 and 2 stay locked off. The slot-to-controller mapping, actual bore path and existing spare length are [UNKNOWN / VERIFY ON HAND]. Do not energize either motor to trace it.',51)
end()
page('Comparison   /   reference views','Original reference and R12 proposal','The left column reproduces the supplied CAD screenshots. The right column shows the model from a matched direction. Compare the paths, not the display scales.')
for j,front in enumerate([True,False]):
 y=425-234*j
 txt(34,y+201,'ORIGINAL   /   '+('PALM' if front else 'BACK'),9.5,muted,True);txt(310,y+201,'R12   /   PROPOSED',9.5,teal,True)
 c.drawImage(str(docs/('Hand_Front.png' if front else 'Hand_Back.png')),34,y+39,width=258,height=145,preserveAspectRatio=True)
 c.saveState();c.translate(319 if front else 571,y+104);c.rotate(-90 if front else 90)
 drawhand(front,0,0,1.12,False);c.restoreState()
 path([(34,y+12),(578,y+12)],line)
txt(34,164,'What changed',13,navy,True)
y=wrap(34,145,'On the palm, angle 1 and 3 toward the thumb. Keep 5 and 7 centered. Protect 9 and try the deeper line on 11. On the back, keep 10 and the working 6. Use 4 for a diagonal index pull and 8 for a middle return. Reserve 0 and 2 on paper only.',534,10)
warn(101,'The supplied back screenshot omits the full dorsal line set. Its blank areas provide no measured old paths. The R12 curves show the proposed layout.',44)
end('Sources    /    Supplied RSS_DexHand front and back screenshots    •    R12 surface projection')
page('Bench sheet   /   01','Prepare and sew one line','Use existing SpiderWire, the existing Teflon tubes, the existing wrist channels and your existing glue. Keep the rest of the hand unchanged while checking one line.')
warn(657,'Disconnect motor power and isolate the supply. Keep fingers clear of loaded lines. Leave 0, 2 and roll 12 off. Take photos of the flat hand, every path, port and pulley before loosening anything.',46)
y=598
for j,(t,b) in enumerate([
('Trace the line end to end.','Match the controller ID to the finger, wrist hole and pulley. Mark the flat-rest position as 0° on the spool and body. This is a witness mark only. Take tension off before loosening the line.'),
('Check that the old material will reach.','The manual starts with about 20 inches of line. Your used line may be shorter. Lay it along the proposed path, including the tube, knot, tail and pulley wraps. If it is too short, frayed or stuck, keep the original route. Do not cut, splice or add a part.'),
('Find the knot end first.','Measure about 3/4 inch (19.05 mm) from the top of the actual finger cot along the chosen side. Mark the last OUT here. Count backward along the skin using the line card to find IN1 near the finger base. If the cot or seam changes the fit, recheck the route.'),
('Sew from the base toward the tip.','Enter at IN1. Lay the curved needle almost flat. Slide between the cloth and foam and exit at OUT1. Leave the next 1/4 inch on top of the cloth. Go in again at IN2. Keep alternating until the final OUT. Never drive the needle through the foam or pinch another line.'),
('Tie the double constrictor.','At the last OUT catch a small bundle of cloth fibers. Pass the tail around them. Cross over the standing line, make the second turn on the same side, cross over the standing line again and tuck under both riding turns and the first wrap. Snug the knot at the marked side. Follow the six pictures on guide p. 16. Do not tie around the whole finger.'),
('Keep the tail until the fit is proven.','Leave about 1/2 inch (12.7 mm) at the finished knot. Keep any extra until you check reach. A used line with no tying allowance should stay on its original path.')],1):
 y=step(j,y,t,b)
txt(34,131,'One repeat along the cloth',11,navy,True)
path([(70,95),(541,95)],line,1.3)
for j in range(4):
 x=87+j*140;circ(x,95,4,teal if j%2 else white,teal,1.3);txt(x,108,('OUT' if j%2 else 'IN')+str(j//2+1),9,teal,True,'center')
 if j<3:
  path([(x+5,95),(x+135,95)],teal,1.9,() if j%2 else [4,3]);txt(x+70,73,'6.35 mm  '+('outside' if j%2 else 'under'),9,navy,True,'center')
end('Hand fabrication 1.1    /    pp. 24–31, 38     •     Station drawings are enlarged. Use the printed numbers.')
page('Bench sheet   /   02','Seat the tube and tie the pulley','Use the route card for the matching ID. Work from the finger toward the wrist. Do not shorten a reused tube just because the model gives a different length.')
y=647
for j,(t,b) in enumerate([
('Line up the old tube.','Slip the existing tube through its traced wrist channel. Feed the line into it. Keep the tube mouth right at IN1 with no bare gap. Sight along the tube. It should point toward the first stitch and stay open.'),
('Check the forearm end before using glue.','Hand manual p. 34 leaves about 1 inch (25.4 mm) past the bottom of the insert during a new build. Forearm p. 13 later trims that end just below the inside face. A finished tube may already be short. Dry fit the existing ends in their seats. Do not pull the skin to make a short tube fit.'),
('Check clearance and free motion.','Measure each bridge spot along the tube from IN1 toward the wrist. Check both the flat and gently curved positions. If a line rubs, binds, kinks or lifts the cloth, stop. Never stack two tubes at a crossing. Keep the working path if the new one cannot lie flat.'),
('Bridge the tube, leaving both ends open.','Use the existing glue only. Keep hands off hot glue and the nozzle. With the tube held still, lay a short bridge from cloth to cloth over G1. Keep the bore and thread clear. Allow about a minute to set, then repeat at G2 and G3. Check that the line slides after each bridge. Stop if the tube lifts or slides.'),
('Trace the retainer to the spool.','Follow the existing channel through the forearm and retainer without crossing a neighbor. With power isolated, align the flat 0° marks. Follow the existing tangent for 1–2 wraps around the pulley. Slip the line into its channel. Start the removed screw halfway. See page 17.'),
('Wrap the line around the screw.','Looking down at the screw head, wind the line clockwise around the screw 2–3 times. Tighten the screw fully. Count only the wraps of line. Check the 0° marks and that the finger is not being pulled at rest.'),
('Stop before powered testing.','Check every knot, open tube end, free pulley and fastener. Remove tools. Check the hand returns when released. Recheck the real map, stop control and individual travel and force limits with a qualified supervisor. Old tick offsets and solver numbers cannot set the new travel.')],1):
 y=step(j,y,t,b)
print('second sheet bottom',y)
warn(110,'Do not power a line with unknown safe travel. Keep both locked lines unloaded and isolated. If a manual check fails, restore the original route while power is disconnected.',45)
end('Hand fabrication 1.1    /    pp. 32–38     •     Inner forearm 1.4    /    pp. 12–17')
details={
1:('Start on the ring side of the pinky. Keep the last OUT on that same side. Bend the tube toward the thumb across the outer palm.','Check whether the pinky moves inward for D and O. Compare I and Y after release.'),
3:('Bias the line a little toward the middle finger. Keep the knot closer to center than on 1. Leave the web clear.','Compare the ring to the middle pad. They must not rub as the hand curls.'),
5:('Keep the center of the middle finger. Keep the old knot and stitches if they already match.','Watch the middle pad in D. Keep its tube clear of 3 and 7.'),
7:('Follow the middle of the index pad. Leave the original line alone if it is centered.','Check F. Look closely at the closest approach of 7 and 9 on the palm.'),
9:('Keep the working sweep. Stay on the thumb edge facing the fingers. Aim toward the pinky base, then turn to P5 before the tube reaches 7.','Preserve the thumb sweep. Do not lay it across the other tubes to copy the sketch.'),
11:('Follow the deeper palm pad of the thumb. Keep the knot on the outside of 9. Keep both mouths clear.','Check the thumb tuck and compare O with N. The model still misses O at nominal stiffness.'),
10:('Keep the existing line on the back of the pinky. The drawn line is a reference for the old route.','Check return and I and Y. Inspect the tight turn near the wrist. Do not force a bend.'),
2:('Design only. The proposed line is centered on the back of the ring finger. Do not change the locked line.','No powered test. The log does not show that the ring caused the return drift.'),
6:('Keep the working V line. The drawing assumes the ring side of the middle finger. Trace it before using this card. If different, preserve it.','Check U versus V. Keep this line separate from 8. Its exact anchor is unverified.'),
8:('Move the old ring-side pull to the back of the middle finger. Start on the index edge and end close to the center at the top.','Check K. This path aims to put more pull at the tip. Do not add a spacer or touch 6.'),
4:('Stay on the index finger. Start near the middle-facing edge. Aim the tube diagonally toward the middle base. Tie on the middle side of the index.','Check R from two views. Cross the fingers, never the tendons. Keep the web free.'),
0:('Design only. The path follows the finger-facing side of the thumb. The intended effect is a deeper tuck. Keep this line locked off.','No powered test. Thumb motion from a back-side pull is uncertain.')}
def card(i,y):
 a=routes[i];q=st[i];cl=ink(i)
 box(34,y-263,544,264,ice);box(34,y-263,4,264,cl)
 badge(i,59,y-22,12);txt(80,y-27,a['port']+'   /   '+a['role'],14,cl,True)
 txt(562,y-25,'LOCKED   /   DESIGN ONLY' if i in (0,2) else str(a['bites'])+' UNDER-SKIN PASSES',9.2,cl,True,'right')
 wrap(51,y-49,details[i][0],508,10.3,navy)
 txt(51,y-89,'KNOT',8.5,muted,True);txt(94,y-89,'Last OUT about 19.05 mm short of the cot tip.',9,navy)
 txt(557,y-89,'6.35 mm per interval',9,cl,True,'right')
 if i in (1,3,4,6,8):
  new=[t for t in read('cad/stitch_sequence.csv') if str(i)==t['id']]
  def offset(t):return ('%.1f mm '%abs(float(t['projected_offset_from_design_axis_mm'])))+t['toward']
  txt(51,y-105,'CAD offset from finger center     IN1   '+offset(new[0])+'       Last OUT   '+offset(new[-1])+'     (top view)',8.6,muted)
 liney=y-131
 for j,p in enumerate(q[5:]):
  x=60+j*44
  if j>0:path([(x-40,liney),(x-4,liney)],cl,1.75,[3,2] if j%2 else [])
  circ(x,liney,3.6,cl if j%2 else white,cl,1.3)
  if p==q[-1]:circ(x,liney,5.6,white,cl,1.35);circ(x,liney,2.4,cl)
  txt(x,liney+10,p['event'].split()[0],8.3,navy,True,'center')
  txt(x,liney-16,'%.2f'%float(p['from_first_hole_mm']),8.4,navy,False,'center')
 txt(51,y-166,'TUBE',8.5,muted,True)
 txt(94,y-166,'%s mm exposed   /   %s mm from IN1 to wrist face   /   no gap at IN1'%(a['exposed_mm'],a['tube_interface_to_IN1_mm']),9.2,navy,True)
 txt(51,y-186,'GLUE',8.5,muted,True)
 txt(94,y-186,'From IN1 toward wrist     '+'      '.join('G%d   %s mm'%(j+1,v) for j,v in enumerate(a['G1_G2_G3_from_IN1_wristward_mm'].split())),9.3,navy,True)
 path([(51,y-201),(561,y-201)],line)
 wrap(51,y-219,details[i][1],507,9.6,cl,True)
 txt(51,y-250,'Actual usable tube  __________ mm       Path checked  ________       Free slide and return  ________',9,muted)
for k in range(6):
 i,j=order[2*k:2*k+2]
 page('Route cards   /   '+('Palm' if k<3 else 'Back'),'Lines %d and %d   /   stitch positions'%(i,j),'Read each strip left to right, from base to knot. Numbers are distances along the skin from IN1. A dashed line goes under the cloth. A solid line stays outside. Confirm the spacing on your cot.')
 card(i,646);card(j,368)
 wrap(35,83,'Proposed distances only. Check tube reach against the actual insert and retainer. No cut length is authorized. Use the strip for the order only. It is not life size.',535,9.5,muted,True)
 end()
page('Mechanical screen','Clearance and tube bends','Unloaded CAD centerlines only. A smaller radius is a tighter bend. The real tube diameter, allowable bend and friction are unknown. Do not force a reused tube to this shape.')
pairs=read('cad/pair_clearance.csv')
rowheader(633,['ID','Port','Nearest tube','Centers (mm)','Radius (mm)','From IN1 (mm)'],[46,96,154,260,373,482])
for j,i in enumerate(order):
 z=routes[i]
 p=min([v for v in pairs if str(i) in (v['a'],v['b']) and v['face']=='same'],key=lambda v:float(v['exposed_tubes_min_mm']))
 y=609-j*21
 if j%2==0:box(34,y-6,544,21,ice)
 for x,t in zip([46,96,154,260,373,482],[i,z['port'],p['a'] if str(i)==p['b'] else p['b'],'%.3f'%float(p['exposed_tubes_min_mm']),z['min_exposed_radius_mm'],z['radius_at_from_IN1_mm']]):txt(x,y,t,10,ink(i) if x<150 else navy,x<150)
y=346
for h,t in [('Read this table','The centers column gives the closest spacing to another exposed tube on the same face. Radius is the tightest exposed bend on this line. The last column locates that bend from IN1 toward the wrist.'),('Watch 7 beside 9','The first drawing gave 3.61 mm between centers. The revised turn gives 4.16 mm. The free gap is this distance minus half of each tube’s outside diameter. Check both the flat hand and a gentle curl.'),('Watch the turn on 10','The tightest modeled bend is 6.56 mm on the pinky return. Leave the old working bend in place if it is smoother. Tube 0 is also tight and stays off.'),('Check the whole route','No nominal centerline crossing appeared in the same-face projection. Movement, glue width, routing inside the insert and the run to the pulleys can change that result. Inspect the flat and curled hand.')]:
 txt(35,y,h,11,navy,True);y=wrap(35,y-16,t,534,9.8,muted)-14
warn(111,'Permitted tube radius, friction force, installed clearance and safe spool travel are [UNKNOWN / VERIFY ON HAND]. This table describes proposed curves. It cannot certify a powered test.',48)
end('CAD screening    /    See cad/pair_clearance.csv for all 66 pairs and cad/routes.csv for all 12 runs.')
page('Simulation   /   24 static shapes','Which targets changed?','Each entry shows the nominal pass (+) or miss (–), followed by retuned passes out of 15 stiffness settings. Only the ten-drive columns keep 0 and 2 locked. The twelve-drive columns are hypothetical.')
xs=[45,113,224,343,462]
rowheader(633,['Letter','Old 10','New 10','Old 12*','New 12*'],xs)
for j,r in enumerate(read('sim/comparison.csv')):
 y=611-j*17.25-(6 if j>=12 else 0)
 if j%2==0:box(34,y-5,544,17.25,ice)
 txt(xs[0],y,r['letter'],9.7,teal if j<12 else navy,True)
 for x,t in zip(xs[1:],['OLD10','NEW10','OLD12','NEW12']):
  ok=r[t+'_nominal']=='PASS'
  txt(x,y,('+' if ok else '–')+'      '+str(r[t+'_retuned15'])+' / 15',9.4,(teal if t.startswith('NEW') else navy) if ok else red,True)
txt(34,169,'Nominal raw shapes',11,navy,True)
for x,v in zip(xs[1:],['17','23','19','23']):txt(x+27,146,v+' / 24',12,navy,True,'center')
wrap(35,119,'The ten-drive model improved R and K. D passed only with the assumed outer palm motion at nominal stiffness. O still missed. With fixed inputs I and Y lost some stiffness coverage. Static scoring does not measure release lag or human recognition.',535,10,muted)
wrap(35,69,'* Old 12 assumes thumb and ring returns on 0 and 2. Their old paths are unknown.',530,9,rust,True)
end('R12 simulation only    /    Contact band ±0.5 mm    /    24 static targets    /    J and Z excluded')
exec(Path('print/more.py').read_text())
c.save()
pdf=fitz.open('print/R12_field_guide.pdf')
names={0:'01_palm',1:'02_dorsal',2:'03_wrist_ports',3:'04_old_vs_new',12:'05_clearance',13:'06_simulation',14:'07_first_changes',15:'08_knot',16:'09_assembly'}
for j,p in enumerate(pdf):
 p.get_pixmap(matrix=fitz.Matrix(1,1)).save('audit/proof%02d.png'%(j+1))
 if j in names:p.get_pixmap(dpi=300).save('print/'+names[j]+'.png')
print(len(pdf),'pages')
