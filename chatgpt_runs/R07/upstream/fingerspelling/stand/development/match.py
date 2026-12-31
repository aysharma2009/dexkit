from pathlib import Path
p=Path('s04.py')
s=p.read_text().replace('PILOT=4.1','PILOT=4.15').replace('DEPTH=5.3','DEPTH=5.5').replace('def foot(front):','''def rings(z,spec,seal=False):
 ts=[];last=None
 for x,r in spec:
  pts=[[x,round(y,5),round(h,5)] for h,y in arc(z,0,r,0,360,40)[:-1]]
  if last is not None:
   for j in range(len(pts)):
    k=(j+1)%len(pts)
    ts.extend([[last[k],last[j],pts[j]],[last[k],pts[j],pts[k]]])
  last=pts
 if seal:
  for j in range(len(pts)):ts.append([[x,0,z],pts[(j+1)%len(pts)],pts[j]])
 return np.array(ts,dtype='f')
def insert(z,x,r):
 return rings(z,[(x,r+.25),(x-.25,r),(x-DEPTH,r)],True)
def foot(front):''').replace("z,0,1.8","z,0,3.15").replace(" top=top[~(top[:,:,2]==58).all(1)]",""" for z in heights:
  k=(np.abs(np.hypot(top[:,:,1],top[:,:,2]-z)-3.15)<.0001).all(1)&(np.ptp(top[:,:,0],axis=1)>0)
  assert k.sum()==80
  top=np.concatenate([top[~k],rings(z,[(64,3.15),(62.55,1.7),(54,1.7),(54,3.15)])])
 top=top[~(top[:,:,2]==58).all(1)]""")
p.write_text(s)
p=Path('boss.py');s=p.read_text().replace('(z,0,PILOT/2)','(z,0,PILOT/2+.25)')
s=s[:s.index('  ts.extend(cap')]+"""  ts.extend(cap[(cap[:,:,0]==54).all(1)])
  for z in heights:ts.extend(insert(z,54,PILOT/2))
"""+s[s.index('  t=np.concatenate([t[~k]'):]
p.write_text(s)
p=Path('a4.py');s=p.read_text().replace('[],64,3','[],62.6,1.4');p.write_text(s)

