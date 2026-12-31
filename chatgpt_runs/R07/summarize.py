from model import *
rows=json.load(open('refine.json'))
w=csv.writer(open('refine.csv','w'));w.writerow(['letter','case','seed','evaluations','score_mm','tip','x','y','z','correction_x','correction_y','correction_z','gap_mm','contact_violation_mm','max_pair_violation_mm'])
from PIL import Image,ImageDraw,ImageFont
im=Image.new('RGB',(1050,650),'white');draw=ImageDraw.Draw(im)
def label(x,y,s,size=22):draw.text((x,y),s,font=ImageFont.load_default(size=size),fill='#152f48')
label(35,25,'R07   |   Simulated contact constraint violations',34)
label(35,83,'Worst excess in mm per search. Shorter bars indicate closer approaches.',22)
for k,r in enumerate(rows):
 for digit,vec,g in zip('IMRP'[-len(r['gaps']):],r['vectors'],r['gaps']):
  w.writerow([r['letter'],r['mode'],r['seed'],r['n'],r['score'],digit,*r['xyz']['TIMRP'.index(digit)],*vec,g,max(0,abs(g)-5),max(0,16-min(r['pair_distances']))])
 y=135+54*(k//2)+21*(k%2);v=max(0,r['score'])
 if k%2==0:label(35,y,r['letter']+'   '+r['mode'])
 draw.rectangle([220,y,220+v*24,y+14],fill=['#136d79','#dda03a'][k%2])
 label(230+v*24,y-3,f'{v:.2f}',17)
label(35,580,'Teal = seed 71     Gold = seed 72     Combined includes hypothetical tip shifts.',20)
label(35,610,'Geometric screen only. No motor loads, human trials or recognition estimates.',19)
im.save('audit.png')
