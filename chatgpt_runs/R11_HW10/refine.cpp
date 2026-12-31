#define main unused_r09_entrypoint
#include "model.hpp"
#undef main
// Diagnostic only. Look for isolated B or F at 1 and 2 active motors.
int main(){
    Config c{};c.mode11=c.mode9="return";c.ring=.14;c.pinky=.48;
    int d[]={8,4,6,-1,-1};copy(d,d+5,c.drivers);
    ofstream f("refine_candidates.csv");
    f<<setprecision(17)<<"mask,letter,u4,u10,worst_mm_eq";
    for(char i:string(digits))for(string k:{"x","y","z"})f<<','<<i<<'_'<<k;
    f<<'\n';
    for(int i=0;i<=400;i++)for(int j=0;j<=(i?400:10000);j++){
        Control u{};u[4]=i/400.;u[10]=double(j)/(i?400:10000);
        Pose<96> p;simulate(c,u,1.,1.,p);
        char l=i?'F':'B';
        if(i && (abs((p.q[0][96]-p.q[1][96]).length()-18)>.5||p.bend[1]<.75))continue;
        auto m=assess(p,l);
        if(m.worst>0)continue;
        f<<(i?260:256)<<','<<l<<','<<u[4]<<','<<u[10]<<','<<m.worst;
        for(auto &q:p.q)f<<','<<q[96].x<<','<<q[96].y<<','<<q[96].z;
        f<<'\n';
    }
}
