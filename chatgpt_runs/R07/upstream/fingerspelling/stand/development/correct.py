from pathlib import Path
p=Path('s04.py')
s=p.read_text()
s=s[:s.index("  k=(np.abs")]+"""  k=(np.hypot(top[:,:,1],top[:,:,2]-z)<3.2).all(1)&(np.ptp(top[:,:,0],axis=1)>0)
  rim=top[k];rim=rim[rim[:,:,0]==64];rim=np.unique(rim,axis=0)
  rim=rim[np.argsort(np.arctan2(rim[:,1],rim[:,2]-z))]
  pieces=[]
  for x,r in [(62.55,1.7),(54,1.7),(54,3.15)]:
   q=rim.copy();q[:,0]=x
   if r<3:
    q[:,1:]=(q[:,1:]-[0,z])*(r/3.15)+[0,z]
   else:q=outer.copy();q[:,0]=54
   if x==62.55:outer=rim.copy()
   for j in range(len(q)):
    n=(j+1)%len(q)
    pieces.extend([[rim[n],rim[j],q[j]],[rim[n],q[j],q[n]]])
   rim=q
  top=np.concatenate([top[~k],pieces])
"""+s[s.index(" top=top[~(top"):]
p.write_text(s)
