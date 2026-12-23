from pathlib import Path
def get(f):return Path(f).read_text(encoding='utf8')
def put(f,s):Path(f).write_text(s,encoding='utf8')
s=get('a3.py').replace('s03','s04').replace('scene3','scene4').replace('meta3','meta4')
s=s[:s.index(" if k=='B1'")]+""" if k=='B1':add(k,'b2c1cf',np.load('rear4.npy'))
 else:add(k,'d2dce4',v[t])
"""+s[s.index('bottom='):]
s=s[:s.index('for sign')]+"""for i in range(3):
 for z in heights:
  head=side(plate(arc(z,0,3,0,360,36)[:-1],[],64,3))
  shank=side(plate(arc(z,0,1.5,0,360,36)[:-1],[],50,14))
  if i==1:head=head*[-1,-1,1];shank=shank*[-1,-1,1]
  if i==2:head=head[:,:,[1,0,2]]*[-1,1,1];shank=shank[:,:,[1,0,2]]*[-1,1,1]
  add('Screw'+str(i)+str(z),'283e51',np.concatenate([head,shank]))
"""+s[s.index("with open('scene"):]
put('a4.py',s)
s=get('render3.cjs').replace('meta3','meta4').replace('scene3','scene4').replace('2.52,.12,270,336','2.45,.2,270,354').replace('2.82,.06,70,271','.32,.09,72,320').replace('1.04,.14,83,302,0','2.64,.66,62,365,0').replace("'s'+i","'q'+i")
put('render4.cjs',s)
s=get('viewer3.txt').replace('S03','S04').replace('stand 03','stand 04').replace('Shell-mounted feet','Three rounded feet').replace('Two identical feet bolt straight to the lower casing.','Three flat soles mount to the lower shell.').replace('2.9,.045,60,274','.28,.05,60,320').replace('Same part twice, rotated 180 degrees.','Left and right are mirrored. The third faces away from the servo.').replace("['Left','Right']","['Left','Right','Front']").replace("['Inside',","['Soles',0,-1.57,45,345,2,'Full contact faces. Use equal-thickness non-slip sheet.'],['Inside',").replace('2.52,.14,270','2.45,.2,270')
put('viewer4.txt',s)
s=get('pack3.py').replace('s03','s04').replace('S03','S04').replace('viewer3','viewer4').replace('meta3','meta4').replace('scene3','scene4').replace('Path("s"','Path("q"').replace('proof3','proof4').replace('Shell-mounted feet','Three rounded feet').replace('Direct attachment','Third foot opposite the servo').replace('Two screws per side   /   39 mm spacing','Three flat soles   /   244 x 199 mm overall footprint').replace('Proposed casing pads','Integrated casing pads')
put('pack4.py',s)
