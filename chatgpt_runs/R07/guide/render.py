from PIL import Image,ImageDraw,ImageFont
import numpy as np,glob,pypdf
t=np.load('solid0.npy')
def render(back=False):
 im=Image.new('RGB',(780,1030),'#f6f5ef');d=ImageDraw.Draw(im)
 sign=-1 if back else 1
 for a in t[np.argsort(-sign*t[:,:,1].mean(1))]:
  n=np.cross(a[1]-a[0],a[2]-a[0]); n/=np.linalg.norm(n)+1e-9
  if n[1]*sign>0:n=-n
  v=int(164+66*np.dot(n,[-.45,-.75*sign,-.45*sign]))
  d.polygon([(390+sign*z*5,1140-x*4.65) for x,y,z in a],(v-9,v,v+3))
 im.save('guide/'+('back' if back else 'palm')+'.png')
for i in [0,1]:render(i)
r=pypdf.PdfReader(glob.glob('inputs/*Assembly.pdf')[0])
for i in [14,17]:
 for k,p in enumerate(r.pages[i-1].images):
  if p.image.width>250:
   print(i,k,p.image.size);p.image.convert('RGB').save(f'guide/{i}-{k}.jpg')
