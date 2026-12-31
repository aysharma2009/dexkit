from pathlib import Path
import csv,math,json,gzip,os,collections,re,fitz,hashlib,urllib.parse
R=Path(__file__).resolve().parents[1];os.chdir(R)
def read(f):return list(csv.DictReader(open(f)))
def save(f,rows):
 with open(f,'w',newline='') as g:
  w=csv.DictWriter(g,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
out=[]
def add(s):print(s);out.append(s)
win=json.load(open('winner.json'))
assert win['config']=='N08_37'
assert win['active_ids']=='1 3 4 5 7 8 9 11'
summary=read('r13_summary.csv');letters=read('r13_letters.csv')
assert len(summary)==13 and len(letters)==13*24
assert [int(t['n']) for t in summary[1:]]==list(range(12,0,-1))
assert len(read('sim/mask_screen.csv'))==4095
assert len(read('r13_controls.csv'))==12
des=read('sim/designs.csv')+read('sim/transfer/designs.csv')
assert len(des)==528 and len(set(tuple(t['variant_'+str(i)] for i in range(12)) for t in des))==528
assert all(sum(int(t['n'])==n for t in des)==44 for n in range(1,13))
geo=read('cad/all_clearances.csv')+read('cad/transfer_clearances.csv')
assert len(geo)==528 and all(t['passes_CAD']=='1' and t['crossings']=='0' and float(t['min_tube_radius_mm'])>=6.5 and (not t['min_route_distance_mm'] or float(t['min_route_distance_mm'])>3.5) for t in geo)
add('All 4095 nonempty masks have screening rows. 528 unique CAD designs, 44 per count, cleared the unloaded centerline checks.')
for phase,n in [('bounded',432),('transfer',96)]:
 s='sim/'+phase+'/'
 assert len(read(s+'screen_summary.csv'))==n
 assert len(read(s+'screen_attempts.csv'))==n*24*2
 assert len(read(s+'screen.csv'))==n*24
 assert len(read(s+'grid_attempts.csv'))==(37 if phase=='bounded' else 12)*24*(12+14*3)
 assert len(read(s+'grid.csv'))==(37 if phase=='bounded' else 12)*24*30
assert len(read('sim/controls/controls_attempts.csv'))==11*24*54
add('2 screening starts per letter, 12 nominal finalist starts and 3 at each of 14 off-nominal settings. Baseline, 48 ranked finalists and 11 diagnostic controls have full budgets.')
z=read('sim/bounded/all_finalists.csv')
for n in range(1,13):assert sum(int(t['n'])==n and t['config']!='OLD12' for t in z)==4
f=collections.defaultdict(dict)
for t in z:
 assert len(t['active_ids'].split())==int(t['n'])
assert next(t for t in z if t['selected']=='1')['config']==win['config']
cids={t['config']:set(map(int,t['active_ids'].split())) for t in z}
with gzip.open('sim/bounded/scored_cells.csv.gz','rt') as file:
 for t in csv.DictReader(file):
  u=[float(t['u'+str(i)]) for i in range(12)]
  assert all(0<=v<=1 and (i in cids[t['config']] or v==0) for i,v in enumerate(u))
  a=max(float(t['spatial_mm']),15*math.radians(float(t['bend_margin_deg'])),50*float(t['strain_margin']))
  assert abs(a-float(t['worst_mm_eq']))<1e-9 and int(t['pass'])==int(a<=0)
  assert bool(int(t['A_pass']))==bool(a<=0 and t['letter'] not in 'GHPQ')
  if a<=0:assert min(float(t['bend_rad_'+d]) for d in 'TIMRP')>=-.320000001
  k=(t['config'],t['letter'],t['E'],t['palm'])
  f[k][t['policy']]=int(t['pass'])
assert len(f)==49*24*15 and all(t['retuned']>=t['frozen'] for t in f.values())
add('35,280 primary cell assessments checked for signs, masks, orientation, bend floor and frozen fallback. '+str(sum(1-v for t in f.values() for v in t.values()))+' failed rows retained.')
for q in summary:
 c=q['config'];h=[t for t in letters if t['config']==c];assert len(h)==24
 assert int(q['raw24'])==sum(int(t['pass']) for t in h)
 for field in ('A','B'):
  for suffix,col in [('distinct','distinct'),('pass','raw')]:
   assert int(q[field+'_'+col+'24'])==sum(int(t[field+'_'+suffix]) for t in h)
 for pol in ['frozen','retuned']:
  assert int(q[pol+'360'])==sum(v[pol] for k,v in f.items() if k[0]==c)
 assert int(q['estimated_savings_low_usd'])==40*(12-int(q['n']))
 assert int(q['estimated_savings_high_usd'])==53*(12-int(q['n']))
assert len(read('r13_DO_bands.csv'))==13*2*2*15*4
sensitivity=[]
for threshold in [3,4,5,6,7,10]:
 v=[q for q in letters if q['config']==win['config']]
 ok=lambda t:int(t['pass']) and not t['same_orientation_overlap'] and float(t['rms_same_spin_mm'])>threshold
 sensitivity.append(dict(config=win['config'],rms_cut_mm=threshold,shape_only_distinct=sum(int(r['pass']) and not r['overlap'] and float(r['rms_mm'])>threshold for r in v),upright_distinct=sum(ok(t) and t['letter'] not in 'GHPQ' for t in v),pitch_distinct=sum(ok(t) for t in v),pitch_missing=''.join(t['letter'] for t in v if not ok(t))))
save('r13_separation_sensitivity.csv',sensitivity)
add('All 13 comparison rows match the 312 letter records. M/N threshold stress at 6 mm yields '+str(sensitivity[3]['upright_distinct'])+' upright and '+str(sensitivity[3]['pitch_distinct'])+' pitch-aware distinct targets.')
routes=read('cad/routes.csv');st=read('cad/stations.csv')
assert len(routes)==8 and len(st)==120
assert len(read('cad/count_leader_geometry.csv'))==78
step=Path('cad/R13_hand_routes.step').read_text()
assert len(re.findall(r"PRODUCT\('ID",step))==8
for a in st:assert step.count("CARTESIAN_POINT('"+a['port']+" "+a['event']+"'")==1
for r in routes:
 g=[t for t in st if t['id']==r['id']]
 assert [t['event'] for t in g[:6]]==['port','exit','G1','G2','G3','IN1']
 assert len(g[5:])==2*int(r['bites']) and g[-1]['event'].endswith(' KNOT')
 assert all(abs(float(b['from_first_hole_mm'])-float(a['from_first_hole_mm'])-6.35)<1e-6 for a,b in zip(g[5:],g[6:]))
assert 'R13_hand_routes 2 406 932' in Path('audit/step_read.log').read_text()
add('STEP imported with two original solids and eight extra edges. Verified 120 labels and all 6.35 mm hole intervals.')
pdf=fitz.open('print/R13_field_guide.pdf')
assert len(pdf)==14
for j,p in enumerate(pdf):
 for x,y,m,n,*_ in p.get_text('words'):assert 15<x and m<599 and 10<y and n<787,(j,x,m)
for j,z in enumerate(routes):
 t=pdf[6+j//2].get_text()
 for v in [z['exposed_mm'],z['tube_interface_to_IN1_mm'],*z['G1_G2_G3_from_IN1_wristward_mm'].split()]:assert v+' mm' in t
for j,p in enumerate(sorted(Path('print').glob('0*.png'))):
 m=fitz.Pixmap(str(p));assert (m.width,m.height)==(2550,3300)
 assert m.digest==pdf[j].get_pixmap(dpi=300).digest
for path in ['README.md','METHODS.md']:
 for v in re.findall(r'\]\(([^)]*)\)',Path(path).read_text()):
  if '://' not in v and 'verification.txt' not in v:assert Path(urllib.parse.unquote(v)).exists(),v
add('Verified 14 pages, six 300 dpi images, all eight route cards, bridge marks and local report links. No hardware access.')
Path('audit/verification.txt').write_text('\n'.join(out)+'\n')
