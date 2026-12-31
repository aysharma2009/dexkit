from pathlib import Path
def change(src,dst,changes):
 s=Path(src).read_text()
 for a,b in changes:
  assert a in s,a
  s=s.replace(a,b)
 Path(dst).write_text(s)
change('viewer.txt','viewer2.txt',[('S01','S02'),('stand 01','stand 02'),('Open forearm stand','Braced forearm stand'),('570 mm','573 mm'),('256,0','352,0'),("['Stand',.61,.63,25,312","['Stand',.61,.45,165,480"),('210 x 190','278 x 244'),("'Left','Right','Yoke'","'Left','Right','Yoke','Collar','LeftShoe','RightShoe'"),('Rear opening faces the belt path.','Four M6 rods connect both levels.'),("['Underside'", "['Collar',2.4,.48,314,220,4,'Lined support around the stationary shell. Verify fit before tightening.'],['Underside'"),("||mode===3","||mode===4&&['B0','Collar','Left','Right','Liner','Bolt0','Bolt1','Bolt2','Bolt3'].includes(k)||mode===3")])
