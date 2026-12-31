from export_step import *
import re
for filename in ['R13_hand_routes','R13_stations','R13_paths']:
 f=CAD/(filename+'.step')
 s=f.read_text()
 labels=['ID%02d %s %s %s'%(i,port[i],names[i],action(i)) for i in order]
 dots=['Stations '+x for x in labels]
 ids=(['Reference ONLY','Reference foam','Reference wrist']+labels+dots if 'hand' in filename else dots if 'stations' in filename else labels)
 vals=re.findall(r"PRODUCT\('([^']+)'",s)
 if vals!=ids:
  assert len(vals)==len(ids)
  for old,new in zip(vals,ids):s=s.replace("'"+old+"'","'"+new+"'")
  if dots[0] in s:
   r=list(csv.DictReader(open(CAD/'stations.csv')));j=iter(r)
   def fix(m):
    text=m[0]
    if text.endswith('(0.,0.,0.))'):return text
    if 'CARTESIAN_POINT' not in text:return text
    a=next(j)
    return text.replace("''","'"+a['port']+' '+a['event']+"'")
   start=s.index("PRODUCT('Stations")
   tail=re.sub(r"CARTESIAN_POINT\('',\([^)]*?\)\)",fix,s[start:])
   assert next(j,None) is None
   s=s[:start]+tail
  f.write_text(s)
 raw=read(f)
 print(filename,count(raw,TopAbs_SOLID),count(raw,TopAbs_EDGE),count(raw,TopAbs_VERTEX),flush=True)
