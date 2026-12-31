"""R14 score audit. Command vectors are offline model inputs only."""
from rank import *
import sys,json
old=R.parent/'R13'
preview='quick' in sys.argv
log=[];detail=[];cells=[];key=lambda x:(*rank(x),-x['n'],x['upright_distinct_frozen360'],x['frozen360'],x['retuned360'],-x['sum_positive_mm_eq'])
geo={r['config']:r for r in read('../cad/clearances.csv')}
sets=['core','geometry','combined','extras']
for file in sets:
 if not (S/(file+'.csv')).exists() and preview:continue
 for ln in (S/(file+'.txt')).read_text().splitlines():
  v=ln.split();ids[v[0]]=' '.join(v[2:2+int(v[1])])
 data=collections.defaultdict(list)
 for r in read(file+'.csv'):data[r['config']].append(r)
 if not preview:
  assert len(data)==len((S/(file+'.txt')).read_text().splitlines())
  assert set(collections.Counter(r['config'] for r in read(file+'_attempts.csv')).values())=={1296}
 for name,rows in data.items():
  if preview and len(rows)!=720:continue
  assert len(rows)==720
  g=collections.defaultdict(list)
  for a in rows:g[a['policy'],float(a['E']),float(a['palm'])].append(a)
  for block in g.values():assess(block)
  nom=g['frozen',1,1];n=stats(nom);l={a['letter']:a for a in nom}
  def tips(c):return [float(l[c][d+k]) for d in 'TIMRP' for k in 'xyz']
  n['MN_mm']=math.dist(tips('M'),tips('N'))/math.sqrt(5)
  n['upright_missing_including_tilt']=''.join(c for c in AZ if not l[c]['A_distinct'])
  shared=name.startswith(('RP','MR'));control=name.startswith('RESET')
  n['category']='reset_control' if control else 'coupling_sensitivity' if shared else 'independent'
  n['sewn_legs']=n['n']+int(shared)
  for k in ['min_route_distance_mm','pair','crossings','min_tube_radius_mm','passes_CAD']:n[k]=geo.get(name,{}).get(k,'unverified' if shared else 'control')
  for pol in ('frozen','retuned'):
   d=[a for a in rows if a['policy']==pol]
   assert len(d)==360
   n[pol+'360']=sum(int(a['pass']) for a in d)
   n['upright_distinct_'+pol+'360']=sum(a['A_distinct'] for a in d)
   for c in 'DOKPRIY':n[c+'_'+pol]=sum(int(a['pass']) for a in d if a['letter']==c)
  for c,a in l.items():
   t=dict(config=name,letter=c,**{k:a[k] for k in ['pass','A_distinct','B_distinct','nearest_same_spin','rms_same_spin_mm','same_orientation_overlap','worst_mm_eq','spatial_mm','bend_margin_deg','strain_margin','binding']})
   for pol in ('frozen','retuned'):
    sub=[a for a in rows if a['policy']==pol and a['letter']==c]
    t[pol+'_raw15']=sum(int(a['pass']) for a in sub)
    t[pol+'_upright_distinct15']=sum(int(a['A_distinct']) for a in sub)
   detail.append(t)
  # R13 support skips nominal failures. Count actual replays, retaining off-nominal recoveries.
  n['nominal_pass_support']=sum(int(x['support']) for x in nom)
  assert n['nominal_pass_support']==sum(int(x['pass']) for x in rows if x['policy']=='frozen' and l[x['letter']]['pass']=='1')
  log.append(n);cells.extend(rows)
print('ID        n raw up B  fr  rt upfr MNmm  D/O D/O-rt I/Y  rawFAIL')
for n in log:
 print('%-9s %s %2d %2d %2d %3d %3d %3d %5.2f %d/%d %2d/%2d %d/%d '%tuple(n[k] for k in 'config n raw24 A_distinct24 B_distinct24 frozen360 retuned360 upright_distinct_frozen360 MN_mm D_frozen O_frozen D_retuned O_retuned I_frozen Y_frozen'.split()),n['failed'])
if preview:sys.exit()
orig={a['config']:a for a in read('../../R13/r13_controls.csv')}
for n in log[:2]:
 a=orig['N08_37' if n['n']==8 else 'C10']
 for k in ['raw24','frozen360','retuned360','D_frozen','O_frozen','D_retuned','O_retuned','I_frozen','Y_frozen']:assert str(n[k])==a[k]
 assert str(n['A_distinct24'])==a['A_distinct']
eligible=sorted([n for n in log if n['passes_CAD']=='1' and n['category']=='independent'],key=key,reverse=True)
for n in log:n['rank_independent']=eligible.index(n)+1 if n in eligible else ''
win=eligible[0];print('R13 order',win['config'])
save('../r14_comparison.csv',log);save('../r14_letters.csv',detail)
(R/'winner.json').write_text(json.dumps(win,indent=2)+'\n')
