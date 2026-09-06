#include "Flight/SeaplaneFlightModelComponent.h"
#include "Flight/SeaplaneAircraftBodyComponent.h"
#include "Flight/SeaplaneAircraftDataAsset.h"
#include "Flight/SeaplaneFlightSnapshots.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Components/PrimitiveComponent.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Physics/Experimental/PhysScene_Chaos.h"
#include "PhysicsEngine/PhysicsSettings.h"
#include "PBDRigidsSolver.h"
#include "Water/WaterSurfaceSubsystem.h"
#include "Water/SeaplaneHydrodynamicsComponent.h"

DEFINE_LOG_CATEGORY_STATIC(LogSeaplaneRuntime, Log, All);
using namespace SeaplanePhysicsBridge;
namespace Kernel = SeaplaneFlightKernel;
namespace
{
constexpr double CommandLifetimeSeconds = 0.20;
bool CopyFlatWater(UWaterSurfaceSubsystem* Water, Kernel::FWaterSnapshot& Out, FString& Error)
{
    if (!Water) { Error = TEXT("Missing water subsystem"); return false; }
    SeaplaneWaterWaves::FWaterWaveSnapshot Snapshot;
    if (!Water->BuildPhysicsSnapshot(Snapshot, Error)) return false;
    for (uint32 I = 0; I < Snapshot.WaveCount; ++I)
        if (Snapshot.Waves[I].AmplitudeM != 0)
        { Error = TEXT("This integration supports explicit flat water only; wave activation is pending"); return false; }
    Out = {}; Out.Kind = Kernel::EWaterKind::Flat; Out.HeightM = Snapshot.SeaLevelM;
    return Kernel::ValidateWater(Out);
}
}

void FSeaplaneFlightPostPhysicsTick::ExecuteTick(float, ELevelTick, ENamedThreads::Type, const FGraphEventRef&)
{ if (Target) Target->PublishAfterPhysics(); }
FString FSeaplaneFlightPostPhysicsTick::DiagnosticMessage() { return TEXT("SeaplaneFlight.PostPhysics"); }

