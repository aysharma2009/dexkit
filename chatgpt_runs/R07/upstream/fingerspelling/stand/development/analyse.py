from pathlib import Path
import zipfile
s=Path('S05/README.md').read_text(encoding='utf8').replace('S05','S06').replace('s05','s06').replace('200.42','199.8').replace('One-piece wraparound support','Rounded one-piece support').replace('The straight taper narrows upward.','The main taper narrows upward and blends into each mounting tab. The contact face is flat inside a rounded perimeter. Use the revised grip pattern. The screw profiles and flat seating areas are retained. Select Detail in the viewer to see the shoulders.')
Path('S06/README.md').write_text(s,encoding='utf8')
with zipfile.ZipFile('DexKit-S06.zip','w',8) as z:
 for p in Path('S06').iterdir():z.write(p,p.name)
with zipfile.ZipFile('DexKit-S06.zip') as z:print(z.testzip(),len(z.namelist()))
