"""Parametric CAD plates. Raster export uses Poppler."""
from pathlib import Path
import os,csv,json,subprocess,math,collections
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as C
from reportlab.lib.utils import simpleSplit
R=Path(__file__).resolve().parents[1];os.chdir(R)
for n,f in [('a','Arial'),('b','Arial Bold')]:fm.registerFont(TTFont(n,'/System/Library/Fonts/Supplemental/'+f+'.ttf'))
read=lambda p:list(csv.DictReader(open(p)))
def group(p):
 x=collections.defaultdict(list)
 for v in read('cad/'+p+'.csv'):x[int(v['id'])].append(v)
 return x
V=json.load(open('winner.json'));assert V['config']=='PINK'
routes={int(a['id']):a for a in read('cad/routes.csv')};ids=list(routes)
st=group('stations');points=group('centerlines');ax=group('axes');mark=group('stitch_sequence')
ctrl={r['config']:r for r in read('../R13/r13_controls.csv')}
score={r['config']:r for r in read('r14_comparison.csv')}
navy='#112F42';blue='#126373';light='#E7F3F2';pale='#F1F5F6';white='#FFFFFF';muted='#405B67';gray='#555B63';orange='#F65A0B';rust='#A83E08';edge='#CEDCDE';yellow='#FFF1E5'
W,H=792,612
pdf='print/R14_stitch_card.pdf'
c=Canvas(pdf,pagesize=(W,H),pageCompression=1);c.setTitle('DexKit  /  R14 PINK     •     Minute Changes and stitch card')
def txt(x,y,t,s=10,k=navy,b=0,a='l',w=None):
 f='b' if b else 'a';t=str(t)
 if w and fm.stringWidth(t,f,s)>w:raise ValueError((t,s,fm.stringWidth(t,f,s),w))
 c.setFillColor(C(k));c.setFont(f,s);{'l':c.drawString,'r':c.drawRightString,'c':c.drawCentredString}[a](x,y,t)
def para(x,y,t,w,s=10,k=muted,b=0,lead=13):
 for l in simpleSplit(t,'b' if b else 'a',s,w):
  txt(x,y,l,s,k,b);y-=lead
 return y
def box(x,y,w,h,k):
 c.setFillColor(C(k));c.rect(x,y,w,h,stroke=0,fill=1)
def ball(x,y,r,k,b=None,d=1):
 c.setLineWidth(d);c.setFillColor(C(k));c.setStrokeColor(C(b or k));c.circle(x,y,r,stroke=int(bool(b)),fill=1)
def line(q,k=edge,d=1,dash=()):
 c.saveState();c.setStrokeColor(C(k));c.setLineWidth(d);c.setLineCap(1);c.setLineJoin(1);c.setDash(dash);p=c.beginPath();p.moveTo(*q[0])
 for a in q[1:]:p.lineTo(*a)
 c.drawPath(p);c.restoreState()
def arrow(x1,x2,y):
 line([(x1,y),(x2,y)],white,3.7);line([(x1,y),(x2,y)],navy,1.55)
 for a,b in [(x1,x2),(x2,x1)]:
  d=math.copysign(5,b-a)
  line([(a+d,y-2.8),(a,y),(a+d,y+2.8)],navy,1.5)
def head(pg,title,subtitle):
 txt(27,584,'DEXKIT     /     R14     +     PINK',10,blue,1);txt(765,584,'ZERO NEW PARTS      /      SIMULATION & PROPOSED GEOMETRY       •       0'+str(pg),9,blue,1,'r')
 line([(27,574),(765,574)])
 txt(26,542,title,26,navy,1);txt(27,521,subtitle,10.5,muted,0,w=738)
def foot(t):
 line([(27,39),(765,39)]);txt(27,22,t,8.5,muted,0,w=735);c.showPage()
def pos(a):return float(a['x_mm']),float(a['z_mm'])
def base(front,x0,y0,scale):
 c.drawImage('../R13/cad/'+('front' if front else 'back')+'_shade.png',x0-85.1*scale,y0-25.1*scale,170.2*scale,250.2*scale)
 return lambda x,z:(x0+(-1 if front else 1)*scale*z,y0+scale*(x-25))
