#if WITH_DEV_AUTOMATION_TESTS

#include "Engine/Engine.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Components/PrimitiveComponent.h"
#include "Chaos/ShapeInstance.h"
#include "FlightChaosJourneyWorld.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Flight/SeaplaneAircraft.h"
#include "Flight/SeaplaneFlightModelComponent.h"
#include "Flight/SeaplaneScriptedPilot.h"
#include "HAL/PlatformTime.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/AutomationTest.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "PhysicsEngine/PhysicsObjectExternalInterface.h"
#include "Physics/Experimental/PhysScene_Chaos.h"
#include "Tests/AutomationCommon.h"

// G-FLIGHT-0 (GAME-RUNBOOK P0.H1): on flat water, full throttle and a nose-up command must reach
// 40 m/s and 100 m within 60 s; with the throttle cut the aircraft must come back down to the
// water without ever going through it, and nothing may go non-finite. It also MEASURES the
// torque-axis signs: if pitch-up input pitched the nose down, the climb never happens and the
// trajectory file says so. Runs in the game client like the Chaos regression test.
namespace
{
struct FFlightSmokeState
{
    TWeakObjectPtr<ASeaplaneAircraft> Aircraft;
    double StartedAt = 0.0;
    double LastFreshAt = 0.0;
    double SimulationOrigin = -1.0;
    double PreviousCompleted = -1.0;
    double LastSample = -1.0;
    uint64 LastSequence = 0;
    uint64 BodyGeneration = 0;
    uint64 Epoch = 0;
    float MaxSpeed = 0.0f;
    float MaxAltitude = 0.0f;
    float MinAltitude = 1.0e9f;
    float MaxPitch = -1.0e9f;
    float MinPitch = 1.0e9f;
    bool bReachedTarget = false;
    bool bLanded = false;
    bool bNonFinite = false;
    FString Failure;
    FString Csv = TEXT("t,speed_mps,alt_m,alpha_deg,pitch_deg,roll_deg,thrust_n,lift_n,wet_probes,substeps\n");
};

UWorld* FindFlightGameWorld()
{
    if (GEngine == nullptr)
    {
        return nullptr;
    }
    for (const FWorldContext& Context : GEngine->GetWorldContexts())
    {
        if (Context.World() != nullptr
            && (Context.WorldType == EWorldType::Game || Context.WorldType == EWorldType::PIE))
        {
            return Context.World();
        }
    }
    return nullptr;
}

constexpr double ClimbDeadlineSec = 60.0;
constexpr double LandDeadlineSec = 170.0;
constexpr float TargetSpeedMps = 40.0f;
constexpr float TargetAltitudeM = 100.0f;
constexpr float LandedAltitudeM = 3.0f;
constexpr float FloorAltitudeM = -3.0f;

bool HasSimulationShape(UPrimitiveComponent* Component, UWorld* World)
{
    if (!Component->IsRegistered() || !Component->IsPhysicsStateCreated()) return false;
    TArray<Chaos::FConstPhysicsObjectHandle> Objects;
    for (const auto* Object : Component->GetAllPhysicsObjects())
        if (Object) Objects.Add(Object);
    if (Objects.IsEmpty()) return false;
    bool bFound = false;
    auto Interface = FPhysicsObjectExternalInterface::LockRead(World->GetPhysicsScene());
    Interface->VisitEveryShape(Objects, [&](const Chaos::FConstPhysicsObjectHandle,
        Chaos::TThreadShapeInstance<Chaos::EThreadContext::External>* Shape) -> bool
    {
        bFound = Shape && Shape->GetSimEnabled();
        return bFound;
    });
    return bFound;
}
}

DEFINE_LATENT_AUTOMATION_COMMAND_TWO_PARAMETER(FSpawnSeaplaneForSmoke, FAutomationTestBase*, Test, TSharedRef<FFlightSmokeState>, State);

