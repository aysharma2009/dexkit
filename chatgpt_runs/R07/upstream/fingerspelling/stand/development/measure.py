import numpy as n,collections
for name,sign in [('I1',1),('B1',-1),('B0',-1)]:
 v=n.load('inputs/'+name+'.npz')['v'];v[:,1]+={'I1':0,'B1':-12.025,'B0':4.35}[name];z=sign*v[:,2];z-=z.min();r=n.linalg.norm(v[:,:2],axis=1)
 for h in range(0,23,2):
  p=r[(z>=h)&(z<h+2)]
  if len(p):print(name,h,len(p),p.min().round(2),p.max().round(2))
print([l.strip() for l in open('inputs/Surface.obj') if l.startswith('o ') and ('shell' in l or 'foam' in l)][-6:])
