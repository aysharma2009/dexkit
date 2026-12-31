import numpy as np,csv,json
p=np.unique(np.load('solid0.npy').reshape(-1,3),axis=0)
tips=[]
for lo,hi in [(-80,-49),(-48,-18),(-18,10),(10,38),(38,65)]:
 a=p[(p[:,2]>lo)&(p[:,2]<hi)&(p[:,0]>140)]
 t=a[a[:,0]>a[:,0].max()-4].mean(0);t[0]-=8
 tips.append(t)
root=np.array([[90,-20,-34],[130,6,-26],[130,6,-4],[130,6,20],[130,4,44]])
d=np.array(tips)-root
print(tips)
s=(np.arange(64)+.5)/64
def pose(b,sweep,lat):
 # Rest derivative integrates to CAD proxy. Apply distributed rotations
 x,y,z=d.T
 dy=y[:,None]+np.array([0,35,40,35,22])[:,None]*(.5-s)
 theta=b[:,:,None]*s
 u=x[:,None]*np.cos(theta)+dy*np.sin(theta)
 v=dy*np.cos(theta)-x[:,None]*np.sin(theta)
 w=np.broadcast_to(z[:,None],v.shape).copy()
 for i,k in [(0,sweep),(1,lat)]:
  c=np.cos(k[:,None]*s);q=np.sin(k[:,None]*s)
  u[:,i],w[:,i]=u[:,i]*c-w[:,i]*q,u[:,i]*q+w[:,i]*c
 return root+np.stack([u.mean(2),v.mean(2),w.mean(2)],2)
