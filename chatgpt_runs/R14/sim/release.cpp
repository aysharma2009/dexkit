// Static perturbation test only. No time, friction or measured preload assumed.
#include "model.hpp"
int main(){
 ifstream input("release_inputs.txt");
 cout<<"config,letter,E,palm,pinky_floor,pass_passive,best_pass_assisted,passive_worst_mm_eq,best_assisted_worst_mm_eq,first_passing_assist_index\n"<<setprecision(12);
 Config c{};
 while(input>>c.id>>c.count){
  for(int i=0;i<c.count;i++)input>>c.active[i];
  for(auto&g:c.gain)for(double&x:g)input>>x;
  c.active[c.count++]=10;c.gain[10][2]=1;
  for(char l:string("IY")){
   Control u{};for(double&x:u)input>>x;
   for(double e:{.52,.8,1.,1.25,1.92})for(double p:{.7,1.,1.4})for(double f:{0.,.025,.05,.075,.10,.15,.20}){
    Control v=u;v[1]=max(v[1],f);double passive=0,best=1.e9;int first=-1;
    for(int i=0;i<=100;i++){
     v[10]=i*.01;Pose<96> a;simulate(c,v,e,p,a);
     double w=assess(a,l).worst;
     if(!i)passive=w;
     if(w<=0&&first<0)first=i;
     best=min(best,w);
    }
    cout<<c.id<<','<<l<<','<<e<<','<<p<<','<<f<<','<<(passive<=0)<<','<<(best<=0)<<','<<passive<<','<<best<<','<<first<<'\n';
   }
  }
 }
}
