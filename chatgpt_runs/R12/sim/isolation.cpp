// R12 Offline only. Strict 0.5 mm static poses with frozen and individually retuned inputs.
// R09. R08 final.cpp mechanics with explicit controller IDs and routed loads.
// All quantities except positions, geometry and angles use relative units.
#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <random>
#include <sstream>
#include <stdexcept>
#include <thread>
#include <vector>
using namespace std;

struct Point {
    double x,y,z;
    Point operator+(Point v) const { return {x+v.x,y+v.y,z+v.z}; }
    Point operator-(Point v) const { return {x-v.x,y-v.y,z-v.z}; }
    Point operator*(double k) const { return {x*k,y*k,z*k}; }
    double squared() const { return x*x+y*y+z*z; }
    double length() const { return sqrt(squared()); }
};
constexpr Point root[]={{90,-20,-34},{130,6,-26},{130,6,-4},{130,6,20},{130,4,44}};
constexpr Point tip[]={{163.2,-38.72,-64.56},{208.24,-16.18,-31.84},{226.54,-23.81,-3.35},
                       {215.61,-20.4,26.75},{186.7,-8.32,49.34}};
constexpr char digits[]="TIMRP";

constexpr double radius[]={10,9,9,9,7.5}, restCurl[]={0,35,40,35,22};
using Control=array<double,12>;
struct Config {
    string id,mode11,mode9;
    int count,active[12],drivers[5];
    bool revised; double cup; int changes=0;
};

struct Station {
    Point tangent;
    double flex,ext,lateral,depth2,ds,bias;
};
template<int N> auto buildStations() {
    array<array<Station,N>,5> stations;
    for(int j=0;j<5;j++) {
        Point d=tip[j]-root[j];
        for(int k=0;k<N;k++) {
            double s=(k+.5)/N, h=radius[j]*(1.12-.24*s);
            double compliance=38/(h*h*h*h);
            double transfer=exp(-.12*s)*compliance*(j==0?1.45:1.);
            stations[j][k]={{d.x,d.y+restCurl[j]*(.5-s),d.z},
                5*(1-.16*s)*transfer,(1+6*s)*transfer,4.8*(1-.45*s)*compliance,
                h*h,d.length()/N,j==1?.24*s:0};
        }
    }
    return stations;
}
template<int N> struct Pose {
    Point q[5][N+1];
    double bend[5],distal[5],strain=0;
};
template<int N> void simulate(const Config& c,const Control& u,double E,double palm,Pose<N>& pose) {
    static const auto stations=buildStations<N>();
    double pull[5];
    for(int j=0;j<5;j++) pull[j]=c.drivers[j]<0?0:u[c.drivers[j]];
    double load=pull[1]+pull[2]+pull[3]+pull[4];
    const bool fresh=c.revised;
    const bool cross=fresh||(c.changes&4), middle=fresh||(c.changes&8);
    const bool inward=fresh||(c.changes&1), deepen=fresh||(c.changes&2);
    // Signed offsets from the proposed sewn runs. Half transmitted across soft skin.
    // The gains 0.5, 0.65 and 0.25 are trial assumptions, not measured.
    double fan[]={1.28*u[9]+(fresh?.65*u[0]:0),cross?0.53291667*u[4]:0,0.636875*u[6],
                  (inward?-0.23239583*pull[3]:0)+(middle?0:.45*u[8]),inward?-0.51708333*pull[4]:0};
    double palmFactors[]={.79,.24,.24,.45,.53};
    pose.strain=0;
    for(int j=0;j<5;j++) {
        const double reverse[]={fresh?.25*u[0]:u[0],fresh?.30*u[4]:.30*u[4],
                      .15*u[6]+(middle?u[8]:0),u[2]+(middle?0:.15*u[8]),u[10]};
        double ret=reverse[j];
        double angle=((j?.024*load:0)+(j==4?c.cup*pull[4]:0))/(palm*E);
        double side=fan[j]*palmFactors[j]/(palm*E);
        Point r=root[j]+Point{35*(cos(side)*cos(angle)-1)/3,-17.5*sin(angle),17.5*sin(side)};
        pose.q[j][0]=r;
        for(int k=0;k<N;k++) {
            const auto& a=stations[j][k];
            double f=pull[j]*((deepen && j==0)?1.08:1.);
            double b=(f*a.flex-ret*a.ext)/E;
            double z=fan[j]*a.lateral/E;
            double e=a.depth2*(b*b+z*z), factor=1;
            for(int step=0;step<4;step++)
                factor-=(factor+1.8*e*factor*factor*factor-1)/(1+5.4*e*factor*factor);
            pose.strain=max(pose.strain,sqrt(e)*factor);
            double db=b*factor*a.ds, dz=z*factor*a.ds;
            double A=angle+db/2,B=side+dz/2-a.bias;
            Point v=a.tangent;
            double x=v.x*cos(A)+v.y*sin(A),y=v.y*cos(A)-v.x*sin(A);
            double norm=sqrt(x*x+y*y),scale=cos(B)-v.z*sin(B)/norm;
            r=r+Point{x*scale,y*scale,norm*sin(B)+v.z*cos(B)}*(1./N);
            pose.q[j][k+1]=r;
            angle+=db;side+=dz;
            if(k+1==N/2) pose.distal[j]=angle;
        }
        pose.bend[j]=angle;
        pose.distal[j]=angle-pose.distal[j];
    }
}

