import zipfile,glob,re,numpy as np,csv
w=csv.writer(open('rings.csv','w'))
w.writerow(['object','x_mm','y_mm','z_mm','radius_mm','distinct_angles','max_gap_deg'])
s=zipfile.ZipFile(glob.glob('inputs/Batch*')[0]).read('3D/3dmodel.model')
for i in [3,4]:
 b=s.split(f'<object id="{i}"'.encode())[1].split(b'</object>')[0]
 v=np.array(re.findall(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',b),float)
 for x in [-10,-6,-2,2,6,10]:
  for z in np.unique(v[:,2].round(3)):
   a=v[v[:,2].round(3)==z,:2]-[x,0]
   r=np.linalg.norm(a,axis=1).round(3)
   for radius in np.unique(r):
    if radius>=2:continue
    t=np.unique(np.arctan2(*a[r==radius].T))
    gap=np.diff(np.r_[t,t[0]+2*np.pi]).max()*180/np.pi
    if gap<20:w.writerow([i,x,0,z,radius,len(t),round(gap,2)])
