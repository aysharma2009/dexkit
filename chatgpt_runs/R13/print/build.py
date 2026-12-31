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
import json
W=json.load(open('winner.json'))
n=W['n']
dec={int(t['id']):t for t in read('cad/wrist_ports.csv')}
full=list(dec)
grey='#53687A'
def ink(i):return {'REDESIGN':rust,'KEEP':teal,'LEAVE UNSTRUNG':grey}[dec[i]['action']]
def desc(i):return dec[i]['target']
routes={int(r['id']):r for r in read('cad/routes.csv')}
st=defaultdict(list);data=defaultdict(list)
for r in read('cad/stations.csv'):st[int(r['id'])].append(r)
for r in read('cad/centerlines.csv'):data[int(r['id'])].append(r)
order=list(routes)
c=Canvas('print/R13_field_guide.pdf',pagesize=letter);c.setTitle('DexKit R13  |  Zero-new-parts tendon routing')
def txt(x,y,s,z=10,cl=navy,b=False,align='left'):
 s=str(s);font='B' if b else 'A';c.setFont(font,z);c.setFillColor(col(cl))
 w=fm.stringWidth(s,font,z);xx=x if align=='left' else x-w/2 if align=='center' else x-w
 if c.getPageNumber()!=5 and (xx<5 or xx+w>607):print('WIDTH',c.getPageNumber(),xx,xx+w,s[:50])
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
 txt(34,755,'DEXKIT     /     R13                                         '+head.upper(),9,teal,True)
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
 for i in [i for i in order if i%2==int(front)]:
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
 # Crosses indicate ports deliberately left empty.
 for i in full:
  if i in order or i%2!=int(front):continue
  X,Y=axes(25,10-4*(full.index(i)%6))
  for k in [1,-1]:path([(X-1.25*s,Y-k*1.25*s),(X+1.25*s,Y+k*1.25*s)],grey,s*.82)
def labels():
 txt(36,73,'Orange    Redesign',9.2,rust,True);txt(172,73,'Green    Keep',9.2,teal,True);txt(294,73,'Gray ×    Empty wrist port',9.2,grey,True)
 txt(36,56,'Short bar = glue bridge     Open dot = IN     Filled dot = OUT     Ring = knot     Dashes = under cloth or assumed channel',8.6,navy)
def val(i):
 t=dec[i]
 if i not in routes:return 'Leave this port empty. Keep the original line intact.'
 if t['action']=='KEEP':return 'Keep the working '+desc(i).lower()+' path and its knot.'
 return desc(i)+'    /    '+t['IN1'].replace(' mm','')+' to '+t['OUT_knot'].replace(' mm','')
page('Build decision   /   '+W['config'],f'Use {n} tendons on the repaired hand','Count from the pinky on both faces. Each changed line lists the proposed first hole and knot offsets from the finger center in millimeters. Keep all original parts.')
rowheader(631,['ID','Port','Decision','What to do'][0:4],[44,86,141,263])
for k,i in enumerate(range(12)):
 t=dec[i];y=602-k*29
 if k%2==0:box(34,y-9,544,28,ice)
 badge(i,50,y+3,9);txt(86,y,t['port'],10.5,navy,True)
 txt(141,y,t['action'],9.4,ink(i),True)
 txt(263,y,val(i),9.3,navy)
