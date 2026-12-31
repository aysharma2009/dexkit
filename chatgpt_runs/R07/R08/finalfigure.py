import csv,subprocess,numpy as np
from PIL import Image,ImageFont,ImageDraw
read=lambda f:list(csv.DictReader(open(f+'.csv')))
b={x['letter']:x for x in read('checked-best') if x['layout']=='246'}
data=' '.join(b[l]['u'+str(i)] for l in 'DO' for i in (8,4,6,2,0,10,3,11,9,5,7,1))
p=np.fromstring(subprocess.check_output('./finaltrace',input=data.encode()),sep=' ').reshape(2,5,5,3)
im=Image.new('RGB',(1500,1020),'#f5f5ef');d=ImageDraw.Draw(im)
ink='#142e3a';teal='#00796f';rust='#bb4d27'
def label(x,y,t,size=25,col=ink,bold=False):
 d.text((x,y),t,font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial'+(' Bold' if bold else '')+'.ttf',size),fill=col)
label(54,38,'DEXKIT     /     R08     •     DESIGN 246',24,teal,True)
label(50,86,'Eight hand drives + separate wrist roll',53,ink,True)
label(54,164,'Candidate routing for a removable mock-up. All paths are inferred. No physical contact verified.',28)
for k,l in enumerate('DO'):
 x=50+k*470
 d.rounded_rectangle((x,230,x+442,660),20,fill='white')
 label(x+20,246,l+'   /   palm projection',26,ink,True)
 for j,color in enumerate([rust,teal,'#31576e','#566190','#997440']):
  pts=[(x+214+z*2.72,567-(a-90)*2.4) for a,y,z in p[k,j]]
  d.line(pts,color,9,joint='curve')
  for a,y in pts:d.ellipse((a-5,y-5,a+5,y+5),fill=color)
  a,y=pts[0];label(a-8,y+10,'TIMRP'[j],20,color,True)
 label(x+22,619,'Max |gap|  '+('0.25' if not k else '0.40')+' mm     •     1/15 conditions',20,rust)
label(1010,241,'Controller assignments',29,ink,True)
for i,t in enumerate(['8     Thumb curl, increased leverage','10   Thumb sweep','4     Index curl','3     Index inward pull + passive bias','6     Middle curl','5     Progressive middle return','2     Ring curl + inward offset','0     Pinky curl + larger inward offset']):
 label(1010,303+42*i,t,23,teal if i>4 else ink)
label(50,700,'Initial sweep   •   static handshape checks by motor count',30,ink,True)
for i,a in enumerate(read('leaders')):
 x=60+i*116;v=int(a['shape24']);y=923-v*5
 d.rectangle((x,y,x+79,923),fill=teal if i==7 else '#7495a1')
 label(x+23,y-34,str(v),24,ink,True);label(x+24,935,str(i+1),23)
label(50,977,'24 static shape tests only. Fixed upright orientation reduces design 246 to 20. J and Z require trajectories.',22)
im.save('final.png')
