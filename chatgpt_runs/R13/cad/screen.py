"""R13 unloaded radius over the FULL nominal tube. Confirm the closest approach of each pair."""
from bank import *
from scipy.optimize import minimize_scalar,minimize
def read(f):return list(csv.DictReader(open(f)))
def code(d):return {int(i):int(d['variant_'+i]) for i in d['active_ids'].split()}
@functools.lru_cache(None)
def radius(i,k):
 r=curve(i,k);f=r['spl'];u=r['stations'][5]['x_mm']
 def rad(t):
  b=f(t,1);a=f(t,2)
  return np.linalg.norm(b,axis=-1)**3/np.maximum(1.e-16,np.linalg.norm(np.cross(b,a),axis=-1))
 t=np.unique(np.r_[np.arange(25,u,.02),u,f.t[f.t<=u]])
 v=rad(t);m=v.argmin()
 hit=minimize_scalar(rad,bounds=(t[max(0,m-1)],t[min(m+1,len(t)-1)]),method='bounded')
 return float(min(hit.fun,v[m])),float(t[m] if v[m]<hit.fun else hit.x)
@functools.lru_cache(None)
def precise(i,k,h,j):
 a=curve(i,k);b=curve(h,j)
 d,v=a['tree'].query(b['P'])
 m=d.argmin()
 X=[a['P'][v[m],0],b['P'][m,0]]
 def dist(t):return np.linalg.norm(a['spl'](t[0])-b['spl'](t[1]))
 fit=minimize(dist,X,method='L-BFGS-B',bounds=[(25,q['P'][-1,0]) for q in [a,b]])
 x,y=fit.x
 return dict(id1=i,variant1=k,id2=h,variant2=j,distance_mm=float(min(d[m],fit.fun)),X1=x,X2=y,same_face=int(i%2==h%2),projection_cross=int(pair(i,k,h,j)[1]) if i%2==h%2 else 0)
def check(d):
 v=code(d);data=[precise(i,v[i],h,v[h]) for i,h in itertools.combinations(sorted(v),2)]
 r,idx,x=min((radius(i,k)[0],i,radius(i,k)[1]) for i,k in v.items())
 a=min(data,key=lambda z:z['distance_mm']) if data else None
 ok=r>=6.5 and all(item['distance_mm']>3.5 and item['projection_cross']==0 for item in data)
 return dict(config=d['config'],min_tube_radius_mm=r,radius_id=idx,radius_at_X_mm=x,min_route_distance_mm=a['distance_mm'] if a else '',pair=str(a['id1'])+'-'+str(a['id2']) if a else '',crossings=sum(item['projection_cross'] for item in data),passes_CAD=int(ok))
if __name__=='__main__':
 z=[dict(id=i,variant=k,min_full_tube_radius_mm=radius(i,k)[0],X_of_bend=radius(i,k)[1]) for i in variants for k in range(len(variants[i]))]
 write(CAD/'radius_audit.csv',z)
 print('radius',sorted((round(p['min_full_tube_radius_mm'],4),p['id'],p['variant']) for p in z)[:12],flush=True)
 rows=[check(d) for d in read(ROOT/'sim/designs.csv')];write(CAD/'all_clearances.csv',rows)
 print('clearances',len(rows),sum(q['passes_CAD'] for q in rows),flush=True)
