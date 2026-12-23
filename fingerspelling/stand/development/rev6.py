from pathlib import Path
for a,b in [('a5.py','a6.py'),('render5.cjs','render6.cjs'),('pack5.py','pack6.py'),('viewer5.txt','viewer6.txt'),('test5.py','test6.py')]:
 s=Path(a).read_text(encoding='utf8')
 for pre in ['S0','s0','scene','meta','proof','viewer']:s=s.replace(pre+'5',pre+'6')
 s=s.replace("'u'+i","'v'+i").replace('Path("u"','Path("v"').replace('Straight taper','Blended tabs').replace('Single printed part','Rounded shoulders').replace('Wraparound support','Rounded support').replace('wraparound support','rounded support').replace("['Inside',","['Detail',2.68,.38,70,142,2,'Rounded transitions and recessed fasteners.'],['Inside',")
 if b=='test6.py':
  s=s[:s.index('p=rails')]+"""flat=t[(t[:,:,2]==0).all(1)]
base=set()
for tri in flat:
 for a,b in zip(tri,np.roll(tri,1,0)):
  x,y=tuple(a[:2]),tuple(b[:2])
  if (y,x) in base:base.remove((y,x))
  else:base.add((x,y))
links=dict(base);p=[min(links)]
while len(p)<len(links):p.append(links[p[-1]])
assert links[p[-1]]==p[0] and len(set(p))==len(links)
points=' '.join('%.4f,%.4f'%(110+x,111-y) for x,y in p)
"""+s[s.index("(out/'Grip"):]
 Path(b).write_text(s,encoding='utf8')

