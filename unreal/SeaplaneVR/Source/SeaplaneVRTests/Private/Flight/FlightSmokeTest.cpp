#if WITH_DEV_AUTOMATION_TESTS

#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Flight/SeaplaneAircraft.h"
#include "Flight/SeaplaneFlightModelComponent.h"
#include "Flight/SeaplaneScriptedPilot.h"
#include "HAL/PlatformTime.h"
#include "Misc/AutomationTest.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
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
    double LastSample = 0.0;
    float MaxSpeed = 0.0f;
    float MaxAltitude = 0.0f;
    float MinAltitude = 1.0e9f;
    float MaxPitch = -1.0e9f;
    float MinPitch = 1.0e9f;
    bool bReachedTarget = false;
    bool bLanded = false;
    bool bNonFinite = false;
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
}

DEFINE_LATENT_AUTOMATION_COMMAND_TWO_PARAMETER(FSpawnSeaplaneForSmoke, FAutomationTestBase*, Test, TSharedRef<FFlightSmokeState>, State);

bool FSpawnSeaplaneForSmoke::Update()
{
    UWorld* World = FindFlightGameWorld();
    if (World == nullptr)
    {
        return false;
    }
    FActorSpawnParameters Params;
    Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    ASeaplaneAircraft* Aircraft = World->SpawnActor<ASeaplaneAircraft>(FVector(0.0, 0.0, 100.0), FRotator::ZeroRotator, Params);
    State->Aircraft = Aircraft;
    State->StartedAt = FPlatformTime::Seconds();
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
    Pilot->Start();
    return true;
}

DEFINE_LATENT_AUTOMATION_COMMAND_TWO_PARAMETER(FWatchSeaplaneSmoke, FAutomationTestBase*, Test, TSharedRef<FFlightSmokeState>, State);

bool FWatchSeaplaneSmoke::Update()
{
    ASeaplaneAircraft* Aircraft = State->Aircraft.Get();
    if (Aircraft == nullptr)
    {
        Test->AddError(TEXT("aircraft vanished during the smoke flight"));
        return true;
    }
    const double Now = FPlatformTime::Seconds();
    const double T = Now - State->StartedAt;
    const FSeaplaneFlightTelemetry& Tel = Aircraft->GetFlightModel()->GetTelemetry();

    State->MaxSpeed = FMath::Max(State->MaxSpeed, Tel.AirspeedMps);
    State->MaxAltitude = FMath::Max(State->MaxAltitude, Tel.AltitudeM);
    State->MinAltitude = FMath::Min(State->MinAltitude, Tel.AltitudeM);
    State->MaxPitch = FMath::Max(State->MaxPitch, Tel.PitchDeg);
    State->MinPitch = FMath::Min(State->MinPitch, Tel.PitchDeg);
    State->bNonFinite |= Tel.bSawNonFinite || !FMath::IsFinite(Tel.AltitudeM) || !FMath::IsFinite(Tel.AirspeedMps);
    if (!State->bReachedTarget && State->MaxSpeed >= TargetSpeedMps && State->MaxAltitude >= TargetAltitudeM)
    {
        State->bReachedTarget = true;
    }
    if (State->bReachedTarget && T > 50.0 && Tel.AltitudeM < LandedAltitudeM)
    {
        State->bLanded = true;
    }
    if (Now - State->LastSample >= 0.5)
    {
        State->LastSample = Now;
        State->Csv += FString::Printf(TEXT("%.1f,%.2f,%.2f,%.2f,%.2f,%.2f,%.0f,%.0f,%d,%d\n"),
            T, Tel.AirspeedMps, Tel.AltitudeM, Tel.AlphaDeg, Tel.PitchDeg, Tel.RollDeg, Tel.ThrustN, Tel.LiftN, Tel.WetProbes, Tel.Substeps);
    }

    const bool bFailedFloor = State->MinAltitude < FloorAltitudeM;
    const bool bMissedClimb = !State->bReachedTarget && T > ClimbDeadlineSec;
    const bool bMissedLanding = State->bReachedTarget && !State->bLanded && T > LandDeadlineSec;
    const bool bDone = State->bLanded || bFailedFloor || bMissedClimb || bMissedLanding || State->bNonFinite;
    if (!bDone)
    {
        return false;
    }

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
    Aircraft->Destroy();
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(
    FSeaplaneFlightSmoke,
    "SeaplaneVR.Flight.Smoke",
    EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)

bool FSeaplaneFlightSmoke::RunTest(const FString& Parameters)
{
    AutomationOpenMap(TEXT("/Game/SeaplaneVR/Maps/L_FlightTest"));
    const TSharedRef<FFlightSmokeState> State = MakeShared<FFlightSmokeState>();
    ADD_LATENT_AUTOMATION_COMMAND(FSpawnSeaplaneForSmoke(this, State));
    ADD_LATENT_AUTOMATION_COMMAND(FWatchSeaplaneSmoke(this, State));
    return true;
}

#endif