void USeaplaneFlightModelComponent::RegisterComponentTickFunctions(bool bRegister)
{
    Super::RegisterComponentTickFunctions(bRegister);
    if (bRegister && GetOwner())
    {
        PostPhysicsTick.Target = this;
        PostPhysicsTick.SetTickFunctionEnable(true);
        PostPhysicsTick.RegisterTickFunction(GetOwner()->GetLevel());
    }
    else PostPhysicsTick.UnRegisterTickFunction();
}
void USeaplaneFlightModelComponent::AddPresentationPrerequisite(AActor* Consumer)
{
    if (Consumer) Consumer->PrimaryActorTick.AddPrerequisite(this, PostPhysicsTick);
}
void USeaplaneFlightModelComponent::OnUnregister()
{
    ensure(RetirePhysics());
    // A component re-registration must Configure again before it can own a body.
    // Otherwise its removed pre-TermBody hook could be missing on the new run.
    bActivationFailed = true;
    if (auto* Managed = Cast<USeaplaneAircraftBodyComponent>(Body))
    {
        Managed->BeforePhysicsStateDestroy.Remove(BodyDestroyHandle);
        Managed->MassPropertiesChanged.Remove(MassChangedHandle);
    }
    Super::OnUnregister();
}
void USeaplaneFlightModelComponent::OnWorldTearDown(UWorld* World)
{
    if (World == GetWorld()) { bEnding = true; ensure(RetirePhysics()); }
}
void USeaplaneFlightModelComponent::OnApplicationDeactivated()
{ bSuspended = true; RequestNeutralReset(); }
void USeaplaneFlightModelComponent::OnApplicationReactivated()
{ bSuspended = false; RequestNeutralReset(); }
void USeaplaneFlightModelComponent::RequestNeutralReset()
{
    check(IsInGameThread());
    CancelPendingMooring(TEXT("Neutral reset cancelled the mooring request"));
    NeutralizeRouter();
    bResetRequested = true; Telemetry.bControlsReady = false;
    if (Body && Body->IsSimulatingPhysics()) Body->WakeAllRigidBodies();
}
bool USeaplaneFlightModelComponent::RetirePhysics()
{
    check(IsInGameThread());
    CancelPendingMooring(TEXT("Physics retirement cancelled the mooring request"));
    if (!Adapter) return true;
    FPhysScene* Scene = GetWorld() ? GetWorld()->GetPhysicsScene() : nullptr;
    FSeaplaneRetirementTicket Ticket;
    if (!Scene || !Adapter->BeginRetirement_External(*Scene, Ticket) || !Ticket.CanReleaseBody()) return false;
    NeutralizeRouter();
    Retirements.Add(MoveTemp(Ticket));
    Adapter.Reset();
    Telemetry.bCompletedPhysicsValid = false; Telemetry.bControlsReady = false;
    CompletedStep = {}; LatestStep = {};
    bResetRequested = true; bResetPublished = bResumePublished = false;
    UE_LOG(LogSeaplaneRuntime, Display, TEXT("FLIGHT_BODY_DETACHED generation=%llu pending_retirements=%d"), BodyGeneration, Retirements.Num());
    return true;
}
bool USeaplaneFlightModelComponent::RegisterSolverPath()
{
    if (Adapter || !Body || !Data || bEnding || bActivationFailed) return false;
    FBodyInstance* BI = Body->GetBodyInstance();
    FPhysScene* Scene = GetWorld() ? GetWorld()->GetPhysicsScene() : nullptr;
    // A disabled diagnostic body remains disabled; never silently enable simulation.
    if (!BI || !BI->IsInstanceSimulatingPhysics() || !BI->ActorHandle || !Scene) return false;
    Kernel::FTuningSnapshot Tuning;
    Kernel::FWaterSnapshot WaterSnapshot;
    FString Error;
    Water = GetWorld()->GetSubsystem<UWaterSurfaceSubsystem>();
    const auto* Settings = GetDefault<UPhysicsSettings>();
    const auto* Managed = Cast<USeaplaneAircraftBodyComponent>(Body);
    if (!Settings->bSubstepping || Settings->bTickPhysicsAsync || Settings->bSubsteppingAsync
        || Settings->MaxSubstepDeltaTime <= 0 || Settings->MaxSubsteps <= 0 || Settings->MaxSubsteps > 16
        || !Managed || !Managed->VerifyMassProperties(Data->MassKg, Error)
        || !SeaplaneFlightSnapshots::CopyTuningOnGameThread(*Data, Tuning, Error)
        || !CopyFlatWater(Water, WaterSnapshot, Error)
        || !FMath::IsNearlyEqual(static_cast<double>(Body->GetMass()), static_cast<double>(Tuning.MassKg), 0.01))
    {
        UE_LOG(LogSeaplaneRuntime, Error, TEXT("FLIGHT_ACTIVATION_REFUSED %s (requires synchronous physics and matching body mass)"), *Error);
        bActivationFailed = true; return false;
    }
    auto Candidate = MakeUnique<FSeaplaneChaosAdapter>();
    if (!Candidate->Register_External(*Scene, BI->ActorHandle, ++BodyGeneration, Tuning, WaterSnapshot,
        Settings->MaxSubstepDeltaTime, 0.25))
    {
        UE_LOG(LogSeaplaneRuntime, Error, TEXT("FLIGHT_ACTIVATION_REFUSED solver/body registration"));
        bActivationFailed = true; return false;
    }
    Adapter = MoveTemp(Candidate);
    FrozenSeaLevelM = WaterSnapshot.HeightM;
    RunOriginSeconds = Scene->GetSolver()->GetSolverTime();
    InputSequence = 0; InputEpoch = 0; ResetAckFrame = 0;
    bResetRequested = true; bResetPublished = bResumePublished = false;
    LatestStep = {}; CompletedStep = {};
    UE_LOG(LogSeaplaneRuntime, Display, TEXT("FLIGHT_SOLVER_REGISTERED generation=%llu origin_s=%.9f water=flat mass_kg=%.3f"),
        BodyGeneration, RunOriginSeconds, Tuning.MassKg);
    return true;
}
void USeaplaneFlightModelComponent::TickSolverPath()
{
    check(IsInGameThread());
    ++ExternalFrame;
    Retirements.RemoveAll([](const FSeaplaneRetirementTicket& Ticket) { return Ticket.IsRetired(); });
    if (bEnding || bActivationFailed) return;
    if (!Adapter && !RegisterSolverPath()) return;
    FPhysScene* Scene = GetWorld()->GetPhysicsScene();
    if (!Body->IsSimulatingPhysics()) { ensure(RetirePhysics()); return; }
    Kernel::FWaterSnapshot CurrentWater; FString Error;
    if (!CopyFlatWater(Water, CurrentWater, Error) || CurrentWater.HeightM != FrozenSeaLevelM)
    {
        UE_LOG(LogSeaplaneRuntime, Error, TEXT("FLIGHT_SNAPSHOT_CHANGED requires retirement/reconfiguration: %s"), *Error);
        bActivationFailed = true; ensure(RetirePhysics()); return;
    }
    AdvanceMooringBeforePhysics();
    if (!Adapter || bActivationFailed || bEnding) return;
    FCommandPacket Packet;
    Packet.BodyGeneration = BodyGeneration;
    Packet.SampleSimulationTimeSeconds = Scene->GetSolver()->GetSolverTime();
    Packet.ValidUntilSimulationTimeSeconds = Packet.SampleSimulationTimeSeconds + CommandLifetimeSeconds;
    if (bResetRequested)
    {
        ++InputEpoch; bResetRequested = false; bResetPublished = true; bResumePublished = false;
        ResetAckFrame = 0;
        Packet.Kind = ECommandKind::Reset;
        if (HasPendingMooringTransition())
        {
            check(Mooring.Phase == EMooringPhase::AwaitAck && Mooring.Token.Epoch == InputEpoch);
            Packet.TransitionKind = Mooring.Token.Kind;
            Packet.TransitionSequence = Mooring.Token.Sequence;
        }
        Body->WakeAllRigidBodies();
    }
    else if (!bResumePublished)
    {
        if (bSuspended || !ResetAckFrame || ExternalFrame <= ResetAckFrame) return;
        if (HasPendingMooringTransition() && Mooring.Phase != EMooringPhase::AwaitObservation) return;
        // Re-arm only through an explicitly neutral packet after the completed ack.
        // Stale controls are discarded at the reset boundary, never replayed.
        Packet.Kind = ECommandKind::ResumeNeutral;
        bResumePublished = true;
        Body->WakeAllRigidBodies();
    }
    else
    {
        Packet.Kind = ECommandKind::Continuous;
        if (!bSuspended && !HasPendingMooringTransition() && Input)
        {
            Packet.Controls.Pitch = Input->GetPitch(); Packet.Controls.Roll = Input->GetRoll();
            Packet.Controls.Yaw = Input->GetYaw(); Packet.Controls.Throttle = Input->GetThrottle();
            Packet.Controls.bEngine = Input->IsEngineRunning();
            Packet.Controls.PitchTrimRate = Input->GetPitchTrimRate();
        }
        if (!IsNeutral(Packet.Controls)) Body->WakeAllRigidBodies();
    }
    Packet.Epoch = InputEpoch; Packet.Sequence = ++InputSequence;
    if (!Adapter->Publish_External(Packet, ExternalFrame))
    {
        UE_LOG(LogSeaplaneRuntime, Error, TEXT("FLIGHT_PUBLICATION_REJECTED generation=%llu epoch=%llu sequence=%llu"),
            BodyGeneration, InputEpoch, InputSequence);
        bActivationFailed = true; ensure(RetirePhysics());
    }
}
bool USeaplaneFlightModelComponent::HasPropellerHazard() const
{
    check(IsInGameThread());
    using Mode=SeaplanePowerplant::EMode;
    const auto* Scene=GetWorld()?GetWorld()->GetPhysicsScene():nullptr;
    // A retained zero-RPM record cannot authorize access after physics advanced
    // without publication. A paused solver may retain its exact completed state.
    return !Scene || !Scene->GetSolver() || !Telemetry.bCompletedPhysicsValid || Telemetry.bSawNonFinite
        || !FMath::IsFinite(Telemetry.CompletedSimulationTimeSeconds)
        || FMath::Abs(Scene->GetSolver()->GetSolverTime()-Telemetry.CompletedSimulationTimeSeconds)>1e-5
        || !FMath::IsFinite(Telemetry.EngineRpm) || Telemetry.EngineRpm<0 || Telemetry.EngineRpm>5
        || Telemetry.EngineMode<int32(Mode::Off) || Telemetry.EngineMode>int32(Mode::Stop)
        || Telemetry.EngineMode==int32(Mode::Prime) || Telemetry.EngineMode==int32(Mode::Crank)
        || Telemetry.EngineMode==int32(Mode::Run);
}

