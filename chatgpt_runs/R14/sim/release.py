from rank import *
import json,subprocess,os
os.chdir(S)
winner=json.loads((R/'winner.json').read_text())['config']
blocks=[]
for name in dict.fromkeys(['N08_37',winner]):
 for f in ['geometry','combined','core']:
  row=next((s for s in (S/(f+'.txt')).read_text().splitlines() if s.split()[0]==name),None)
  if row:
   blocks.append(row)
   t=read(f+'.csv')
   for l in 'IY':
    r=next(r for r in t if r['config']==name and r['letter']==l and float(r['E'])==float(r['palm'])==1 and r['policy']=='frozen')
    assert float(r['u10'])==0
    blocks.append(' '.join(r['u'+str(i)] for i in range(12)))
   break
(S/'release_inputs.txt').write_text('\n'.join(blocks)+'\n')
with open(R/'r14_release.csv','w') as f:subprocess.run(['./release'],check=True,stdout=f)
t=read('../r14_release.csv')
out=[]
for name in ['N08_37',winner]:
 for level in ['0','0.025','0.05','0.075','0.1','0.15','0.2']:
  g=[r for r in t if r['config']==name and r['pinky_floor']==level]
  assert len(g)==30
  out.append(dict(config=name,floor=level,**{l+'_'+k:sum(int(r[k]) for r in g if r['letter']==l) for l in 'IY' for k in ['pass_passive','best_pass_assisted']}))
save('../r14_release_summary.csv',out)
