import numpy as np,glob,re
p=np.array([list(map(float,a.split(','))) for a in re.findall(r"POINT\('Ctrl Pts',\(([^)]+)",open(glob.glob('inputs/*step')[0]).read())])
print(p.min(0),p.max(0))
for x in range(85,220,10):
 a=p[abs(p[:,0]-x)<4]
 print(x,''.join('#' if n else '.' for n in np.histogram(a[:,2],np.arange(-90,94,3))[0]))
for lo,hi in [(-80,-49),(-48,-18),(-18,10),(10,38),(38,65)]:
 a=p[(p[:,2]>lo)&(p[:,2]<hi)&(p[:,0]>140)]
 print(a[a[:,0]>a[:,0].max()-5].mean(0),a[abs(a[:,0]-157)<5].mean(0))
