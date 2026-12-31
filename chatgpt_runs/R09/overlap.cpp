// Check whether the chosen pose satisfies other letter rules at the same time.
#define main sweep_entry
#include "r09.cpp"
#undef main
int main() {
    auto configs=readConfigs();
    ifstream commands("r09_commands.csv");
    ofstream report("r09_overlap.csv");
    string line;
    getline(commands,line);
    report<<"config,pose,seed,strict_pass,other_static_tests_passed,other_count\n";
    while(getline(commands,line)){
        replace(line.begin(),line.end(),',',' ');
        istringstream fields(line);
        string id;
        int seed;
        char letter;
        fields>>id>>letter>>seed;
        auto config=find_if(configs.begin(),configs.end(),[&](const Config& c){return c.id==id;});
        if(config==configs.end())return 2;
        Control u{};
        for(double &x:u)fields>>x;
        Pose<96> p;
        simulate(*config,u,1,1,p);
        string other;
        for(char label='A';label<='Z';label++){
            if(label!=letter && label!='J' && label!='Z' && assess(p,label).worst<=0)other+=label;
        }
        report<<id<<','<<letter<<','<<seed<<','<<(assess(p,letter).worst<=0?"PASS":"FAIL")
              <<','<<other<<','<<other.size()<<'\n';
    }
    return 0;
}
