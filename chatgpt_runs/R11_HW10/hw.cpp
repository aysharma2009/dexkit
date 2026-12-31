// R11_HW10. Offline analysis. Only file I/O. The R09 model is unchanged.
#define main unused_r09_entrypoint
#include "model.hpp"
#undef main
#include <map>
#include <numeric>
#include <cstdlib>
constexpr int ids[]={1,3,4,5,6,7,8,9,10,11};
Config route(int mask){
    if(mask<=0||mask>1023) throw runtime_error("bad mask");
    Config c{};c.id=to_string(mask); c.ring=.14;c.pinky=.48;
    c.mode11="return"; c.mode9="return";
    int flex[]={8,4,6,-1,-1};
    copy(flex,flex+5,c.drivers);
    for(int i=0;i<10;i++) if(mask>>i&1)c.active[c.count++]=ids[i];
    return c;
}
void check(int mask,const Control& u) {
    bool on[12]={};
    for(int i=0;i<10;i++)on[ids[i]]=(mask>>i)&1;
    for(int i=0;i<12;i++)
        if(!isfinite(u[i])||u[i]<0||u[i]>1||(!on[i]&&u[i]!=0))
            throw runtime_error("invalid input or locked value");
}
struct Trial {
    int mask,seed;
    char letter;
    Control u;
    int support=0;
    Metrics m;
    string bitmap;
    void replay(){
        check(mask,u);
        auto c=route(mask);
        bitmap.clear();support=0;
        for(double e:{.52,.8,1.,1.25,1.92})for(double p:{.7,1.,1.4}){
            Pose<96> pose;simulate(c,u,e,p,pose);
            auto score=assess(pose,letter);
            if(!isfinite(score.worst))throw runtime_error("nonfinite");
            if(e==1&&p==1)m=score;
            bool pass=score.worst<=0;
            support+=pass;bitmap+=pass?'1':'0';
        }
    }
    auto key()const{return make_tuple(max(0.,m.worst),-support,m.worst,seed);}
    void save(ostream &f,bool details)const{
        f<<mask<<','<<letter<<','<<seed<<','<<support<<','<<bitmap<<','<<m.worst;
        for(double x:u)f<<','<<x;
        if(details){
            Pose<96> pose;simulate(route(mask),u,1,1,pose);
            double mm=m.contact>=0?max(m.spatial,m.contact-.5):m.spatial;
            string rule=m.rule;
            if(m.contact>=0&&mm==m.contact-.5)rule=string("contact_")+digits[m.contactDigit];
            string limiting=rule;
            if(m.worst==15*m.angular)limiting=string("bend_")+digits[m.angleDigit];
            if(m.worst==50*m.strain)limiting="strain";
            f<<','<<mm<<','<<rule<<','<<limiting<<','<<m.angular<<','<<digits[m.angleDigit]<<','<<m.strain<<','<<m.minimum<<','<<digits[m.pairA]<<digits[m.pairB]<<','<<m.contact;
            for(int i=1;i<=4;i++)f<<','<<(pose.q[0][96]-pose.q[i][96]).length()-18;
            for(int j=0;j<5;j++){
                auto p=pose.q[j][96];f<<','<<p.x<<','<<p.y<<','<<p.z<<','<<pose.bend[j];
            }
            f<<',';
            for(char k='A';k<='Z';k++) if(k!=letter&&k!='J'&&k!='Z'&&assess(pose,k).worst<=0)f<<k;
        }
        f<<'\n';
    }
};
void header(ostream& f,bool details){
    f<<setprecision(17)<<"mask,letter,seed,support,grid_bitmap,worst_mm_eq";
    for(int i=0;i<12;i++)f<<",u"<<i;
    if(details){
        f<<",spatial_mm,spatial_rule,limiting_rule,angle_rad,angle_digit,strain_margin,min_distal_mm,closest_pair,contact_abs_mm,gap_I,gap_M,gap_R,gap_P";
        for(char d:string(digits))for(string k:{"x","y","z","bend_rad"})f<<','<<d<<'_'<<k;
        f<<",other_static_rules";
    }
    f<<'\n';
}
int main(int argc,char **argv) {
    if(argc<3)throw runtime_error("prefix + screen or list of masks or replay");
    string prefix=argv[1],mode=argv[2];
    ofstream out(prefix+"_poses.csv");header(out,true);
    if(mode=="replay"){
        Trial r{};
        while(cin>>r.mask>>r.letter>>r.seed){
            for(double& x:r.u)if(!(cin>>x))throw runtime_error("format");
            r.replay();r.save(out,true);
        }
        return 0;
    }
    ofstream audit(prefix+"_seeds.csv");header(audit,false);
    vector<pair<int,char>> jobs;
    if(mode=="screen"){
        for(int mask=1;mask<=1023;mask++){
            if(mask&(1<<8))jobs.emplace_back(mask,'B');
            if((mask&260)==260)jobs.emplace_back(mask,'F');
        }
    } else {
        for(int k=2;k<argc;k++)for(char l='A';l<='Z';l++)jobs.emplace_back(stoi(argv[k]),l);
    }
    vector<array<Trial,starts>> results(jobs.size());
    atomic<size_t> next(0);
    vector<thread> threads;
    int workers=getenv("R11_THREADS")?stoi(getenv("R11_THREADS")):4;
    for(int w=0;w<workers;w++)threads.emplace_back([&](){
        for(;;){
            size_t j=next++;
            if(j>=jobs.size())break;
            auto [mask,l]=jobs[j];
            auto c=route(mask);
            for(int s=0;s<starts;s++){
                auto &r=results[j][s];
                r.mask=mask;r.letter=l;r.seed=101+s;
                r.u=optimize(c,l,r.seed);
                r.replay();
            }
        }
    });
    for(auto &t:threads)t.join();
    for(auto &group:results){
        for(auto &r:group)r.save(audit,false);
        auto it=min_element(group.begin(),group.end(),[](auto&a,auto&b){return a.key()<b.key();});
        it->save(out,true);
    }
    if(!out||!audit)throw runtime_error("output error");
    cerr<<prefix<<" complete "<<jobs.size()*starts<<" searches"<<endl;
}