constexpr const char* shapes[]={"1111","0000","2222","0111","1111","1000","0111",
    "0011","1110","1110","0011","0111","1111","1111","1111","0011","0111",
    "0011","1111","1111","0011","0011","0001","3111","1110","0111"};
struct Metrics {
    double spatial=-1e6,angular=-1e6,strain=0,contact=-1,minimum=1e6;
    int angleDigit=0,pairA=0,pairB=0,contactDigit=0;
    const char *rule="";
    double loss=0,worst=-1e6;
    void add(double residual) {
        worst=max(worst,residual);
        if(residual>0) loss+=residual*residual;
    }
    void mm(double value,const char *name) {
        if(value>spatial){spatial=value;rule=name;}
        add(value);
    }
    void rad(double value,int digit) {
        if(value>angular){angular=value;angleDigit=digit;}
        add(15*value);
    }
    void span(double x,double low,double high,const char* label) {
        mm(max(low-x,x-high),label);
    }
    double objective()const {
        return worst>0 ? worst*worst+.03*loss : worst*.0001;
    }
};
template<int N> Metrics assess(const Pose<N>& p,char letter) {
    Metrics m;
    Point t[5];for(int j=0;j<5;j++) t[j]=p.q[j][N];
    auto gap=[&](int j){return (t[0]-t[j]).length()-18;};
    auto contact=[&](int j){
        double d=abs(gap(j));
        if(d>m.contact){m.contact=d;m.contactDigit=j;}
        m.add(d-.5);
    };
    m.strain=p.strain-.45;m.add(50*m.strain);
    for(int j=1;j<=4;j++) {
        char g=shapes[letter-'A'][j-1];
        double b=p.bend[j];
        if(g=='0')m.rad(b-.32,j);
        else if(g=='2')m.rad(max(.7-b,b-1.5),j);
        else if(g=='3'){m.rad(max(1-b,b-31./15),j);m.rad(.68-p.distal[j],j);}
        else {
            bool relaxed=letter=='O'||letter=='D'||letter=='F'||letter=='W';
            m.rad(max((relaxed?.75:1.48)-b,b-2.8),j);
        }
        for(int i=0;i<j;i++) {
            m.mm(16-(t[i]-t[j]).length(),"pad_spacing");
            double closest2=1e12;
            for(int a=N/2;a<=N;a++)for(int b=N/2;b<=N;b++)
                closest2=min(closest2,(p.q[i][a]-p.q[j][b]).squared());
            double distance=sqrt(closest2);
            if(distance<m.minimum){m.minimum=distance;m.pairA=i;m.pairB=j;}
            m.mm((N==12?13.65:13.)-distance,"shaft_clearance");
        }
    }
    double spread=t[2].z-t[1].z;
    switch(letter) {
        case 'D':case 'O':for(int j=letter=='D'?2:1;j<=4;j++)contact(j);break;
        case 'F':contact(1);break;
        case 'W':contact(4);break;
        case 'U':case 'H':m.span(spread,14,24,"spread");m.mm((t[1]-t[2]).length()-31,"join");break;
        case 'V':m.span(spread,32,65,"spread");break;
        case 'R':m.mm(spread+4,"cross");break;
        case 'K':case 'P':
            m.span(spread,26,65,"spread");m.span(t[0].z,t[1].z,t[2].z,"thumb_region");
            m.mm((t[0]-p.q[2][N/2]).length()-24,"middle_side");break;
        case 'M':case 'N':case 'T':{
            int j=letter=='M'?3:letter=='N'?2:1;
            Point center=(t[j]+t[j+1])*.5;
            m.mm(abs(t[0].z-center.z)-6,"thumb_slot");m.mm((t[0]-center).length()-29,"slot_range");break;}
        case 'S':m.mm(abs(t[0].z-t[2].z)-12,"thumb_side");m.mm(t[0].y-t[2].y+6,"thumb_cover");m.mm(gap(2)-14,"thumb_distance");break;
        case 'E':contact(2);m.mm(t[0].x-t[2].x+4,"thumb_under");break;
        case 'C':m.span(gap(1),16,46,"index_opening");m.span(gap(2),16,50,"middle_opening");break;
        case 'A':contact(1);m.mm(t[0].z-t[1].z+10,"thumb_side");break;
        case 'L':case 'Y':m.mm(t[0].z+52,"thumb_out");m.rad(p.bend[0]-.4,0);break;
        case 'G':case 'Q':m.span(gap(1),6,32,"pinch_opening");m.mm(abs(t[0].y-t[1].y)-25,"thumb_level");break;
        default:m.span(t[0].z,-32,8,"thumb_region");m.mm(t[0].y+18,"thumb_depth");
    }
    return m;
}

