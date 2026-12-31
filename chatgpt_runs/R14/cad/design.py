"""R14 geometry search. All model imports from R13 are read-only."""
from pathlib import Path
import sys,itertools,csv,json,copy
R=Path(__file__).resolve().parents[1];old=R.parent/'R13'
sys.path.insert(0,str(old/'cad'))
import bank as b,screen as screen
assert (old/'audit/depth.npz').exists()
base=screen.code(next(d for d in screen.read(old/'sim/transfer/designs.csv') if d['config']=='N08_37'))
def build():
 trials={};layout={};log=[];rows=[];params={}
 orig_mod=b.mod
 def custom(i,j):
  out=orig_mod(i,j)
  dx=params.get((i,j),{})
  return [out[0]]+[(x,z+dx.get(x,0)) for x,z in out[1:]]
 b.mod=custom
 def add(i,a,d,dx=0,w=None):
  j=len(b.variants[i]);b.variants[i].append((a,d,dx));params[i,j]=w or {};return j
 def test(name,mods={},drops=()):
  v={i:j for i,j in {**base,**mods}.items() if i not in drops}
  d=dict(config=name,active_ids=' '.join(map(str,sorted(v))),**{'variant_'+str(i):k for i,k in v.items()})
  try:
   info=screen.check(d)
   gains=[g for i in range(12) for g in (b.gains(i,v[i]) if i in v else (0.,)*4)]
   q=' '.join(map(str,[name,len(v),*sorted(v),*gains]))
   if name=='N08_37':assert q==(R/'sim/core.txt').read_text().splitlines()[0]
   if name=='N09':
    assert list(map(float,q.split()[1:]))==list(map(float,(R/'sim/core.txt').read_text().splitlines()[1].split()[1:]))
   info['reason']='' if info['passes_CAD'] else 'crossing, clearance or curvature'
   if info['passes_CAD'] and name not in ('N08_37','N09'):trials[name]=q
   for i,j in v.items():
    row=copy.deepcopy(b.curve(i,j)['row'])
    rows.append(dict(config=name,**row,**dict(zip(['lat','flex','reverse','cup'],b.gains(i,j)))))
   print(name,info['passes_CAD'],round(info['min_route_distance_mm'],2),round(info['min_tube_radius_mm'],2),[round(gains[i],4) for i in (4,7,12,16,34)],flush=True)
  except ValueError as ex:
   info=dict(config=name,passes_CAD=0,reason='outside projected hand '+str(ex)[:120])
   print(name,info['reason'],flush=True)
  layout[name]=v;log.append(info)
 test('N08_37');test('N09',{10:0})
 # A fixed port order is required by the X-monotone splines. At X=60 mm the paths already have final lateral order.
 palm=[1,3,5,7,9,11];perms=[]
 for order in itertools.permutations(palm):
  inv=sum(i>j for i,j in itertools.combinations(order,2))
  perms.append(dict(ids_P1_to_P6=' '.join(map(str,order)),unavoidable_order_inversions=inv,passes_order=int(inv==0)))
 b.write(R/'cad/port_order.csv',perms)
 p=add(1,.25,.15,-13,{60:-1,90:-2,116:-.8});t=add(1,-.3,-.5,-18,{60:-1.2,90:-2,116:-1})
 r=add(3,.75,.55,0,{60:-.5,90:-1,116:-1});s=add(3,-.1,-.2,-4,{60:-.9,90:-1.7,116:-1.25})
 z=add(4,1.2,2.2);z2=add(4,1.7,2.8,0,{137:-.2});z3=add(4,1.6,-.4,0,{180:2.3,200:-.5})
 m=add(8,-.65,.5);m2=add(8,-1.2,.9,0,{165:-.6,190:1.7});m3=add(8,-.25,.55,0,{165:-1.4,190:3.6,212:2.4})
 test('PINK',{1:p});test('PINKX',{1:t});test('RING',{3:r});test('RINGX',{3:s})
 test('CUP',{1:p,3:r});test('CUPX',{1:t,3:s})
 test('INDEX',{4:z});test('INDEXX',{4:z2});test('IARC',{4:z3})
 test('MID',{8:m});test('MIDX',{8:m2});test('MARC',{8:m3})
 test('BACK',{4:z,8:m});test('BACKX',{4:z2,8:m2});test('BOW',{4:z3,8:m3})
 test('ALL',{1:p,3:r,4:z,8:m});test('ALLX',{1:t,3:s,4:z2,8:m2})
 test('NO8',{4:z},[8]);test('NO8X',{1:p,3:r,4:z3},[8]);test('NO4',{8:m},[4])
 test('NO3',{1:p,8:m},[3]);test('NO1',{3:s,4:z},[1])
 test('PINDEX',{1:p,4:z});test('PARC',{1:p,4:z3});test('PMID',{1:p,8:m2})
 test('PBOTH',{1:p,4:z3,8:m2});test('PXARC',{1:t,4:z3});test('PXMID',{1:t,8:m2})
 # Confirm that the same order test applies to these deviations.
 for name in trials:
  v=layout[name];line=[b.curve(i,v[i])['spl'](60)[2] for i in palm if i in v];assert all(x>y for x,y in zip(line,line[1:]))
 b.write(R/'cad/clearances.csv',log);b.write(R/'cad/variations.csv',rows)
 (R/'cad/layouts.json').write_text(json.dumps(layout,indent=1))
 (R/'sim/geometry.txt').write_text('\n'.join(list(trials.values())[:-6])+'\n')
 (R/'sim/combined.txt').write_text('\n'.join(list(trials.values())[-6:])+'\n')
 return layout
if __name__=='__main__':build()