def overlay(i,cx,cy,sz,midX,midZ):
 r=102
 c.saveState();p=c.beginPath();p.circle(cx,cy,r);c.clipPath(p,stroke=0)
 XY=base(i==1,cx-(-1 if i==1 else 1)*midZ*sz,cy-(midX-25)*sz,sz)
 orig=read('cad/king_palm_trace.csv') if i==1 else ax[3 if i==8 else 4]
 q=[XY(*pos(z)) for z in orig]
 if i in (8,1):line([XY(*pos(z)) for z in ax[i]],blue,1.05,(1,3))
 line(q,white,4.5,(6,5));line(q,gray,2.6,(6,5))
 g=[XY(*pos(z)) for z in points[i][::3]];line(g,white,6.1);line(g,orange,4.2)
 for z in mark[i][1:]:ball(*XY(*pos(z)),2.15,white,rust,.8)
 a=mark[i][0];x,z=pos(a);off=float(a['nominal_side_offset_mm'])
 px,py=XY(x,z);x0,_=XY(x,z-off);ball(px,py,4.6,orange,white,1.25)
 for a0 in (px,x0):line([(a0,py-4),(a0,py-17)],navy,.9)
 arrow(x0,px,py-13)
 tx=(x0+px)*.5
 box(tx-26,py-36,52,18,navy);txt(tx,py-31,'%.1f mm'%abs(off),11,white,1,'c')
 if i==8:
  for zx,label,k in [(-3.5,'MIDDLE',rust),(24.5,'RING',gray)]:
   x,y=XY(180,zx);box(x-20,y-4,40,12,k);txt(x,y-1,label,7,white,1,'c')
 c.restoreState();c.setStrokeColor(C(blue));c.setLineWidth(1.6);c.circle(cx,cy,r)
def loss(k):
 a=ctrl[k];return a['raw24']+'/24   •   lost '+', '.join(a['failed'])
head(1,'Minute Changes','Only the pinky line changes from N08_37. Each dimension starts at the modeled finger axis and ends at the first hole (IN1).')
line([(29,498),(58,498)],gray,2.7,(6,4));txt(66,495,'King reference*',10,gray,1)
line([(198,498),(227,498)],orange,4.2);txt(235,495,'R14 route',10,rust,1)
line([(347,498),(376,498)],blue,1.2,(1,3));txt(384,495,'Finger axis',10,blue,1)
ball(493,498,4,orange);txt(503,495,'First hole',10,muted,1)
txt(765,495,'ZOOMED VIEWS    /    TIPS UP',9,blue,1,'r')
for x in (272,520):line([(x,141),(x,475)])
for i,cx,h,sub,dim,key,note in [
(1,148,'01    Pinky curl','PALM    /    P1','6.3 mm toward thumb','CCENTER','Five palm routes reset together. R14 also lost D and O with only the pinky’s lateral pull set to zero.'),
(4,396,'04    Index diagonal','BACK    /    D5','6.4 mm toward pinky','CBACK4','Restoring the old index back pull cost four raw shapes. Keep the new line on the index, clear of the web.'),
(8,644,'08    Ring to middle','BACK    /    D4','6.3 mm toward index','CRING8','Returning this line to the ring cost three raw shapes. The new return ends 1.0 mm from the middle axis.')]:
 txt(cx,464,h,16,navy,1,'c');txt(cx,448,sub,9,blue,1,'c')
 overlay(i,cx,333,*{1:(4.6,136,39),4:(4.7,155,-24),8:(3.5,165,7)}[i])
 txt(cx,207,dim,14,rust,1,'c')
 txt(cx,187,'R13   /   '+key+'    '+loss(key),10,navy,1,'c',226)
 assert para(cx-104,169,note,211,9.6,muted,0,12)>112