constexpr int population=24,rounds=160,starts=12;
struct Task{int index;char letter;int seed;};
Control optimize(const Config &c,char letter,int seed,double E,double palm) {
    mt19937 engine(seed);
    auto uniform=[&](){return engine()/4294967296.;};
    auto evaluate=[&](const Control &u) {
        Pose<12> p;
        simulate(c,u,E,palm,p);
        return assess(p,letter).objective();
    };
    array<Control,population> pool{};
    array<double,population> scores;
    for(int i=0;i<population;i++) {
        for(int k=0;k<c.count;k++)pool[i][c.active[k]]=i?uniform():0;
        scores[i]=evaluate(pool[i]);
    }
    for(int g=0;g<rounds;g++)for(int i=0;i<population;i++) {
        int best=min_element(scores.begin(),scores.end())-scores.begin();
        Control v=pool[i],a=pool[engine()%population],b=pool[engine()%population];
        int force=engine()%c.count;
        for(int k=0;k<c.count;k++)if(k==force||uniform()<.72) {
            int j=c.active[k];
            double noise=(uniform()-.5)*.08*(1.-double(g)/rounds);
            v[j]=clamp(pool[best][j]+.75*(a[j]-b[j])+noise,0.,1.);
        }
        double result=evaluate(v);
        if(result<scores[i]){pool[i]=v;scores[i]=result;}
    }
    // Dense comparison of all survivors, including seeds with zero feasible solutions.
    double bestScore=numeric_limits<double>::infinity();
    Control choice{};
    for(const auto& u:pool) {
        Pose<96> p;
        simulate(c,u,E,palm,p);
        auto m=assess(p,letter);
        if(m.worst<bestScore){choice=u;bestScore=m.worst;}
    }
    return choice;
}


