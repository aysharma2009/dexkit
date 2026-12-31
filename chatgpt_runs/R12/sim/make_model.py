"""Build R12 on the archived R09 mechanics and retain its alphabet and DE objective."""
from pathlib import Path
import csv
R={int(a['id']):a for a in csv.DictReader(open('../cad/routes.csv'))}
src=Path('r09_source.cpp').read_text()
src=src[:src.index('vector<Config> readConfigs')]+'\n'+src[src.index('struct Station'):src.index('struct Output')]
src=src.replace('double ring,pinky;', 'bool revised; double cup;')
i=src.index('    double cup=');j=src.index('    double palmFactors',i)
src=src[:i]+'''    const bool fresh=c.revised;
    // Signed offsets from the proposed sewn runs. Half transmitted across soft skin.
    // The gains 0.5, 0.65 and 0.25 are trial assumptions, not measured.
    double fan[]={1.28*u[9]+(fresh?.65*u[0]:0),fresh?G4*u[4]:0,G6*u[6],
                  fresh?G3*pull[3]:.45*u[8],fresh?G1*pull[4]:0};
''' +src[j:]
src=src.replace('constexpr int returnId[]={1,7,5,9,11};','').replace('        double ret=u[returnId[j]];\n        if((j==3 && c.mode9!="return") || (j==4 && c.mode11!="return")) ret=0;', '''        const double reverse[]={fresh?.25*u[0]:u[0],fresh?.30*u[4]:.30*u[4],
                      .15*u[6]+(fresh?u[8]:0),u[2]+(fresh?0:.15*u[8]),u[10]};
        double ret=reverse[j];''').replace('.56*pull[4]','c.cup*pull[4]')
src=src.replace('double b=(pull[j]*a.flex-ret*a.ext)/E;', '''double f=pull[j]*((fresh && j==0)?1.08:1.);
            double b=(f*a.flex-ret*a.ext)/E;''')
for k in [1,3,4,6]:
 src=src.replace('G'+str(k),str(round(float(R[k]['mean_lateral_mm'])*.5/4.8,8)))
assert 'mode9!=' not in src and 'returnId' not in src
Path('model.hpp').write_text(src)
src=src.replace('letter,int seed) {','letter,int seed,double E,double palm) {').replace('simulate(c,u,1,1,p)','simulate(c,u,E,palm,p)')
assert src.count('simulate(c,u,E,palm,p)')==2
Path('model.hpp').write_text(src)
