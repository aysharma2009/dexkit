from model import *
from scipy.optimize import differential_evolution
out=[]
for L in 'DO':
 ids=np.arange(2 if L=='D' else 1,5)
 i,j=np.triu_indices(len(ids),1)
 for mode in ['base','sweep','lateral','combined']:
  def fun(X,save=False):
   B=X.T.copy();b=B[:,:5]
   if L=='D':b[:,1]=0
   P=pose(b,B[:,5],B[:,6])
   if mode=='combined':P[:,2:,2]+=B[:,7:]
   V=P[:,0,None]-P[:,ids];R=np.linalg.norm(V,axis=2)
   sep=np.linalg.norm(P[:,ids[i]]-P[:,ids[j]],axis=2)
   g=R-18
   score=np.maximum(abs(g).max(1)-5,16-sep.min(1))
   if save:return dict(letter=L,mode=mode,controls=B[0].tolist(),xyz=P[0].tolist(),gaps=g[0].tolist(),vectors=(V[0]*(g[0]/R[0])[:,None]).tolist(),pair_distances=sep[0].tolist(),score=score[0])
   return score
  for seed in [71,72]:
   bounds=[(0,2.8)]+[(.75,2.8)]*4+[(0,3 if mode in ('sweep','combined') else 1.8),(0,1.2 if mode in ('lateral','combined') else .35)]+([(-30,30)]*3 if mode=='combined' else [])
   sol=differential_evolution(fun,bounds,vectorized=True,updating='deferred',popsize=10,maxiter=140,tol=0,polish=False,seed=seed)
   row=fun(sol.x[:,None],True);row.update(seed=seed,n=(sol.nit+1)*len(sol.population));out.append(row)
   print(L,mode,seed,round(sol.fun,2),np.round(row['gaps'],2))
json.dump(out,open('refine.json','w'),indent=2)
