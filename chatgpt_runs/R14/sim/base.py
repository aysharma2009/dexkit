from pathlib import Path
p=Path('../../R13/sim')
def lookup(path,key):return next(x for x in (p/path).read_text().splitlines() if x.startswith(key+' '))
base=lookup('transfer/trials.txt','N08_37');ids=list(map(int,base.split()[2:10]))
g=base.split()[10:]
ctr=lookup('controls/inputs.txt','CCENTER').split()[10:]
def line(tag,mask,gg):return ' '.join(map(str,[tag,len(mask),*sorted(mask),*gg]))
lines=[base, lookup('controls/inputs.txt','C10').replace('C10 ','N09 ')]
for tag,slave in [('RP',1),('MR',3)]:
 for split in [30,50,70,100]:
  lines.append(line(tag+str(split),set(ids)-{slave},g))
for i in [1,3,5,7,11]:
 gg=g.copy();gg[4*i:4*i+4]=ctr[4*i:4*i+4];lines.append(line('RESET'+str(i),ids,gg))
Path('core.txt').write_text('\n'.join(lines)+'\n')

# Constant fractions to both legs simultaneously. MR100 is the full-load reference.
extras=[]
for scale in [75,85,90,95]:
 gg=g.copy()
 for i in [3,5]:
  for k in range(4):gg[4*i+k]=float(gg[4*i+k])*scale/100
 extras.append(line('MR100x'+str(scale),set(ids)-{3},gg))
gg=g.copy();gg[4]=0
extras.append(line('RESET1LAT',ids,gg))
Path('extras.txt').write_text('\n'.join(extras)+'\n')