txt(34,245,'What changes first',14,navy,True)
y=wrap(34,225,'Disconnect power. Photograph the original hand, mark each spool at flat rest and trace its line to the wrist. Dry fit the back paths first. Test the finger paths by hand. Change only one line at a time. Keep every unused line loose and clear of the moving parts.',535,10.5,muted)
y=wrap(34,y-8,f"The {n} hand lines use the same servos and pulleys. ID 12 spins the stand upright and is counted separately. A future build with {12-n} fewer servos avoids an estimated ${W['estimated_savings_low_usd']}–${W['estimated_savings_high_usd']} in purchases. Leaving owned motors empty saves no cash.",535,10.5,muted)
warn(116,'The slots and lengths are design targets. Trace the actual holes before changing a line. Never shorten the line or tube to match this drawing. A powered travel limit cannot be read from the model.',56)
end('R13    /    One proposed build    /    Simulation and geometry only    /    No physical validation yet')
def overlay(front):
 items=full[:6] if front else full[6:]
 t=sum(i in order for i in items)
 page('Routing   /   '+('Front' if front else 'Back'),('Palm' if front else 'Dorsal')+f' face   /   {t} active lines',('Thumb at right. Start at the pinky on the left and count toward the thumb.' if front else 'Thumb at left. Start at the pinky on the right and count toward the thumb.')+' Port names are proposed.')
 drawhand(front,289 if front else 323,190,2.13)
 for j,i in enumerate(items):
  x=49+(j%3)*182;y=146-(j//3)*32
  badge(i,x,y,9.5);txt(x+15,y+1,dec[i]['port']+'    '+(desc(i) if i in order else 'Unused'),10,ink(i),True)
  txt(x+15,y-11,dec[i]['action'],8,ink(i),True)
 path([(34,89),(578,89)],line);labels()
 end('R13    /    Proposed wrap and stitch locations on the R07 STEP reference    /    Dimensions on route cards')
overlay(True);overlay(False)
page('Port map   /   proposed','Wrist ports and controller IDs','Fingers point up. Turn the hand over without changing which edge is the pinky. The two rows show how the ports appear from each side. Write in the actual slot only after tracing a line.')
for k,arr in enumerate([full[:6],full[6:][::-1]]):
 x=34+k*280;box(x,576,264,80,ice)
 txt(x+10,637,'PALM     pinky to thumb' if not k else 'BACK     thumb to pinky',10,navy,True)
 for j,i in enumerate(arr):
  u=x+23+j*43.5
  if i in order:badge(i,u,612,11)
  else:
   circ(u,612,10,white,grey,1.3);txt(u,608,'×',14,grey,True,'center')
  txt(u,588,dec[i]['port'],10,ink(i),True,'center')
xs=[44,98,139,270,396,495]
rowheader(539,['Port','ID','Old role','R13 route','Action','Real slot'],xs)
for j,i in enumerate(full):
 t=dec[i];y=513-j*24-(7 if j>=6 else 0)
 if j%2==0:box(34,y-6,544,23,ice)
 for x,v in zip(xs,[t['port'],i,t['original_function'],desc(i),t['action'],'________']):
  txt(x,y,v,9 if x in [139,396] else 10,ink(i) if x!=139 else muted,x in (44,98,396))
txt(34,206,'A port, a controller ID and a servo slot are different labels.',12,navy,True)
wrap(34,186,'P1 and D1 are both at the pinky edge. The original forearm mesh has 4 mm between centers. The internal channels are missing from the available wrist solid. Never use a one-number shift to assign a motor. The real pulley-to-port map is [UNKNOWN / VERIFY ON HAND].',538,10.4,muted)
warn(115,'Use only the existing ports. Keep the tubes side by side. If a line cannot reach its assigned pulley without rubbing, pulling the textile or crossing a neighbor, leave the original line in place.',51)
end('R13    /    Original roles from the historical video map    /    Ports numbered for this proposal only')
page('Before and after','Original 12 and the R13 build','The left column shows the supplied DexKit CAD views. The right column shows the selected curves in the same viewing directions. The reference back view omits the full dorsal path set.')
for j,front in enumerate([True,False]):
 y=425-234*j
 txt(34,y+201,'DR. KING   /   '+('PALM' if front else 'BACK'),9.5,muted,True);txt(310,y+201,'R13   /   '+str(n)+' HAND TENDONS',9.5,teal,True)
 c.drawImage(str(docs/('Hand_Front.png' if front else 'Hand_Back.png')),34,y+39,width=258,height=145,preserveAspectRatio=True)
 c.saveState();c.translate(319 if front else 571,y+104);c.rotate(-90 if front else 90)
 drawhand(front,0,0,1.12,False);c.restoreState()
 path([(34,y+12),(578,y+12)],line)
txt(34,163,'Controller IDs for each action',12,navy,True)
for j,(act,k) in enumerate([('REDESIGN',rust),('KEEP',teal),('LEAVE UNSTRUNG',grey)]):
 txt(34,141-18*j,act,10,k,True)
 txt(183,141-18*j,', '.join(str(i) for i in range(12) if dec[i]['action']==act) or 'None',11,k,True)
labels()
end('Reference views    /    Supplied RSS_DexHand CAD screenshots    /    Scales differ between images')
page('Bench sequence','Re-string one line at a time','Use only the SpiderWire, Teflon tubes, existing hot glue, original channels and pulleys. Do not drill, cut, splice or add hardware. Leave KEEP lines intact.')
y=646
for j,(h,t) in enumerate([
('Isolate power and trace the old line.','Take photos. Mark the spool and body at the flat 0° position. Check the port and pulley with power disconnected and the line unloaded. Keep fingers clear of stored tension.'),
('Lay out the full path before untying anything.','The original manual starts with about 20 inches of line. Check that your existing line reaches the new knot and the pulley wraps. Check the tube against the actual seat. If the knot will not release intact, keep the old route.'),
('Mark the knot and the first hole.','Find the final OUT about 3/4 inch (19.05 mm) from the cot tip along the chosen side. Use the route card and count back toward the base. The side offsets are measured across the finger in the flat top view.'),
('Sew under, then over.','Enter at IN1. Keep the curved needle nearly flat between the textile and foam. Come out after 1/4 inch (6.35 mm). Leave the next 1/4 inch on top of the cloth. Repeat up to the final OUT. Avoid the foam and other lines.'),
('Tie to a bundle of cloth fibers.','Use the double constrictor shown at the end of this guide. Leave about 1/2 inch of tail. Keep extra line intact and clear. Do not wrap the knot around the whole finger.'),
('Seat the tube and check both ends.','Feed the line through the existing tube. Put the open mouth at IN1. Keep both ends clear. Check the tube lies flat as the hand curls. Measure G1, G2 and G3 along the tube toward the wrist.'),
('Bridge and check the slide.','At each mark put a short bridge of existing glue over the tube from cloth to cloth. Keep hands away from hot glue. Let it cool for about a minute. Check for free sliding before the next bridge.'),
('Match the rest marks and restore the wraps.','Follow the existing tangent for 1–2 pulley wraps. Start the screw halfway. Looking down, wrap the line clockwise around it 2–3 times. Tighten fully. Check release by hand and stop before powered testing.')],1):
 y=step(j,y,h,t)
print('steps end',y)
warn(112,'Recheck the stop control and measured travel limits before any powered bench test. A simulated input cannot set a physical spool limit.',48)
end('DexKit 1.1 Hand Fabrication, pp. 24–38    /    DexKit 1.4 Inner Forearm, pp. 12–17    /    R13 layout proposal')
def card(i,y):
 q=st[i];z=routes[i];a=dec[i];cl=ink(i)
 box(34,y-265,544,265,ice);box(34,y-265,4,265,cl)
 badge(i,59,y-21,12);txt(80,y-26,z['port']+'    /    '+z['role'],14,cl,True)
 txt(562,y-24,a['action']+'   •   '+a['bite_count']+' PASSES',9.2,cl,True,'right')
 wrap(51,y-47,a['task'] if a['action']!='KEEP' else 'Leave the existing knot, tube and stitches in place. These distances describe the reference curve only.',505,10.3,navy)
 for x,k,v in [(51,'IN1',a['IN1']),(214,'KNOT',a['OUT_knot']),(404,'ENTRY ANGLE','%+.1f°'%float(a['tube_angle_XZ_deg']))]:
  txt(x,y-84,k,8.5,muted,True);txt(x,y-99,v,10,navy,True)
 yy=y-132;sp=min(44,483/(len(q)-6))
 for j,p in enumerate(q[5:]):
  x=60+j*sp
  if j>0:path([(x-sp+4,yy),(x-4,yy)],cl,1.7,[3,2] if j%2 else [])
  circ(x,yy,3.6,cl if j%2 else white,cl,1.3)
  if p==q[-1]:circ(x,yy,5.6,white,cl,1.35);circ(x,yy,2.4,cl)
  txt(x,yy+10,p['event'].split()[0],8.5,navy,True,'center')
  txt(x,yy-16,'%.2f'%float(p['from_first_hole_mm']),8.5,navy,False,'center')
 txt(51,y-172,'TUBE',8.7,muted,True);txt(105,y-172,z['exposed_mm']+' mm exposed     /     '+z['tube_interface_to_IN1_mm']+' mm to proposed wrist face     /     mouth at IN1',9.2,navy,True)
 txt(51,y-192,'GLUE',8.7,muted,True);txt(105,y-192,'From IN1 to wrist    '+'      '.join('G%d   %s mm'%(j+1,v) for j,v in enumerate(z['G1_G2_G3_from_IN1_wristward_mm'].split())),9.2,navy,True)
 path([(51,y-207),(561,y-207)],line)
 txt(51,y-225,'Final OUT and double constrictor about 19.05 mm from the cot tip. Keep the tail intact.',9.5,cl,True)
 txt(51,y-249,'Actual usable tube  __________ mm      Port traced  ________      Free slide and return  __________',9.3,muted)
for k in range(0,n,2):
 pair=order[k:k+2]
 page('Route cards   /   sewing order','Lines '+' and '.join(map(str,pair))+'   /   stitch positions','Read each strip from base to knot. Distances run along the skin from IN1 in millimeters. Dashed intervals go under the cloth. Solid intervals stay outside. Each interval is 6.35 mm.')
 for b,i in enumerate(pair):card(i,647-280*b)
 wrap(34,83,'Side offsets are measured from the finger center in the top view. Positive entry angles point toward the pinky relative to the wrist-to-tip axis. Use the numbers, never the scale of the picture. No cuts.',538,9.5,muted,True)
 end()
rows=read('r13_summary.csv')
page('Simulation   /   count study','How few lines meet the target?','A is upright spin only. B assumes unrestricted pitch as well. Pairs show raw then distinct counts, each out of 24. The last two columns count handshape passes across 24 letters and 15 stiffness settings.')
xs=[44,121,295,368,446,518]
rowheader(631,['Design','Hand IDs','A /24','B /24','Fixed','Retuned'],xs)
for j,q in enumerate(rows):
 y=606-j*23
 sel=q['config']==W['config']
 if j%2==0 or sel:box(34,y-7,544,22,'#D5F1EB' if sel else ice)
 for x,v in zip(xs,[q['config'],q['active_ids'],q['A_raw24']+'  /  '+q['A_distinct24'],q['B_raw24']+'  /  '+q['B_distinct24'],q['frozen360'],q['retuned360']]):txt(x,y,v,9.7,teal if sel else navy,sel or x==44)
txt(34,296,'How to read the scores',13,navy,True)
s=wrap(34,275,f"The selected build passes {W['raw24']}/24 shape rules. With no mount cues, {W['shape_only_distinct24']}/24 also pass the exclusivity and 5 mm separation tests. Upright spin cannot point the hand sideways for G or H or down for P or Q. The pitch case is a comparison only. No pitch hardware is added.",533,10.5,muted)
s=wrap(34,s-12,'Fixed means one simulated input per letter at all settings. Retuned searches again for each setting. Neither measures a real person identifying letters. The original 12 uses reconstructed routes. Its two undocumented motors are modeled as ordinary returns.',533,10.5,muted)
s=wrap(34,s-12,'The selected design reaches the highest sampled coverage and distinction with the fewest lines. M and N are 5.085 mm apart, only 0.085 mm above the cutoff. A 6 mm cutoff rejects both. No global minimum has been established.',533,10.5,muted)
warn(106,'The model assumes force transfer through the skin, passive reopening and outer palm motion. It cannot validate load, delay, wear, safe travel or tactile recognition.',46)
end('R13   /   Symmetric extension limit   /   Strict contact ±0.5 mm   /   Static letters only   /   J and Z excluded')
page('Simulation   /   pad sensitivity','Do D and O survive the change?','Each row rechecks the same selected poses at a different contact tolerance. All other limits stay fixed. The wider bands allow a gap or an overlap. They do not predict actual foam compression.')
xs=[44,115,209,316,391,483]
rowheader(630,['Target','Band','Nominal','Fixed /15','Retuned /15','Residual'],xs)
for j,r in enumerate([r for r in read('r13_DO_summary.csv') if r['config']==W['config']]):
 y=604-25*j
 if j%4==0:box(34,y-7,544,23,'#D5F1EB')
 for x,v in zip(xs,[r['letter'],r['band_mm']+' mm','PASS' if int(r['nominal_pass']) else 'FAIL',r['frozen_of_15'],r['retuned_of_15'],'%+.3f mm'%float(r['nominal_contact_residual_mm'])]):txt(x,y,v,10,teal if j%4==0 else navy,j%4==0)
wrap(34,398,'Residual is the largest absolute departure from the 18 mm pad-center distance minus the contact band. Positive means a miss. A contact pass can still fail the bend, shaft, pad spacing or strain checks.',535,10,muted)
txt(34,343,'What the drawing can establish',13,navy,True)
s=wrap(34,320,'The closest nominal route centers are %.3f mm apart on IDs %s. The smallest modeled tube bend radius is %.3f mm. No same-face centerlines cross in the unloaded drawing. These numbers include an assumed passage through the insert.'%(float(W['min_route_distance_mm']),W['pair'].replace('-',' and '),float(W['min_tube_radius_mm'])),535,10.5,muted)
txt(34,246,'What still needs a real hand',13,navy,True)
s=wrap(34,225,'Compare the actual tube fit and reach before tying a knot. Check free sliding and return with power isolated. Pay special attention to reopening the pinky for I and Y, U versus V, and crossing R without rubbing. Preserve the original lines if the cloth lifts or the fingers bind.',535,10.5,muted)
warn(134,'Installed clearance, safe bend radius, travel, force, passive reopening and tactile recognition are [UNKNOWN / VERIFY ON HAND]. The model does not authorize powered motion.',60)
end('R13    /    Nominal values use relative stiffness E = 1 and palm = 1    /    All 15 cells are modeled scenarios')
exec(Path('print/manual.py').read_text())
c.save()
pdf=fitz.open('print/R13_field_guide.pdf')
titles=['00_build_decisions','01_palm','02_dorsal','03_wrist_ports','04_old_vs_new','05_sewing']
for j,p in enumerate(pdf):
 p.get_pixmap().save('audit/proof%02d.png'%(j+1))
 if j<len(titles):p.get_pixmap(dpi=300).save('print/'+titles[j]+'.png')
print(len(pdf),'pages')
