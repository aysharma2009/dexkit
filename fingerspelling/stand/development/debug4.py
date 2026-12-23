from s04 import *
# Reproduce the same sideways hole and countersink on short samples
tab=side(plate([(0,-8),(18,-8),(18,8),(0,8)],[(9,0,3.15)],0,10))
k=(np.hypot(tab[:,:,1],tab[:,:,2]-9)<3.2).all(1)&(np.ptp(tab[:,:,0],axis=1)>0)
tab=np.concatenate([tab[~k],rings(9,[(10,3.15),(8.55,1.7),(0,1.7),(0,3.15)])])
pad=side(plate([(0,-8),(18,-8),(18,8),(0,8)],[(9,0,2.325)],0,10))
k=(np.hypot(pad[:,:,1],pad[:,:,2]-9)<2.4).all(1)&(np.ptp(pad[:,:,0],axis=1)>0)
pocket=insert(9,10,2.075)
bottom=rings(9,[(0,2.325)],True)[:,::-1]
pad=np.concatenate([pad[~k],pocket,bottom])
stl('Fit-test',np.concatenate([tab,pad+[16,0,0]]).astype('f'))
# Inspect radial geometry for each mounted connection
rear=np.load('rear4.npy')
def local(t,i):
 if i==1:return t*[-1,1,1]
 if i==2:return t[:,:,[1,0,2]]*[1,-1,1]
 return t
for i,(name,t) in enumerate(parts.items()):
 a=local(rear,i).reshape(-1,3);b=local(t,i).reshape(-1,3)
 assert b[:,0].min()==54 and b[:,2].min()==0
 for z in heights:
  for v,planes in [(a,[(54,2.325),(53.75,2.075),(48.5,2.075)]),(b,[(54,1.7),(62.55,1.7),(64,3.15)])]:
   r=np.hypot(v[:,1],v[:,2]-z)
   for x,rad in planes:
    print(name,z,x,rad,np.count_nonzero((abs(v[:,0]-x)<.001)&(abs(r-rad)<.001)))
  assert not ((a[:,0]>54.001)&(np.hypot(a[:,1],a[:,2]-z)<8)).any()
  print(name,z,'coaxial screw and pocket profiles confirmed')
# A4/Letter compatible template
(out/'Grip.svg').write_text("""<svg xmlns="http://www.w3.org/2000/svg" width="190mm" height="245mm" viewBox="0 0 190 245">
<rect width="190" height="245" fill="white"/>
<g stroke="#152d43" stroke-width=".25" fill="none">
<rect x="16" y="20" width="68" height="130" rx="33"/><rect x="106" y="20" width="68" height="130" rx="33"/>
<rect x="47" y="161" width="96" height="62" rx="30"/><path d="M70 232v5m0-2.5h50m0-2.5v5"/></g>
<g font-family="Arial" text-anchor="middle" font-size="4" fill="#17334a"><text x="95" y="10">S04   /   Rubber sole patterns   /   Print at actual size</text>
<text x="50" y="85">Left</text><text x="140" y="85">Right</text><text x="95" y="192">Front</text>
<text x="95" y="242">Check 50 mm</text></g></svg>""")