box(27,75,738,36,light)
txt(39,89,'ID 1   /   N08_37 to R14',11,blue,1);txt(197,89,'First hole   5.34 to 6.32 mm',11,navy,1);txt(387,89,'Knot   4.19 to 4.64 mm',11,navy,1);txt(751,89,'Both move thumbward.',10,blue,1,'r')
txt(27,58,'* Palm trace digitized from King’s front CAD image. Back paths are reconstructed from original roles. The source back view omits those lines.',9,muted,0,w=738)
foot('R13 controls show simulated losses against N08_37. Both layouts pass D and O at nominal stiffness. Each still passes only 1 of 15 frozen settings.')
head(2,'Stitch card   /   all eight lines','Start with the stripped hand. Use the existing line, tubes, bridges and ports. Disconnect power, unload every pulley and dry-fit before sewing.')
box(27,473,738,32,light)
txt(38,485,'Side offsets in mm',11,blue,1);txt(165,485,'+  toward pinky',11,navy,1);txt(294,485,'−  toward thumb',11,navy,1);txt(752,485,'Measure across the digit from its center, on either face.',10,navy,0,'r')
cols=[218+31*j for j in range(12)]
box(27,440,738,25,navy)
for x,t in [(35,'ID'),(66,'Port'),(100,'Route'),(607,'Run'),(650,'Tube'),(712,'Bridges to wrist')]:txt(x,449,t,8.8,white,1,'c' if x>=607 else 'l')
for j,x in enumerate(cols):txt(x,449,('IN' if j%2==0 else 'OUT')+str(j//2+1),8.6,white,1,'c')
for row,i in enumerate(ids):
 y=439-31*row;h=y-30;a=routes[i]
 box(27,h,738,30,yellow if i==1 else pale if row%2 else white)
 if i==8:line([(27,y+.5),(765,y+.5)],blue,1.2)
 txt(36,h+11,'%02d'%i,11,rust if i==1 else navy,1);txt(67,h+11,a['port'],10,blue,1)
 txt(100,h+11,{1:'Pinky cup',3:'Ring curl',4:'Index diagonal',5:'Middle curl',7:'Index curl',8:'Middle return',9:'Thumb sweep',11:'Thumb curl'}[i],10,navy,1,w=99)
 for j,x in enumerate(cols):
  if j>=len(mark[i]):txt(x,h+11,'–',9,muted,0,'c');continue
  v=float(mark[i][j]['nominal_side_offset_mm']);last=(j==len(mark[i])-1)
  if last:box(x-14,h+5,28,20,blue)
  txt(x,h+11,('%+.1f'%v).replace('-','−'),9.3,white if last else navy,1 if j==0 or last else 0,'c')
 for x,k in [(607,'stitch_run_mm'),(650,'exposed_mm')]:txt(x,h+11,'%.2f'%float(a[k]),9,navy,1,'c')
 for j,k in enumerate(a['G1_G2_G3_from_IN1_wristward_mm'].split()):txt(682+j*30,h+11,'%.1f'%float(k),8.4,navy,0,'c')
line([(27,190),(765,190)])
txt(27,173,'Teal cell = last OUT and knot. Run = IN1 to knot. Tube = exposed span only. Measure each bridge from IN1 toward the wrist.',10,blue,1,w=741)
for x,num,title,body in [(27,'1','Mark the last hole','Measure 19.05 mm (¾ in) from the cot tip along the planned line. Mark the last OUT there. Count the run back to find IN1. Use 6.35 mm (¼ in) between every two holes.'),(277,'2','Sew the skin only','From IN1 to OUT1, slide under the cloth above the foam. Go over the cloth to IN2. Repeat. At the last OUT, tie a double constrictor around cloth fibers. Leave the tail intact and clear.'),(526,'3','Seat the tube at IN1','Allow about 25 mm beyond the insert. Dry-fit all existing tubes before placing the three bridges per line. Keep both ends open. No cuts, new parts or extra glue.')]:
 txt(x,145,num+'    '+title,12,navy,1);assert para(x,127,body,226,10,muted,0,13)>46
foot('Port labels count from pinky to thumb on both faces. ID 9 is a proposed replacement path for the stripped hand. No cut lengths or powered travel are specified.')
head(3,'Route map   /   both faces','Count each bank from the pinky edge to the thumb edge. The back view mirrors the palm. The labels are controller IDs, not servo slots.')
inks={1:orange,3:'#067766',5:'#6251A1',7:'#174F9B',9:'#9B3A60',11:'#1A5964',4:orange,8:'#067766'}
def show(front,cx):
 c.saveState();p=c.beginPath();p.rect(cx-131,174,262,324);c.clipPath(p,stroke=0)
 XY=base(front,cx+(9 if front else -9),182,1.38)
 for i in ids:
  if i%2!=front:continue
  color=inks[i];S=st[i];q=points[i];j=float(S[5]['from_wrist_mm'])
  before=[XY(*pos(t)) for t in q[::4] if float(t['arc_mm'])<=j]+[XY(*pos(S[5]))]
  line(before,white,3.8);line(before,color,2.15)
  for t in S[2:5]:
   x,y=XY(*pos(t));line([(x-3,y),(x+3,y)],white,3.6);line([(x-3,y),(x+3,y)],navy,1.6)
  for j,(v,w) in enumerate(zip(S[5:],S[6:])):
   a=XY(*pos(v));b=XY(*pos(w))
   line([a,b],white,3.7);line([a,b],color,2.2,(2,2) if j%2==0 else ())
  x,y=XY(*pos(S[5]));ball(x,y,3.3,white,color,1.8)
  x,y=XY(*pos(S[-1]));ball(x,y,3.3,color,white,1)
  dx,dy={1:(-23,12),3:(-21,11),5:(-2,24),7:(20,13),9:(-4,25),11:(19,-2),8:(10,22),4:(-21,7)}[i]
  line([(x,y),(x+dx,y+dy)],color,1.2)
  ball(x+dx,y+dy,9,color,white,1.2);txt(x+dx,y+dy-3.4,i,10,white,1,'c')
 c.restoreState()
for centre,front in [(152,True),(414,False)]:
 show(front,centre);txt(centre,498,'PALM   /   P1–P6' if front else 'BACK   /   D1–D6',10.5,blue,1,'c')
 txt(centre,161,'Pinky     1    3    5    7    9    11     Thumb' if front else 'Thumb     –     4     8     –     –     –     Pinky',10,navy,1,'c')
line([(548,155),(548,503)])
def step(y,title,s):
 txt(565,y,title,12,navy,1);return para(565,y-17,s,198,10,muted,0,12.5)-14
y=step(484,'1    Trace every channel','Use P1–P6, D4 and D5. Leave IDs 0, 2, 6 and 10 unstrung. Keep ID 10 intact for a return test. Match each exit to its actual pulley before tying.')
y=step(y,'2    Restore both thumb lines','Route 9 along the inner thumb, toward the fingers. Keep 11 on the outside. The two tubes stay side by side. The index diagonal stays on the index.')
y=step(y,'3    Check before fixing','With power off, curl and reopen the hand. Check every tube for rubbing, lift or a kink. Reuse the glue only where it holds without pinching. Recheck free sliding after each bridge cools.')
y=step(y,'4    Check the pinky','Pull and release by hand. Repeat from a curled pose. If the pinky stays bent for I or Y, hold off on power. The study cannot predict return time.')
print('last step y',y)
box(27,118,738,26,light)
for x,t in [(45,'Tube'),(154,'Under cloth'),(290,'Over cloth'),(419,'Bridge'),(523,'First hole'),(648,'Knot')]:
 if x==523:ball(x,131,3.3,white,blue,1.7)
 elif x==648:ball(x,131,3.4,blue)
 elif x==419:line([(x,124),(x,138)],blue,2.4);line([(x-4,131),(x+4,131)],navy,1.7)
 else:line([(x-5,131),(x+12,131)],blue,2.4,(2,2) if x==154 else ())
 txt(x+20,127,t,10,navy,1)
txt(27,96,'Before any powered test',11,rust,1)
para(27,80,'Mark the flat 0° rest position. Follow the existing pulley tangent for 1–2 wraps. With the screw halfway seated, loop the line clockwise around the screw 2–3 times, then secure it. Recheck free return by hand. Travel limits and actual tube clearance remain unverified.',733,10,muted,0,13)
foot('Reference geometry from the R13 alternate STEP. Routing and offsets are proposals. Sewing and wrap method adapted from DexKit 1.1 and 1.4.')
c.save()
for i,file in enumerate(['zoomed_diff','stitch_card','route_map'],1):
 for dpi,fn in ((300,'print/R14_'+file),(100,'audit/view'+str(i))):
  subprocess.run(['pdftoppm','-r',str(dpi),'-png','-singlefile','-f',str(i),'-l',str(i),pdf,fn],check=True)
