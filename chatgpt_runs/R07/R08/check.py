exec(open('finalfigure.py').read().split('data=')[0])
import itertools
letters=sorted(b)
data=' '.join(b[l]['u'+str(i)] for l in letters for i in (8,4,6,2,0,10,3,11,9,5,7,1))
p=np.fromstring(subprocess.check_output('./check',input=data.encode()),sep=' ').reshape(-1,5,97,3)
w=csv.writer(open('clearance.csv','w'));w.writerow(['letter','min_distal_mm','digits','passes13'])
for l,q in zip(letters,p):
 v,a,c=min((np.linalg.norm(q[i,48:,None]-q[j,None,48:],axis=-1).min(),i,j) for i,j in itertools.combinations(range(5),2))
 w.writerow([l,v,'TIMRP'[a]+'TIMRP'[c],int(v>=13)])
