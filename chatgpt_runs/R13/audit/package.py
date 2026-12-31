from pathlib import Path
import hashlib,json,zipfile,os
os.chdir(Path(__file__).resolve().parents[1])
def include(p):
 if p.suffix not in ['.md','.csv','.py','.hpp','.cpp','.in','.html','.sh','.txt','.json','.npz','.npy','.png','.pdf','.step','.log','.gz']:return False
 if p.name.startswith('proof') or p.name in ['SHA256.json','finish.sh','render.log','export.log']:return False
 return True
files=[f for f in Path('.').rglob('*') if f.is_file() and include(f)]
manifest={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(files)}
Path('SHA256.json').write_text(json.dumps(manifest,indent=2))
name='R13_blueprint.zip'
with zipfile.ZipFile(name,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for f in [*manifest,'SHA256.json']:z.write(f,'R13/'+f)
with zipfile.ZipFile(name) as z:
 assert z.testzip() is None
 for f,h in manifest.items():assert hashlib.sha256(z.read('R13/'+f)).hexdigest()==h
 print('Verified',len(z.namelist()),'files',Path(name).stat().st_size,'bytes')
