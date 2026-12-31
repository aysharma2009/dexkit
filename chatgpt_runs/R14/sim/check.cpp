// R13 offline, no device connections. Each candidate uses the same normalized effort.
#include "model.hpp"
#include <tuple>
#include <map>
#include <chrono>
const string letters="ABCDEFGHIKLMNOPQRSTUVWXY";
const double es[]={.52,.8,1.,1.25,1.92},ps[]={.7,1,1.4};
int group(char l){return l=='G'||l=='H'?1:(l=='P'||l=='Q'?2:0);}
template<int N>string overlap(Pose<N>&p,char l,bool same){
 string z;
 for(char other:letters)if(other!=l&&(!same||group(other)==group(l))&&assess(p,other,false).worst<=0)z+=other;
 return z;
}
struct Result{
 Control u{};double w=1e10;int seed=0,support=0;bool excl=false;
 auto key()const{return make_tuple(max(w,0.),!excl,-support,w,seed);}
};
inline void score(const Config&c,char l,int k,Control u,int seed,Result &out){
 Pose<96> p;simulate(c,u,es[k/3],ps[k%3],p);auto m=assess(p,l);
 if(m.worst>0&&m.worst>=out.w)return;
 bool ex=m.worst<=0&&overlap(p,l,true).empty();
 if(m.worst<=0 && out.w<=0 && (ex<out.excl||(ex==out.excl && m.worst>=out.w)))return;
 out={u,m.worst,seed,0,ex};
}
void coverage(const Config&c,char l,Result &out){
 if(out.w<=0){Pose<96> p;for(double e:es)for(double h:ps){simulate(c,out.u,e,h,p);out.support+=assess(p,l).worst<=0;}}
}
Result solve(const Config&c,char l,int k,int seed,int rounds,const Control*warm){
 double E=es[k/3],palm=ps[k%3];
 mt19937 rng(seed+30006);auto rnd=[&](){return rng()/4294967296.;};
 const int population=20;
 auto loss=[&](const Control &u){
  Pose<12> p;simulate(c,u,E,palm,p);auto m=assess(p,l);
  if(k==7 && seed>=13105 && seed%3!=0){
   double hinge=0;
   for(char other:letters)if(other!=l && group(other)==group(l)){
    bool relevant=string("AEMNSTX").find(l)!=string::npos ? string("AEMNSTX").find(other)!=string::npos : (l=='V'||l=='K'||l=='R'||l=='U') && string("VKRU").find(other)!=string::npos;
    if(relevant){double d=assess(p,other,false).worst;hinge=max(hinge,.25-d);}
   }
   return m.objective()+hinge*hinge*.55;
  }
  if(m.worst<=0 && seed%2 && overlap(p,l,true).empty())return -1.+m.objective();
  return m.objective();};
 array<Control,population> pool{};array<double,population> scores;
 for(int i=0;i<population;i++){
  for(int t=0;t<c.count;t++)pool[i][c.active[t]]=i?rnd():0;
  if(warm&&i==1)pool[i]=*warm;
  if(warm&&i==2)for(int t=0;t<c.count;t++){int f=c.active[t];pool[i][f]=min(1.,(*warm)[f]*E);}
  scores[i]=loss(pool[i]);
 }
 for(int g=0;g<rounds;g++)for(int i=0;i<population;i++){
  int best=min_element(scores.begin(),scores.end())-scores.begin();
  Control v=pool[i],a=pool[rng()%population],b=pool[rng()%population];
  int force=rng()%c.count;
  for(int t=0;t<c.count;t++)if(t==force||rnd()<.72){
   int j=c.active[t];v[j]=clamp(pool[best][j]+.75*(a[j]-b[j])+(rnd()-.5)*.08*(1.-double(g)/rounds),0.,1.);
  }
  double y=loss(v);
  if(y<scores[i]){scores[i]=y;pool[i]=v;}
 }
 Result out;
 for(auto &u:pool)score(c,l,k,u,seed,out);
 if(k==7)coverage(c,l,out);
 return out;
}
void record(ostream&o,const Config&c,char l,int k,Result a,string policy){
 Pose<96>p;simulate(c,a.u,es[k/3],ps[k%3],p);auto m=assess(p,l);
 string why=m.rule;
 if(m.contact>=0&&m.contact-.5==m.worst)why=string("contact_")+digits[m.contactDigit];
 else if(m.worst==m.angular*15)why=string((p.bend[m.angleDigit]<-.32)?"extension_floor_":"bend_")+digits[m.angleDigit];
 else if(m.worst==m.strain*50)why="strain";
 double spatial=max(m.spatial,m.contact<0?-1e6:m.contact-.5);
 o<<c.id<<','<<l<<','<<policy<<','<<es[k/3]<<','<<ps[k%3]<<','<<a.seed<<','<<(m.worst<=0)<<','<<m.worst<<','<<why<<','<<spatial<<','<<m.spatial<<','<<m.angular*180/acos(-1.)<<','<<m.strain<<','<<m.minimum<<','<<digits[m.pairA]<<digits[m.pairB]<<','<<m.contact;
 for(int i=1;i<5;i++)o<<','<<(p.q[i][96]-p.q[0][96]).length()-18;
 o<<','<<(m.worst<=0?overlap(p,l,false):"")<<','<<(m.worst<=0?overlap(p,l,true):"")<<','<<a.support;
 for(double u:a.u)o<<','<<u;
 for(auto&f:p.q)o<<','<<f[96].x<<','<<f[96].y<<','<<f[96].z;
 for(double v:p.bend)o<<','<<v;
 o<<'\n';
}
template<typename F>void batch(int n,F f){
 atomic<int>idx(0);vector<thread> ts;
 for(int i=0;i<6;i++)ts.emplace_back([&](){for(;;){int t=idx++;if(t>=n)return;f(t);}});
 for(auto&t:ts)t.join();
}
int main(int argc,char**argv){
 if(argc!=5)return 1;
 string prefix=argv[2];int starts=stoi(argv[3]),rounds=stoi(argv[4]);
 ifstream in(argv[1]);ofstream o(prefix+".csv"),s(prefix+"_attempts.csv");
 o<<setprecision(17)<<"config,letter,policy,E,palm,seed,pass,worst_mm_eq,binding,spatial_mm,noncontact_spatial_mm,bend_margin_deg,strain_margin,min_shaft_mm,shaft_pair,contact_abs_max_mm,gap_I,gap_M,gap_R,gap_P,overlap,same_orientation_overlap,support";
 for(int i=0;i<12;i++)o<<",u"<<i;
 for(char a:string(digits))for(char x:string("xyz"))o<<','<<a<<x;
 for(char a:string(digits))o<<",bend_rad_"<<a;o<<'\n';
 s<<setprecision(17)<<"config,letter,cell,seed,worst_mm_eq,exclusive_orientation,nominal_support\n";
 Config c{};int count=0;
 while(in>>c.id>>c.count){
  c.old=c.id=="OLD12";
  c.slave=c.id.substr(0,2)=="RP"?1:(c.id.substr(0,2)=="MR"?3:-1);
  c.split=c.slave<0?0:stod(c.id.substr(2))/100.;
  for(int i=0;i<c.count;i++)in>>c.active[i];for(auto &d:c.gain)for(double &v:d)in>>v;
  if(!in)return 2;
  constexpr int nom=12; vector<Result> nominal(24),a(24*nom);
  batch(24*nom,[&](int t){a[t]=solve(c,letters[t/nom],7,13101+t%nom,t%nom<2?90:160,nullptr);});
  auto save=[&](int l,int k,Result &r){
   s<<c.id<<','<<letters[l]<<','<<k<<','<<r.seed<<','<<r.w<<','<<r.excl<<','<<r.support<<'\n';};
  for(int l=0;l<24;l++){
   for(int i=0;i<nom;i++){auto &r=a[l*nom+i];save(l,7,r);if(r.key()<nominal[l].key())nominal[l]=r;}
   if(prefix=="screen")record(o,c,letters[l],7,nominal[l],"nominal");
  }
  if(prefix!="screen"){
   auto distinct=[&](vector<Result>&v){
    int count=0,rob=0;
    Pose<96> pp[24];
    for(int l=0;l<24;l++)simulate(c,v[l].u,1,1,pp[l]);
    for(int l=0;l<24;l++){
     rob+=v[l].support;
     if(!v[l].excl)continue;
     bool ok=true;
     for(int h=0;h<24;h++)if(l!=h&&group(letters[h])==group(letters[l])){
      double d=0;for(int i=0;i<5;i++)d+=(pp[l].q[i][96]-pp[h].q[i][96]).squared();
      if(d<=125)ok=false;
     }
     if(ok)count+=group(letters[l])==0?6:1;
    }
    return make_pair(count,rob);
   };
   auto prior=distinct(nominal);
   for(int loop=0;loop<2;loop++)for(int l=0;l<24;l++)for(int i=0;i<nom;i++){
    auto &v=a[l*nom+i];
    if(v.w>0||v.seed==nominal[l].seed)continue;
    auto stored=nominal[l];nominal[l]=v;
    auto trial=distinct(nominal);
    if(trial>prior)prior=trial;else nominal[l]=stored;
   }
   vector<Result> grid(24*15*starts);
   batch(grid.size(),[&](int t){int l=t/starts/15,k=t/starts%15;if(k!=7)grid[t]=solve(c,letters[l],k,13101+t%starts,rounds,&nominal[l].u);});
   for(int l=0;l<24;l++)for(int k=0;k<15;k++){
    Result f=nominal[l];record(o,c,letters[l],k,f,"frozen");Result pick;
    score(c,letters[l],k,f.u,f.seed,pick);
    for(int i=0;i<starts&&k!=7;i++){auto&r=grid[(l*15+k)*starts+i];save(l,k,r);if(r.key()<pick.key())pick=r;}
    record(o,c,letters[l],k,pick,"retuned");
   }
  }
  o.flush();s.flush();if(!o||!s)return 3;
  if(++count%12==0||prefix!="screen")cerr<<prefix<<" "<<count<<" "<<c.id<<endl;
 }
 return count?0:4;
}
