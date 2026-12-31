from rank import *
import json
out=[]
winner=json.load(open(R/'winner.json'))['config']
def measure(g,seed):
 t=collections.defaultdict(list)
 for a in g:t[a['policy'],a['E'],a['palm']].append(a)
 assert len(g)==720
 for v in t.values():assess(v)
 q=t['frozen','1','1'];name=q[0]['config']
 def coords(l):
  a=next(a for a in q if a['letter']==l)
  return [float(a[d+i]) for d in 'TIMRP' for i in 'xyz']
 n=dict(stream_start=seed,config=name,raw=sum(int(a['pass']) for a in q),upright=sum(a['A_distinct'] for a in q),MN_mm=math.dist(coords('M'),coords('N'))/math.sqrt(5))
 for p in ['frozen','retuned']:
  w=[a for a in g if a['policy']==p];n[p]=sum(int(a['pass']) for a in w);n['distinct_'+p]=sum(a['A_distinct'] for a in w)
  for l in 'DO':n[l+'_'+p]=sum(int(a['pass']) for a in w if a['letter']==l)
 out.append(n)
for f in ['core','geometry','combined']:
 for g in [read(f+'.csv')]:
  for n in ('N08_37',winner):
   k=[a for a in g if a['config']==n]
   if k:measure(k,13101)
for seed in [23103,33105,43107]:
 g=read('post%d.csv'%seed)
 for n in ('N08_37',winner):measure([a for a in g if a['config']==n],seed)
save('../r14_repeats.csv',out)
