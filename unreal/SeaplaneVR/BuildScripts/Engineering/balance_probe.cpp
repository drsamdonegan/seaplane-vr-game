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

K::FVec3 Subtract(K::FVec3 A,K::FVec3 B){return {A.X-B.X,A.Y-B.Y,A.Z-B.Z};}
K::FVec3 Cross(K::FVec3 A,K::FVec3 B){return {A.Y*B.Z-A.Z*B.Y,A.Z*B.X-A.X*B.Z,A.X*B.Y-A.Y*B.X};}
K::FVec3 InverseInertia(K::FVec3 Torque)
{
    double M[3][4]{{LiveBodyInertiaRows[0].X,LiveBodyInertiaRows[0].Y,LiveBodyInertiaRows[0].Z,Torque.X},
        {LiveBodyInertiaRows[1].X,LiveBodyInertiaRows[1].Y,LiveBodyInertiaRows[1].Z,Torque.Y},
        {LiveBodyInertiaRows[2].X,LiveBodyInertiaRows[2].Y,LiveBodyInertiaRows[2].Z,Torque.Z}};
    for(int I=0;I<3;++I)
    {
        if(!(M[I][I]>0))throw std::runtime_error("non-positive native inertia pivot");
        const double Div=M[I][I];for(int J=I;J<4;++J)M[I][J]/=Div;
        for(int Row=0;Row<3;++Row)if(Row!=I)
        {const double Factor=M[Row][I];for(int J=I;J<4;++J)M[Row][J]-=Factor*M[I][J];}
    }
    const K::FVec3 A{M[0][3],M[1][3],M[2][3]};
    const double Values[3]{A.X,A.Y,A.Z},Want[3]{Torque.X,Torque.Y,Torque.Z};
    for(int I=0;I<3;++I)
    {const auto R=LiveBodyInertiaRows[I];if(std::abs(R.X*Values[0]+R.Y*Values[1]+R.Z*Values[2]-Want[I])>1e-7)throw std::runtime_error("full inertia inverse residual");}
    return A;
}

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
        std::ofstream Csv(Argv[1]);Csv<<std::setprecision(12);
        Csv<<"speed_mps,status,alpha_deg,throttle,rpm,thrust_n,power_w,elevator_normalized,elevator_deg,aileron_normalized,trim_available,force_residual_n,torque_residual_nm,neutral_pitch_accel_deg_s2,neutral_roll_accel_deg_s2,fuel_limited,rudder_normalized\n";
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
            const K::FVec3 AeroForce{Lift(Alpha)*std::sin(Alpha)-Drag(Alpha)*std::cos(Alpha),0,
                Lift(Alpha)*std::cos(Alpha)+Drag(Alpha)*std::sin(Alpha)};
            const auto AeroArm=Subtract(D.AeroMomentReferenceM,LiveComBodyM);
            const auto PropArm=Subtract(D.PropellerStationM,LiveComBodyM);
            const auto AeroMoment=Cross(AeroArm,AeroForce);
            const auto PropMoment=Cross(PropArm,{Plant.AppliedThrustN,0,0});
            const K::FVec3 Bias{AeroMoment.X+PropMoment.X+Plant.MountReactionNm,
                AeroMoment.Y+PropMoment.Y,AeroMoment.Z+PropMoment.Z};
            const double Deflection=D.MaxControlDeflectionDeg*Pi/180;
            const double Elevator=(-Bias.Y/(D.PitchTorqueSign*QS*D.WingChordM)-D.Cm0-D.CmAlpha*Alpha)/(D.CmDeltaE*Deflection);
            const double Aileron=-Bias.X/(D.RollTorqueSign*QS*D.WingSpanM*D.ClDeltaA*Deflection);
            const double WashPressure=D.RudderPropwashFraction*std::max(0.,Plant.AppliedThrustN)/(Pi*D.PropDiameterM*D.PropDiameterM*.25);
            const double Rudder=-Bias.Z/(D.YawTorqueSign*(Q+WashPressure)*D.WingAreaM2*D.WingSpanM*D.CnDeltaR*Deflection);
            if(std::abs(Elevator)>1 || std::abs(Aileron)>1 || std::abs(Rudder)>1)
            {Csv<<Speed<<",NO_LEVEL_CONTROL,"<<Alpha*180/Pi<<','<<Throttle<<','<<Plant.Rpm<<','<<Plant.AppliedThrustN<<','<<Plant.BrakePowerW<<','<<Elevator<<'\n';continue;}
            K::FCommand Command;Command.bEngine=true;Command.Throttle=float(Throttle);Command.Pitch=float(Elevator);Command.Roll=float(Aileron);Command.Yaw=float(Rudder);
            K::FWaterSnapshot Water;Water.Kind=K::EWaterKind::Disabled;
            K::FOutput Out,Neutral;
            if(!K::Evaluate(Rigid(Speed,Alpha),Command,Plant,D,Water,0,Dt,Out))throw std::runtime_error("production kernel evaluation failed");
            Command.Pitch=Command.Roll=Command.Yaw=0;
            if(!K::Evaluate(Rigid(Speed,Alpha),Command,Plant,D,Water,0,Dt,Neutral))throw std::runtime_error("neutral control evaluation failed");
            const double ForceResidual=std::sqrt(Out.ForceWorldN.X*Out.ForceWorldN.X+Out.ForceWorldN.Y*Out.ForceWorldN.Y+(Out.ForceWorldN.Z-Weight)*(Out.ForceWorldN.Z-Weight));
            const double TorqueResidual=std::sqrt(Out.TorqueWorldNm.X*Out.TorqueWorldNm.X+Out.TorqueWorldNm.Y*Out.TorqueWorldNm.Y+Out.TorqueWorldNm.Z*Out.TorqueWorldNm.Z);
            if(ForceResidual>.02 || TorqueResidual>.02)throw std::runtime_error("independent equilibrium disagrees with production kernel");
            const bool TrimAvailable=std::abs(Elevator)<=D.MaxPitchTrim;
            ++Balanced;if(!TrimAvailable)++TrimExcess;
            // Neutral torque expressed in physical body axes; Rotator pitch/roll
            // signs convert the acceleration back to player-visible directions.
            const double RollMoment=Neutral.TorqueWorldNm.X*std::cos(Alpha)+Neutral.TorqueWorldNm.Z*std::sin(Alpha);
            const K::FVec3 MomentBody{RollMoment,Neutral.TorqueWorldNm.Y,
                -Neutral.TorqueWorldNm.X*std::sin(Alpha)+Neutral.TorqueWorldNm.Z*std::cos(Alpha)};
            const auto Acceleration=InverseInertia(MomentBody);
            Csv<<Speed<<",BALANCED,"<<Alpha*180/Pi<<','<<Throttle<<','<<Plant.Rpm<<','<<Plant.AppliedThrustN<<','<<Plant.BrakePowerW<<','
                <<Elevator<<','<<Elevator*D.MaxControlDeflectionDeg<<','<<Aileron<<','<<int(TrimAvailable)<<','<<ForceResidual<<','<<TorqueResidual<<','
                <<D.PitchTorqueSign*Acceleration.Y*180/Pi<<','<<D.RollTorqueSign*Acceleration.X*180/Pi<<','<<int(Plant.bFuelLimited)<<','<<Rudder<<'\n';
        }
        std::cout<<"BALANCE_WORKSHEET_COMPLETE balanced="<<Balanced<<" exceeds_current_trim="<<TrimExcess<<" no_power="<<NoPower<<" no_attached_lift="<<NoLift<<" runtime_acceptance=false\n";
        return Balanced?0:1;
    }
    catch(const std::exception& E){std::cerr<<"BALANCE_WORKSHEET_ERROR "<<E.what()<<'\n';return 1;}
}
