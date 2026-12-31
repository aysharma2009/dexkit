// Direct numerical regression against local R08. R08 files are read only.
// Use namespacing for the old solver's globals.
#include <cmath>
#include <cstdio>
#include <random>
#include <algorithm>
#include <vector>
#include <thread>
#include <atomic>
#include <iostream>
#include <iomanip>
#include <sstream>
#include <fstream>
#include <array>
#include <string>
namespace reference {
#define main legacy_entry
#include "../R07/R08/dense.cpp"
#undef main
}
#define main sweep_entry
#include "r09.cpp"
#undef main

int main(){
    auto configs=readConfigs();
    std::ifstream commands("r09_commands.csv");
    std::string line;
    std::getline(commands,line);
    std::ofstream report("r09_regression.csv");
    report<<"config,letter,seed,cells,max_position_difference_mm,max_bend_difference_rad,max_strain_difference\n";
    int tested=0;
    while(std::getline(commands,line)){
        std::replace(line.begin(),line.end(),',',' ');
        std::istringstream fields(line);
        std::string id;
        int seed;
        char letter;
        fields>>id>>letter>>seed;
        if(id[0]!='A')continue;
        auto config=*std::find_if(configs.begin(),configs.end(),[&](const Config& c){return c.id==id;});
        Control u{};for(double &x:u)fields>>x;
        reference::U old;
        for(int j=0;j<12;j++)old.f[j]=u[reference::ids[j]];
        reference::route=2;
        double xyz=0,bend=0,strain=0;
        for(double E:{.52,.8,1.,1.25,1.92})for(double palm:{.7,1.,1.4}){
            auto r=reference::sim(old,6,E,palm,96);
            Pose<96> p; simulate(config,u,E,palm,p);
            strain=std::max(strain,std::abs(r.strain-p.strain));
            for(int j=0;j<5;j++){
                bend=std::max(bend,std::abs(r.bend[j]-p.bend[j]));
                for(int k=0;k<=96;k++){
                    auto q=r.q[j][k];
                    xyz=std::max(xyz,(p.q[j][k]-Point{q.x,q.y,q.z}).length());
                }
            }
        }
        report<<id<<','<<letter<<','<<seed<<",15,"<<std::setprecision(17)<<xyz<<','<<bend<<','<<strain<<'\n';
        if(xyz>1e-8||bend>1e-9||strain>1e-9)return 2;
        tested++;
    }
    std::cout<<"Primary commands checked: "<<tested<<std::endl;
    return tested==312?0:1;
}
