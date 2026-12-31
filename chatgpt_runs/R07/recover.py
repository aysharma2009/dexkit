from pathlib import Path
import hashlib,csv,re,zipfile,numpy as np,pypdf
w=csv.writer(open('mesh.csv','w'))
w.writerow(['file','id','vertices','local_x_mm','local_y_mm','local_z_mm','build_items'])
h=open('hashes.txt','w')
for f in sorted(Path('inputs').glob('*')):
 print(hashlib.sha256(f.read_bytes()).hexdigest(),f,sep="  ",file=h)
 if f.suffix=='.pdf':
  pages=pypdf.PdfReader(f).pages
  f.with_suffix('.txt').name
  Path(f.stem+'.txt').write_text('\n'.join(f'Page {i+1}\n'+p.extract_text() for i,p in enumerate(pages)))
 if f.suffix!='.3mf':continue
 s=zipfile.ZipFile(f).read('3D/3dmodel.model')
 assert b'unit="millimeter"' in s
 for k,b in re.findall(rb'<object id="(\d+)"[^>]*>(.*?)</object>',s,re.S):
  v=np.array(re.findall(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',b),float)
  assert len(v)==b.count(b'<vertex ')>0
  w.writerow([f.name,k.decode(),len(v),*np.ptp(v,axis=0).round(4),s.count(b'<item objectid="'+k+b'"')])
