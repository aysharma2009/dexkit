#include <cmath>
#include <cstdio>
#include <random>
#include <algorithm>
#include <vector>
#include <thread>
#include <atomic>
using namespace std;
struct V{double x,y,z;V operator+(V a)const{return{x+a.x,y+a.y,z+a.z};} V operator-(V a)const{return{x-a.x,y-a.y,z-a.z};} V operator*(double a)const{return{x*a,y*a,z*a};}double len()const{return sqrt(x*x+y*y+z*z);}};
V root[]={{90,-20,-34},{130,6,-26},{130,6,-4},{130,6,20},{130,4,44}},tip[]={{163.2,-38.72,-64.56},{208.24,-16.18,-31.84},{226.54,-23.81,-3.35},{215.61,-20.4,26.75},{186.7,-8.32,49.34}};
struct U{double f[12]={};};
struct P{V all[5][97];V q[5][5];double bend[5],strain=0,distal[5];};
int ids[]={8,4,6,2,0,10,3,11,9,5,7,1};
double sq(double x){return x*x;}
thread_local int route=0;
P sim(U u,int type,double E=1,double palm=1,int n=12){
 P p;auto a=u.f;
 bool stock=type==0;
 double cup=stock?0:a[7], load=0;
 for(int j=1;j<5;j++)load+=a[j];
 for(int j=0;j<5;j++){
 double pull=a[j];if(type==3&&j==3)pull=a[2];if(type==4&&j==4)pull=a[3];
 double ret=stock?(j?a[11-j]:a[11]):(j==2?a[9]:j==1?a[10]:j==0?a[11]:0);
 double fan=j==0?a[5]*1.28:j==1?a[6]*(stock?.42:.86):j==2?0:j==3?-(cup*.38+a[8]*.45):-(cup*.92);
 if((type==2||type==6||type==8)&&j>=3)fan-=pull*(j==3?.12+.02*route:.48);
 if(type==5&&j==4)fan=-a[7]*1.2;
 V d=tip[j]-root[j],r=root[j];
 double angle=0,side=0,L=d.len(),radius=j==0?10:j==4?7.5:9;
 double base=(j?load*.024:0)/(palm*E),sw=(j==0?fan*.79:j==4?fan*.53:j==3?fan*.45:fan*.24)/(palm*E);
 // distributed palm strain over a 35 mm straight rest rail
 if(j==4)base+=pull*.56/(palm*E);
 r=r+V{35*(cos(sw)*cos(base)-1)/3,-17.5*sin(base),17.5*sin(sw)};
 p.q[j][0]=r;angle=base;side=sw;
 for(int k=0;k<n;k++){
 double t=(k+.5)/n,h=radius*(1.12-.24*t),arm=5*(1-.16*t);
 double m=(pull*arm*(type==5?.65+.7*t:1)-ret*(stock?arm:1+6*t))*exp(-.12*t);
 if(j==0&&type>=6)m*=1.45;
 double z=fan*4.8*(1-.45*t);
 double inv=38/(E*pow(h,4)),b=m*inv,c=z*inv;
 double e=h*h*(b*b+c*c),f=1;for(int l=0;l<4;l++)f-=(f+1.8*e*f*f*f-1)/(1+5.4*e*f*f);
 p.strain=max(p.strain,sqrt(e)*f);
 double db=b*f*L/n,dc=c*f*L/n;
 V v={d.x,d.y+(j==0?0:j==4?22:j==2?40:35)*(.5-t),d.z};
 double A=angle+db/2,B=side+dc/2-(type>=6&&j==1?.24*t:0),xx=v.x*cos(A)+v.y*sin(A),yy=v.y*cos(A)-v.x*sin(A);
 double norm=hypot(xx,yy),scale=cos(B)-v.z*sin(B)/norm;
 r=r+V{xx*scale,yy*scale,norm*sin(B)+v.z*cos(B)}*(1./n);
 p.all[j][(k+1)*96/n]=r;angle+=db;side+=dc;if(k+1==n/2)p.distal[j]=angle;
 if((k+1)%(n/4)==0)p.q[j][(k+1)*4/n]=r;
 }
 p.bend[j]=angle;p.distal[j]=angle-p.distal[j];
 }return p;
}
const char* shapes[]={"1111","0000","2222","0111","1111","1000","0111","0011","1110","1110","0011","0111","1111","1111","1111","0011","0111","0011","1111","1111","0011","0011","0001","3111","1110","0111"};
double score(P p,char l,double &worst){
 double loss=0;worst=0;
 auto chk=[&](double v){if(v>0){loss+=v*v;worst=max(v,worst);}};
 auto range=[&](double x,double a,double b){chk(a-x);chk(x-b);};
 V t[5];for(int j=0;j<5;j++)t[j]=p.q[j][4];
 auto gap=[&](int j){return (t[0]-t[j]).len()-18;};
 chk((p.strain-.45)*50);
 for(int j=1;j<=4;j++){
 int g=shapes[l-'A'][j-1]-48;
 double b=p.bend[j];
 if(!g)chk((b-.32)*15);
 else if(g==2)range(b*15,10.5,22.5);
 else if(g==3){range(b*15,15,31);chk((.68-p.distal[j])*15);}
 else range(b*15,(l=='O'||l=='D'||l=='F'||l=='W'?.75:1.48)*15,42);
 for(int i=0;i<j;i++){
 chk(16-(t[i]-t[j]).len());
 for(int k=48;k<=96;k+=8)for(int m=48;m<=96;m+=8)chk(13.65-(p.all[i][k]-p.all[j][m]).len());
 }}
 double spread=t[2].z-t[1].z;
 switch(l){
 case 'D':case 'O':for(int j=l=='D'?2:1;j<=4;j++)chk(abs(gap(j))-0.5);break;
 case 'F':chk(abs(gap(1))-5);break;
 case 'W':chk(abs(gap(4))-5);break;
 case 'U':case 'H':range(spread,14,24);chk((t[1]-t[2]).len()-31);break;
 case 'V':range(spread,32,65);break;
 case 'R':chk(spread+4);break;
 case 'P':case 'K':range(spread,26,65);range(t[0].z,t[1].z,t[2].z);chk((t[0]-p.q[2][2]).len()-24);break;
 case 'M':case 'N':case 'T':{int i=l=='M'?3:l=='N'?2:1;chk(abs(t[0].z-(t[i].z+t[i+1].z)/2)-6);chk((t[0]-(t[i]+t[i+1])*.5).len()-29);break;}
 case 'S':chk(abs(t[0].z-t[2].z)-12);chk(t[0].y-t[2].y+6);chk(gap(2)-14);break;
 case 'E':chk(abs(gap(2))-7);chk(t[0].x-t[2].x+4);break;
 case 'C':range(gap(1),16,46);range(gap(2),16,50);break;
 case 'A':chk(abs(gap(1))-8);chk(t[0].z-t[1].z+10);break;
 case 'L':case 'Y':chk(t[0].z+52);chk(p.bend[0]*15-6);break;
 case 'G':case 'Q':range(gap(1),6,32);chk(abs(t[0].y-t[1].y)-25);break;
 default:range(t[0].z,-32,8);chk(t[0].y+18);
 }
 return loss+worst*worst;
}
struct Job{int type,count,seed;char l;};
void run(Job j,FILE*file){
 int n=j.count,h=j.type%10;route=j.type/100;
 int order[]={0,1,2,3,4,5,6,7,8,9,10,11};
 if(h==1||h==5)swap(order[6],order[7]);
 if(h==8)swap(order[3],order[5]);
 if(h==7)swap(order[6],order[7]);
 if(h==2)swap(order[4],order[5]);
 if(h==3||h==4){int a=h==3?3:4;for(int k=a;k<11;k++)swap(order[k],order[k+1]);}
 if(h==0){swap(order[7],order[10]);}
 if(j.type>=10){int a=7;for(int k=7;k<12;k++)if(((j.type%100)/10)&(1<<(k-7)))order[a++]=k;}
 mt19937 rng(j.seed);auto rand01=[&](){return rng()/4294967296.;};
 auto eval=[&](U u){double w;return score(sim(u,h),j.l,w);};
 constexpr int N=24;U pop[N];double val[N];
 for(int i=0;i<N;i++){
 for(int k=0;k<n;k++)pop[i].f[order[k]]=i?rand01()*(k>=7?.65:1):0;
 val[i]=eval(pop[i]);}
 int rounds=(j.l=='O'||j.l=='D')?480:105;
 for(int g=0;g<rounds;g++)for(int i=0;i<N;i++){
 int best=min_element(val,val+N)-val;
 U v=pop[i],a=pop[rng()%N],b=pop[rng()%N];
 int force=rng()%n;
 for(int k=0;k<n;k++)if(k==force||rand01()<.72){int m=order[k];v.f[m]=clamp(pop[best].f[m]+.75*(a.f[m]-b.f[m])+(rand01()-.5)*.08*(1.-double(g)/rounds),0.,1.);}
 double y=eval(v);if(y<val[i]){pop[i]=v;val[i]=y;}
 }
 U u=pop[min_element(val,val+N)-val];P p=sim(u,h,1,1,96);double w;score(p,j.l,w);
 int good=0;for(double e:{.52,.8,1.,1.25,1.92})for(double palm:{.7,1.,1.4}){double z;score(sim(u,h,e,palm,96),j.l,z);good+=z<1e-6;}
 P coarse=sim(u,h,1,1,48);double delta=0;for(int k=0;k<5;k++)delta=max(delta,(p.q[k][4]-coarse.q[k][4]).len());
 char mask[13]="000000000000";for(int k=0;k<n;k++)mask[ids[order[k]]]='1';
 flockfile(file);
 fprintf(file,"%d,%d,%d,%c,%s,%.8f,%d,%.6f",j.type,n,j.seed,j.l,mask,w,good,p.strain);
 fprintf(file,",%.6f",delta);for(double x:u.f)fprintf(file,",%.9g",x);
 for(int k=0;k<5;k++){V v=p.q[k][4];fprintf(file,",%.6f,%.6f,%.6f,%.6f",v.x,v.y,v.z,p.bend[k]);}
 fprintf(file,"\n");funlockfile(file);
}
int main(){
 vector<Job> jobs;for(int h:{206})for(int mask:{0,4})for(char l='A';l<='Z';l++)for(int s=101;s<=112;s++)jobs.push_back({h+10*mask,7+__builtin_popcount(mask),s,l});
 FILE*f=fopen("verified.csv","w");fprintf(f,"layout,n,seed,letter,mask,violation,robust,strain,delta");for(int id:ids)fprintf(f,",u%d",id);for(char c:"TIMRP")if(c)fprintf(f,",%cx,%cy,%cz,%cb",c,c,c,c);fprintf(f,"\n");
 atomic<int> index(0);thread th[6];for(auto &t:th)t=thread([&](){while(true){int k=index++;if(k>=jobs.size())break;run(jobs[k],f);}});for(auto&t:th)t.join();fclose(f);}
