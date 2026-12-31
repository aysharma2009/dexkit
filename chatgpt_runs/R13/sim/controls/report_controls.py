from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from rank import *
z=read('controls/controls.csv')
w='N08_37';core=[r for r in read('transfer/grid.csv') if r['config']==w]
ids[w]='1 3 4 5 7 8 9 11'
for line in (S/'controls/inputs.txt').read_text().splitlines():
 u=line.split();ids[u[0]]=' '.join(u[2:2+int(u[1])])
key=lambda r:(r['letter'],r['E'],r['palm'])
winner={key(r):int(r['pass']) for r in core if r['policy']=='retuned'}
out=[]
for k in [w]+list(dict.fromkeys(r['config'] for r in z)):
 q=core if k==w else [r for r in z if r['config']==k]
 if len(q)!=720:continue
 nom=[r for r in q if r['policy']=='frozen' and r['E']==r['palm']=='1']
 t=stats(nom)
 rec=dict(config=k,n=t['n'],hand_ids=t['active_ids'],raw24=t['raw24'],A_distinct=t['A_distinct24'],B_distinct=t['B_distinct24'],failed=t['failed'],frozen360=t['frozen360'],retuned360=sum(int(r['pass']) for r in q if r['policy']=='retuned'))
 if k in ['C0','C2','C6','C10','CALL']:
  rec['retuned_with_optional_zero_fallback']=sum(max(winner[key(r)],int(r['pass'])) for r in q if r['policy']=='retuned')
 else:rec['retuned_with_optional_zero_fallback']=''
 for l in 'DORKIYV':
  for p in ['frozen','retuned']:rec[l+'_'+p]=sum(int(r['pass']) for r in q if r['policy']==p and r['letter']==l)
 out.append(rec)
for r in out:print(r['config'],r['raw24'],r['A_distinct'],r['B_distinct'],r['failed'],r['frozen360'],r['retuned360'],r['retuned_with_optional_zero_fallback'],r['D_retuned'],r['O_retuned'],r['I_frozen'],r['Y_frozen'])
if len(out)==12:save(R/'r13_controls.csv',out)
