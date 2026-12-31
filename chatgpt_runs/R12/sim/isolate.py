"""Run controlled R12 single-change checks against OLD10 across 15 cells. No device access."""
from pathlib import Path
import subprocess,os
os.chdir(Path(__file__).parent)
s=Path('model.hpp').read_text()
s=s.replace('bool revised; double cup;', 'bool revised; double cup; int changes=0;')
s=s.replace('const bool fresh=c.revised;', '''const bool fresh=c.revised;
    const bool cross=fresh||(c.changes&4), middle=fresh||(c.changes&8);
    const bool inward=fresh||(c.changes&1), deepen=fresh||(c.changes&2);''')
s=s.replace(':.45*u[8],fresh?',':0)+(middle?0:.45*u[8]),fresh?').replace('fresh?-','(fresh?-',1)
assert '(middle?0:.45*u[8])' in s
s=s.replace(',fresh?',',cross?',1).replace('fresh?-','inward?-').replace('fresh?u[8]','middle?u[8]').replace('fresh?0:.15','middle?0:.15').replace('fresh && j==0','deepen && j==0')
assert s.count('inward?')==2 and 'cross?0.' in s and s.count('middle?')==3
test=Path('simulate.cpp').read_text().replace('#include "model.hpp"',s)
a=test.index(' vector<Config> cc=');b=test.index(' ofstream o(',a)
test=test[:a]+''' vector<Config> cc;
 for(auto [id,flags]:vector<pair<string,int>>{{"ID4",4},{"ID8",8},{"ID4_8",12},{"ID1_3",1},{"ID11",2},{"ID1_3_4_8",13}}){
   auto v=setup(id,false,10,flags&1?.28:0);v.changes=flags;cc.push_back(v);
 }
''' +test[b:]
test=test.replace('o("cells.csv"),s("seeds.csv")','o("isolation_cells.csv"),s("isolation_seeds.csv")').replace('c.id.find("CUP")!=string::npos','false')
Path('isolation.cpp').write_text(test)
subprocess.run(['clang++','-O3','-std=c++17','-pthread','isolation.cpp','-o','isolation'],check=True)
subprocess.run(['./isolation'],check=True)