void USeaplaneFlightModelComponent::PublishAfterPhysics()
{
    check(IsInGameThread());
    if (bLegacyDiagnostic || !Adapter || !Body || bEnding) return;
    FStepOutput Step;
    if (!Adapter->ReadAfterPhysics_External(ExternalFrame, Step)) return; // pause holds the last completed state
    const auto* Scene = GetWorld()->GetPhysicsScene();
    const double Completed = Step.SimulationTimeSeconds + Step.DeltaSeconds;
    const bool bComplete = Scene && Step.bPostIntegrateObserved && Step.BodyGeneration == BodyGeneration
        && Step.Epoch == InputEpoch && Step.CallbackSequence > LatestStep.CallbackSequence
        && FMath::IsFinite(Completed) && FMath::Abs(Scene->GetSolver()->GetSolverTime() - Completed) < 1e-5;
    Telemetry.bCompletedPhysicsValid = bComplete && Step.Faults == 0;
    Telemetry.bControlsReady = Telemetry.bCompletedPhysicsValid && !Step.bWaitingForResume && !bSuspended;
    if (!Telemetry.bCompletedPhysicsValid)
    {
        UE_LOG(LogSeaplaneRuntime, Error, TEXT("FLIGHT_COMPLETION_REJECTED complete=%d faults=%u generation=%llu epoch=%llu callback=%llu powerplant_status=%u"),
            bComplete, Step.Faults, Step.BodyGeneration, Step.Epoch, Step.CallbackSequence, uint32(Step.PowerplantStatus));
        bActivationFailed = true; ensure(RetirePhysics()); return;
    }
    LatestStep = Step;
    if (Step.bWaitingForResume && Step.ResetAckSequence && !ResetAckFrame) ResetAckFrame = ExternalFrame;
    CompletedStep = {Step.BodyGeneration, Step.Epoch, Step.CallbackSequence, Step.CallbackSequence,
        Step.SimulationTimeSeconds, Step.DeltaSeconds, Step.Faults, Step.bPostIntegrateObserved, true};
    // This is the contact-solved GT body state, after EndPhysics pulled the proxy.
    // Kernel.RigidState remains the separate pre-integration force sample.
    const FTransform Pose = Body->GetComponentTransform();
    const FRotator Rotation = Pose.Rotator();
    const auto& K = Step.Kernel;
    Telemetry.CompletedBodyWorld = Pose;
    Telemetry.VelocityWorldMps = Body->GetPhysicsLinearVelocity() * 0.01;
    Telemetry.AngularVelocityWorldRadps = Body->GetPhysicsAngularVelocityInRadians();
    Telemetry.CompletedSimulationTimeSeconds = Completed;
    Telemetry.LastPhysicsDeltaSeconds = Step.DeltaSeconds;
    Telemetry.AirspeedMps = Telemetry.VelocityWorldMps.Size();
    Telemetry.AltitudeM = Body->GetCenterOfMass().Z * 0.01;
    Telemetry.PitchDeg = Rotation.Pitch; Telemetry.RollDeg = Rotation.Roll; Telemetry.HeadingDeg = Rotation.Yaw;
    const FVector Vb = Pose.InverseTransformVectorNoScale(Telemetry.VelocityWorldMps);
    Telemetry.AlphaDeg = Vb.Size() > 0.5 ? FMath::RadiansToDegrees(FMath::Atan2(-Vb.Z, FMath::Max(Vb.X, 0.1))) : 0;
    Telemetry.BetaDeg = Vb.Size() > 0.5 ? FMath::RadiansToDegrees(FMath::Atan2(Vb.Y, FMath::Max(Vb.X, 0.1))) : 0;
    Telemetry.ThrustN = K.ThrustN; Telemetry.LiftN = K.LiftN;
    const auto& P=K.Powerplant;
    Telemetry.EngineMode=static_cast<int32>(P.Mode); Telemetry.EngineRpm=P.Rpm;
    Telemetry.PropellerPhaseRad=P.PhaseRad; Telemetry.EngineTorqueNm=P.EngineTorqueNm;
    Telemetry.PropellerLoadNm=P.AppliedAirTorqueNm; Telemetry.BrakePowerW=P.BrakePowerW;
    Telemetry.RotorEnergyJ=P.RotorEnergyJ; Telemetry.bEngineOverspeed=P.bOverspeedWarning;
    Telemetry.bEngineFuelLimited=P.bFuelLimited; Telemetry.bEngineNonReverseStop=P.bNonReverseStop;
    Telemetry.PitchTrim = Step.PitchTrim; Telemetry.EffectivePitch = Step.EffectivePitch;
    Telemetry.BuoyancyN = K.BuoyancyN; Telemetry.PlaningLiftN = K.PlaningLiftN;
    Telemetry.WaterFormAndSkinDragN = K.WaterFormAndSkinDragN;
    Telemetry.DisplacedVolumeM3 = K.DisplacedVolumeM3; Telemetry.WettedAreaM2 = K.WettedAreaM2;
    Telemetry.ClampedWaterPanels = K.ClampedPanels; Telemetry.WetProbes = K.WetProbes;
    Telemetry.Substeps = static_cast<int32>(Step.CallbackSequence);
    Telemetry.bSleeping = !Body->IsAnyRigidBodyAwake();
    if (Hydro) Hydro->LastWetProbes = Telemetry.WetProbes;
    ObserveMooringAfterPhysics();
}
