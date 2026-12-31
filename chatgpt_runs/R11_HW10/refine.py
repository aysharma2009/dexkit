from run import *
allr=rows('hw10_letter_matrix.csv')
data=[]
for m,l in [(260,'F'),(256,'B')]:
    pool=[r for r in rows('refine_candidates.csv') if r['letter']==l]
    reference={r['letter']:sep.signature(r) for r in allr if int(r['mask'])==m and r['letter']!=l}
    for r in pool:
        r['nearest_mm'],r['neighbor']=min((sep.rms(sep.signature(r),v),k) for k,v in reference.items())
    z=max(pool,key=lambda r:r['nearest_mm'])
    print(l,len(pool),sum(r['nearest_mm']>5 for r in pool),z)
    data.extend(pool)
sep.write('refine_diagnostics.csv',data)
