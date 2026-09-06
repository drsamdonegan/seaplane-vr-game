#include "Physics/SeaplaneChaosRegressionProbe.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Engine/Engine.h"
#include "Engine/World.h"
#include "HAL/PlatformTime.h"
#include "Misc/AutomationTest.h"
#include "Tests/AutomationCommon.h"

namespace
{
struct FChaosRegressionState
{
    TWeakObjectPtr<ASeaplaneChaosRegressionProbe> Probe;
    double StartedAtSeconds = 0.0;
};

UWorld* FindGameWorld()
{
    if (GEngine == nullptr)
    {
        return nullptr;
    }
    for (const FWorldContext& Context : GEngine->GetWorldContexts())
    {
        if (Context.World() != nullptr
            && (Context.WorldType == EWorldType::Game
                || Context.WorldType == EWorldType::PIE))
        {
            return Context.World();
        }
    }
    return nullptr;
}
}

DEFINE_LATENT_AUTOMATION_COMMAND_TWO_PARAMETER(
    FSpawnSeaplaneChaosProbe,
    FAutomationTestBase*, Test,
    TSharedRef<FChaosRegressionState>, State);

bool FSpawnSeaplaneChaosProbe::Update()
{
    UWorld* World = FindGameWorld();
    if (World == nullptr)
    {
        return false;
    }
    State->Probe = World->SpawnActor<ASeaplaneChaosRegressionProbe>(
        FVector(0.0, 0.0, 500.0), FRotator::ZeroRotator);
    State->StartedAtSeconds = FPlatformTime::Seconds();
    if (!State->Probe.IsValid())
    {
        Test->AddError(TEXT("Could not spawn Chaos regression probe."));
    }
    return true;
}

DEFINE_LATENT_AUTOMATION_COMMAND_TWO_PARAMETER(
    FWaitForSeaplaneChaosProbe,
    FAutomationTestBase*, Test,
    TSharedRef<FChaosRegressionState>, State);

bool FWaitForSeaplaneChaosProbe::Update()
{
    if (!State->Probe.IsValid())
    {
        Test->AddError(TEXT("Chaos regression probe was destroyed before completion."));
        return true;
    }
    if (State->Probe->HasFailed())
    {
        Test->AddError(State->Probe->GetFailure());
        State->Probe->Destroy();
        return true;
    }
    if (State->Probe->HasPassed())
    {
        Test->TestTrue(TEXT("pre-recreation custom-physics callbacks"),
            State->Probe->GetPreRecreateCallbackCount() >= 3);
        Test->TestTrue(TEXT("post-recreation custom-physics callbacks"),
            State->Probe->GetPostRecreateCallbackCount() >= 3);
        State->Probe->Destroy();
        return true;
    }
    if (FPlatformTime::Seconds() - State->StartedAtSeconds > 10.0)
    {
        Test->AddError(TEXT("Chaos regression probe timed out after 10 seconds."));
        State->Probe->Destroy();
        return true;
    }
    return false;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(
    FSeaplaneChaosLifetimeRegression,
    "SeaplaneVR.Smoke.ChaosLifetime",
    EAutomationTestFlags::ClientContext | EAutomationTestFlags::EngineFilter)

bool FSeaplaneChaosLifetimeRegression::RunTest(const FString& Parameters)
{
    AutomationOpenMap(TEXT("/Game/SeaplaneVR/Maps/L_FlightTest"));
    const TSharedRef<FChaosRegressionState> State = MakeShared<FChaosRegressionState>();
    ADD_LATENT_AUTOMATION_COMMAND(FSpawnSeaplaneChaosProbe(this, State));
    ADD_LATENT_AUTOMATION_COMMAND(FWaitForSeaplaneChaosProbe(this, State));
    return true;
}

#endif
