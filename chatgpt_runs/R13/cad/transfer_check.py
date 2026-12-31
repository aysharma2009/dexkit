from screen import *
groups=read(ROOT/'sim/transfer/designs.csv')
d=[check(r) for r in groups]
write(CAD/'transfer_clearances.csv',d)
print('transfers:',len(d),sum(x['passes_CAD'] for x in d))
