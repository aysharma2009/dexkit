"""One immutable ranking rule for both R13 panels. Report strict and permissive metrics independently."""
from rank import *
import json,sys,gzip
def readp(path):return list(csv.DictReader(path.open()))
def both(phase='bounded',preview=False):
 base=S/phase;out=R if phase=='bounded' else S
 geo={z['config']:z for z in readp(R/'cad/all_clearances.csv')} if (R/'cad/all_clearances.csv').exists() else {}
 raw=readp(base/'grid.csv')
 if phase=='bounded':
  ids.update({r['config']:r['active_ids'] for r in readp(S/'transfer/designs.csv')})
  if (S/'transfer/grid.csv').exists():raw+=readp(S/'transfer/grid.csv')
  if (R/'cad/transfer_clearances.csv').exists():geo.update({z['config']:z for z in readp(R/'cad/transfer_clearances.csv')})
 g=collections.defaultdict(list);cases=collections.defaultdict(list)
 for r in raw:
  c=r['config'];g[c,r['policy'],float(r['E']),float(r['palm'])].append(r)
  cases[c].append(r)
 scores=[];detail=[];bands=[];nom=[];mat=[]
 for c,z in cases.items():
  if len(z)!=720:
   if preview:continue
   raise ValueError(c)
  for pol in ('frozen','retuned'):
   for e in [.52,.8,1,1.25,1.92]:
    for p in [.7,1,1.4]:assess(g[c,pol,e,p])
  M=g[c,'frozen',1.,1.];s=stats(M);n=s['n']
  s['model']='R13 bounded' if phase=='bounded' else 'R13 original rule'
  for key,name in [('pass','raw'),('shape_exclusive','shape_distinct'),('A_pass','A_raw'),('B_pass','B_raw'),('A_distinct','A_distinct'),('B_distinct','B_distinct')]:
   s[name+'_kept']=''.join(t['letter'] for t in M if int(t[key]))
   s[name+'_missing']=''.join(t['letter'] for t in M if not int(t[key]))
   for pol in ('frozen','retuned'):
    k=(name+'_' if name!='raw' else '')+pol+'360'
    value=sum(int(t[key]) for t in z if t['policy']==pol)
    if k=='frozen360':assert value==s['frozen360']
    s[k]=value
  s.update(raw_per_tendon=s['raw24']/n,A_distinct_per_tendon=s['A_distinct24']/n,B_distinct_per_tendon=s['B_distinct24']/n,estimated_savings_low_usd=(12-n)*40,estimated_savings_high_usd=(12-n)*53,A_actuators=n+1,B_actuators=n+2)
  for field in ['min_tube_radius_mm','min_route_distance_mm','pair','crossings','passes_CAD']:s[field]=geo.get(c,{}).get(field,'[UNKNOWN / VERIFY ON HAND]')
  scores.append(s)
  for r in M:
   l=r['letter'];target=orient(l)
   part=[t for t in z if t['letter']==l]
   d=dict(config=c,n=n,active_ids=ids[c],letter=l,**{k:r[k] for k in ['pass','shape_exclusive','A_pass','A_distinct','B_pass','B_distinct','spin_target_deg','pitch_target_deg','nearest_shape','rms_mm','nearest_same_spin','rms_same_spin_mm','overlap','same_orientation_overlap','worst_mm_eq','spatial_mm','binding','bend_margin_deg','strain_margin','min_shaft_mm','shaft_pair','gap_I','gap_M','gap_R','gap_P','seed']})
   d.update(A_constraint='tilt_unavailable' if l not in A else r['binding'] if not int(r['pass']) else 'pass',A_pitch_deficit_deg=target[1],positive_spatial_miss_mm=max(0.,float(r['spatial_mm'])),extension_min_deg=min(math.degrees(float(r['bend_rad_'+i])) for i in 'TIMRP'))
   for pol in ('frozen','retuned'):
    for key in ('pass','shape_exclusive','A_pass','A_distinct','B_pass','B_distinct'):d[pol+'_'+key+'_of_15']=sum(int(v[key]) for v in part if v['policy']==pol)
   if l in 'DO':
    for band in (.5,1.,2.,3.):
     for v in part:
      w=[float(v['noncontact_spatial_mm']),float(v['contact_abs_max_mm'])-band,math.radians(float(v['bend_margin_deg']))*15,float(v['strain_margin'])*50]
      ok=max(w)<=0
      if band==.5:assert ok==bool(int(v['pass']))
      bands.append(dict(config=c,letter=l,policy=v['policy'],E=v['E'],palm=v['palm'],seed=v['seed'],band_mm=band,passed=int(ok),contact_only=int(w[1]<=0),signed_contact_residual_mm=w[1],signed_spatial_mm=max(w[:2]),signed_worst_mm_eq=max(w),largest_term=['other spatial','contact','angle','strain'][w.index(max(w))],strict_binding=v['binding'],**{k:v[k] for k in ['gap_I','gap_M','gap_R','gap_P']}))
   nom.append(d)
  detail.extend(z)
 if not preview:
  assert (len(scores),len(geo))==((49,528) if phase=='bounded' else (37,432))
 current=next(x for x in scores if x['config']=='OLD12')
 leaders=[]
 for x in scores:
  for k in ('raw24','shape_only_distinct24','A_raw24','A_distinct24','B_raw24','B_distinct24','frozen360','retuned360'):
   x['delta_vs_original_'+k]=x[k]-current[k]
  x['rank_at_count']=''
 for n in range(12,0,-1):
  q=[t for t in scores if t['n']==n and t!=current and str(t['passes_CAD'])!='0']
  q.sort(key=lambda r:(*rank(r),r['A_distinct_frozen360'],r['frozen360'],r['retuned360'],-r['sum_positive_mm_eq']),reverse=True)
  for k,t in enumerate(q):t['rank_at_count']=k+1
  if q:leaders.append(q[0])
 if preview:
  for t in [current]+leaders:print(t['config'],t['active_ids'],rank(t),t['shape_only_distinct24'],t['frozen360'],t['retuned360'],t['failed'],t['B_distinct_missing'])
  return
 assert len(leaders)==12
 # Maximize upright and pitch-enabled coverage, then distinction. First count attaining all four maxima in order.
 winner=max(leaders,key=lambda t:(*rank(t),-t['n']))
 for t in scores:t['selected']=int(t==winner)
 top=[current]+leaders
 for t in top:print(t['config'],t['active_ids'],rank(t),t['shape_only_distinct24'],t['frozen360'],t['retuned360'],t['failed'],t['B_distinct_missing'])
 print('chosen',winner['config'])
 selected=[t['config'] for t in top]
 def keep(rows):return sorted([r for r in rows if r['config'] in selected],key=lambda r:(selected.index(r['config']),r['letter']))
 save(base/'all_finalists.csv',scores)
 save(out/'r13_summary.csv',top);save(out/'r13_letters.csv',keep(nom))
 save(out/'r13_DO_bands.csv',keep(bands))
 save(base/'nominal_finalists.csv',nom)
 save(base/'band_replay.csv',bands)
 save(out/'r13_best12_comparison.csv',[{**{'winner':winner['config']},**{k:leaders[0][k] for k in ['config','active_ids','raw24','A_raw24','A_distinct24','B_raw24','B_distinct24','frozen360','retuned360']},**{'extra_'+k:leaders[0][k]-winner[k] for k in ['n','raw24','A_raw24','A_distinct24','B_raw24','B_distinct24','frozen360','retuned360']}}])
 with gzip.open(base/'scored_cells.csv.gz','wt',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(detail[0]));w.writeheader();w.writerows(detail)
 (out/'winner.json').write_text(json.dumps(winner,indent=2))
 agg=[]
 for k in selected:
  for l in 'DO':
   h=[t for t in bands if t['config']==k and t['letter']==l]
   for b in (.5,1.,2.,3.):
    trial=[t for t in h if t['band_mm']==b];u=next(t for t in trial if t['policy']=='frozen' and float(t['E'])==float(t['palm'])==1)
    agg.append(dict(config=k,letter=l,band_mm=b,nominal_pass=u['passed'],nominal_contact_only=u['contact_only'],nominal_worst_mm_eq=u['signed_worst_mm_eq'],nominal_contact_residual_mm=u['signed_contact_residual_mm'],**{pol+'_of_15':sum(t['passed'] for t in trial if t['policy']==pol) for pol in ('frozen','retuned')}))
 save(out/'r13_DO_summary.csv',agg)
 # RMS matrices for every leader. Orientation does not alter local coordinates.
 for c in selected:
  u=g[c,'frozen',1.,1.]
  points={t['letter']:[float(t[k+q]) for k in 'TIMRP' for q in 'xyz'] for t in u}
  for l,p in points.items():mat.append(dict(config=c,letter=l,**{j:math.dist(p,q)/math.sqrt(5) for j,q in points.items()}))
 save(out/'r13_rms_mm.csv',mat)
if __name__=='__main__':both(sys.argv[1] if len(sys.argv)>1 else 'bounded',len(sys.argv)>2)
