"""Check project links and contents. Package the design with reproducible offline computations."""
import csv,hashlib,json,zipfile,re,os,math,fitz,urllib.parse
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.chdir(root)
read=lambda f:list(csv.DictReader(open(f)))
for p in [Path('README.md'),Path('sim/METHODS.md'),Path('audit/SOURCES.md')]:
 for rel in re.findall(r'\]\(([^)]*)\)',p.read_text()):
  if '://' not in rel:assert (p.parent/urllib.parse.unquote(rel)).is_file(),rel
files=[Path('README.md'),Path('R12_viewer.html'),Path('audit/package.py')]
for d in ['cad','sim','print']:
 files+=[f for f in Path(d).rglob('*') if f.is_file() and f.suffix in {'.md','.step','.py','.npy','.html','.in','.csv','.log','.cpp','.hpp','.png','.pdf'}]
files+=[Path('audit')/n for n in ['SOURCES.md','verify_step.py','reimport.log','nominal/isolation_summary.csv','names.log','depth.npz','source_hashes.json','forearm_fit.csv','fit_ports.py','first_pairs.csv','first_routes.csv','run4_summary.csv','evidence.py','viewer.png','viewer8.png']]
rr=read('cad/routes.csv');ports=read('cad/wrist_ports.csv')
assert sorted(int(a['controller_ID']) for a in ports)==list(range(12))
assert [a['proposed_port'] for a in ports]==[s+str(i) for s in 'PD' for i in range(1,7)]
assert set(a['controller_ID'] for a in ports if a['state']=='LOCKED')=={'0','2'}
assert len(read('cad/stitch_sequence.csv'))==118 and len(read('cad/pair_clearance.csv'))==66
pairs=[p for p in read('cad/pair_clearance.csv') if p['face']=='same']
assert len(pairs)==30 and all(p['same_face_XZ_intersection']=='none' for p in pairs)
p=fitz.open('print/R12_field_guide.pdf')
assert len(p)==17
for k,page in enumerate(p):
 for x,y,m,n,*_ in page.get_text("words"):
  assert 15<x and m<599 and 10<y and n<787,(k,x,y,m,n)
for j,q in enumerate(rr):
 txt=p[6+j//2].get_text()
 for key in ['tube_interface_to_IN1_mm','exposed_mm']:
  assert q[key]+' mm' in txt,(j,key)
 for a in q['G1_G2_G3_from_IN1_wristward_mm'].split():assert a+' mm' in txt,(j,a)
for j,n in enumerate(['01_palm','02_dorsal','03_wrist_ports','04_old_vs_new','05_clearance','06_simulation','07_first_changes','08_knot','09_assembly']):
 out=fitz.Pixmap('print/'+n+'.png')
 assert out.width==2550 and out.height==3300
 assert out.digest==p[[0,1,2,3,12,13,14,15,16][j]].get_pixmap(dpi=300).digest,n
assert len(read('sim/comparison.csv'))==24
assert all(z['spatial_mm'] and z['worst_mm_eq'] for z in read('sim/failures.csv'))
for f in ('sim/seeds.csv','sim/isolation_seeds.csv'):
 for row in read(f):
  if not row['config'].endswith('12'):assert float(row['u0'])==float(row['u2'])==0
for r in read('sim/isolation_summary.csv'):
 for q in read('audit/nominal/isolation_summary.csv') if Path('audit/nominal/isolation_summary.csv').exists() else []:
  if q['changes_from_old10']==r['changes_from_old10']:assert all(r[k]==v for k,v in q.items())
manifest={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(set(files))}
assert manifest['sim/r09_source.cpp']==json.load(open('audit/source_hashes.json'))['r09.cpp']
Path('SHA256.json').write_text(json.dumps(manifest,indent=2))
with zipfile.ZipFile('R12_blueprint.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for f in list(manifest)+['SHA256.json']:z.write(f,'R12/'+f)
with zipfile.ZipFile('R12_blueprint.zip') as z:
 assert z.testzip() is None
 for f,h in manifest.items():assert h==hashlib.sha256(z.read('R12/'+f)).hexdigest()
print('Verified archive, hashes, local links, STEP source, guides, cards, all IDs, ten-drive locks and all 9 PNG renderings.',len(manifest)+1,'files',Path('R12_blueprint.zip').stat().st_size,'bytes')
