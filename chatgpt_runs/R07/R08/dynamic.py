import csv,math
w=csv.writer(open('motion.csv','w'));w.writerow(['n','layout','letter','waypoint','target_longitudinal_mm','target_transverse_mm','roll_only_longitudinal_error_mm','initial_shape_pass','possible_within_5mm'])
for r in csv.DictReader(open('best.csv')):
 l=r['letter']
 if l not in 'JZ':continue
 # rigidly held shape under arbitrary axial wrist roll
 path=[(0,0),(-30,0),(-40,10),(-30,24)] if l=='J' else [(0,0),(0,32),(-30,0),(-30,32)]
 for i,(x,z) in enumerate(path):w.writerow([r['n'],r['layout'],l,i,x,z,abs(x),float(r['violation'])==0,int(abs(x)<=5)])
