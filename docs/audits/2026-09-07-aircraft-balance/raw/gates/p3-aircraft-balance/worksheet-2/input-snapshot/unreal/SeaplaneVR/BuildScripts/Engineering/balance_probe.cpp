// Engineering equilibrium worksheet using the production kernel/powerplant.
// No aircraft state integrator or gameplay acceptance is substituted here.
#include "Flight/SeaplaneFlightKernel.h"
#include "balance_inputs.h"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
namespace K=SeaplaneFlightKernel;
namespace P=SeaplanePowerplant;
constexpr double Pi=3.14159265358979323846;
constexpr double Dt=1./180;

P::FOutput Steady(const K::FTuningSnapshot& D,double Axial,double Throttle)
{
    auto At=[&](double Rpm)
    {
        P::FState S;S.Mode=P::EMode::Run;S.ModeSeconds=20;S.OmegaRadps=Rpm*2*Pi/60;
        P::FOutput Out;
        if(!P::Advance(D.Powerplant,D.AirDensity,Axial,true,Throttle,Dt,S,Out))throw std::runtime_error("steady shaft evaluation fault");
        return Out;
    };
    double Lo=50.01,Hi=D.Powerplant.FuelCutRpm;
    if(At(Lo).ShaftAccelerationRadps2<0 || At(Hi).ShaftAccelerationRadps2>0)throw std::runtime_error("no bracketed shaft equilibrium");
    for(int I=0;I<56;++I)
    {
        const double Mid=(Lo+Hi)/2;
        if(At(Mid).ShaftAccelerationRadps2>0)Lo=Mid;else Hi=Mid;
    }
    auto Out=At((Lo+Hi)/2);
    if(std::abs(Out.ShaftAccelerationRadps2)>1e-7)throw std::runtime_error("shaft residual");
    return Out;
}

K::FRigidState Rigid(double Speed,double Alpha)
{
    K::FRigidState S;
    S.RotationBodyToWorld={0,-std::sin(Alpha/2),0,std::cos(Alpha/2)};
    S.LinearVelocityWorldMps={Speed,0,0};
    // Preserve the measured COM arm, rotated with the body into this test basis.
    S.CenterOfMassWorldM={LiveComBodyM.X*std::cos(Alpha)-LiveComBodyM.Z*std::sin(Alpha),
        LiveComBodyM.Y,-LiveComBodyM.X*std::sin(-Alpha)+LiveComBodyM.Z*std::cos(Alpha)};
    return S;
}

