from pathlib import Path
import json, shutil
ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/'unreal/SeaplaneVR/Source/SeaplaneVR'
def edit(rel, old, new):
    p=SRC/rel
    s=p.read_bytes().decode('utf-8')
    # Preserve the file's existing line endings, including mixed legacy files.
    old=old.replace('\n','\r\n') if '\r\n' in s and old.replace('\n','\r\n') in s else old
    new=new.replace('\n','\r\n') if '\r\n' in old else new
    assert s.count(old)==1,(rel,old[:100],s.count(old))
    p.write_bytes(s.replace(old,new).encode('utf-8'))
for rel in ['Public/Flight/SeaplanePowerplant.h','Private/Flight/SeaplanePowerplant.cpp']:
    shutil.copyfile(SRC/rel,ROOT/'gates/p3-powerplant/kernel-2'/('source-'+Path(rel).name))
shutil.copyfile(ROOT/'unreal/SeaplaneVR/BuildScripts/Engineering/powerplant_probe.cpp',ROOT/'gates/p3-powerplant/kernel-2/source-powerplant_probe.cpp')
fields='BrakePowerW IdleRpm WarningRpm FuelCutRpm LimitRpm ShaftInertiaKgm2 StarterTorqueNm FiringRpm PrimeSeconds CrankTimeoutSeconds MechanicalDragNm MechanicalDragNmPerRadps2 RootRadiusFraction RootChordM TipChordM PitchM LiftSlopePerRad LiftLimit Drag0 Drag90 RotationSense'.split()
struct='''// Version 1 is an uncalibrated fictional design; see docs/vr/POWERPLANT_IMPLEMENTATION.md.
// Diameter and rated RPM remain the existing aircraft-level fields.
USTRUCT(BlueprintType)
struct FSeaplanePowerplantDesign
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 Version = 1;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 BladeCount = 2;
'''
for f in fields: struct+=f'    UPROPERTY(EditAnywhere, BlueprintReadOnly) double {f} = 0;\n'
struct+='    FSeaplanePowerplantDesign()\n    {\n        const SeaplanePowerplant::FTuning D;\n'
for f in fields: struct+=f'        {f}=D.{f};\n'
struct+='    }\n    SeaplanePowerplant::FTuning ToPOD() const\n    {\n        SeaplanePowerplant::FTuning D;\n        D.BladeCount=static_cast<std::uint32_t>(BladeCount);\n'
for f in fields: struct+=f'        D.{f}={f};\n'
struct+='        return D;\n    }\n};\n\n'
edit('Public/Flight/SeaplaneAircraftDataAsset.h','#include "Engine/DataAsset.h"','#include "Engine/DataAsset.h"\n#include "Flight/SeaplanePowerplant.h"')
edit('Public/Flight/SeaplaneAircraftDataAsset.h','// Every number the aircraft\'s physics reads.',struct+'// Every number the aircraft\'s physics reads.')
edit('Public/Flight/SeaplaneAircraftDataAsset.h','    // ---- engine (Pass 0: thrust = throttle * Tmax * (1 - ThrustFalloff * V / VRef)) --------','''    // Solver-owned powerplant. The old thrust coefficients below are retained only
    // for the explicitly requested legacy immediate diagnostic, never production.
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Engine") FSeaplanePowerplantDesign PowerplantDesign;
    // Measured PropDisc centre, relative to the body origin (not the live COM).
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Engine") FVector PropellerStationM = FVector(-1.05,0,1.95);''')
edit('Public/Flight/SeaplaneFlightKernel.h','#include <type_traits>','#include <type_traits>\n#include "Flight/SeaplanePowerplant.h"')
edit('Public/Flight/SeaplaneFlightKernel.h','    FVec3 HullHalfExtentM;','    SeaplanePowerplant::FTuning Powerplant;\n    FVec3 PropellerStationM;\n    FVec3 HullHalfExtentM;')
edit('Public/Flight/SeaplaneFlightKernel.h','InvalidWater, InvalidTime, NonFiniteOutput','InvalidWater, InvalidTime, InvalidPowerplant, NonFiniteOutput')
edit('Public/Flight/SeaplaneFlightKernel.h','    FVec3 HydroForceWorldN, HydroTorqueWorldNm;','    FVec3 HydroForceWorldN, HydroTorqueWorldNm;\n    FVec3 PowerplantTorqueBodyNm;\n    SeaplanePowerplant::FOutput Powerplant;')
edit('Public/Flight/SeaplaneFlightKernel.h','SEAPLANE_FLIGHT_KERNEL_API bool Evaluate(const FRigidState&, const FCommand&,','''// Propeller-point axial velocity includes live COM offset and body rotation.
SEAPLANE_FLIGHT_KERNEL_API bool PropellerInflow(const FRigidState&, const FTuningSnapshot&, double& AxialMps) noexcept;
SEAPLANE_FLIGHT_KERNEL_API bool Evaluate(const FRigidState&, const FCommand&, const SeaplanePowerplant::FOutput&,''')
edit('Private/Flight/SeaplaneFlightSnapshots.cpp','    FTuningSnapshot Candidate{};','''    if (Data.PowerplantDesign.Version!=1)
    { Error=TEXT("Unsupported powerplant design version"); return false; }
    FTuningSnapshot Candidate{};
    Candidate.Powerplant=Data.PowerplantDesign.ToPOD();
    Candidate.Powerplant.DiameterM=Data.PropDiameterM;
    Candidate.Powerplant.RatedRpm=Data.PropRpmMax;
    Candidate.PropellerStationM={Data.PropellerStationM.X,Data.PropellerStationM.Y,Data.PropellerStationM.Z};''')
