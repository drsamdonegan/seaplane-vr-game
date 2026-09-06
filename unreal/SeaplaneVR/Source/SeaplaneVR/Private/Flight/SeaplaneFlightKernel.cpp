#include "Flight/SeaplaneFlightKernel.h"

#include <algorithm>
#include <cmath>

namespace SeaplaneFlightKernel
{
namespace
{
constexpr float Pi = 3.14159265358979323846f;
constexpr float Small = 1.0e-4f;
FVec3 Add(FVec3 A, FVec3 B) noexcept { return {A.X+B.X, A.Y+B.Y, A.Z+B.Z}; }
FVec3 Sub(FVec3 A, FVec3 B) noexcept { return {A.X-B.X, A.Y-B.Y, A.Z-B.Z}; }
FVec3 Scale(FVec3 A, double K) noexcept { return {A.X*K, A.Y*K, A.Z*K}; }
double Dot(FVec3 A, FVec3 B) noexcept { return A.X*B.X+A.Y*B.Y+A.Z*B.Z; }
FVec3 Cross(FVec3 A, FVec3 B) noexcept
{
    return {A.Y*B.Z-A.Z*B.Y, A.Z*B.X-A.X*B.Z, A.X*B.Y-A.Y*B.X};
}
bool Finite(FVec3 V) noexcept { return std::isfinite(V.X) && std::isfinite(V.Y) && std::isfinite(V.Z); }
double Length(FVec3 V) noexcept { return std::sqrt(Dot(V,V)); }
bool Normalize(FVec3& V) noexcept
{
    const double Squared = Dot(V,V);
    if (Squared <= 1.0e-8) return false;
    V = Scale(V, 1.0/std::sqrt(Squared));
    return true;
}
FVec3 Rotate(FQuat Q, FVec3 V) noexcept
{
    const FVec3 Axis{Q.X,Q.Y,Q.Z};
    const FVec3 TwiceCross = Scale(Cross(Axis,V),2.0);
    return Add(Add(V,Scale(TwiceCross,Q.W)),Cross(Axis,TwiceCross));
}
FVec3 InverseRotate(FQuat Q, FVec3 V) noexcept { return Rotate({-Q.X,-Q.Y,-Q.Z,Q.W},V); }
float Radians(float Degrees) noexcept { return Degrees*(Pi/180.0f); }
float Degrees(float RadiansValue) noexcept { return RadiansValue*(180.0f/Pi); }
bool Fail(EStatus Status, FOutput& Out) noexcept { Out = {}; Out.Status = Status; return false; }
float PressureCoefficient(const FTuningSnapshot& D, float AngleDeg) noexcept
{
    if (AngleDeg <= 0.0f) return 0.0f;
    double PreviousAngle = 0, PreviousCoefficient = 0;
    for (std::uint32_t I=0; I<D.CurveCount; ++I)
    {
        const auto& Key = D.Curve[I];
        if (AngleDeg <= Key.AngleDeg && Key.AngleDeg > PreviousAngle)
        {
            const double Alpha = (AngleDeg-PreviousAngle)/(Key.AngleDeg-PreviousAngle);
            return static_cast<float>(PreviousCoefficient+Alpha*(Key.Coefficient-PreviousCoefficient));
        }
        PreviousAngle = Key.AngleDeg;
        PreviousCoefficient = Key.Coefficient;
    }
    return static_cast<float>(PreviousCoefficient);
}
bool FinitePanel(const FPanelOutput& P) noexcept
{
    const float Values[]{P.DepthM,P.Immersion,P.WettedAreaM2,P.BuoyancyN,P.NormalDampingN,
        P.PlaningLiftN,P.FormDragN,P.SkinDragN};
    for (const float V : Values) if (!std::isfinite(V)) return false;
    return Finite(P.PositionWorldM) && Finite(P.ArmWorldM) && Finite(P.RelativeVelocityWorldMps)
        && Finite(P.ForceWorldN) && Finite(P.TorqueWorldNm) && std::isfinite(P.PressureRelativePowerW);
}
}

bool ValidateRigidState(const FRigidState& S) noexcept
{
    const auto& Q=S.RotationBodyToWorld;
    const double Norm=Q.X*Q.X+Q.Y*Q.Y+Q.Z*Q.Z+Q.W*Q.W;
    return Finite(S.PositionWorldM) && Finite(S.CenterOfMassWorldM)
        && Finite(S.LinearVelocityWorldMps) && Finite(S.AngularVelocityWorldRadps)
        && std::isfinite(Norm) && std::abs(Norm-1.0) <= 1.0e-6;
}
bool ValidateCommand(const FCommand& C) noexcept
{
    return std::isfinite(C.Pitch) && std::abs(C.Pitch)<=1 && std::isfinite(C.Roll) && std::abs(C.Roll)<=1
        && std::isfinite(C.Yaw) && std::abs(C.Yaw)<=1 && std::isfinite(C.Throttle) && C.Throttle>=0 && C.Throttle<=1
        && std::isfinite(C.PitchTrimRate) && std::abs(C.PitchTrimRate)<=1;
}
bool AdvanceControls(const FCommand& In, const FTuningSnapshot& D, double Dt,
    FControlState& State, FCommand& Applied) noexcept
{
    Applied = {};
    if (!ValidateCommand(In) || !std::isfinite(Dt) || Dt<=0
        || !std::isfinite(D.MaxPitchTrim) || D.MaxPitchTrim<0 || D.MaxPitchTrim>1
        || !std::isfinite(D.PitchTrimPerSecond) || D.PitchTrimPerSecond<0 || D.PitchTrimPerSecond>1
        || !std::isfinite(State.PitchTrim) || std::abs(State.PitchTrim)>D.MaxPitchTrim) return false;
    const double Trim = std::clamp(State.PitchTrim + In.PitchTrimRate*D.PitchTrimPerSecond*Dt,
        -double(D.MaxPitchTrim), double(D.MaxPitchTrim));
    Applied = In;
    // Neutral stick gets the selected bias. Both full-stick endpoints retain full
    // authority, so opposite stick can always override an extreme trim setting.
    Applied.Pitch = static_cast<float>(In.Pitch + Trim*(1.0-std::abs(In.Pitch)));
    Applied.PitchTrimRate = 0;
    State.PitchTrim = Trim;
    return true;
}
bool ValidateTuning(const FTuningSnapshot& D) noexcept
{
    const float Values[]{
        D.MassKg,
        D.WingAreaM2,
        D.WingSpanM,
        D.WingChordM,
        D.AirDensity,
        D.CLAlphaPerRad,
        D.CLMax,
        D.CL0,
        D.CD0,
        D.InducedK,
        D.CYBeta,
        D.Cm0,
        D.CmAlpha,
        D.CmQ,
        D.CmDeltaE,
        D.ClBeta,
        D.ClP,
        D.ClDeltaA,
        D.CnBeta,
        D.CnR,
        D.CnDeltaR,
        D.PitchTorqueSign,
        D.RollTorqueSign,
        D.YawTorqueSign,
        D.ThrustMaxN,
        D.ThrustFalloff,
        D.ThrustVRefMps,
        D.PropRpmMax, D.PropDiameterM, D.RudderPropwashFraction,
        D.WaterDensity,
        D.PlaningWettingDepthM,
        D.PlaningSkinFrictionCd,
        D.WaterLateralDragMultiplier,
        D.WaterReferenceVolumeM3,
        D.ProbeDampingNsPerM,
        D.WaterLinearDragNsPerM,
        D.WaterQuadDragCdA,
        D.MaxProbeForceN,
        D.MaxControlDeflectionDeg, D.MaxPitchTrim, D.PitchTrimPerSecond,
    };
    for (const float V : Values) if (!std::isfinite(V)) return false;
    if (!ValidateBuoyancyGeometry(D.BuoyancyGeometry)
        || !SeaplanePowerplant::Validate(D.Powerplant) || !Finite(D.PropellerStationM) || !Finite(D.AeroMomentReferenceM)
        || !Finite(D.HullHalfExtentM) || D.HullHalfExtentM.X<=0 || D.HullHalfExtentM.Y<=0 || D.HullHalfExtentM.Z<=0
        || D.MassKg<=0 || D.WingAreaM2<=0 || D.WingSpanM<=0 || D.WingChordM<=0
        || D.AirDensity<=0 || D.CLAlphaPerRad<=0 || D.CLMax<=0 || D.CD0<0 || D.InducedK<0
        || D.CmQ>0 || D.ClP>0 || D.CnR>0
        || std::abs(D.PitchTorqueSign)!=1 || std::abs(D.RollTorqueSign)!=1 || std::abs(D.YawTorqueSign)!=1
        || D.ThrustMaxN<0 || D.ThrustFalloff<0 || D.ThrustFalloff>1 || D.ThrustVRefMps<=0 || D.PropRpmMax<0
        || D.PropDiameterM<0 || D.RudderPropwashFraction<0 || D.RudderPropwashFraction>1
        || (D.RudderPropwashFraction>0 && D.PropDiameterM<0.1f)
        || D.WaterDensity<=0 || D.PlaningWettingDepthM<=0 || D.PlaningSkinFrictionCd<0
        || D.WaterLateralDragMultiplier<0 || D.WaterReferenceVolumeM3<=0 || D.ProbeDampingNsPerM<0
        || D.WaterLinearDragNsPerM<0 || D.WaterQuadDragCdA<0 || D.MaxProbeForceN<=0
        || D.MaxControlDeflectionDeg<=0 || D.MaxControlDeflectionDeg>90
        || D.MaxPitchTrim<0 || D.MaxPitchTrim>1 || D.PitchTrimPerSecond<0 || D.PitchTrimPerSecond>1
        || D.PanelCount==0 || D.PanelCount>MaxPanels || D.CurveCount<2 || D.CurveCount>MaxCurveKeys) return false;
    for (std::uint32_t I=0; I<D.PanelCount; ++I)
    {
        const auto& P=D.Panels[I];
        if (!Finite(P.PlaningNormalBody) || std::abs(Dot(P.PlaningNormalBody,P.PlaningNormalBody)-1)>1e-6
            || std::abs(P.PlaningNormalBody.Y)>1e-8 || P.PlaningNormalBody.Z<=0
            || !Finite(P.OffsetM) || !std::isfinite(P.VolumeM3) || P.VolumeM3<0
            || !std::isfinite(P.HeightM) || P.HeightM<=0 || !std::isfinite(P.AreaM2) || P.AreaM2<0) return false;
    }
    if (D.Curve[0].AngleDeg!=0 || D.Curve[0].Coefficient!=0) return false;
    for (std::uint32_t I=0; I<D.CurveCount; ++I)
    {
        const auto& K=D.Curve[I];
        if (!std::isfinite(K.AngleDeg) || !std::isfinite(K.Coefficient) || K.AngleDeg<0 || K.Coefficient<0
            || (I && K.AngleDeg<=D.Curve[I-1].AngleDeg)) return false;
    }
    return true;
}
bool ValidateWater(const FWaterSnapshot& W) noexcept
{
    if (!std::isfinite(W.HeightM) || !std::isfinite(W.ReferenceTimeSeconds)
        || !Finite(W.NormalWorld) || !Finite(W.VelocityWorldMps)) return false;
    if (W.Kind==EWaterKind::Disabled) return true;
    return W.Kind==EWaterKind::Flat && std::abs(W.NormalWorld.X)<=1.0e-8
        && std::abs(W.NormalWorld.Y)<=1.0e-8 && std::abs(W.NormalWorld.Z-1.0)<=1.0e-8;
}

bool SampleWater(const FWaterSnapshot& W, const FVec3& PositionWorldM,
    double SimulationTimeSeconds, FWaterSample& Out) noexcept
{
    Out = {};
    if (!ValidateWater(W) || W.Kind!=EWaterKind::Flat || !Finite(PositionWorldM)
        || !std::isfinite(SimulationTimeSeconds)) return false;
    const double Height = W.HeightM+(SimulationTimeSeconds-W.ReferenceTimeSeconds)*W.VelocityWorldMps.Z;
    if (!std::isfinite(Height)) return false;
    Out.HeightM=Height; Out.NormalWorld=W.NormalWorld; Out.VelocityWorldMps=W.VelocityWorldMps;
    return true;
}

bool PropellerInflow(const FRigidState& S, const FTuningSnapshot& D, double& AxialMps) noexcept
{
    AxialMps=0;
    if (!ValidateRigidState(S) || !Finite(D.PropellerStationM)) return false;
    const auto R=S.RotationBodyToWorld;
    const auto Arm=Sub(D.PropellerStationM,InverseRotate(R,Sub(S.CenterOfMassWorldM,S.PositionWorldM)));
    AxialMps=Add(InverseRotate(R,S.LinearVelocityWorldMps),Cross(InverseRotate(R,S.AngularVelocityWorldRadps),Arm)).X;
    return std::isfinite(AxialMps);
}

bool Evaluate(const FRigidState& S, const FCommand& In, const SeaplanePowerplant::FOutput& Powerplant, const FTuningSnapshot& D,
    const FWaterSnapshot& Water, double SimulationTimeSeconds, double DeltaSeconds, FOutput& Out) noexcept
{
    Out = {};
    if (!ValidateRigidState(S)) return Fail(EStatus::InvalidRigidState,Out);
    if (!ValidateCommand(In)) return Fail(EStatus::InvalidCommand,Out);
    if (!ValidateTuning(D)) return Fail(EStatus::InvalidTuning,Out);
    if (!ValidateWater(Water)) return Fail(EStatus::InvalidWater,Out);
    if (!std::isfinite(SimulationTimeSeconds) || !std::isfinite(DeltaSeconds) || DeltaSeconds<=0)
        return Fail(EStatus::InvalidTime,Out);
    if (Powerplant.Status!=SeaplanePowerplant::EStatus::Ok || !std::isfinite(Powerplant.AppliedThrustN)
        || !std::isfinite(Powerplant.MountReactionNm) || !std::isfinite(Powerplant.AngularMomentumKgm2ps))
        return Fail(EStatus::InvalidPowerplant,Out);
    Out.Powerplant=Powerplant;
    Out.RigidState=S;
    Out.SimulationTimeSeconds=SimulationTimeSeconds;
    Out.DeltaSeconds=DeltaSeconds;
    const FQuat Rotation=S.RotationBodyToWorld;
    const FVec3 Vb=InverseRotate(Rotation,S.LinearVelocityWorldMps);
    const FVec3 Wb=InverseRotate(Rotation,S.AngularVelocityWorldRadps);
    const float V=static_cast<float>(Length(Vb));
    const float Q=0.5f*D.AirDensity*V*V;
    const float Alpha=V>0.5f ? static_cast<float>(std::atan2(-Vb.Z,std::max(Vb.X,0.1))) : 0.0f;
    const float Beta=V>0.5f ? static_cast<float>(std::atan2(Vb.Y,std::max(Vb.X,0.1))) : 0.0f;
    FVec3 ForceB{},MomentB{},AeroForceB{};
    const float Thrust=static_cast<float>(Powerplant.AppliedThrustN);
    ForceB=Add(ForceB,{Thrust,0,0});
    float Lift=0;
    if (V>0.5f)
    {
        const FVec3 Vhat=Scale(Vb,1.0/V);
        const float CL=std::clamp(D.CL0+D.CLAlphaPerRad*Alpha,-D.CLMax,D.CLMax);
        const float CD=D.CD0+D.InducedK*CL*CL;
        Lift=Q*D.WingAreaM2*CL;
        const float Drag=Q*D.WingAreaM2*CD;
        const float Side=Q*D.WingAreaM2*D.CYBeta*Beta;
        FVec3 LiftDir=Cross(Vhat,{0,1,0});
        if (!Normalize(LiftDir)) LiftDir={0,0,1};
        AeroForceB=Add(Sub(Scale(LiftDir,Lift),Scale(Vhat,Drag)),{0,Side,0});
        ForceB=Add(ForceB,AeroForceB);
        const float Sb=D.WingAreaM2*D.WingSpanM, Sc=D.WingAreaM2*D.WingChordM;
        const float RateScaleB=D.WingSpanM/(2.0f*V), RateScaleC=D.WingChordM/(2.0f*V);
        const float dE=In.Pitch*Radians(D.MaxControlDeflectionDeg);
        const float dA=In.Roll*Radians(D.MaxControlDeflectionDeg);
        const float dR=In.Yaw*Radians(D.MaxControlDeflectionDeg);
        const float p=static_cast<float>(D.RollTorqueSign*Wb.X);
        const float q=static_cast<float>(D.PitchTorqueSign*Wb.Y);
        const float r=static_cast<float>(D.YawTorqueSign*Wb.Z);
        MomentB.Y=Q*Sc*(D.Cm0+D.CmAlpha*Alpha+D.CmQ*q*RateScaleC+D.CmDeltaE*dE);
        MomentB.X=Q*Sb*(D.ClBeta*Beta+D.ClP*p*RateScaleB+D.ClDeltaA*dA);
        MomentB.Z=Q*Sb*(D.CnBeta*Beta+D.CnR*r*RateScaleB+D.CnDeltaR*dR);
    }
    // Actuator-disc far wake: delta dynamic pressure = thrust / disc area.
    // Apply only the covered rudder derivative, including at rest. The existing
    // free-stream weathercock/rate terms and all water forces remain unchanged.
    // This is an effective moment model, not a resolved slipstream/RPM simulation.
    if (Thrust>0 && D.RudderPropwashFraction>0)
    {
        const float DiscArea=0.25f*Pi*D.PropDiameterM*D.PropDiameterM;
        const float WashPressure=D.RudderPropwashFraction*Thrust/DiscArea;
        MomentB.Z+=WashPressure*D.WingAreaM2*D.WingSpanM*D.CnDeltaR
            *In.Yaw*Radians(D.MaxControlDeflectionDeg);
    }
    if (Water.Kind==EWaterKind::Flat)
    {
        const FVec3 Forward=Rotate(Rotation,{1,0,0});
        Out.PanelCount=D.PanelCount;
        for (std::uint32_t I=0; I<D.PanelCount; ++I)
        {
            const auto& Panel=D.Panels[I];
            auto& P=Out.Panels[I];
            P.PositionWorldM=Add(S.PositionWorldM,Rotate(Rotation,Panel.OffsetM));
            FWaterSample Surface;
            if (!SampleWater(Water,P.PositionWorldM,SimulationTimeSeconds,Surface))
                return Fail(EStatus::InvalidWater,Out);
            P.ArmWorldM=Sub(P.PositionWorldM,S.CenterOfMassWorldM);
            P.DepthM=static_cast<float>(Surface.HeightM-P.PositionWorldM.Z);
            const FVec3 PointVelocity=Add(S.LinearVelocityWorldMps,Cross(S.AngularVelocityWorldRadps,P.ArmWorldM));
            P.RelativeVelocityWorldMps=Sub(PointVelocity,Surface.VelocityWorldMps);
            if (P.DepthM<=0) continue;
            P.bWet=true; ++Out.WetProbes;
            P.Immersion=std::clamp(P.DepthM/std::max(Panel.HeightM,0.01f),0.0f,1.0f);
            const float Contact=std::clamp(P.DepthM/std::max(D.PlaningWettingDepthM,0.01f),0.0f,1.0f);
            const float VolumeScale=Panel.VolumeM3/std::max(D.WaterReferenceVolumeM3,0.01f);
            Out.MaxImmersion=std::max(Out.MaxImmersion,P.Immersion);
            const FVec3 RelVel=P.RelativeVelocityWorldMps;
            const float LegacyBuoyancy=D.WaterDensity*9.81f*Panel.VolumeM3*P.Immersion;
            P.BuoyancyN=D.BuoyancyGeometry.Version==1 ? 0 : LegacyBuoyancy;
            P.NormalDampingN=static_cast<float>(-D.ProbeDampingNsPerM*VolumeScale*Contact*Dot(RelVel,Surface.NormalWorld));
            // Retain the existing bounded damping contribution, but give closed
            // geometry sole ownership of hydrostatic displacement and its arm.
            const float NormalForce=std::max(0.0f,LegacyBuoyancy+P.NormalDampingN)
                -(D.BuoyancyGeometry.Version==1 ? LegacyBuoyancy : 0.0f);
            FVec3 Force=Scale(Surface.NormalWorld,NormalForce);
            const FVec3 Horizontal=Sub(RelVel,Scale(Surface.NormalWorld,Dot(RelVel,Surface.NormalWorld)));
            const float Speed=static_cast<float>(Length(Horizontal));
            if (Speed>Small)
            {
                P.FormDragN=VolumeScale*P.Immersion*(D.WaterLinearDragNsPerM*Speed
                    +0.5f*D.WaterDensity*D.WaterQuadDragCdA*Speed*Speed);
                Force=Sub(Force,Scale(Horizontal,P.FormDragN/Speed));
            }
            const auto NormalB=Panel.PlaningNormalBody;
            const FVec3 BottomNormal=Rotate(Rotation,NormalB);
            // Cross(body right, normal) is the forward tangent of a longitudinal
            // strip. Default (0,0,1) preserves the historical flat-panel basis.
            const FVec3 BottomTangent=Rotate(Rotation,{NormalB.Z,0,-NormalB.X});
            const float ForwardSpeed=static_cast<float>(Dot(RelVel,BottomTangent));
            const float IncomingSpeed=static_cast<float>(-Dot(RelVel,BottomNormal));
            P.WettedAreaM2=std::max(Panel.AreaM2,0.0f)*Contact;
            if (Panel.bPlaning && ForwardSpeed>0 && IncomingSpeed>0 && Dot(BottomNormal,Surface.NormalWorld)>0)
            {
                const float Incidence=Degrees(std::atan2(IncomingSpeed,ForwardSpeed));
                const float Pressure=0.5f*D.WaterDensity*ForwardSpeed*ForwardSpeed*P.WettedAreaM2*PressureCoefficient(D,Incidence);
                Force=Add(Force,Scale(BottomNormal,Pressure));
                P.PlaningLiftN=static_cast<float>(Pressure*Dot(BottomNormal,Surface.NormalWorld));
                P.PressureRelativePowerW=Pressure*Dot(BottomNormal,RelVel);
            }
            if (Speed>Small)
            {
                P.SkinDragN=0.5f*D.WaterDensity*D.PlaningSkinFrictionCd*P.WettedAreaM2*Speed*Speed;
                Force=Sub(Force,Scale(Horizontal,P.SkinDragN/Speed));
            }
            FVec3 Longitudinal=Sub(Forward,Scale(Surface.NormalWorld,Dot(Forward,Surface.NormalWorld)));
            if (Normalize(Longitudinal))
            {
                const FVec3 Lateral=Sub(Horizontal,Scale(Longitudinal,Dot(Horizontal,Longitudinal)));
                Force=Sub(Force,Scale(Lateral,D.WaterLinearDragNsPerM*VolumeScale*P.Immersion
                    *std::max(0.0f,D.WaterLateralDragMultiplier-1.0f)));
            }
            const double Magnitude=Length(Force);
            if (Magnitude>D.MaxProbeForceN)
            {
                P.bClamped=true; ++Out.ClampedPanels;
                Force=Scale(Force,D.MaxProbeForceN/Magnitude);
            }
            P.ForceWorldN=Force;
            P.TorqueWorldNm=Cross(P.ArmWorldM,Force);
            Out.HydroForceWorldN=Add(Out.HydroForceWorldN,Force);
            Out.HydroTorqueWorldNm=Add(Out.HydroTorqueWorldNm,P.TorqueWorldNm);
            Out.BuoyancyN+=P.BuoyancyN;
            Out.PlaningLiftN+=P.PlaningLiftN;
            // Preserve the original two additions to this float accumulator.
            Out.WaterFormAndSkinDragN+=P.FormDragN;
            Out.WaterFormAndSkinDragN+=P.SkinDragN;
            if (D.BuoyancyGeometry.Version==0) Out.DisplacedVolumeM3+=Panel.VolumeM3*P.Immersion;
            Out.WettedAreaM2+=P.WettedAreaM2;
        }
        if (D.BuoyancyGeometry.Version==1)
        {
            FWaterSample Surface; FBuoyancyVolume Displaced;
            if (!SampleWater(Water,S.PositionWorldM,SimulationTimeSeconds,Surface)) return Fail(EStatus::InvalidWater,Out);
            if (!SubmergedBuoyancyVolume(S,D.BuoyancyGeometry,Surface.HeightM,Displaced)) return Fail(EStatus::NonFiniteOutput,Out);
            const FVec3 Force=Scale(Surface.NormalWorld,D.WaterDensity*9.81*Displaced.VolumeM3);
            const FVec3 Arm=Add(Sub(S.PositionWorldM,S.CenterOfMassWorldM),Displaced.CenterRelativeWorldM);
            Out.HydroForceWorldN=Add(Out.HydroForceWorldN,Force);
            Out.HydroTorqueWorldNm=Add(Out.HydroTorqueWorldNm,Cross(Arm,Force));
            Out.BuoyancyN=static_cast<float>(D.WaterDensity*9.81*Displaced.VolumeM3);
            Out.DisplacedVolumeM3=static_cast<float>(Displaced.VolumeM3);
            // A submerged boundary between sparse dynamic probes must not report
            // dry flight. One volume contact is the fallback when all probes dry.
            if (Displaced.VolumeM3>1e-9 && Out.WetProbes==0) Out.WetProbes=1;
        }
    }
    // Physical cross products use angular-vector axes directly. Aerodynamic
    // coefficient sign conversion applies only to MomentB, exactly once.
    const auto PropArm=Sub(D.PropellerStationM,InverseRotate(Rotation,Sub(S.CenterOfMassWorldM,S.PositionWorldM)));
    Out.PowerplantTorqueBodyNm=Sub(Add(Cross(PropArm,{Powerplant.AppliedThrustN,0,0}),{Powerplant.MountReactionNm,0,0}),
        Cross(Wb,{Powerplant.AngularMomentumKgm2ps,0,0}));
    const FVec3 TorqueB=Add({D.RollTorqueSign*MomentB.X,D.PitchTorqueSign*MomentB.Y,D.YawTorqueSign*MomentB.Z},
        Add(Out.PowerplantTorqueBodyNm,
            Cross(Sub(D.AeroMomentReferenceM,InverseRotate(Rotation,Sub(S.CenterOfMassWorldM,S.PositionWorldM))),AeroForceB)));
    Out.ForceWorldN=Add(Rotate(Rotation,ForceB),Out.HydroForceWorldN);
    Out.TorqueWorldNm=Add(Rotate(Rotation,TorqueB),Out.HydroTorqueWorldNm);
    Out.AirspeedMps=V; Out.AlphaRad=Alpha; Out.BetaRad=Beta; Out.ThrustN=Thrust; Out.LiftN=Lift;
    const float Values[]{Out.AirspeedMps,Out.AlphaRad,Out.BetaRad,Out.ThrustN,Out.LiftN,Out.BuoyancyN,
        Out.PlaningLiftN,Out.WaterFormAndSkinDragN,Out.DisplacedVolumeM3,Out.WettedAreaM2,Out.MaxImmersion};
    for (const float Value : Values) if (!std::isfinite(Value)) return Fail(EStatus::NonFiniteOutput,Out);
    for (std::uint32_t I=0; I<Out.PanelCount; ++I)
        if (!FinitePanel(Out.Panels[I])) return Fail(EStatus::NonFiniteOutput,Out);
    if (!Finite(Out.ForceWorldN) || !Finite(Out.TorqueWorldNm)
        || !Finite(Out.HydroForceWorldN) || !Finite(Out.HydroTorqueWorldNm)) return Fail(EStatus::NonFiniteOutput,Out);
    return true;
}
}
