#include "Flight/SeaplanePowerplant.h"
#include <algorithm>
#include <cmath>

namespace SeaplanePowerplant
{
namespace
{
constexpr double Pi=3.14159265358979323846;
constexpr double RpmToOmega=2*Pi/60;
constexpr int RadialSamples=8, InductionIterations=26;
bool Finite(double X) noexcept { return std::isfinite(X); }
bool Fail(EStatus Status,FOutput& Out) noexcept { Out={};Out.Status=Status;return false; }

FPropellerLoads BladeLoads(const FTuning& D,double Rho,double Axial,double Omega) noexcept
{
    FPropellerLoads Out;
    const double Radius=D.DiameterM/2, Root=Radius*D.RootRadiusFraction;
    const double Dr=(Radius-Root)/RadialSamples;
    for (int I=0;I<RadialSamples;++I)
    {
        const double U=(I+.5)/RadialSamples, R=Root+(I+.5)*Dr;
        const double Chord=D.RootChordM+(D.TipChordM-D.RootChordM)*U;
        const double Tangential=Omega*R, W=std::hypot(Tangential,Axial);
        const double Phi=std::atan2(Axial,Tangential);
        const double Alpha=std::atan2(D.PitchM,2*Pi*R)-Phi;
        // Smooth bounded attached/flat-plate approximation. The drag rise at
        // high incidence limits L/D; this is not a measured blade polar.
        const double Sin=std::sin(Alpha),Cos=std::cos(Alpha);
        const double Cl=D.LiftLimit*std::tanh(D.LiftSlopePerRad*Sin*Cos/D.LiftLimit);
        const double Cd=D.Drag0+D.Drag90*Sin*Sin;
        const double Q=.5*Rho*W*W*Chord*Dr*D.BladeCount;
        const double Lift=Q*Cl,Drag=Q*Cd;
        Out.ThrustN+=Lift*std::cos(Phi)-Drag*std::sin(Phi);
        Out.AirTorqueNm+=R*(Lift*std::sin(Phi)+Drag*std::cos(Phi));
        Out.ProfileDissipationW+=Drag*W;
    }
    return Out;
}

double Mechanical(const FTuning& D,double Omega) noexcept
{
    // Smooth bearing/compression resistance avoids injecting reverse rotation at
    // the stopped boundary. Negative aerodynamic torque can start windmilling.
    return (D.MechanicalDragNm+D.MechanicalDragNmPerRadps2*Omega*Omega)*std::tanh(Omega);
}
double FullBrakeTorque(const FTuning& D,double Omega) noexcept
{
    const double Rated=D.RatedRpm*RpmToOmega,R=Omega/Rated;
    return D.BrakePowerW/ Rated*(R<=1 ? 1.15-.15*R : 1/R);
}
double Drive(const FTuning& D,EMode Mode,double Throttle,double IdleFraction,double Omega) noexcept
{
    if (Mode==EMode::Crank)
        return D.StarterTorqueNm*std::max(0.,1-Omega/(1.5*D.FiringRpm*RpmToOmega));
    if (Mode!=EMode::Run) return 0;
    const double FuelLimit=std::clamp((D.FuelCutRpm-Omega/RpmToOmega)/(D.FuelCutRpm-D.WarningRpm),0.,1.);
    // Brake curve is net of running mechanical losses. Gross drive and the
    // separately dissipative mechanical term retain correct mount reaction.
    return (FullBrakeTorque(D,Omega)*(IdleFraction+(1-IdleFraction)*Throttle)+Mechanical(D,Omega))*FuelLimit;
}
}

bool Validate(const FTuning& D) noexcept
{
    const double Values[]{D.BrakePowerW,D.RatedRpm,D.IdleRpm,D.WarningRpm,D.FuelCutRpm,D.LimitRpm,
        D.ShaftInertiaKgm2,D.StarterTorqueNm,D.FiringRpm,D.PrimeSeconds,D.CrankTimeoutSeconds,
        D.MechanicalDragNm,D.MechanicalDragNmPerRadps2,D.DiameterM,D.RootRadiusFraction,
        D.RootChordM,D.TipChordM,D.PitchM,D.LiftSlopePerRad,D.LiftLimit,D.Drag0,D.Drag90,D.RotationSense};
    for (double V:Values) if (!Finite(V)) return false;
    return D.BrakePowerW>0 && D.RatedRpm>D.IdleRpm && D.IdleRpm>D.FiringRpm && D.FiringRpm>0
        && D.WarningRpm>D.RatedRpm && D.FuelCutRpm>D.WarningRpm && D.LimitRpm>D.FuelCutRpm && D.LimitRpm<=10000
        && D.ShaftInertiaKgm2>0 && D.StarterTorqueNm>0 && D.PrimeSeconds>=0 && D.CrankTimeoutSeconds>0
        && D.MechanicalDragNm>=0 && D.MechanicalDragNmPerRadps2>=0 && D.DiameterM>=.1 && D.DiameterM<=10
        && D.RootRadiusFraction>0 && D.RootRadiusFraction<1 && D.RootChordM>0 && D.TipChordM>0
        && D.PitchM>0 && D.LiftSlopePerRad>0 && D.LiftLimit>0 && D.Drag0>0 && D.Drag90>0
        && D.BladeCount>0 && D.BladeCount<=8 && std::abs(D.RotationSense)==1;
}

bool Propeller(const FTuning& D,double Rho,double V,double Omega,FPropellerLoads& Out) noexcept
{
    Out={};
    if (!Validate(D) || !Finite(Rho) || Rho<=0 || !Finite(V) || std::abs(V)>350
        || !Finite(Omega) || Omega<0 || Omega>D.LimitRpm*RpmToOmega) return false;
    const double Area=Pi*D.DiameterM*D.DiameterM/4;
    const auto At=[&](double Vi)
    {
        auto P=BladeLoads(D,Rho,V+Vi,Omega);P.InducedVelocityMps=Vi;
        P.MomentumResidualN=P.ThrustN-2*Rho*Area*Vi*std::abs(V+Vi);return P;
    };
    const auto Base=At(0);
    if (std::abs(Base.ThrustN)<1e-12) {Out=Base;return true;}
    const double Bound=std::abs(V)+Omega*D.DiameterM/2+1;
    double Lo=Base.ThrustN>0?0:-Bound,Hi=Base.ThrustN>0?Bound:0;
    if (At(Lo).MomentumResidualN<0 || At(Hi).MomentumResidualN>0) return false;
    for (int I=0;I<InductionIterations;++I)
    {
        const double Mid=(Lo+Hi)/2;
        if (At(Mid).MomentumResidualN>0) Lo=Mid;else Hi=Mid;
    }
    const auto P=At((Lo+Hi)/2);
    const double Scale=std::max(1.,Rho*Area*Bound*Bound);
    // Blade energy identity: shaft work minus axial disc work is profile loss.
    const double Balance=P.AirTorqueNm*Omega-P.ThrustN*(V+P.InducedVelocityMps)-P.ProfileDissipationW;
    if (!Finite(P.ThrustN) || !Finite(P.AirTorqueNm) || !Finite(P.ProfileDissipationW)
        || std::abs(P.MomentumResidualN)>Scale*1e-6 || std::abs(Balance)>std::max(1.,P.ProfileDissipationW)*1e-9) return false;
    Out=P;return true;
}

bool Advance(const FTuning& D,double Rho,double V,bool Start,double Throttle,double Dt,FState& State,FOutput& Out) noexcept
{
    Out={};
    if (!Validate(D) || !Finite(Throttle) || Throttle<0 || Throttle>1 || !Finite(Dt) || Dt<=0 || Dt>.05)
        return Fail(EStatus::InvalidInput,Out);
    if (State.Mode>EMode::Stop || !Finite(State.ModeSeconds) || State.ModeSeconds<0
        || !Finite(State.OmegaRadps) || State.OmegaRadps<0 || !Finite(State.PhaseRad)
        || State.PhaseRad<0 || State.PhaseRad>=2*Pi) return Fail(EStatus::InvalidState,Out);
    FState Next=State;
    const auto SetMode=[&](EMode Mode) {if (Next.Mode!=Mode) {Next.Mode=Mode;Next.ModeSeconds=0;}};
    if (!Start && Next.Mode!=EMode::Off) SetMode(EMode::Stop);
    if (Start && (Next.Mode==EMode::Off || Next.Mode==EMode::Stop)) SetMode(EMode::Prime);
    if (Next.Mode==EMode::Prime && Next.ModeSeconds>=D.PrimeSeconds) SetMode(EMode::Crank);
    if (Next.Mode==EMode::Crank && Next.OmegaRadps>=D.FiringRpm*RpmToOmega) SetMode(EMode::Run);
    if (Next.Mode==EMode::Crank && Next.ModeSeconds>=D.CrankTimeoutSeconds) return Fail(EStatus::StartTimeout,Out);
    if (Next.Mode==EMode::Run && Next.OmegaRadps<50*RpmToOmega) SetMode(EMode::Crank);
    FPropellerLoads Before,Idle;
    if (!Propeller(D,Rho,V,Next.OmegaRadps,Before) || !Propeller(D,Rho,0,D.IdleRpm*RpmToOmega,Idle))
        return Fail(EStatus::InductionFailure,Out);
    const double IdleFraction=Idle.AirTorqueNm/FullBrakeTorque(D,D.IdleRpm*RpmToOmega);
    if (!Finite(IdleFraction) || IdleFraction<0 || IdleFraction>=1) return Fail(EStatus::InvalidInput,Out);
    const double Q0=Drive(D,Next.Mode,Throttle,IdleFraction,Next.OmegaRadps),F0=Mechanical(D,Next.OmegaRadps);
    const double Predicted=std::max(0.,Next.OmegaRadps+(Q0-F0-Before.AirTorqueNm)*Dt/D.ShaftInertiaKgm2);
    if (Predicted>D.LimitRpm*RpmToOmega) return Fail(EStatus::Overspeed,Out);
    FPropellerLoads PredictedLoads;
    if (!Propeller(D,Rho,V,Predicted,PredictedLoads)) return Fail(EStatus::InductionFailure,Out);
    const double Q1=Drive(D,Next.Mode,Throttle,IdleFraction,Predicted),F1=Mechanical(D,Predicted);
    const double Q=(Q0+Q1)/2,AirQ=(Before.AirTorqueNm+PredictedLoads.AirTorqueNm)/2;
    double F=(F0+F1)/2;
    const double FreeOmega=Next.OmegaRadps+(Q-F-AirQ)*Dt/D.ShaftInertiaKgm2;
    const double Omega=std::max(0.,FreeOmega);
    // Explicit non-reversing crank stop: account for its reaction so rotor plus
    // mount angular momentum still balances. It is not an aircraft velocity clamp.
    if (FreeOmega<0) {F=Q-AirQ-D.ShaftInertiaKgm2*(Omega-Next.OmegaRadps)/Dt;Out.bNonReverseStop=true;}
    if (Omega>D.LimitRpm*RpmToOmega || !Finite(Omega)) return Fail(EStatus::Overspeed,Out);
    FPropellerLoads Final;
    if (!Propeller(D,Rho,V,Omega,Final)) return Fail(EStatus::InductionFailure,Out);
    Out.ShaftAccelerationRadps2=(Omega-State.OmegaRadps)/Dt;
    Next.PhaseRad=std::fmod(Next.PhaseRad+(State.OmegaRadps+Omega)*.5*Dt,2*Pi);
    Next.OmegaRadps=Omega;Next.ModeSeconds+=Dt;
    if (Next.Mode==EMode::Stop && Omega<1e-6) SetMode(EMode::Off);
    Out.Mode=Next.Mode;Out.Rpm=Omega/RpmToOmega;Out.PhaseRad=Next.PhaseRad;
    Out.EngineTorqueNm=Q;Out.MechanicalTorqueNm=F;Out.MountReactionNm=-(Q-F)*D.RotationSense;
    Out.AppliedThrustN=(Before.ThrustN+PredictedLoads.ThrustN)/2;Out.AppliedAirTorqueNm=AirQ;
    Out.AngularMomentumKgm2ps=D.ShaftInertiaKgm2*Omega*D.RotationSense;
    Out.BrakePowerW=(Q-F)*.5*(State.OmegaRadps+Omega);Out.RotorEnergyJ=.5*D.ShaftInertiaKgm2*Omega*Omega;
    Out.bOverspeedWarning=Out.Rpm>=D.WarningRpm;Out.bFuelLimited=Out.bOverspeedWarning;
    Out.Propeller=Final;State=Next;return true;
}
}
