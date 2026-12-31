#define main unused
#include "final.cpp"
#undef main
int main(){route=2;U u;while(scanf("%lf",&u.f[0])==1){for(int i=1;i<12;i++)scanf("%lf",&u.f[i]);P p=sim(u,6,1,1,96);for(auto &d:p.q)for(V v:d)printf("%.6f %.6f %.6f\n",v.x,v.y,v.z);}return 0;}
