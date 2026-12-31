from pathlib import Path
def get(p):return Path(p).read_text(encoding='utf8')
def put(p,s):Path(p).write_text(s,encoding='utf8')
s=get('s04.py').replace("Path('S04')","Path('S05')")
s=s[:s.index(' tris=list(top)')]+""" top[:,:,0]+=.30
 return top
def rails(x,slot=46):
 r=m.hypot(x,14)
 a=m.atan2(14,x);b=m.acos(slot/r)
 p=[];tabs=[]
 def curve(l,h,n,start,end):
  ps=[[r*m.cos(t),r*m.sin(t)] for t in np.linspace(l,h,n+1)]
  ps[0]=start;ps[-1]=end
  p.extend(ps)
 y=-m.sqrt(r*r-slot*slot)
 curve(-b,-a,36,[slot,y],[x,-14])
 tabs.append(len(p)-1)
 curve(a,m.pi/2-a,48,[x,14],[14,x])
 tabs.append(len(p)-1)
 curve(m.pi/2+a,m.pi-a,48,[-14,x],[-x,14])
 tabs.append(len(p)-1)
 curve(m.pi+a,m.pi+b,36,[-x,-14],[-slot,y])
 return np.array(p),tabs
def xyz(edge,z):return np.column_stack((edge,np.full(len(edge),z)))
def wrap():
 ts=[]
 for i in range(3):ts.extend(transform(foot(False),i))
 inner,tabs=rails(54.30)
 outer,_=rails(64.30)
 sole,_=rails(m.sqrt(114**2-14**2))
 def quad(a,b,c,d):ts.extend([[a,b,c],[a,c,d]])
 for z,Z,o,O in [(0,5,sole,sole),(5,58,sole,outer)]:
  a=xyz(inner,z);b=xyz(o,z);c=xyz(O,Z);d=xyz(inner,Z)
  for j in range(len(a)-1):
   k=j+1
   if z==0:quad(a[j],a[k],b[k],b[j])
   quad(b[j],b[k],c[k],c[j])
   quad(a[k],a[j],d[j],d[k])
   if Z==58 and j not in tabs:quad(d[j],c[j],c[k],d[k])
  quad(a[0],b[0],c[0],d[0])
  quad(b[-1],a[-1],d[-1],c[-1])
 return np.array(ts,dtype='f')
parts={'Wrap':wrap()}
if __name__=='__main__':
 t=parts['Wrap']
 stl('Wrap-S05',t)
 a=t[(t[:,:,2]==0).all(1)]
 print('Flat contact mm2',abs(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])[:,2].sum())/2)
""";put('s05.py',s)
s=get('a4.py').replace('s04','s05').replace('scene4','scene5').replace('meta4','meta5').replace('62.6,1.4','62.9,1.4').replace('50,14','50.3,14')
put('a5.py',s)
s=get('render4.cjs').replace('meta4','meta5').replace('scene4','scene5').replace('2.45,.2,270,354','2.55,.19,270,350').replace('.32,.09,72,320','.18,.24,57,298').replace('2.64,.66,62,365,0','2.6,.46,59,303,2').replace("'q'+i","'u'+i").replace('view2.js','view5.js')
put('view5.js',get('view2.js').replace("['Deck','Yoke'","['Wrap','Deck','Yoke'"))
put('render5.cjs',s)
s=get('viewer4.txt').replace('S04','S05').replace('stand 04','stand 05').replace('Three rounded feet','Wraparound support').replace('Three flat soles mount to the lower shell.','One continuous support with three mounting tabs.').replace('Two screws per side. Insert dimensions are provisional.','Six countersunk holes match the S04 casing.').replace("['Left','Right','Front']","['Wrap']").replace("['Feet',.6,.36,68,310,2,'Left and right are mirrored. The third faces away from the servo.']","['Support',.42,.55,52,310,2,'92 mm opening toward the motor mount.']").replace('Soles','Bottom').replace('Full contact faces. Use equal-thickness non-slip sheet.','Continuous flat base. Keep the belt opening unobstructed.')
put('viewer5.txt',s)
s=get('pack4.py').replace('s04','s05').replace('S04','S05').replace('viewer4','viewer5').replace('meta4','meta5').replace('scene4','scene5').replace('Path("q"','Path("u"').replace('proof4','proof5').replace('Three rounded feet','Wraparound support').replace('Third foot opposite the servo','Single printed part').replace('Three flat soles   /   244 x 199 mm overall footprint','Straight taper   /   228 mm wide   /   flat sole').replace('24.2 mm nominal clearance above the table','92 mm opening   /   24.2 mm below the pulley')
put('pack5.py',s)
