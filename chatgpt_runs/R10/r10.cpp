// Simulation only. Every search runs within a single material and tolerance cell.
#include "model.hpp"
#include <map>

constexpr double stiffnessGrid[] = {.52,.8,1.,1.25,1.92};
constexpr double palmGrid[] = {.7,1.,1.4};
constexpr double toleranceGrid[] = {.5,1.,2.,5.};
struct Target {
    const Config* config;
    char letter;
    int seed;
    Control command;
};
struct Job {
    Target target;
    double stiffness, palm, tolerance;
};
struct Records {
    string finalists;
    string attempts;
};

vector<Target> loadTargets(const vector<Config>& configs) {
    vector<Target> targets;
    ifstream input("inputs/r09_commands.csv");
    string line;
    getline(input,line);
    while(getline(input,line)){
        replace(line.begin(),line.end(),',',' ');
        istringstream fields(line);
        string id;
        Target target{};
        fields >> id >> target.letter >> target.seed;
        for(double &x:target.command) fields >> x;
        auto it=find_if(configs.begin(),configs.end(),[&](const Config& c){return c.id==id;});
        if(!fields||it==configs.end())throw runtime_error("Missing finalist or command");
        target.config=&*it;
        targets.push_back(target);
    }
    if(targets.size()!=260)throw runtime_error("Expected ten full alphabets");
    return targets;
}

void outputHeader(ostream& out){
    out<<"config,letter,E,palm,tol_mm,policy,seed,worst_mm_eq,spatial_mm,angle_rad,strain_margin,"
          "contact_abs_mm,contact_digit,noncontact_mm,spatial_rule,angle_digit,distal_mm,distal_pair";
    for(char j:string("IMRP"))out<<",gap_"<<j;
    for(int i=0;i<12;i++)out<<",u"<<i;
    for(char digit:string(digits))for(auto axis:{"x","y","z"})out<<','<<digit<<'_'<<axis;
    out<<",other_static_rules\n";
}
void record(ostream& out,const Job& job,const Control& command,int seed,bool frozen) {
    const auto& target=job.target;
    Pose<96> pose;
    simulate(*target.config,command,job.stiffness,job.palm,pose);
    auto m=assess(pose,target.letter,job.tolerance);
    double space=m.contact<0?m.spatial:max(m.spatial,m.contact-job.tolerance);
    out<<target.config->id<<','<<target.letter<<','<<job.stiffness<<','<<job.palm<<','
       <<job.tolerance<<','<<(frozen?"frozen":"retuned")<<','<<seed<<','<<m.worst<<','
       <<space<<','<<m.angular<<','<<m.strain<<','<<m.contact<<','
       <<(m.contactDigit?digits[m.contactDigit]:'-')<<','<<m.spatial<<','<<m.rule<<','
       <<digits[m.angleDigit]<<','<<m.minimum<<','<<digits[m.pairA]<<digits[m.pairB];
    for(int j=1;j<=4;j++)out<<','<<(pose.q[0][96]-pose.q[j][96]).length()-18;
    for(double x:command)out<<','<<x;
    for(auto& finger:pose.q){
        Point tipPosition=finger[96];
        out<<','<<tipPosition.x<<','<<tipPosition.y<<','<<tipPosition.z;
    }
    out<<',';
    for(char other='A';other<='Z';other++) {
        if(other=='J'||other=='Z'||other==target.letter)continue;
        if(assess(pose,other,job.tolerance).worst<=0)out<<other;
    }
    out<<'\n';
}

Records search(const Job& job) {
    ostringstream finalists,attempts;
    finalists<<setprecision(17);
    attempts<<setprecision(17);
    const Target& t=job.target;
    record(attempts,job,t.command,t.seed,true);
    for(int seed=101;seed<101+starts;seed++){
        auto command=optimize(*t.config,t.letter,seed,job.stiffness,job.palm,job.tolerance,finalists);
        record(attempts,job,command,seed,false);
    }
    return {finalists.str(),attempts.str()};
}

int main(){
    auto configs=readConfigs();
    auto targets=loadTargets(configs);
    ofstream signatures("r10_signatures.csv"),audit("r10_finalists.csv"),attempts("r10_attempts.csv");
    outputHeader(signatures);
    outputHeader(attempts);
    signatures<<setprecision(17);
    audit<<"config,letter,E,palm,tol_mm,seed,member,worst_mm_eq,spatial_mm,angle_rad,strain_margin\n";
    for(const Target& t:targets)for(double E:stiffnessGrid)for(double palm:palmGrid)
        record(signatures,{t,E,palm,.5},t.command,t.seed,true);
    signatures.flush();
    cerr<<"Finished 3900 frozen signature and rule evaluations\n";
    for(string id:{"B12","C08","D08","A07","C07"}){
        vector<Job> jobs;
        for(const auto& t:targets)if(t.config->id==id && (t.letter=='D'||t.letter=='O'))
            for(double E:stiffnessGrid)for(double palm:palmGrid)for(double tol:toleranceGrid)
                jobs.push_back({t,E,palm,tol});
        if(jobs.size()!=120)throw runtime_error("Expected 120 calibration cells");
        vector<Records> results(jobs.size());
        atomic<size_t> index(0);
        vector<thread> workers;
        for(int i=0;i<6;i++)workers.emplace_back([&](){
            for(;;){
                size_t k=index++;
                if(k>=jobs.size())break;
                results[k]=search(jobs[k]);
            }
        });
        for(auto& worker:workers)worker.join();
        for(auto& output:results){
            audit<<output.finalists;
            attempts<<output.attempts;
        }
        audit.flush();attempts.flush();
        if(!signatures||!audit||!attempts)throw runtime_error("Write error");
        cerr<<id<<" completed 120 independent cells, "<<jobs.size()*starts<<" searches\n";
    }
    return 0;
}