edit('Private/Flight/SeaplaneFlightKernel.cpp','    if (!Finite(D.HullHalfExtentM)', '    if (!SeaplanePowerplant::Validate(D.Powerplant) || !Finite(D.PropellerStationM)\n        || !Finite(D.HullHalfExtentM)')
edit('Private/Flight/SeaplaneFlightKernel.cpp','bool Evaluate(const FRigidState& S, const FCommand& In, const FTuningSnapshot& D,','''bool PropellerInflow(const FRigidState& S, const FTuningSnapshot& D, double& AxialMps) noexcept
{
    AxialMps=0;
    if (!ValidateRigidState(S) || !Finite(D.PropellerStationM)) return false;
    const auto R=S.RotationBodyToWorld;
    const auto Arm=Sub(D.PropellerStationM,InverseRotate(R,Sub(S.CenterOfMassWorldM,S.PositionWorldM)));
    AxialMps=Add(InverseRotate(R,S.LinearVelocityWorldMps),Cross(InverseRotate(R,S.AngularVelocityWorldRadps),Arm)).X;
    return std::isfinite(AxialMps);
}

bool Evaluate(const FRigidState& S, const FCommand& In, const SeaplanePowerplant::FOutput& P, const FTuningSnapshot& D,''')
edit('Private/Flight/SeaplaneFlightKernel.cpp','    Out.RigidState=S;','''    if (P.Status!=SeaplanePowerplant::EStatus::Ok || !std::isfinite(P.AppliedThrustN)
        || !std::isfinite(P.MountReactionNm) || !std::isfinite(P.AngularMomentumKgm2ps))
        return Fail(EStatus::InvalidPowerplant,Out);
    Out.Powerplant=P;
    Out.RigidState=S;''')
edit('Private/Flight/SeaplaneFlightKernel.cpp','''    float Thrust=0;
    if (In.bEngine)
    {
        const float Falloff=1.0f-D.ThrustFalloff*std::clamp(V/std::max(D.ThrustVRefMps,1.0f),0.0f,1.0f);
        Thrust=In.Throttle*D.ThrustMaxN*std::max(Falloff,0.1f);
    }''','    const float Thrust=static_cast<float>(P.AppliedThrustN);')
edit('Private/Flight/SeaplaneFlightKernel.cpp','    const FVec3 TorqueB{D.RollTorqueSign*MomentB.X,D.PitchTorqueSign*MomentB.Y,D.YawTorqueSign*MomentB.Z};','''    // Physical cross products use angular-vector axes directly. Aerodynamic
    // coefficient sign conversion applies only to MomentB, exactly once.
    const auto PropArm=Sub(D.PropellerStationM,InverseRotate(Rotation,Sub(S.CenterOfMassWorldM,S.PositionWorldM)));
    Out.PowerplantTorqueBodyNm=Sub(Add(Cross(PropArm,{P.AppliedThrustN,0,0}),{P.MountReactionNm,0,0}),
        Cross(Wb,{P.AngularMomentumKgm2ps,0,0}));
    const FVec3 TorqueB=Add({D.RollTorqueSign*MomentB.X,D.PitchTorqueSign*MomentB.Y,D.YawTorqueSign*MomentB.Z},
        Out.PowerplantTorqueBodyNm);''')
