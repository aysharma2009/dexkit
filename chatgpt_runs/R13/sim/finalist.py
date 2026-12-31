from pathlib import Path
s=Path('run.cpp').read_text()
s=s.replace('  if(m.worst<=0 && seed%2', '''  if(k==7 && seed>=13105 && seed%3!=0){
   double hinge=0;
   for(char other:letters)if(other!=l && group(other)==group(l)){
    bool relevant=string("AEMNSTX").find(l)!=string::npos ? string("AEMNSTX").find(other)!=string::npos : (l=='V'||l=='K'||l=='R'||l=='U') && string("VKRU").find(other)!=string::npos;
    if(relevant){double d=assess(p,other,false).worst;hinge=max(hinge,.25-d);}
   }
   return m.objective()+hinge*hinge*.55;
  }
  if(m.worst<=0 && seed%2''')
# Retain all early screen starts and their original budget. Ten extra shots for each nominal pose.
s=s.replace('  vector<Result> nominal(24),a(24*starts);','  constexpr int nom=12; vector<Result> nominal(24),a(24*nom);')
s=s.replace('batch(24*starts,[&](int t){a[t]=solve(c,letters[t/starts],7,13101+t%starts,rounds,nullptr);});','batch(24*nom,[&](int t){a[t]=solve(c,letters[t/nom],7,13101+t%nom,t%nom<2?90:160,nullptr);});')
s=s.replace('i<starts;i++){auto &r=a[l*starts+i];save','i<nom;i++){auto &r=a[l*nom+i];save')
s=s.replace('  for(int l=0;l<24;l++){\n   for(int','  for(int l=0;l<24;l++){\n   for(int')
# Adjust choices together to avoid a coincident same-spin pair. Only switch to an equal pose-pass state.
s=s.replace('  if(prefix!="screen"){','''  if(prefix!="screen"){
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
   }''')
Path('final.cpp').write_text(s)
