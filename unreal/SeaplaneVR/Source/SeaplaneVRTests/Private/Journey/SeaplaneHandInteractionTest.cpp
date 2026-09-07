#if WITH_DEV_AUTOMATION_TESTS
#include "Journey/SeaplaneTeleportComponent.h"
#include "Journey/SeaplanePointerComponent.h"
#include "Journey/SeaplaneFlightTutorial.h"
#include "Journey/JourneyPromptPresentation.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Misc/AutomationTest.h"
#include <limits>

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneTeleportHoldTest,"SeaplaneVR.Journey.HandInteraction.TeleportHold",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneTeleportHoldTest::RunTest(const FString&)
{
    auto* Teleport=NewObject<USeaplaneTeleportComponent>();
    Teleport->SetTriggerHold(0);TestFalse(TEXT("Release without a hold does not travel"),Teleport->IsEngaged());
    Teleport->SetTriggerHold(.8f);TestTrue(TEXT("Squeezing L2 begins aim"),Teleport->IsEngaged());
    TestFalse(TEXT("Holding L2 never commits"),Teleport->IsReleasePending());
    Teleport->SetTriggerHold(.5f);TestFalse(TEXT("Partial release retains the preview"),Teleport->IsReleasePending());
    Teleport->SetAim(FVector2D::ZeroVector);TestTrue(TEXT("Right stick cannot cancel left-hand aim"),Teleport->IsEngaged());
    Teleport->SetTriggerHold(.1f);TestTrue(TEXT("Full release queues one destination recheck"),Teleport->IsReleasePending());
    TestFalse(TEXT("Release alone never bypasses collision/fade"),Teleport->IsTransitioning());
    Teleport->Cancel();TestFalse(TEXT("Focus or context cancellation discards queued travel"),Teleport->IsEngaged());
    Teleport->SetTriggerHold(1);Teleport->Cancel();Teleport->SetTriggerHold(0);
    TestFalse(TEXT("Release after focus cancellation cannot resurrect travel"),Teleport->IsReleasePending());
    Teleport->SetTriggerHold(1);Teleport->SetTriggerHold(std::numeric_limits<float>::quiet_NaN());
    TestFalse(TEXT("Invalid input cancels instead of travelling"),Teleport->IsEngaged());
    return !HasAnyErrors();
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplanePointerOcclusionTest,"SeaplaneVR.Journey.HandInteraction.PointerOcclusion",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplanePointerOcclusionTest::RunTest(const FString&)
{
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).RequiresHitProxies(false)
        .CreatePhysicsScene(true).ShouldSimulatePhysics(false).CreateNavigation(false)
        .CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    if (!TestNotNull(TEXT("Actual selection collision world"),World)) return false;
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    auto Box=[&](float X)
    {
        auto* Actor=World->SpawnActor<AActor>();auto* C=NewObject<UBoxComponent>(Actor);
        Actor->SetRootComponent(C);Actor->AddInstanceComponent(C);C->InitBoxExtent(FVector(20,40,40));
        C->SetCollisionProfileName(TEXT("BlockAll"));C->SetWorldLocation(FVector(X,0,0));C->RegisterComponent();
        return Actor;
    };
    auto* Owner=World->SpawnActor<AActor>();auto* Plane=Box(500);FHitResult Hit;
    const auto Trace=[&](float Range=800,const FTransform& Aim=FTransform::Identity)
    { return USeaplanePointerComponent::TraceSelectable(World,Owner,Aim,Plane,Range,Hit); };
    TestTrue(TEXT("Aimed plane is selectable from five metres"),Trace());
    TestFalse(TEXT("Pointing away cannot select nearby plane"),Trace(800,FTransform(FRotator(0,90,0))));
    TestFalse(TEXT("Beyond ray reach cannot be selected"),Trace(100));
    auto* Wall=Box(250);TestFalse(TEXT("Wall blocks plane selection"),Trace());
    Wall->Destroy();TestTrue(TEXT("Removing wall allows a fresh click query"),Trace());
    Plane->SetActorLocation(FVector(500,300,0));TestFalse(TEXT("Moved target is rechecked instead of cached"),Trace());
    Plane->SetActorLocation(FVector(500,0,0));
    auto* Wing=NewObject<UStaticMeshComponent>(Plane);Plane->AddInstanceComponent(Wing);
    Wing->SetupAttachment(Plane->GetRootComponent());
    Wing->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube")));
    Wing->SetCollisionEnabled(ECollisionEnabled::NoCollision);Wing->SetRelativeLocation(FVector(0,200,0));Wing->RegisterComponent();
    const FTransform WingAim((FVector(500,200,0)).Rotation());
    TestTrue(TEXT("Visible wing remains selectable without adding physical collision"),Trace(800,WingAim));
    auto* WingWall=Box(250);WingWall->SetActorLocation(FVector(250,100,0));
    TestFalse(TEXT("Visual-part selection still respects an intervening wall"),Trace(800,WingAim));
    GEngine->DestroyWorldContext(World);World->DestroyWorld(false);World->ReleasePhysicsScene();
    return !HasAnyErrors();
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneFlightGuideTest,"SeaplaneVR.Journey.HandInteraction.FlightGuide",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneFlightGuideTest::RunTest(const FString&)
{
    using namespace SeaplaneFlightTutorial;
    FProgress P;
    TestTrue(TEXT("Guide begins with the ramp"),Next(P)==EStep::Gangway);
    P.bGangwayStowed=true;TestTrue(TEXT("Mooring precedes throttle/engine"),Next(P)==EStep::Mooring);
    P.bMoored=false;TestTrue(TEXT("Engine instruction appears next"),Next(P)==EStep::Engine);
    P.bStarting=true;TestTrue(TEXT("Startup asks the pilot to wait instead of toggling Cross off"),Next(P)==EStep::Starting);
    P.bStartFailed=true;TestTrue(TEXT("Failed startup gives a retry instruction"),Next(P)==EStep::StartFailed);
    P.bStarting=false;P.bStartFailed=false;
    P.bEngine=true;TestTrue(TEXT("Teach physical hands before departure"),Next(P)==EStep::Hands);
    P.bUsedStick=true;TestTrue(TEXT("Both controls must have been tried"),Next(P)==EStep::Hands);
    P.bUsedThrottle=true;TestTrue(TEXT("Departure follows hands"),Next(P)==EStep::Takeoff);
    P.bAirborne=true;TestTrue(TEXT("Airborne switches to small corrections"),Next(P)==EStep::Flight);
    P.bEngine=false;TestTrue(TEXT("Stopped engine restores relevant help"),Next(P)==EStep::Engine);
    auto* Layer=NewObject<UJourneyPromptLayer>();
    TestTrue(TEXT("Changing prompts use an updatable OpenXR layer"),Layer->bLiveTexture);
    Layer->ShowTutorial(Text(EStep::Gangway));
    Layer->ShowPrompt(TEXT("Ramp is obstructed"),true);
    TestTrue(TEXT("Refusal remains visible alongside guide"),Layer->GetPromptText().Contains(TEXT("Ramp is obstructed"))&&Layer->GetPromptText().Contains(TEXT("Flight guide")));
    Layer->ShowTutorial(TEXT(""));
    TestTrue(TEXT("Suspension can remove the guide without losing confirmation"),Layer->GetPromptText()==TEXT("Ramp is obstructed"));
    return !HasAnyErrors();
}
#endif