edit('Private/Flight/SeaplaneChaosAdapter.cpp','&& (bNewReset || !IsNeutral(Controls)))','&& (bNewReset || !IsNeutral(Controls) || PowerplantState.OmegaRadps>0))')
edit('Private/Flight/SeaplaneChaosAdapter.cpp','''        auto CandidateControls = ControlState;
        Kernel::FCommand AppliedControls;
        if (!Kernel::AdvanceControls(Controls, Tuning, Dt, CandidateControls, AppliedControls)
            || !Kernel::Evaluate(Body, AppliedControls, Tuning, Water, Time, Dt, Pending.Kernel)''','''        auto CandidateControls = ControlState;
        auto CandidatePowerplant = PowerplantState;
        SeaplanePowerplant::FOutput Powerplant;
        double AxialSpeed=0;
        Kernel::FCommand AppliedControls;
        // Neutral epochs cut fuel/start commands but preserve physical shaft
        // momentum. Only a fresh body generation initializes the rotor at rest.
        if (!Kernel::AdvanceControls(Controls, Tuning, Dt, CandidateControls, AppliedControls)
            || !Kernel::PropellerInflow(Body,Tuning,AxialSpeed)
            || !SeaplanePowerplant::Advance(Tuning.Powerplant,Tuning.AirDensity,AxialSpeed,
                AppliedControls.bEngine,AppliedControls.Throttle,Dt,CandidatePowerplant,Powerplant)
            || !Kernel::Evaluate(Body, AppliedControls, Powerplant, Tuning, Water, Time, Dt, Pending.Kernel)''')
edit('Private/Flight/SeaplaneChaosAdapter.cpp','        ControlState = CandidateControls;','        ControlState = CandidateControls;\n        PowerplantState = CandidatePowerplant;')
edit('Private/Flight/SeaplaneChaosAdapter.cpp','    Kernel::FControlState ControlState{};','    SeaplanePowerplant::FState PowerplantState{};\n    Kernel::FControlState ControlState{};')
edit('Public/Flight/SeaplaneFlightModelComponent.h','    UPROPERTY(BlueprintReadOnly, Category = "Flight") float ThrustN = 0.0f;','''    UPROPERTY(BlueprintReadOnly, Category = "Flight") float ThrustN = 0.0f;
    // Mode ordinals follow SeaplanePowerplant::EMode; this is completed solver data.
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Engine") int32 EngineMode = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Engine") double EngineRpm = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Engine") double PropellerPhaseRad = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Engine") double EngineTorqueNm = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Engine") double PropellerLoadNm = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Engine") double BrakePowerW = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Engine") double RotorEnergyJ = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Engine") bool bEngineOverspeed = false;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Engine") bool bEngineFuelLimited = false;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Engine") bool bEngineNonReverseStop = false;''')
edit('Public/Flight/SeaplaneFlightModelComponent.h','    bool IsLegacyImmediateDiagnostic() const { return bLegacyDiagnostic; }','''    bool IsLegacyImmediateDiagnostic() const { return bLegacyDiagnostic; }
    // Fail closed on missing/stalled physics. An off switch alone is not a stopped propeller.
    bool HasPropellerHazard() const
    {
        using Mode=SeaplanePowerplant::EMode;
        return !Telemetry.bCompletedPhysicsValid || Telemetry.bSawNonFinite
            || !FMath::IsFinite(Telemetry.EngineRpm) || Telemetry.EngineRpm>5
            || Telemetry.EngineMode==int32(Mode::Prime) || Telemetry.EngineMode==int32(Mode::Crank)
            || Telemetry.EngineMode==int32(Mode::Run);
    }''')
edit('Private/Flight/SeaplaneFlightRuntime.cpp','    Telemetry.ThrustN = K.ThrustN; Telemetry.LiftN = K.LiftN;','''    Telemetry.ThrustN = K.ThrustN; Telemetry.LiftN = K.LiftN;
    const auto& P=K.Powerplant;
    Telemetry.EngineMode=static_cast<int32>(P.Mode); Telemetry.EngineRpm=P.Rpm;
    Telemetry.PropellerPhaseRad=P.PhaseRad; Telemetry.EngineTorqueNm=P.EngineTorqueNm;
    Telemetry.PropellerLoadNm=P.AppliedAirTorqueNm; Telemetry.BrakePowerW=P.BrakePowerW;
    Telemetry.RotorEnergyJ=P.RotorEnergyJ; Telemetry.bEngineOverspeed=P.bOverspeedWarning;
    Telemetry.bEngineFuelLimited=P.bFuelLimited; Telemetry.bEngineNonReverseStop=P.bNonReverseStop;''')
