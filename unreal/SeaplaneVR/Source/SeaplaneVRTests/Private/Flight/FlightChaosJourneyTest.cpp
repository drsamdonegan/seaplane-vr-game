#if WITH_DEV_AUTOMATION_TESTS

#include "FlightChaosJourneyWorld.h"
#include "FlightChaosJourneyPilot.h"
#include "Components/BoxComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Flight/SeaplaneAircraft.h"
#include "Flight/SeaplaneAircraftBodyComponent.h"
#include "Flight/SeaplaneFlightModelComponent.h"
#include "Flight/SeaplaneScriptedPilot.h"
#include "GameFramework/WorldSettings.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformProcess.h"
#include "HAL/PlatformTime.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/AutomationTest.h"
#include "Misc/CommandLine.h"
#include "Misc/EngineVersion.h"
#include "Misc/FileHelper.h"
#include "Misc/Guid.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "PhysicsEngine/PhysicsSettings.h"
#include "PhysicsEngine/PhysicsObjectExternalInterface.h"
#include "Physics/Experimental/PhysScene_Chaos.h"
#include "Chaos/ShapeInstance.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "UObject/UnrealType.h"
#include "Water/WaterSurfaceSubsystem.h"

namespace
{
namespace Pilot = SeaplaneChaosJourneyPilot;
constexpr double ClimbDeadline = 60.0, LandingDeadline = 170.0;
constexpr double StartupWallTimeout = 30.0, StaleWallTimeout = 5.0, RunWallTimeout = 600.0;
constexpr float TargetSpeed = 40.0f, TargetAltitude = 100.0f, FloorAltitude = -3.0f;
constexpr TCHAR JourneyTestMap[] = TEXT("/Game/SeaplaneVR/Maps/L_FlightTest");
constexpr TCHAR Mode[] = TEXT("game=/Script/SeaplaneVRTests.SeaplaneFlightChaosJourneyGameMode");

UWorld* ClientWorld()
{
    if (GEngine)
        for (const FWorldContext& Context : GEngine->GetWorldContexts())
            if (Context.WorldType == EWorldType::Game && Context.World() && Context.World()->GetNetMode() == NM_Standalone)
                return Context.World();
    return nullptr;
}

void Neutral(UFlightInputRouterComponent* Router)
{
    if (!Router) return;
    Router->SetPitch(0); Router->SetRoll(0); Router->SetYaw(0);
    Router->SetThrottle(0); Router->SetEngineRunning(false);
}

bool HasSimulationShape(UPrimitiveComponent* Component, UWorld* World)
{
    if (!Component->IsRegistered() || !Component->IsPhysicsStateCreated()) return false;
    TArray<Chaos::FConstPhysicsObjectHandle> Objects;
    for (const auto* Object : Component->GetAllPhysicsObjects())
        if (Object) Objects.Add(Object);
    if (Objects.IsEmpty()) return false;
    bool bFound = false;
    auto Interface = FPhysicsObjectExternalInterface::LockRead(World->GetPhysicsScene());
    // Visits only existing particles' actual shapes, including multi-body components.
    // A default collision flag on a debug drawing component does not create a collider.
    Interface->VisitEveryShape(Objects, [&](const Chaos::FConstPhysicsObjectHandle,
        Chaos::TThreadShapeInstance<Chaos::EThreadContext::External>* Shape) -> bool
    {
        bFound = Shape && Shape->GetSimEnabled();
        return bFound;
    });
    return bFound;
}

bool IsRunId(const FString& Value)
{
    if (Value.IsEmpty() || Value.Len() > 80) return false;
    for (const TCHAR C : Value)
        if (!((C >= 'a' && C <= 'z') || (C >= 'A' && C <= 'Z') || (C >= '0' && C <= '9') || C == '_' || C == '-')) return false;
    return true;
}

struct FJourney
{
    TWeakObjectPtr<ASeaplaneAircraft> Aircraft;
    TWeakObjectPtr<UWorld> World;
    Pilot::FState Driver;
    TSharedRef<FJsonObject> Evidence = MakeShared<FJsonObject>();
    FString Directory, Failure;
    FString Csv = TEXT("simulation_elapsed_s,completed_s,callback,body_generation,epoch,physics_dt_s,observed_dt_s,phase,x_m,y_m,z_m,speed_mps,vz_mps,pitch_deg,roll_deg,heading_deg,alpha_deg,beta_deg,wet_panels,thrust_n,lift_n,buoyancy_n,planing_n,water_drag_n,clamped_panels,circuit_deg,next_pitch_command,next_roll_command,next_yaw_command,next_throttle_command,next_engine,target_pitch_deg,target_roll_deg,engine_rpm,engine_mode,brake_power_w,engine_fuel_limited,engine_overspeed,com_altitude_m\n");
    double WallStart = FPlatformTime::Seconds(), LastFreshWall = WallStart;
    double Origin = -1.0, PreviousCompleted = -1.0, Elapsed = 0.0;
    double TargetAt = -1.0, CircuitAt = -1.0, CutAt = -1.0, StableWetAt = -1.0, LandedAt = -1.0;
    double MaxObservedDt = 0, MaxPhysicsDt = 0;
    uint64 Generation = 0, Epoch = 0, LastSequence = 0, ObservedRecords = 0;
    float MaxSpeed = 0, MaxAltitude = -1.0e9f, MinAltitude = 1.0e9f, MaxPitch = -1.0e9f;
    double MaxEngineRpm = 0;
    bool bObservedFuelLimited = false, bObservedOverspeed = false;
    int32 ClampedPanels = 0;
    bool bSpawned = false, bArmed = false, bAirborne = false, bNonFinite = false;

