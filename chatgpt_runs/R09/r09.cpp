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
constexpr int returnId[]={1,7,5,9,11};
constexpr double radius[]={10,9,9,9,7.5}, restCurl[]={0,35,40,35,22};
using Control=array<double,12>;
struct Config {
    string id,mode11,mode9;
    int count,active[12],drivers[5];
    double ring,pinky;
};
vector<Config> readConfigs() {
    ifstream file("configurations.csv");
    string line; getline(file,line);
    vector<Config> configs;
    while(getline(file,line)) {
        replace(line.begin(),line.end(),',',' ');
        istringstream fields(line);
        Config c{};
        fields>>c.id>>c.count;
        if(c.count<1 || c.count>12) throw runtime_error("bad count");
        for(int i=0;i<c.count;i++) fields>>c.active[i];
        fields>>c.ring>>c.pinky>>c.mode11>>c.mode9;
        for(int &id:c.drivers) fields>>id;
        if(!fields) throw runtime_error("bad configuration");
        configs.push_back(c);
    }
    if(configs.size()!=96) throw runtime_error("expected 96 candidates");
    return configs;
}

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
    double cup=c.mode11=="cup"?u[11]:0;
    double ringExtra=c.mode9=="inward"?u[9]:0;
    double fan[]={1.28*u[10],.86*u[3],0,-.38*cup-.45*ringExtra-c.ring*pull[3],
                  -.92*cup-c.pinky*pull[4]};
    double palmFactors[]={.79,.24,.24,.45,.53};
    pose.strain=0;
    for(int j=0;j<5;j++) {
        double ret=u[returnId[j]];
        if((j==3 && c.mode9!="return") || (j==4 && c.mode11!="return")) ret=0;
        double angle=((j?.024*load:0)+(j==4?.56*pull[4]:0))/(palm*E);
        double side=fan[j]*palmFactors[j]/(palm*E);
        Point r=root[j]+Point{35*(cos(side)*cos(angle)-1)/3,-17.5*sin(angle),17.5*sin(side)};
        pose.q[j][0]=r;
        for(int k=0;k<N;k++) {
            const auto& a=stations[j][k];
            double b=(pull[j]*a.flex-ret*a.ext)/E;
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
Control optimize(const Config &c,char letter,int seed) {
    mt19937 engine(seed);
    auto uniform=[&](){return engine()/4294967296.;};
    auto evaluate=[&](const Control &u) {
        Pose<12> p;
        simulate(c,u,1,1,p);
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
        simulate(c,u,1,1,p);
        auto m=assess(p,letter);
        if(m.worst<bestScore){choice=u;bestScore=m.worst;}
    }
    return choice;
}

struct Output {string controls,cells;};
Output run(const Config& c,char letter,int seed) {
    auto u=optimize(c,letter,seed);
    ostringstream controls,cells;
    controls<<setprecision(17)<<c.id<<','<<letter<<','<<seed;
    for(double x:u)controls<<','<<x;
    cells<<setprecision(17);
    for(double E:{.52,.8,1.,1.25,1.92})for(double palm:{.7,1.,1.4}){
        Pose<96> p;simulate(c,u,E,palm,p);
        auto m=assess(p,letter);
        if(!isfinite(m.worst))throw runtime_error("invalid pose");
        cells<<c.id<<','<<letter<<','<<seed<<','<<E<<','<<palm<<','<<m.spatial<<','<<m.rule
             <<','<<m.angular<<','<<digits[m.angleDigit]<<','<<m.strain<<','<<m.contact
             <<','<<(m.contactDigit?digits[m.contactDigit]:'-')<<','<<m.minimum<<','
             <<digits[m.pairA]<<digits[m.pairB]<<','<<m.worst;
        for(int j=1;j<=4;j++)cells<<','<<(p.q[0][96]-p.q[j][96]).length()-18;
        cells<<'\n';
        if(E==1 && palm==1)for(int j=0;j<5;j++){
            Point t=p.q[j][96];
            controls<<','<<t.x<<','<<t.y<<','<<t.z<<','<<p.bend[j];
        }
    }
    controls<<'\n';
    return {controls.str(),cells.str()};
}
int main(){
    auto configs=readConfigs();
    ofstream controls("r09_starts.csv"),cells("r09_grid.csv");
    controls<<"config,letter,seed";
    for(int id=0;id<12;id++)controls<<",u"<<id;
    for(int i=0;i<5;i++)for(auto suffix:{"x","y","z","bend_rad"})controls<<','<<digits[i]<<'_'<<suffix;
    controls<<'\n';
    cells<<"config,letter,seed,E,palm,noncontact_worst_mm,spatial_rule,angle_margin_rad,angle_digit,strain_margin,contact_abs_mm,contact_digit,min_distal_mm,pair,worst_strict_mm_eq,gap_I,gap_M,gap_R,gap_P\n";
    for(int n=12;n>=1;n--){
        vector<Task> tasks;
        for(size_t i=0;i<configs.size();i++)if(configs[i].count==n)
            for(char l='A';l<='Z';l++)for(int s=101;s<101+starts;s++)tasks.push_back({int(i),l,s});
        vector<Output> results(tasks.size());
        atomic<size_t> index(0);
        vector<thread> workers;
        for(int i=0;i<6;i++)workers.emplace_back([&](){
            for(;;){
                size_t k=index++;
                if(k>=tasks.size())break;
                auto t=tasks[k];
                results[k]=run(configs[t.index],t.letter,t.seed);
            }
        });
        for(auto& t:workers)t.join();
        for(auto& result:results){controls<<result.controls;cells<<result.cells;}
        controls.flush();cells.flush();
        if(!controls||!cells)throw runtime_error("output error");
        cerr<<"n="<<n<<" completed "<<tasks.size()<<" searches"<<endl;
    }
    return 0;
}