edit('Private/Journey/SeaplaneJourneyAircraft.cpp','if (InputRouter->IsEngineRunning() || InputRouter->GetThrottle() > 0.001f)','if (InputRouter->IsEngineRunning() || InputRouter->GetThrottle() > 0.001f || FlightModel->HasPropellerHazard())')
edit('Private/Journey/SeaplaneJourneyAircraft.cpp','Stop engine and return throttle to zero before transition','Stop engine, return throttle to zero and wait for the propeller before transition')
edit('Private/Journey/SeaplaneJourneyAircraft.cpp','C.bEngineStopped=!InputRouter->IsEngineRunning();','C.bEngineStopped=!InputRouter->IsEngineRunning() && !FlightModel->HasPropellerHazard();')
edit('Private/Journey/VRExplorerCharacter.cpp','        &&CommandThrottle<=0.001f&&!bCommandEngine;','''        &&CommandThrottle<=0.001f&&!bCommandEngine
        &&Aircraft.IsValid()&&Aircraft->FlightModel&&!Aircraft->FlightModel->HasPropellerHazard();''')
edit('Private/Journey/RecoveryWorldSubsystem.cpp','&&FMath::Abs(T.ThrustN)<.001&&FMath::Abs(T.PitchTrim)<.0001&&!A->InputRouter->IsEngineRunning()','&&FMath::Abs(T.ThrustN)<.001&&FMath::Abs(T.PitchTrim)<.0001&&!A->InputRouter->IsEngineRunning()\n        &&!A->FlightModel->HasPropellerHazard()')
edit('Private/Journey/SeaplaneAircraftPresentationComponent.cpp','VisualRpm is a proxy; PropDisc hidden','completed solver RPM/phase; PropDisc hidden')
edit('Private/Journey/SeaplaneAircraftPresentationComponent.cpp','!T.bCompletedPhysicsValid || !T.bControlsReady || T.bSawNonFinite','!T.bCompletedPhysicsValid || T.bSawNonFinite')
edit('Private/Journey/SeaplaneAircraftPresentationComponent.cpp','''        T.AirspeedMps, D->MaxControlDeflectionDeg, D->PropRpmMax, D->ThrustMaxN, D->ThrustFalloff, D->ThrustVRefMps};''','        T.EngineRpm, T.PropellerPhaseRad, D->MaxControlDeflectionDeg};')
edit('Private/Journey/SeaplaneAircraftPresentationComponent.cpp','''    if (D->MaxControlDeflectionDeg < 0 || D->MaxControlDeflectionDeg > 90 || D->PropRpmMax < 0
        || D->ThrustMaxN <= 0 || D->ThrustVRefMps <= 0 || D->ThrustFalloff < 0 || D->ThrustFalloff > 1)''','''    if (D->MaxControlDeflectionDeg < 0 || D->MaxControlDeflectionDeg > 90 || T.EngineRpm<0
        || T.PropellerPhaseRad<0 || T.PropellerPhaseRad>=2*UE_DOUBLE_PI)''')
edit('Private/Journey/SeaplaneAircraftPresentationComponent.cpp','''    // Reconstruct consumed throttle from the current plant's completed thrust. This
    // is only a visual spool proxy; the plant has no shaft-speed/prop governor state.
    const double AvailableThrust = D->ThrustMaxN * FMath::Max(0.1,
        1.0 - D->ThrustFalloff * FMath::Clamp(double(T.AirspeedMps) / FMath::Max(double(D->ThrustVRefMps), 1.0), 0.0, 1.0));
    const double Fraction = FMath::Clamp(double(T.ThrustN) / AvailableThrust, 0.0, 1.0);
    const double TargetRpm = Input->IsEngineRunning()
        ? D->PropRpmMax * FMath::Lerp(VisualIdleFraction, 1.0, Fraction) : 0;
    SeaplanePresentationMath::AdvanceVisualRotor(TargetRpm, Dt,
        TargetRpm > VisualRpm ? VisualSpoolUpSeconds : VisualSpoolDownSeconds, VisualRpm, PropPhaseRad);''','''    // The visible hub consumes completed shaft motion, including startup/coast.
    VisualRpm=T.EngineRpm;
    PropPhaseRad=T.PropellerPhaseRad*D->PowerplantDesign.RotationSense;''')
print('Runtime integration source edits complete')
