// R12 Offline only. Strict 0.5 mm static poses with frozen and individually retuned inputs.
#include "model.hpp"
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
 vector<Config> cc={setup("OLD10",false,10,0),setup("NEW10",true,10,.28),setup("OLD12",false,12,0),setup("NEW12",true,12,.28),setup("NO_CUP10",true,10,0),setup("HIGH_CUP10",true,10,.56)};
 ofstream o("cells.csv"),s("seeds.csv");
 o<<setprecision(17)<<"config,n,letter,policy,E,palm,seed,pass,worst_mm_eq,spatial_mm,binding,bend_deg,strain_margin,clearance_mm,pair,gap_I,gap_M,gap_R,gap_P";
 s<<setprecision(17)<<"config,letter,E,palm,seed,worst_mm_eq,support_if_nominal";
 for(int i=0;i<12;i++){o<<",u"<<i;s<<",u"<<i;}
 for(char d:string(digits))o<<','<<d<<"x,"<<d<<"y,"<<d<<"z";
 o<<",other_static\n";s<<'\n';
 for(const auto&c:cc){
   bool sens=c.id.find("CUP")!=string::npos;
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