bool FSpawnSeaplaneForSmoke::Update()
{
    UWorld* World = FindFlightGameWorld();
    if (World == nullptr || !World->HasBegunPlay()
        || !Cast<ASeaplaneFlightChaosJourneyGameMode>(World->GetAuthGameMode()))
    {
        if (FPlatformTime::Seconds() - State->StartedAt > 30.0)
        {
            State->Failure = TEXT("collider-free flight fixture startup timed out");
            return true;
        }
        return false;
    }
    // Spectators and debug drawing can have primitive components without a
    // simulation collider. Inspect the actual Chaos shapes, as ChaosJourney does.
    for (TActorIterator<AActor> It(World); It; ++It)
    {
        TArray<UPrimitiveComponent*> Components;
        It->GetComponents(Components);
        for (auto* Component : Components)
            if (HasSimulationShape(Component, World))
            {
                State->Failure = TEXT("unexpected simulation collider in flat-water fixture: ") + Component->GetPathName();
                return true;
            }
    }
    FActorSpawnParameters Params;
    Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    ASeaplaneAircraft* Aircraft = World->SpawnActor<ASeaplaneAircraft>(FVector(0.0, 0.0, 100.0), FRotator::ZeroRotator, Params);
    State->Aircraft = Aircraft;
    State->StartedAt = FPlatformTime::Seconds();
    State->LastFreshAt = State->StartedAt;
    if (Aircraft == nullptr)
    {
        Test->AddError(TEXT("could not spawn ASeaplaneAircraft"));
        return true;
    }
    USeaplaneScriptedPilot* Pilot = Aircraft->GetScriptedPilot();
    Pilot->Keys.Reset();
    FScriptedPilotKey K;
    K.Time = 0.0f;  K.Throttle = 0.0f; K.Pitch = 0.0f;  K.bEngine = false; Pilot->Keys.Add(K);   // settle on the water
    K.Time = 3.0f;  K.Throttle = 1.0f; K.Pitch = 0.0f;  K.bEngine = true;  Pilot->Keys.Add(K);   // takeoff run
    K.Time = 12.0f; K.Throttle = 1.0f; K.Pitch = 0.35f; K.bEngine = true;  Pilot->Keys.Add(K);   // rotate and climb
    K.Time = 45.0f; K.Throttle = 0.0f; K.Pitch = 0.05f; K.bEngine = false; Pilot->Keys.Add(K);   // glide down
    Pilot->SetTarget(Aircraft->GetInputRouter());
    // Drive these unchanged keys from completed Chaos time below. Wall time and
    // component tick time can advance differently in an uncapped NullRHI client.
    Pilot->Stop();
    return true;
}

DEFINE_LATENT_AUTOMATION_COMMAND_TWO_PARAMETER(FWatchSeaplaneSmoke, FAutomationTestBase*, Test, TSharedRef<FFlightSmokeState>, State);

