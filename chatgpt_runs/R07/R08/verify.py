import numpy as np,csv,subprocess,itertools
rows=[r for name in ('final','verified') for r in csv.DictReader(open(name+'.csv')) if r['layout'] in ['206','246']]
assert len(rows)==936
data=' '.join(b['u'+str(i)] for b in rows for i in (8,4,6,2,0,10,3,11,9,5,7,1))
p=np.fromstring(subprocess.check_output('./check',input=data.encode()),sep=' ').reshape(-1,5,97,3)
for r,q in zip(rows,p):
 v=min(np.linalg.norm(q[i,48:,None]-q[j,None,48:],axis=-1).min() for i,j in itertools.combinations(range(5),2))
 r['min_mm']=v;r['violation']=max(float(r['violation']),13-v)
with open('combined.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
exec(open('finalreport.py').read().replace("open('final.csv')","open('combined.csv')").replace('1872','936').replace('final-','checked-'))
