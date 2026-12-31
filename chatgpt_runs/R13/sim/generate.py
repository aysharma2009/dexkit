from pathlib import Path
s=Path('R12.hpp').read_text()
s=s[:s.index('constexpr int population')]
s=s.replace('bool revised; double cup;', 'double gain[12][4]; bool old;')
a=s.index('    double pull[5];');b=s.index('    double palmFactors',a)
s=s[:a]+'''    double pull[5]={},fan[5]={},rev[5]={},cup=0;
    const int target[12]={0,4,3,3,1,2,2,1,c.old?3:2,0,4,0};
    for(int k=0;k<c.count;k++){
        int i=c.active[k],j=target[i]; const auto &g=c.gain[i];
        fan[j]+=u[i]*g[0]; pull[j]+=u[i]*g[1]; rev[j]+=u[i]*g[2]; cup+=u[i]*g[3];
    }
    double load=pull[1]+pull[2]+pull[3]+pull[4];
''' +s[b:]
a=s.index('        const double reverse[]');b=s.index('        double angle',a)
s=s[:a]+'''        double ret=rev[j];
''' +s[b:]
s=s.replace('c.cup*pull[4]','cup').replace('pull[j]*((fresh && j==0)?1.08:1.)','pull[j]')
s=s.replace('char letter) {','char letter,bool pairs=true,double band=.5) {').replace('m.add(d-.5)','m.add(d-band)').replace('for(int i=0;i<j;i++) {','if(pairs)for(int i=0;i<j;i++) {')
s=s.replace('double distance=sqrt(closest2);','double distance=sqrt(closest2);')
Path('model.hpp').write_text(s)
