from model import *
rng=np.random.default_rng(9482)
r=rng.random((16384,7))
out=[]
for L in 'DO':
 for mode in ['base','sweep','lateral','free']:
  b=.75+2.05*r[:,:5];b[:,0]=2.8*r[:,0]
  if L=='D':b[:,1]=0
  a=r[:,5]*(3 if mode=='sweep' else 1.8);l=r[:,6]*(1.2 if mode=='lateral' else .35)
  P=pose(b,a,l)
  if mode=='free':
   for j in range(2,5):
    delta=(2*rng.random(len(P))-1)*1.2
    P[:,j,2]+=delta*0.4*d[j,0]
  ids=np.arange(2 if L=='D' else 1,5)
  V=P[:,0,None]-P[:,ids];R=np.linalg.norm(V,axis=2)
  gaps=R-18
  i,j=np.triu_indices(len(ids),1)
  sep=np.linalg.norm(P[:,ids[i]]-P[:,ids[j]],axis=2)
  score=np.maximum(abs(gaps).max(1)-5,16-sep.min(1))
  m=score.argmin()
  np.savez_compressed(L+mode,b=b,a=a,l=l,P=P,gaps=gaps,sep=sep,score=score)
  out.append(dict(letter=L,mode=mode,n=len(P),passes=int(sum(score<=0)),best=int(m),max_violation=float(max(0,score[m])),xyz=P[m].tolist(),b=b[m].tolist(),sweep=a[m],lat=l[m],gaps=gaps[m].tolist(),vectors=(V[m]*(gaps[m]/R[m])[:,None]).tolist(),pair_distances=sep[m].tolist()))
  print(L,mode,sum(score<=0),round(score[m],2),gaps[m].round(1))
json.dump(out,open('screen.json','w'),indent=2)
