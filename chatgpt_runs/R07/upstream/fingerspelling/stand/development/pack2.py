from s02 import *
from PIL import Image,ImageDraw,ImageFont
import base64,shutil
html=Path('viewer2.txt').read_text().replace('META',Path('meta2.json').read_text()).replace('PAYLOAD',base64.b64encode(Path('scene2.bin').read_bytes()).decode())
(out/'Stand-S02.html').write_text(html,encoding='utf8')
Path('syntax.js').write_text(html.split('<script>')[1].split('</script>')[0],encoding='utf8')
im=Image.new('RGB',(1600,1280),'#f4f7f9');d=ImageDraw.Draw(im)
def label(x,y,s,size=22,c='#17334a',bold=False):
 d.text((x,y),s,fill=c,font=ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf',size))
def pic(i,x,y,w,h):
 p=Image.frombytes('RGBA',(1200,740 if i else 2400),Path("r"+str(i)+'.raw').read_bytes()).convert('RGB')
 im.paste(p.resize((w,h),Image.Resampling.LANCZOS),(x,y))
pic(0,10,130,530,1060);pic(1,660,160,820,506);pic(2,660,708,820,506)
label(50,28,'DEXKIT     /     S02                                        MECHANICAL FIT STUDY            MILLIMETRES',21,'#007976',True)
label(48,60,'Braced forearm stand',47,bold=True)
for x,y,s in [(610,128,'01    Exposed roll pulley'),(610,676,'02    Full-height supports')]:label(x,y,s,30,bold=True)
label(610,615,'24.2 mm nominal gap below pulley   /   68 mm rear opening',24)
label(610,1190,'278 x 244 mm deck   /   261 mm towers   /   20 mm collar',24)
label(48,1190,'Approx. 573 mm with feet',24)
label(48,1234,'Original housing meshes      Reconstructed hand      Unverified fastener strength and tactile reach',20,'#486371')
im.save(out/'Stand-S02.png');im.resize((640,512)).save('proof2.png')
for f in ['s02.py','s02checks.txt']:shutil.copy(f,out)
shutil.copy('inputs/parts.csv',out/'source_inventory.csv')
# ISO 10303-21 faceted BREP, separate solids in assembled coordinates
lines=[]
def ent(s):
 lines.append('#%d=%s;'%(len(lines)+1,s));return '#'+str(len(lines))
ap=ent("APPLICATION_CONTEXT('automotive design')")
ent("APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,"+ap+")")
pc=ent("PRODUCT_CONTEXT('',"+ap+",'mechanical')")
prod=ent("PRODUCT('S02','Stand','',("+pc+"))")
form=ent("PRODUCT_DEFINITION_FORMATION('','',"+prod+")")
dc=ent("PRODUCT_DEFINITION_CONTEXT('part definition',"+ap+",'design')")
pd=ent("PRODUCT_DEFINITION('design','',"+form+","+dc+")")
ps=ent("PRODUCT_DEFINITION_SHAPE('','',"+pd+")")
mm=ent('(LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.))')
rad=ent('(NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.))')
sr=ent('(NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT())')
unc=ent("UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-6),"+mm+",'distance_accuracy_value','')")
ctx=ent("(GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT(("+unc+")) GLOBAL_UNIT_ASSIGNED_CONTEXT(("+mm+","+rad+","+sr+")) REPRESENTATION_CONTEXT('','3D'))")
sol=[]
for name,t in parts.items():
 points={};ff=[]
 for tri in t:
  ids=[]
  for p in tri:
   k=tuple(p)
   if k not in points:points[k]=ent("CARTESIAN_POINT('',(%.8f,%.8f,%.8f))"%k)
   ids.append(points[k])
  loop=ent("POLY_LOOP('',("+','.join(ids)+"))")
  bound=ent("FACE_OUTER_BOUND('',"+loop+",.T.)")
  ff.append(ent("FACE('',("+bound+"))"))
 shell=ent("CLOSED_SHELL('"+name+"',("+','.join(ff)+"))")
 sol.append(ent("FACETED_BREP('"+name+"',"+shell+")"))
rep=ent("FACETED_BREP_SHAPE_REPRESENTATION('Stand',("+','.join(sol)+"),"+ctx+")")
ent("SHAPE_DEFINITION_REPRESENTATION("+ps+","+rep+")")
(out/'Stand-S02.step').write_text("""ISO-10303-21;
HEADER;
FILE_DESCRIPTION(('S02 faceted stand'),'2;1');
FILE_NAME('Stand-S02.step','2026-12-22T23:00:00',('DexKit'),('DexKit'),'Python','S02','');
FILE_SCHEMA(('AUTOMOTIVE_DESIGN'));
ENDSEC;
DATA;
"""+'\n'.join(lines)+'\nENDSEC;\nEND-ISO-10303-21;\n')