int main(int Argc,char** Argv)
{
    if(Argc!=2)return 2;
    try
    {
        const auto D=MeasuredTuning();
        if(!K::ValidateTuning(D))throw std::runtime_error("invalid measured tuning");
        if(std::abs(LiveMassKg-D.MassKg)>.01)throw std::runtime_error("live/design mass differs");
        // Current symmetric box identity is an audit, not an aircraft design.
        const auto H=D.HullHalfExtentM;
        const K::FVec3 Box{LiveMassKg*(H.Y*H.Y+H.Z*H.Z)/3,LiveMassKg*(H.X*H.X+H.Z*H.Z)/3,LiveMassKg*(H.X*H.X+H.Y*H.Y)/3};
        if(std::abs(Box.X-LiveInertiaKgm2.X)>.01 || std::abs(Box.Y-LiveInertiaKgm2.Y)>.01 || std::abs(Box.Z-LiveInertiaKgm2.Z)>.01)
            throw std::runtime_error("live inertia is not the current documented uniform-box baseline");
        std::ofstream Csv(Argv[1]);Csv<<std::setprecision(12);
        Csv<<"speed_mps,status,alpha_deg,throttle,rpm,thrust_n,power_w,elevator_normalized,elevator_deg,aileron_normalized,trim_available,force_residual_n,torque_residual_nm,neutral_pitch_accel_deg_s2,neutral_roll_accel_deg_s2,fuel_limited\n";
        int Balanced=0,TrimExcess=0,NoPower=0,NoLift=0;
        for(double Speed:{28.,30.,32.,35.,40.,45.,50.,55.,60.,70.,75.,80.,85.,90.,95.,100.})
        {
            const double Q=.5*D.AirDensity*Speed*Speed,QS=Q*D.WingAreaM2,Weight=LiveMassKg*9.81;
            // Independent wind-axis force identities. In straight level flight,
            // T cos(alpha)=drag and lift+T sin(alpha)=weight.
            auto Lift=[&](double Alpha){return QS*(D.CL0+D.CLAlphaPerRad*Alpha);};
            auto Drag=[&](double Alpha){const double CL=D.CL0+D.CLAlphaPerRad*Alpha;return QS*(D.CD0+D.InducedK*CL*CL);};
            auto Vertical=[&](double Alpha){return Lift(Alpha)+Drag(Alpha)*std::tan(Alpha)-Weight;};
            double Lo=-.08,Hi=(D.CLMax-D.CL0)/D.CLAlphaPerRad;
            if(Vertical(Lo)>0 || Vertical(Hi)<0)
            {Csv<<Speed<<",NO_ATTACHED_LEVEL_LIFT\n";++NoLift;continue;}
            for(int I=0;I<56;++I){double A=(Lo+Hi)/2;if(Vertical(A)>0)Hi=A;else Lo=A;}
            const double Alpha=(Lo+Hi)/2,RequiredThrust=Drag(Alpha)/std::cos(Alpha),Axial=Speed*std::cos(Alpha);
            auto Low=Steady(D,Axial,0),High=Steady(D,Axial,1);
            if(Low.AppliedThrustN>RequiredThrust || High.AppliedThrustN<RequiredThrust)
            {Csv<<Speed<<",NO_LEVEL_POWER,"<<Alpha*180/Pi<<",,,,,,,,,,,,"<<int(High.bFuelLimited)<<'\n';++NoPower;continue;}
            Lo=0;Hi=1;
            for(int I=0;I<40;++I){const double T=(Lo+Hi)/2;if(Steady(D,Axial,T).AppliedThrustN>RequiredThrust)Hi=T;else Lo=T;}
            const double Throttle=(Lo+Hi)/2;const auto Plant=Steady(D,Axial,Throttle);
            const double Elevator=((D.PropellerStationM.Z-LiveComBodyM.Z)*Plant.AppliedThrustN/(QS*D.WingChordM)-D.Cm0-D.CmAlpha*Alpha)
                /(D.CmDeltaE*D.MaxControlDeflectionDeg*Pi/180);
            const double Aileron=Plant.MountReactionNm/(QS*D.WingSpanM*D.ClDeltaA*D.MaxControlDeflectionDeg*Pi/180);
            if(std::abs(Elevator)>1 || std::abs(Aileron)>1)
            {Csv<<Speed<<",NO_LEVEL_CONTROL,"<<Alpha*180/Pi<<','<<Throttle<<','<<Plant.Rpm<<','<<Plant.AppliedThrustN<<','<<Plant.BrakePowerW<<','<<Elevator<<'\n';continue;}
            K::FCommand Command;Command.bEngine=true;Command.Throttle=float(Throttle);Command.Pitch=float(Elevator);Command.Roll=float(Aileron);
            K::FWaterSnapshot Water;Water.Kind=K::EWaterKind::Disabled;
            K::FOutput Out,Neutral;
            if(!K::Evaluate(Rigid(Speed,Alpha),Command,Plant,D,Water,0,Dt,Out))throw std::runtime_error("production kernel evaluation failed");
            Command.Pitch=Command.Roll=0;
            if(!K::Evaluate(Rigid(Speed,Alpha),Command,Plant,D,Water,0,Dt,Neutral))throw std::runtime_error("neutral control evaluation failed");
            const double ForceResidual=std::hypot(Out.ForceWorldN.X,Out.ForceWorldN.Z-Weight);
            const double TorqueResidual=std::sqrt(Out.TorqueWorldNm.X*Out.TorqueWorldNm.X+Out.TorqueWorldNm.Y*Out.TorqueWorldNm.Y+Out.TorqueWorldNm.Z*Out.TorqueWorldNm.Z);
            if(ForceResidual>.02 || TorqueResidual>.02)throw std::runtime_error("independent equilibrium disagrees with production kernel");
            const bool TrimAvailable=std::abs(Elevator)<=D.MaxPitchTrim;
            ++Balanced;if(!TrimAvailable)++TrimExcess;
            // Neutral torque expressed in physical body axes; Rotator pitch/roll
            // signs convert the acceleration back to player-visible directions.
            const double RollMoment=Neutral.TorqueWorldNm.X*std::cos(Alpha)+Neutral.TorqueWorldNm.Z*std::sin(Alpha);
            Csv<<Speed<<",BALANCED,"<<Alpha*180/Pi<<','<<Throttle<<','<<Plant.Rpm<<','<<Plant.AppliedThrustN<<','<<Plant.BrakePowerW<<','
                <<Elevator<<','<<Elevator*D.MaxControlDeflectionDeg<<','<<Aileron<<','<<int(TrimAvailable)<<','<<ForceResidual<<','<<TorqueResidual<<','
                <<D.PitchTorqueSign*Neutral.TorqueWorldNm.Y/LiveInertiaKgm2.Y*180/Pi<<','<<D.RollTorqueSign*RollMoment/LiveInertiaKgm2.X*180/Pi<<','<<int(Plant.bFuelLimited)<<'\n';
        }
        std::cout<<"BALANCE_WORKSHEET_COMPLETE balanced="<<Balanced<<" exceeds_current_trim="<<TrimExcess<<" no_power="<<NoPower<<" no_attached_lift="<<NoLift<<" runtime_acceptance=false\n";
        return Balanced?0:1;
    }
    catch(const std::exception& E){std::cerr<<"BALANCE_WORKSHEET_ERROR "<<E.what()<<'\n';return 1;}
}
