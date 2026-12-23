from pathlib import Path
def get(f):return Path(f).read_text(encoding='utf8')
def put(f,s):Path(f).write_text(s,encoding='utf8')
s=get('s02.py').replace("Path('S02')","Path('S03')")
s=s[:s.index('base=')]+'seat=39\n'+s[s.index('def arc'):]
s=s[:s.index('# Rear belt')]+"""# Profile in height and depth. Two identical pieces, rotated 180 degrees.
profile=[(0,-91),(8,-91),(17,-87),(62,-32),(72,-19),(82,-14),(125,-14),(131,-12),(134,-6),(134,6),(131,12),(125,14),(82,14),(72,19),(62,32),(17,87),(8,91),(0,91),(0,57),(8,55),(40,16),(45,8),(46,0),(45,-8),(40,-16),(8,-55),(0,-57)]
holes=[(83,0,1.75),(122,0,1.75)]
def side(t):
 z,y,x=t.transpose(2,0,1)
 return np.stack([x,y,z],axis=2)[:,::-1].copy()
leg=side(plate(profile,holes,54,10))
leg[:,:,0]+=np.maximum(0,72-leg[:,:,2])*.5
parts={'Right':leg,'Left':(leg*[-1,-1,1]).astype('f')}
"""+s[s.index('def stl'):]
put('s03.py',s)
s=get('a2.py').replace('s02','s03').replace('scene2','scene3').replace('meta2','meta3')
s=s[:s.index('for k,t in parts')]+"""for k,t in parts.items():add(k,'617b90',t)
"""+s[s.index('def mesh'):]
s=s[:s.index(" if k=='B1'")]+""" if k=='B1':
  stl('Rear-original',v[t].astype('f'))
"""+s[s.index(" add(k,'b2"):]
s=s[:s.index('for j,x in enumerate')]+s[s.index('for i,z in enumerate'):]
s=s[:s.index('# Both')]+"""for sign in [-1,1]:
 def attach(key,c,t):add(key+str(sign),c,side(t)*[sign,sign,1])
 attach('Pad','b2c1cf',plate(rr(102.5,0,59,20,5),[(83,0,2.05),(122,0,2.05)],46,8))
 for z in [83,122]:attach('Screw'+str(z),'283e51',plate(arc(z,0,3,0,360,36)[:-1],[],64,3))
"""+s[s.index("with open('scene"):]
put('a3.py',s)
s=get('render2.cjs').replace('meta2','meta3').replace('scene2','scene3').replace("2.55,.12,275,385","2.52,.12,270,336").replace("3.02,.043,75,350","2.82,.06,70,271").replace(".64,.36,169,458,2","1.04,.14,83,302,0").replace("'r'+i","'s'+i")
put('render3.cjs',s)
s=get('viewer2.txt').replace('S02','S03').replace('Braced forearm stand','Shell-mounted feet').replace('stand 02','stand 03')
s=s[:s.index('const presets=')]+"""const presets=[['Full hand',2.52,.14,270,690,0,'Two identical feet bolt straight to the lower casing.'],['Drive',2.9,.045,60,274,0,'24.2 mm nominal pulley clearance above the table.'],['Side',1.35,.1,85,265,0,'Two screws per side. Insert dimensions are provisional.'],['Feet',.6,.36,68,310,2,'Same part twice, rotated 180 degrees.'],['Inside',.44,.12,155,434,1,'Shell hidden. Internal geometry is illustrative.']]
"""+s[s.index('let prog'):]
s=s[:s.index('if(mode===0')]+"""if(mode===0||mode===1&&!['B0','B1'].includes(k)||mode===2&&['Left','Right'].includes(k))"""+s[s.index('{\ngl.uniform3fv'):]
put('viewer3.txt',s)
s=get('pack2.py').replace('s02','s03').replace('S02','S03').replace('viewer2','viewer3').replace('meta2','meta3').replace('scene2','scene3').replace('Path("r"','Path("s"').replace('proof2','proof3').replace('Braced forearm stand','Shell-mounted feet').replace('Full-height supports','Direct attachment').replace('24.2 mm nominal gap below pulley   /   68 mm rear opening','24.2 mm nominal clearance above the table').replace('278 x 244 mm deck   /   261 mm towers   /   20 mm collar','Two screws per side   /   39 mm spacing').replace('573 mm','553 mm').replace('Original housing meshes','Proposed casing pads')
put('pack3.py',s)
