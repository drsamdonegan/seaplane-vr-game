#pragma once
#include "Flight/SeaplanePowerplant.h"
#include "Flight/SeaplaneFlightKernel.h"
#include "Flight/SeaplaneFlightSnapshots.h"
#include "Flight/SeaplaneAircraftDataAsset.h"
#include "Misc/AutomationTest.h"
#include <limits>

// Called by FlightComponent: equations, signs and command semantics complement
// its native component/solver checks. No rendered flight or calibration claim.
inline bool TestSeaplanePowerplant(FAutomationTestBase& Test)
{
    namespace Plant=SeaplanePowerplant;
    constexpr double Pi=3.14159265358979323846;
    const Plant::FTuning D;
    bool bLoads=true, bEnergy=true;
    for(double V : {-30.,0.,10.,40.,80.,120.})
        for(double Rpm : {0.,100.,600.,1500.,1900.,2300.})
        {
            Plant::FPropellerLoads P;
            const double Omega=Rpm*2*Pi/60;
            bLoads &= Plant::Propeller(D,1.225,V,Omega,P);
            const double Shaft=P.AirTorqueNm*Omega,Axial=P.ThrustN*(V+P.InducedVelocityMps);
            bEnergy &= FMath::IsFinite(Shaft) && P.ProfileDissipationW>=0
                && FMath::Abs(Shaft-Axial-P.ProfileDissipationW)<1e-6;
        }
    Test.TestTrue(TEXT("Propeller loads solve startup, forward and adverse inflow grid"),bLoads);
    Test.TestTrue(TEXT("Independent shaft minus disc work equals dissipated profile work"),bEnergy);
    bool bSchedules=true,bMomentum=true,bPower=true;
    double EndRpm[3]{}; int Index=0;
    for(int Hz : {60,90,180})
    {
        Plant::FState S; Plant::FOutput O;
        bool Seen[5]{};
        double IdleRpm=0,FullRpm=0,FirstStopRpm=0;
        for(int I=0;I<44*Hz;++I)
        {
            const double T=double(I)/Hz;
            if(!Plant::Advance(D,1.225,0,T<32,T>=12&&T<27?1:0,1./Hz,S,O))
            { bSchedules=false;break; }
            Seen[int(O.Mode)]=true;
            bMomentum &= FMath::Abs(D.ShaftInertiaKgm2*O.ShaftAccelerationRadps2*D.RotationSense
                +O.MountReactionNm+O.AppliedAirTorqueNm*D.RotationSense)<1e-7;
            bPower &= O.BrakePowerW<=D.BrakePowerW*1.005 && !O.bFuelLimited;
            if(I==12*Hz-1) IdleRpm=O.Rpm;
            if(I==27*Hz-1) FullRpm=O.Rpm;
            if(I==32*Hz) FirstStopRpm=O.Rpm;
        }
        EndRpm[Index++]=O.Rpm;
        bSchedules &= Seen[int(Plant::EMode::Prime)] && Seen[int(Plant::EMode::Crank)]
            && Seen[int(Plant::EMode::Run)] && Seen[int(Plant::EMode::Stop)]
            && FMath::Abs(IdleRpm-D.IdleRpm)<10 && FullRpm>1800 && FullRpm<D.WarningRpm
            && FirstStopRpm>100 && O.Rpm<5;
        Test.AddInfo(FString::Printf(TEXT("POWERPLANT_SCHEDULE hz=%d idle_rpm=%.6f full_rpm=%.6f first_stop_rpm=%.6f end_rpm=%.6f"),
            Hz,IdleRpm,FullRpm,FirstStopRpm,O.Rpm));
    }
    Test.TestTrue(TEXT("Three integration rates traverse real startup, idle, full power and coast"),bSchedules);
    Test.TestTrue(TEXT("Rotor plus mount angular momentum balances applied air torque every step"),bMomentum);
    Test.TestTrue(TEXT("Normal static run respects brake-power ceiling without fuel limiting"),bPower);
    Test.TestTrue(TEXT("Coast endpoint converges across solver intervals"),FMath::Abs(EndRpm[0]-EndRpm[2])<.1);
    Plant::FState Windmill;Plant::FOutput P;
    bool bWindmill=true;
    for(int I=0;I<1800;++I) bWindmill &= Plant::Advance(D,1.225,50,false,0,1./180,Windmill,P);
    Test.TestTrue(TEXT("Engine-off airflow windmills the shaft and produces drag"),bWindmill&&P.Rpm>100&&P.AppliedThrustN<0&&P.EngineTorqueNm==0);
    const auto Before=Windmill;
    Test.TestFalse(TEXT("Nonfinite throttle fails atomically"),Plant::Advance(D,1.225,50,true,
        std::numeric_limits<double>::quiet_NaN(),.01,Windmill,P));
    Test.TestTrue(TEXT("Rejected update preserves shaft state and explicit status"),
        Windmill.OmegaRadps==Before.OmegaRadps&&Windmill.PhaseRad==Before.PhaseRad
        &&P.Status==Plant::EStatus::InvalidInput);
    auto Bad=D;Bad.ShaftInertiaKgm2=0;
    Test.TestFalse(TEXT("Nonphysical shaft inertia is rejected"),Plant::Validate(Bad));
    namespace K=SeaplaneFlightKernel;
    K::FTuningSnapshot T;FString Error;
    if(!Test.TestTrue(TEXT("Versioned reflected powerplant reaches immutable POD"),
        SeaplaneFlightSnapshots::CopyTuningOnGameThread(*GetDefault<USeaplaneAircraftDataAsset>(),T,Error)
        &&T.Powerplant.BrakePowerW==450000&&T.Powerplant.RotationSense==-1)) return false;
    K::FRigidState R;R.CenterOfMassWorldM={.1,-.2,.3};R.AngularVelocityWorldRadps={1,2,3};
    double Axial=0;
    Test.TestTrue(TEXT("Prop inflow includes actual COM arm and angular velocity"),
        K::PropellerInflow(R,T,Axial)&&FMath::Abs(Axial-2.7)<1e-12);
    K::FWaterSnapshot W;W.Kind=K::EWaterKind::Disabled;
    P={};P.AppliedThrustN=1000;P.MountReactionNm=80;P.AngularMomentumKgm2ps=-10;
    K::FOutput Force;
    Test.TestTrue(TEXT("Physical thrust arm, shaft reaction and gyro use angular-vector signs once"),
        K::Evaluate(R,{},P,T,W,0,.01,Force)
        &&FMath::Abs(Force.TorqueWorldNm.X-80)<1e-9
        &&FMath::Abs(Force.TorqueWorldNm.Y-1680)<1e-9
        &&FMath::Abs(Force.TorqueWorldNm.Z+220)<1e-9);
    P.Status=Plant::EStatus::Overspeed;
    Test.TestFalse(TEXT("Faulted powerplant cannot submit an aircraft wrench"),K::Evaluate(R,{},P,T,W,0,.01,Force));
    Test.TestTrue(TEXT("Failed force evaluation has explicit status and zero wrench"),
        Force.Status==K::EStatus::InvalidPowerplant&&Force.ForceWorldN.X==0&&Force.TorqueWorldNm.Y==0);
    return !Test.HasAnyErrors();
}