    bool Finish(FAutomationTestBase* Test)
    {
        ASeaplaneAircraft* Plane = Aircraft.Get();
        bool bRetired = true;
        if (Plane)
        {
            Neutral(Plane->GetInputRouter());
            bRetired = Plane->GetFlightModel()->RetirePhysics();
            if (bRetired) Plane->Destroy(); // Never release the body before the adapter detaches.
        }
        if (!Failure.IsEmpty()) Test->AddError(Failure);
        const bool bTarget = TargetAt >= 0 && TargetAt <= ClimbDeadline;
        const bool bCircuit = CircuitAt >= 0 && Driver.CircuitProgress >= 360.0f;
        const bool bLanded = LandedAt >= 0 && LandedAt <= LandingDeadline && CutAt >= 0 && LandedAt - CutAt >= 5;
        Test->TestTrue(TEXT("actual completed 6DOF flight reached 40m/s AND 100m by 60 simulation seconds"), bTarget);
        Test->TestTrue(TEXT("airborne heading completed an observed 360 degree circuit"), bAirborne && bCircuit);
        Test->TestTrue(TEXT("engine-off return has two seconds of stable wet contact by 170 simulation seconds"), bLanded);
        Test->TestTrue(TEXT("Centre of mass never below -3m"), ObservedRecords > 0 && MinAltitude >= FloorAltitude);
        Test->TestTrue(TEXT("nose-up command raised the nose above 5 degrees"), MaxPitch > 5.0f);
        Test->TestTrue(TEXT("real Chaos callback sequence exceeded 100"), LastSequence > 100);
        Test->TestFalse(TEXT("no nonfinite flight state"), bNonFinite);
        Test->TestTrue(TEXT("no water-panel force clamps masked instability"), ClampedPanels == 0);
        Test->TestTrue(TEXT("managed aircraft body detached before destruction"), bRetired);
        bool bPassed = Failure.IsEmpty() && bTarget && bCircuit && bLanded && bAirborne
            && ObservedRecords > 0 && MinAltitude >= FloorAltitude && MaxPitch > 5.0f
            && LastSequence > 100 && !bNonFinite && ClampedPanels == 0 && bRetired;
        if (!FFileHelper::SaveStringToFile(Csv, *(Directory / TEXT("trajectory.csv")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
        { Test->AddError(TEXT("could not save ChaosJourney trajectory")); bPassed = false; }
        Evidence->SetStringField(TEXT("result"), bPassed ? TEXT("PASS") : TEXT("FAIL"));
        Evidence->SetStringField(TEXT("failure"), Failure);
        Evidence->SetBoolField(TEXT("physics_body_detached"), bRetired);
        Evidence->SetBoolField(TEXT("canonical_flight_smoke_unchanged"), true);
        Evidence->SetBoolField(TEXT("whole_game_acceptance"), false);
        Evidence->SetNumberField(TEXT("simulation_elapsed_s"), Elapsed);
        Evidence->SetNumberField(TEXT("wall_elapsed_s"), FPlatformTime::Seconds() - WallStart);
        Evidence->SetNumberField(TEXT("simulation_origin_s"), Origin);
        Evidence->SetNumberField(TEXT("target_reached_s"), TargetAt);
        Evidence->SetNumberField(TEXT("circuit_completed_s"), CircuitAt);
        Evidence->SetNumberField(TEXT("engine_cut_s"), CutAt);
        Evidence->SetNumberField(TEXT("stable_landing_s"), LandedAt);
        Evidence->SetNumberField(TEXT("max_engine_rpm"),MaxEngineRpm);
        Evidence->SetBoolField(TEXT("observed_engine_fuel_limited"),bObservedFuelLimited);
        Evidence->SetBoolField(TEXT("observed_engine_overspeed"),bObservedOverspeed);
        Evidence->SetNumberField(TEXT("max_speed_mps"), MaxSpeed);
        Evidence->SetNumberField(TEXT("max_altitude_m"), MaxAltitude);
        Evidence->SetNumberField(TEXT("min_altitude_m"), MinAltitude);
        Evidence->SetNumberField(TEXT("max_pitch_deg"), MaxPitch);
        Evidence->SetNumberField(TEXT("circuit_degrees"), Driver.CircuitProgress);
        Evidence->SetNumberField(TEXT("observed_completed_records"), static_cast<double>(ObservedRecords));
        Evidence->SetNumberField(TEXT("last_callback_sequence"), static_cast<double>(LastSequence));
        Evidence->SetNumberField(TEXT("max_observed_step_s"), MaxObservedDt);
        Evidence->SetNumberField(TEXT("max_physics_step_s"), MaxPhysicsDt);
        FString Json;
        const TSharedRef<TJsonWriter<>> Writer = TJsonWriterFactory<>::Create(&Json);
        if (!FJsonSerializer::Serialize(Evidence, Writer) || !FFileHelper::SaveStringToFile(Json, *(Directory / TEXT("result.json")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
            Test->AddError(TEXT("could not save ChaosJourney result"));
        Test->AddInfo(FString::Printf(TEXT("CHAOS_JOURNEY_COMPLETE result=%s evidence=%s"), bPassed ? TEXT("PASS") : TEXT("FAIL"), *Directory));
        return true;
    }
};

bool Initialize(UWorld* World, FJourney& State)
{
    const auto* Settings = GetDefault<UPhysicsSettings>();
    if (!World->GetPhysicsScene() || !World->HasBegunPlay() || World->IsPaused()
        || Settings->DefaultDegreesOfFreedom != ESettingsDOF::Full3D)
    { State.Failure = TEXT("requires an unpaused client world with real full-3D physics"); return false; }
    // A blank flat-water fixture must not be propped up by an unnoticed floor or another pawn.
    for (TActorIterator<AActor> It(World); It; ++It)
    {
        TArray<UPrimitiveComponent*> Components; It->GetComponents(Components);
        for (auto* Component : Components)
            if (HasSimulationShape(Component, World))
            { State.Failure = TEXT("unexpected physics collider in flat-water test world: ") + Component->GetPathName(); return false; }
    }
    auto* Water = World->GetSubsystem<UWaterSurfaceSubsystem>();
    SeaplaneWaterWaves::FWaterWaveSnapshot Snapshot;
    FString Error;
    if (!Water || !Water->BuildPhysicsSnapshot(Snapshot, Error) || Snapshot.SeaLevelM != 0.0)
    { State.Failure = TEXT("requires validated flat water at zero metres: ") + Error; return false; }
    for (uint32 I = 0; I < Snapshot.WaveCount; ++I)
        if (Snapshot.Waves[I].AmplitudeM != 0)
        { State.Failure = TEXT("nonzero wave snapshot is outside this flat-water test"); return false; }
    const FTransform Spawn(FRotator::ZeroRotator, FVector(0, 0, 100));
    auto* Plane = World->SpawnActorDeferred<ASeaplaneAircraft>(ASeaplaneAircraft::StaticClass(), Spawn, nullptr, nullptr,
        ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
    if (!Plane) { State.Failure = TEXT("could not spawn production aircraft"); return false; }
    State.Aircraft = Plane; State.World = World;
    // Use the saved journey data, including authored COM/full inertia and powerplant.
    // No test force, lift, inertia, mass or damping overrides.
    Plane->Data = LoadObject<USeaplaneAircraftDataAsset>(nullptr,
        FParse::Param(FCommandLine::Get(), TEXT("SeaplaneReferenceAircraft"))
            ? TEXT("/Game/SeaplaneVR/Aircraft/Reference_V1/DA_ReferenceAircraft.DA_ReferenceAircraft")
            : TEXT("/Game/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.DA_JourneyFixtureAircraft"));
    if (!Plane->Data || !Plane->Data->MassProperties.bEnabled || Plane->Data->MassProperties.Version!=1)
    { State.Failure=TEXT("saved production aircraft with authored mass profile required"); return false; }
    Plane->FinishSpawning(Spawn);
    Plane->GetScriptedPilot()->Stop();
    Neutral(Plane->GetInputRouter());
    auto* Body = Cast<USeaplaneAircraftBodyComponent>(Plane->GetPhysicsBody());
    FBodyInstance* BI = Body ? Body->GetBodyInstance() : nullptr;
    if (!Body || !BI || !HasSimulationShape(Body, World) || !Body->IsSimulatingPhysics() || !Body->IsGravityEnabled()
        || Plane->GetFlightModel()->IsLegacyImmediateDiagnostic()
        || FBodyInstance::ResolveDOFMode(BI->DOFMode) != EDOFMode::SixDOF
        || BI->bLockXTranslation || BI->bLockYTranslation || BI->bLockZTranslation
        || BI->bLockXRotation || BI->bLockYRotation || BI->bLockZRotation)
    { State.Failure = TEXT("aircraft is not the unlocked managed Chaos 6DOF production body"); return false; }
    if (!Body->VerifyMassProperties(Plane->Data->MassKg,Error))
    { State.Failure=TEXT("native production mass mismatch: ")+Error; return false; }
    const auto NativeMass=Body->GetNativeMassProperties();
    State.Evidence->SetStringField(TEXT("aircraft_data_asset"),Plane->Data->GetPathName());
    State.Evidence->SetBoolField(TEXT("mass_properties_valid"),NativeMass.bValid);
    State.Evidence->SetNumberField(TEXT("mass_properties_version"),Plane->Data->MassProperties.Version);
    State.Evidence->SetStringField(TEXT("native_mass_frame_local"),NativeMass.MassFrameLocal.ToString());
    State.Evidence->SetStringField(TEXT("native_principal_inertia_kg_m2"),NativeMass.PrincipalInertiaKgm2.ToString());
    State.Evidence->SetStringField(TEXT("aircraft_class"), Plane->GetClass()->GetPathName());
    State.Evidence->SetStringField(TEXT("body_class"), Body->GetClass()->GetPathName());
    State.Evidence->SetNumberField(TEXT("body_mass_kg"), Body->GetMass());
    State.Evidence->SetNumberField(TEXT("world_gravity_cm_s2"), World->GetGravityZ());
    State.Evidence->SetNumberField(TEXT("max_substep_delta_s"), Settings->MaxSubstepDeltaTime);
    State.Evidence->SetNumberField(TEXT("max_substeps"), Settings->MaxSubsteps);
    TSharedRef<FJsonObject> Data = MakeShared<FJsonObject>();
    for (TFieldIterator<FProperty> It(Plane->Data->GetClass()); It; ++It)
        if (It->GetOwnerStruct() == USeaplaneAircraftDataAsset::StaticClass())
        {
            FString Value; It->ExportText_InContainer(0, Value, Plane->Data.Get(), nullptr, Plane->Data.Get(), PPF_None);
            Data->SetStringField(It->GetName(), Value);
        }
    State.Evidence->SetObjectField(TEXT("production_data_properties"), Data);
    State.bSpawned = true;
    State.LastFreshWall = FPlatformTime::Seconds();
    return true;
}
}

DEFINE_LATENT_AUTOMATION_COMMAND_TWO_PARAMETER(FRunSeaplaneChaosJourney, FAutomationTestBase*, Test, TSharedRef<FJourney>, State);
bool FRunSeaplaneChaosJourney::Update()
{
    const double Wall = FPlatformTime::Seconds();
    if (!State->bSpawned)
    {
        UWorld* World = ClientWorld();
        if (World && World->HasBegunPlay() && World->GetMapName().EndsWith(TEXT("L_FlightTest"))
            && Cast<ASeaplaneFlightChaosJourneyGameMode>(World->GetAuthGameMode()))
        {
            if (!Initialize(World, *State)) return State->Finish(Test);
        }
        else if (Wall - State->WallStart > StartupWallTimeout)
        { State->Failure = TEXT("client map/test GameMode startup timed out"); return State->Finish(Test); }
        return false;
    }
    auto Fail = [&](const TCHAR* Reason) { State->Failure = Reason; return State->Finish(Test); };
    ASeaplaneAircraft* Plane = State->Aircraft.Get();
    if (!Plane || Plane->GetWorld() != State->World.Get()) return Fail(TEXT("aircraft/world vanished during flight"));
    if (Wall - State->WallStart > RunWallTimeout) return Fail(TEXT("bounded wall watchdog expired; simulation result incomplete"));
    auto* Flight = Plane->GetFlightModel();
    const auto& T = Flight->GetTelemetry();
    const auto Step = Flight->GetCompletedPhysicsStep();
    if (!T.bCompletedPhysicsValid)
    {
        if (State->bArmed || Wall - State->LastFreshWall > StaleWallTimeout)
            return Fail(TEXT("missing or rejected completed physics output; no retry/reseed"));
        return false;
    }
    if (!Step.BodyGeneration || !Step.Epoch || !Step.CallbackSequence || Step.Faults
        || !Step.bPostIntegrateObserved || !Step.bSceneCompletionObserved
        || Step.ObservedLatestCompletedSequence != Step.CallbackSequence
        || !FMath::IsFinite(T.CompletedSimulationTimeSeconds) || !FMath::IsFinite(Step.SimulationTimeSeconds) || !FMath::IsFinite(Step.DeltaSeconds)
        || Step.DeltaSeconds <= 0 || FMath::Abs(T.CompletedSimulationTimeSeconds - Step.SimulationTimeSeconds - Step.DeltaSeconds) > 1e-5)
        return Fail(TEXT("completed physics identity/clock/fault contract failed"));
    if (Step.CallbackSequence == State->LastSequence)
    {
        if (Wall - State->LastFreshWall > StaleWallTimeout) return Fail(TEXT("physics stopped producing fresh completed steps"));
        return false;
    }
    if (State->LastSequence && (Step.CallbackSequence < State->LastSequence || Step.BodyGeneration != State->Generation || Step.Epoch != State->Epoch))
        return Fail(TEXT("unexpected reset/recreated body during flight"));
    const double Dt = State->PreviousCompleted < 0 ? Step.DeltaSeconds : T.CompletedSimulationTimeSeconds - State->PreviousCompleted;
    if (!FMath::IsFinite(Dt) || Dt <= 0 || Dt > 0.25) return Fail(TEXT("invalid or excessive completed-step observation interval"));
    if (State->Origin < 0)
    {
        State->Origin = T.CompletedSimulationTimeSeconds;
        State->Generation = Step.BodyGeneration; State->Epoch = Step.Epoch;
        State->Driver.Reset(T.HeadingDeg);
    }
    State->Elapsed = T.CompletedSimulationTimeSeconds - State->Origin;
    State->PreviousCompleted = T.CompletedSimulationTimeSeconds;
    State->LastSequence = Step.CallbackSequence; ++State->ObservedRecords;
    State->LastFreshWall = Wall;
    State->MaxObservedDt = FMath::Max(State->MaxObservedDt, Dt);
    State->MaxPhysicsDt = FMath::Max(State->MaxPhysicsDt, Step.DeltaSeconds);
    const bool bFinite = !T.bSawNonFinite && !T.CompletedBodyWorld.ContainsNaN() && !T.VelocityWorldMps.ContainsNaN()
        && !T.AngularVelocityWorldRadps.ContainsNaN() && FMath::IsFinite(T.AirspeedMps) && FMath::IsFinite(T.AltitudeM)
        && FMath::IsFinite(T.AlphaDeg) && FMath::IsFinite(T.BetaDeg) && FMath::IsFinite(T.PitchDeg)
        && FMath::IsFinite(T.RollDeg) && FMath::IsFinite(T.HeadingDeg) && FMath::IsFinite(T.ThrustN)
        && FMath::IsFinite(T.LiftN) && FMath::IsFinite(T.BuoyancyN) && FMath::IsFinite(T.PlaningLiftN) && FMath::IsFinite(T.WaterFormAndSkinDragN);
    if (!bFinite) { State->bNonFinite = true; return Fail(TEXT("nonfinite actual flight state")); }
    if (!T.CompletedBodyWorld.Equals(Plane->GetPhysicsBody()->GetComponentTransform(), 0.01)
        || !T.VelocityWorldMps.Equals(Plane->GetPhysicsBody()->GetPhysicsLinearVelocity() * 0.01, 1e-4))
        return Fail(TEXT("completed presentation state disagrees with actual post-physics body"));
    if (Plane->GetScriptedPilot()->IsRunning()) return Fail(TEXT("another scripted pilot is writing controls"));
    if (State->bArmed && !T.bControlsReady) return Fail(TEXT("controls disarmed during flight"));
    State->MaxSpeed = FMath::Max(State->MaxSpeed, T.AirspeedMps);
    State->MaxAltitude = FMath::Max(State->MaxAltitude, T.AltitudeM);
    State->MinAltitude = FMath::Min(State->MinAltitude, T.AltitudeM);
    State->MaxPitch = FMath::Max(State->MaxPitch, T.PitchDeg);
    State->ClampedPanels += T.ClampedWaterPanels;
    State->bAirborne |= T.AltitudeM > 3 && T.WetProbes == 0;
    if (State->TargetAt < 0 && State->Elapsed <= ClimbDeadline && T.AirspeedMps >= TargetSpeed && T.AltitudeM >= TargetAltitude)
        State->TargetAt = State->Elapsed;
    Pilot::FCommand Command;
    if (T.bControlsReady)
    {
        State->bArmed = true;
        const FVector Rates = T.CompletedBodyWorld.InverseTransformVectorNoScale(T.AngularVelocityWorldRadps) * (180.0 / PI);
        const float Roll = FMath::DegreesToRadians(T.RollDeg), Pitch = FMath::DegreesToRadians(T.PitchDeg);
        if (FMath::Abs(FMath::Cos(Pitch)) < 0.1) return Fail(TEXT("pilot attitude singularity"));
        const double YawRate = (-Rates.Y * FMath::Sin(Roll) + Rates.Z * FMath::Cos(Roll)) / FMath::Cos(Pitch);
        Pilot::FSample Sample;
        Sample.Speed = T.AirspeedMps; Sample.Altitude = T.AltitudeM; Sample.VerticalSpeed = T.VelocityWorldMps.Z;
        Sample.Pitch = T.PitchDeg; Sample.Roll = T.RollDeg; Sample.Heading = T.HeadingDeg; Sample.Beta = T.BetaDeg;
        Sample.PitchRate = -(Rates.Y * FMath::Cos(Roll) + Rates.Z * FMath::Sin(Roll));
        Sample.RollRate = -Rates.X + YawRate * FMath::Sin(Pitch); Sample.WetPanels = T.WetProbes;
        if (State->Driver.Phase == Pilot::EPhase::Circuit && (T.WetProbes != 0 || T.AltitudeM < 75 || T.AirspeedMps < 35))
            return Fail(TEXT("circuit lost its airborne speed/altitude envelope"));
        Command = State->Driver.Update(static_cast<float>(Dt), Sample, *Plane->GetData());
        if (!Command.bValid || State->Driver.bFailed) return Fail(TEXT("feedback pilot rejected actual state"));
        if (State->CircuitAt < 0 && State->Driver.CircuitProgress >= 360) State->CircuitAt = State->Elapsed;
        // Preserve the original smoke's unpowered landing contract. The phase-dependent
        // feedback still controls attitude; it cannot restore engine power on approach.
        if (State->Driver.Phase >= Pilot::EPhase::Approach)
        {
            Command.bEngine = false; Command.Throttle = 0;
            if (State->CutAt < 0) State->CutAt = State->Elapsed;
        }
        auto* Router = Plane->GetInputRouter();
        Router->SetPitch(Command.Pitch); Router->SetRoll(Command.Roll); Router->SetYaw(Command.Yaw);
        Router->SetThrottle(Command.Throttle); Router->SetEngineRunning(Command.bEngine);
    }
    else Neutral(Plane->GetInputRouter());
    const FVector P = T.CompletedBodyWorld.GetLocation() * 0.01;
    State->Csv += FString::Printf(TEXT("%.6f,%.9f,%llu,%llu,%llu,%.9f,%.9f,%d,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%d,%.3f,%.3f,%.3f,%.3f,%.3f,%d,%.6f,%.6f,%.6f,%.6f,%.6f,%d,%.6f,%.6f,%.9f,%d,%.6f,%d,%d,%.6f\n"),
        State->Elapsed, T.CompletedSimulationTimeSeconds, Step.CallbackSequence, Step.BodyGeneration, Step.Epoch, Step.DeltaSeconds, Dt,
        static_cast<int32>(State->Driver.Phase), P.X, P.Y, P.Z, T.AirspeedMps, T.VelocityWorldMps.Z, T.PitchDeg, T.RollDeg,
        T.HeadingDeg, T.AlphaDeg, T.BetaDeg, T.WetProbes, T.ThrustN, T.LiftN, T.BuoyancyN, T.PlaningLiftN,
        T.WaterFormAndSkinDragN, T.ClampedWaterPanels, State->Driver.CircuitProgress,
        Command.Pitch, Command.Roll, Command.Yaw, Command.Throttle, Command.bEngine ? 1 : 0, Command.TargetPitch, Command.TargetRoll,
        T.EngineRpm,T.EngineMode,T.BrakePowerW,T.bEngineFuelLimited?1:0,T.bEngineOverspeed?1:0,T.AltitudeM);
    State->MaxEngineRpm=FMath::Max(State->MaxEngineRpm,T.EngineRpm);
    State->bObservedFuelLimited|=T.bEngineFuelLimited; State->bObservedOverspeed|=T.bEngineOverspeed;
    if (!FMath::IsFinite(T.EngineRpm) || T.EngineRpm<0 || !FMath::IsFinite(T.BrakePowerW))
        return Fail(TEXT("nonfinite/invalid completed powerplant observation"));
    if (State->bObservedFuelLimited || State->bObservedOverspeed)
        return Fail(TEXT("engine overspeed/fuel intervention observed; not accepted flight"));
    const bool bStableWet = State->TargetAt >= 0 && State->CircuitAt >= 0 && State->CutAt >= 0
        && State->Elapsed - State->CutAt >= 5 && T.AltitudeM < 3 && T.WetProbes > 0
        && FMath::Abs(T.VelocityWorldMps.Z) <= 1.5 && FMath::Abs(T.RollDeg) <= 10
        && T.ThrustN <= 1 && !Plane->GetInputRouter()->IsEngineRunning();
    if (bStableWet)
    {
        if (State->StableWetAt < 0) State->StableWetAt = State->Elapsed;
        if (State->Elapsed - State->StableWetAt >= 2) State->LandedAt = State->Elapsed;
    }
    else State->StableWetAt = -1;
    if (State->MinAltitude < FloorAltitude) return Fail(TEXT("aircraft penetrated the -3m acceptance floor"));
    if (State->ClampedPanels) return Fail(TEXT("water force clamp observed; instability is not an accepted landing"));
    if (State->TargetAt < 0 && State->Elapsed > ClimbDeadline) return Fail(TEXT("takeoff/climb deadline missed"));
    if (State->LandedAt >= 0 || State->Elapsed > LandingDeadline) return State->Finish(Test);
    return false;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneFlightChaosJourney, "SeaplaneVR.Flight.ChaosJourney",
    EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)
bool FSeaplaneFlightChaosJourney::RunTest(const FString&)
{
    UWorld* World = ClientWorld();
    if (!TestNotNull(TEXT("a standalone game client is required (use -game)"), World)) return false;
    FString Value;
    if (FParse::Param(FCommandLine::Get(), TEXT("SeaplaneLegacyImmediatePhysics"))
        || FParse::Param(FCommandLine::Get(), TEXT("AutoFly")) || FParse::Value(FCommandLine::Get(), TEXT("AutoFly="), Value)
        || FParse::Param(FCommandLine::Get(), TEXT("SeaplaneDiagnosticPilot"))
        || FParse::Param(FCommandLine::Get(), TEXT("SeaplaneWaveV1")) || FParse::Value(FCommandLine::Get(), TEXT("SeaplaneNullConfig="), Value))
    { AddError(TEXT("ChaosJourney requires the production adapter, flat water and its sole test driver; incompatible diagnostic argument")); return false; }
    FString RunId;
    if (!FParse::Value(FCommandLine::Get(), TEXT("SeaplaneChaosJourneyRunId="), RunId)) RunId = FGuid::NewGuid().ToString(EGuidFormats::Digits);
    if (!IsRunId(RunId)) { AddError(TEXT("invalid ChaosJourney run ID")); return false; }
    const TSharedRef<FJourney> State = MakeShared<FJourney>();
    State->Directory = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("Automation/FlightChaosJourney") / RunId);
    if (IFileManager::Get().DirectoryExists(*State->Directory) || !IFileManager::Get().MakeDirectory(*State->Directory, true))
    { AddError(TEXT("ChaosJourney needs a new writable evidence directory")); return false; }
    State->Evidence->SetStringField(TEXT("test"), TEXT("SeaplaneVR.Flight.ChaosJourney"));
    State->Evidence->SetStringField(TEXT("run_id"), RunId);
    State->Evidence->SetStringField(TEXT("engine_version"), FEngineVersion::Current().ToString());
    State->Evidence->SetNumberField(TEXT("pid"), FPlatformProcess::GetCurrentProcessId());
    State->Evidence->SetStringField(TEXT("time_origin_policy"), TEXT("first observed completed physics boundary before applying engine power; completed time drives all pilot and flight deadlines"));
    State->Evidence->SetStringField(TEXT("driver"), TEXT("feedback_circuit_v2_production_data_speed_pi_engine_off_approach; ordinary production router commands only"));
    UGameplayStatics::OpenLevel(World, FName(JourneyTestMap), true, Mode);
    ADD_LATENT_AUTOMATION_COMMAND(FRunSeaplaneChaosJourney(this, State));
    return true;
}

#endif