#include <map>
#include <tuple>
const double es[]={.52,.8,1.,1.25,1.92},ps[]={.7,1,1.4};
const string alphabet="ABCDEFGHIKLMNOPQRSTUVWXY";
Config setup(string name,bool fresh,int n,double cup){
 Config c{};c.id=name;c.revised=fresh;c.cup=cup;
 int a[]={11,7,5,3,1};copy(a,a+5,c.drivers);
 for(int i=0;i<12;i++)if(n==12 || (i!=0 && i!=2))c.active[c.count++]=i;
 return c;
}
struct Candidate{Control u;int seed;double margin;int support;};
Candidate solve(const Config&c,char l,int seed,double E,double palm){
 auto u=optimize(c,l,seed,E,palm);
 if(c.count==10 && (u[0]||u[2]))throw runtime_error("lock");
 Pose<96> p;simulate(c,u,E,palm,p);
 double w=assess(p,l).worst;
 int count=0;
 if(E==1 && palm==1){
 for(double e:es)for(double h:ps){simulate(c,u,e,h,p);count+=assess(p,l).worst<=0;}
 }
 return {u,seed,w,count};
}
void record(ostream &o,const Config& c,char l,const Candidate&a,double E,double palm,const string&policy){
 Pose<96> p;simulate(c,a.u,E,palm,p);auto m=assess(p,l);
 double g=m.contact<0?m.spatial:max(m.spatial,m.contact-.5);
 string binding=m.rule;
 if(m.contact>=0 && m.worst==m.contact-.5)binding=string("contact_")+digits[m.contactDigit];
 if(m.worst==15*m.angular)binding=string("bend_")+digits[m.angleDigit];
 if(m.worst==50*m.strain)binding="strain";
 o<<c.id<<','<<c.count<<','<<l<<','<<policy<<','<<E<<','<<palm<<','<<a.seed<<','<<(m.worst<=0?"PASS":"FAIL")<<','<<m.worst<<','<<g<<','<<binding<<','<<m.angular*180/acos(-1.)<<','<<m.strain<<','<<m.minimum<<','<<digits[m.pairA]<<digits[m.pairB];
 for(int i=1;i<=4;i++)o<<','<<(p.q[i][96]-p.q[0][96]).length()-18;
 for(auto& u:a.u)o<<','<<u;
 for(auto& finger:p.q){auto q=finger[96];o<<','<<q.x<<','<<q.y<<','<<q.z;}
 o<<',';
 if(m.worst<=0)for(char b:alphabet)if(b!=l&&assess(p,b).worst<=0)o<<b;
 o<<'\n';
}
int main(){
 vector<Config> cc;
 for(auto [id,flags]:vector<pair<string,int>>{{"ID4",4},{"ID8",8},{"ID4_8",12},{"ID1_3",1},{"ID11",2},{"ID1_3_4_8",13}}){
   auto v=setup(id,false,10,flags&1?.28:0);v.changes=flags;cc.push_back(v);
 }
 ofstream o("isolation_cells.csv"),s("isolation_seeds.csv");
 o<<setprecision(17)<<"config,n,letter,policy,E,palm,seed,pass,worst_mm_eq,spatial_mm,binding,bend_deg,strain_margin,clearance_mm,pair,gap_I,gap_M,gap_R,gap_P";
 s<<setprecision(17)<<"config,letter,E,palm,seed,worst_mm_eq,support_if_nominal";
 for(int i=0;i<12;i++){o<<",u"<<i;s<<",u"<<i;}
 for(char d:string(digits))o<<','<<d<<"x,"<<d<<"y,"<<d<<"z";
 o<<",other_static\n";s<<'\n';
 for(const auto&c:cc){
   bool sens=false;
   int cells=sens?1:15;
   vector<Candidate> result(24*cells*starts);atomic<int> task(0);vector<thread> workers;
   for(int h=0;h<5;h++)workers.emplace_back([&](){
      for(;;){int t=task++;if(t>=int(result.size()))break;
       int k=sens?7:(t/starts)%15;
       result[t]=solve(c,alphabet[t/starts/cells],101+t%starts,es[k/3],ps[k%3]);}
   });
   for(auto &t:workers)t.join();
   for(int j=0;j<24;j++){
    char l=alphabet[j];vector<Candidate> winners;
    for(int k=0;k<cells;k++){
      int h=sens?7:k;
      auto a=result.begin()+(j*cells+k)*starts;
      auto key=[](const Candidate& v){return make_tuple(max(v.margin,0.),-v.support,v.margin,v.seed);};
      winners.push_back(*min_element(a,a+starts,[&](auto&x,auto&y){return key(x)<key(y);}));
      for(int i=0;i<starts;i++){
        auto&v=a[i];s<<c.id<<','<<l<<','<<es[h/3]<<','<<ps[h%3]<<','<<v.seed<<','<<v.margin<<','<<v.support;
        for(auto u:v.u)s<<','<<u;s<<'\n';
      }
    }
    for(int k=0;k<15;k++){
      record(o,c,l,winners[sens?0:7],es[k/3],ps[k%3],"frozen");
      if(!sens)record(o,c,l,winners[k],es[k/3],ps[k%3],"retuned");
    }
   }
   o.flush();s.flush();if(!o||!s)return 2;
   cerr<<c.id<<" complete "<<result.size()<<" seed searches"<<endl;
 }
}
