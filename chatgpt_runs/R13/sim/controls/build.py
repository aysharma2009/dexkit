"""Predefined follow-up tests. Ineligible for main placement. Core from the strong transfer experiment."""
from pathlib import Path
import csv,os
os.chdir(Path(__file__).parent)
allpaths={x.split()[0]:x.split() for x in Path('../transfer/trials.txt').read_text().splitlines()}
a=allpaths['N08_37']
ids=list(map(int,a[2:10]));g=[a[10+4*i:14+4*i] for i in range(12)]
old=Path('../baseline.txt').read_text().split()[14:]
rows=list(csv.DictReader(open('../../cad/variants.csv')))
lines=[]
for i in (0,2,6,10,'ALL','CUP0','CUP28','BACK4','RING8','CENTER','OFFSETS50'):
 v=[r[:] for r in g];mask=ids[:]
 for j in [0,2,6,10]:
  if i==j or i=='ALL':
   b=next(r for r in rows if int(r['id'])==j and r['variant']=='0')
   mask.append(j);v[j]=[b[z] for z in ['lat','flex','reverse','cup']]
 if i=='CUP0':v[1][3]='0'
 if i=='CUP28':v[1][3]='0.28'
 if i=='BACK4':v[4]=old[16:20]
 if i=='RING8':v[8]=old[32:36]
 if i=='CENTER':
  for j in [1,3,5,7,11]:v[j]=old[4*j:4*j+4]
 if i=='OFFSETS50':
  for j in [1,3,4,5,7]:v[j][0]=str(.5*float(v[j][0]))
 lines.append(' '.join(map(str,['C'+str(i),len(mask),*sorted(mask),*sum(v,[])])))
Path('inputs.txt').write_text('\n'.join(lines)+'\n')
s=Path('../bounded/final.cpp').read_text().replace('c.id=="OLD12"','c.id=="CRING8"')
Path('controls.cpp').write_text(s)
