"""Parameterize the unchanged local R09 optimizer and mechanics in R10."""
from pathlib import Path
cpp=Path('inputs/r09.cpp').read_text().split('struct Output {')[0]
def change(old,new,count=1):
    global cpp
    assert cpp.count(old)==count,old
    cpp=cpp.replace(old,new)
change('Metrics assess(const Pose<N>& p,char letter)', 'Metrics assess(const Pose<N>& p,char letter,double tolerance)')
change('m.add(d-.5);','m.add(d-tolerance);')
change('Control optimize(const Config &c,char letter,int seed)', 'Control optimize(const Config &c,char letter,int seed,double E,double palm,double tolerance,ostream &audit)')
change('simulate(c,u,1,1,p);','simulate(c,u,E,palm,p);',2)
change('assess(p,letter)', 'assess(p,letter,tolerance)',2)
change('Control choice{};', 'Control choice{};\n    int member=0;')
change('if(m.worst<bestScore)', '''audit << c.id << ',' << letter << ',' << E << ',' << palm << ',' << tolerance
              << ',' << seed << ',' << member++ << ',' << m.worst << ',' << max(m.spatial,m.contact-tolerance)
              << ',' << m.angular << ',' << m.strain << '\\n';
        if(m.worst<bestScore)''')
Path('model.hpp').write_text(cpp)
