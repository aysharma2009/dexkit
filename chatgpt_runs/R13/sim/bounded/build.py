from pathlib import Path
import shutil,os
os.chdir(Path(__file__).parent)
for f in ['baseline.txt','trials.txt','designs.csv','rank.py','run.cpp','final.cpp']:shutil.copy2('../'+f,f)
for f in ['run.cpp','final.cpp']:
 p=Path(f);s=p.read_text()
 p.write_text(s.replace('why=string("bend_")+digits[m.angleDigit];','why=string((p.bend[m.angleDigit]<-.32)?"extension_floor_":"bend_")+digits[m.angleDigit];'))
s=Path('../model.hpp').read_text().replace("if(g=='0')m.rad(b-.32,j);","if(g=='0')m.rad(abs(b)-.32,j);").replace('m.strain=p.strain-.45;', 'm.rad(-.32-p.bend[0],0);m.strain=p.strain-.45;')
assert "m.rad(abs(b)-.32,j)" in s
Path('model.hpp').write_text(s)
