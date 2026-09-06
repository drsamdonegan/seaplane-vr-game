#include "Flight/SeaplanePowerplant.h"
#include <cmath>
#include <fstream>
#include <iostream>
#include <limits>
#include <string>
namespace P=SeaplanePowerplant;
int main(int argc,char** argv)
{
    if(argc!=2)return 2;
    P::FTuning D;int Failures=0;int Checks=0;
    auto Check=[&](bool Good,const char* Name){++Checks;if(!Good){++Failures;std::cerr<<"FAIL "<<Name<<'\n';}};
    Check(P::Validate(D),"design validates");
    for(double V:{-30.,0.,10.,40.,80.,120.})for(double Rpm:{0.,100.,600.,1500.,1900.,2300.})
    {
        P::FPropellerLoads L;const double W=Rpm*2*3.141592653589793/60;
        Check(P::Propeller(D,1.225,V,W,L),"finite blade/momentum grid");
        Check(L.ProfileDissipationW>=0,"blade profile loss is dissipative");
        Check(std::abs(L.AirTorqueNm*W-L.ThrustN*(V+L.InducedVelocityMps)-L.ProfileDissipationW)<1e-6,"independent blade energy accounting");
        if(V==0&&Rpm>0)Check(L.ThrustN>0&&L.AirTorqueNm>0,"static rotor needs positive torque and wake power");
    }
    std::ofstream Csv(argv[1]);Csv<<"time_s,mode,rpm,throttle,thrust_n,air_torque_nm,mount_torque_nm,brake_power_w,energy_j\n";
    P::FState State;P::FOutput O;bool Modes[5]{};double Idle=0,Full=0,FirstStop=0;bool Good=true;
    for(int I=0;I<7920;++I)
    {
        const double T=I/180.,Throttle=T<12?0:T<27?1:0;const bool Start=T<32;
        if(!P::Advance(D,1.225,0,Start,Throttle,1./180,State,O)){Good=false;std::cerr<<"MODEL_FAULT t="<<T<<" status="<<int(O.Status)<<'\n';break;}
        Modes[int(O.Mode)]=true;
        if(I%18==0)Csv<<T<<','<<int(O.Mode)<<','<<O.Rpm<<','<<Throttle<<','<<O.Propeller.ThrustN<<','<<O.Propeller.AirTorqueNm<<','<<O.MountReactionNm<<','<<O.BrakePowerW<<','<<O.RotorEnergyJ<<'\n';
        if(I==2159)Idle=O.Rpm;if(I==4859)Full=O.Rpm;if(I==5760)FirstStop=O.Rpm;
        Check(O.BrakePowerW<=D.BrakePowerW*1.005,"brake power stays bounded");
        Check(std::abs(D.ShaftInertiaKgm2*O.ShaftAccelerationRadps2*D.RotationSense+O.MountReactionNm+O.AppliedAirTorqueNm*D.RotationSense)<1e-8,"rotor and mount conserve angular momentum");
    }
    Check(Good,"complete actual model schedule");
    Check(Modes[1]&&Modes[2]&&Modes[3]&&Modes[4],"prime crank run stop observed");
    Check(std::abs(Idle-D.IdleRpm)<10,"static idle settles at design idle");
    Check(Full>Idle+500&&Full<D.LimitRpm,"full power accelerates real shaft");
    Check(FirstStop>100,"ordinary switch off preserves coast energy");
    Check(O.Rpm<5,"static coast down approaches rest");
    P::FState Wind;P::FOutput W;
    for(int I=0;I<1800;++I)Check(P::Advance(D,1.225,50,false,0,1./180,Wind,W),"windmill advance");
    Check(W.Rpm>100&&W.Propeller.ThrustN<0,"off engine windmills with drag");
    P::FState Bad=State,Before=State;P::FOutput Invalid;
    Check(!P::Advance(D,1.225,0,true,std::numeric_limits<double>::quiet_NaN(),1./180,Bad,Invalid),"invalid input rejected");
    Check(Bad.OmegaRadps==Before.OmegaRadps&&Bad.PhaseRad==Before.PhaseRad&&Bad.Mode==Before.Mode,"invalid update is atomic");
    std::cout<<"checks="<<Checks<<" failures="<<Failures<<" idle_rpm="<<Idle<<" full_rpm="<<Full<<" first_stop_rpm="<<FirstStop<<" final_rpm="<<O.Rpm<<" windmill_rpm="<<W.Rpm<<'\n';
    return Failures?1:0;
}