bool FWatchSeaplaneSmoke::Update()
{
    ASeaplaneAircraft* Aircraft = State->Aircraft.Get();
    if (Aircraft == nullptr)
    {
        Test->AddError(State->Failure.IsEmpty() ? TEXT("aircraft vanished during the smoke flight") : State->Failure);
        return true;
    }
    const double Now = FPlatformTime::Seconds();
    const FSeaplaneFlightTelemetry& Tel = Aircraft->GetFlightModel()->GetTelemetry();
    const auto Step = Aircraft->GetFlightModel()->GetCompletedPhysicsStep();
    if (Now - State->StartedAt > 600.0 || Now - State->LastFreshAt > 5.0)
        State->Failure = TEXT("bounded watchdog expired waiting for completed flight physics");
    if (State->Failure.IsEmpty() && (!Tel.bCompletedPhysicsValid || Step.CallbackSequence == State->LastSequence))
        return false;
    if (!Tel.bCompletedPhysicsValid || !Step.BodyGeneration || !Step.Epoch || !Step.CallbackSequence || Step.Faults
        || !Step.bPostIntegrateObserved || !Step.bSceneCompletionObserved
        || Step.ObservedLatestCompletedSequence != Step.CallbackSequence
        || !FMath::IsFinite(Tel.CompletedSimulationTimeSeconds)
        || !FMath::IsFinite(Step.SimulationTimeSeconds) || !FMath::IsFinite(Step.DeltaSeconds)
        || Step.DeltaSeconds <= 0
        || FMath::Abs(Tel.CompletedSimulationTimeSeconds - Step.SimulationTimeSeconds - Step.DeltaSeconds) > 1e-5)
        State->Failure = TEXT("invalid completed physics identity or clock");
    if (State->LastSequence && (Step.CallbackSequence <= State->LastSequence
        || Step.BodyGeneration != State->BodyGeneration || Step.Epoch != State->Epoch
        || Tel.CompletedSimulationTimeSeconds <= State->PreviousCompleted
        || Tel.CompletedSimulationTimeSeconds - State->PreviousCompleted > 0.25))
        State->Failure = TEXT("flight physics reset, regressed or missed its observation interval");
    if (State->SimulationOrigin < 0)
    {
        State->SimulationOrigin = Tel.CompletedSimulationTimeSeconds;
        State->BodyGeneration = Step.BodyGeneration;
        State->Epoch = Step.Epoch;
    }
    const double T = Tel.CompletedSimulationTimeSeconds - State->SimulationOrigin;
    State->PreviousCompleted = Tel.CompletedSimulationTimeSeconds;
    State->LastSequence = Step.CallbackSequence;
    State->LastFreshAt = Now;
    UFlightInputRouterComponent* Router = Aircraft->GetInputRouter();
    const FScriptedPilotKey* Active = &Aircraft->GetScriptedPilot()->Keys[0];
    for (const auto& Key : Aircraft->GetScriptedPilot()->Keys)
        if (Key.Time <= T) Active = &Key;
    Router->SetPitch(Active->Pitch); Router->SetRoll(Active->Roll); Router->SetYaw(Active->Yaw);
    Router->SetThrottle(Active->Throttle); Router->SetEngineRunning(Active->bEngine);

    State->MaxSpeed = FMath::Max(State->MaxSpeed, Tel.AirspeedMps);
    State->MaxAltitude = FMath::Max(State->MaxAltitude, Tel.AltitudeM);
    State->MinAltitude = FMath::Min(State->MinAltitude, Tel.AltitudeM);
    State->MaxPitch = FMath::Max(State->MaxPitch, Tel.PitchDeg);
    State->MinPitch = FMath::Min(State->MinPitch, Tel.PitchDeg);
    State->bNonFinite |= Tel.bSawNonFinite || !FMath::IsFinite(Tel.AltitudeM) || !FMath::IsFinite(Tel.AirspeedMps);
    if (!State->bReachedTarget && T <= ClimbDeadlineSec
        && Tel.AirspeedMps >= TargetSpeedMps && Tel.AltitudeM >= TargetAltitudeM)
    {
        State->bReachedTarget = true;
    }
    if (State->bReachedTarget && T > 50.0 && T <= LandDeadlineSec
        && Tel.AltitudeM < LandedAltitudeM && Tel.WetProbes > 0 && !Router->IsEngineRunning())
    {
        State->bLanded = true;
    }
    if (T - State->LastSample >= 0.5)
    {
        State->LastSample = T;
        State->Csv += FString::Printf(TEXT("%.1f,%.2f,%.2f,%.2f,%.2f,%.2f,%.0f,%.0f,%d,%d\n"),
            T, Tel.AirspeedMps, Tel.AltitudeM, Tel.AlphaDeg, Tel.PitchDeg, Tel.RollDeg, Tel.ThrustN, Tel.LiftN, Tel.WetProbes, Tel.Substeps);
    }

    const bool bFailedFloor = State->MinAltitude < FloorAltitudeM;
    const bool bMissedClimb = !State->bReachedTarget && T > ClimbDeadlineSec;
    const bool bMissedLanding = State->bReachedTarget && !State->bLanded && T > LandDeadlineSec;
    const bool bDone = State->bLanded || bFailedFloor || bMissedClimb || bMissedLanding
        || State->bNonFinite || !State->Failure.IsEmpty();
    if (!bDone)
    {
        return false;
    }

    if (!State->Failure.IsEmpty()) Test->AddError(State->Failure);
    Test->TestFalse(TEXT("no non-finite state during the flight"), State->bNonFinite);
    Test->TestTrue(FString::Printf(TEXT("reached %.0f m/s and %.0f m within %.0f s (max speed %.1f, max alt %.1f)"),
        TargetSpeedMps, TargetAltitudeM, ClimbDeadlineSec, State->MaxSpeed, State->MaxAltitude), State->bReachedTarget);
    Test->TestTrue(FString::Printf(TEXT("never below %.0f m (min %.2f)"), FloorAltitudeM, State->MinAltitude), !bFailedFloor);
    Test->TestTrue(FString::Printf(TEXT("back on the water by %.0f s"), LandDeadlineSec), State->bLanded);
    Test->TestTrue(FString::Printf(TEXT("nose-up input raised the nose (max pitch %.1f deg)"), State->MaxPitch), State->MaxPitch > 5.0f);
    Test->TestTrue(TEXT("custom physics substeps ran"), Aircraft->GetFlightModel()->GetTelemetry().Substeps > 100);

    const FString OutDir = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../../gates"));
    const FString OutPath = OutDir / TEXT("flight_smoke.csv");
    FFileHelper::SaveStringToFile(State->Csv, *OutPath);
    Test->AddInfo(FString::Printf(TEXT("trajectory written to %s; max speed %.1f m/s, max alt %.1f m, pitch %.1f..%.1f deg"),
        *OutPath, State->MaxSpeed, State->MaxAltitude, State->MinPitch, State->MaxPitch));
    Router->SetThrottle(0); Router->SetEngineRunning(false);
    const bool bRetired = Aircraft->GetFlightModel()->RetirePhysics();
    Test->TestTrue(TEXT("managed body detached before destruction"), bRetired);
    if (bRetired) Aircraft->Destroy();
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(
    FSeaplaneFlightSmoke,
    "SeaplaneVR.Flight.Smoke",
    EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)

bool FSeaplaneFlightSmoke::RunTest(const FString& Parameters)
{
    UWorld* World = FindFlightGameWorld();
    if (!TestNotNull(TEXT("a game client is required"), World)) return false;
    const TSharedRef<FFlightSmokeState> State = MakeShared<FFlightSmokeState>();
    State->StartedAt = FPlatformTime::Seconds();
    UGameplayStatics::OpenLevel(World, FName(TEXT("/Game/SeaplaneVR/Maps/L_FlightTest")), true,
        TEXT("game=/Script/SeaplaneVRTests.SeaplaneFlightChaosJourneyGameMode"));
    ADD_LATENT_AUTOMATION_COMMAND(FSpawnSeaplaneForSmoke(this, State));
    ADD_LATENT_AUTOMATION_COMMAND(FWatchSeaplaneSmoke(this, State));
    return true;
}

#endif
