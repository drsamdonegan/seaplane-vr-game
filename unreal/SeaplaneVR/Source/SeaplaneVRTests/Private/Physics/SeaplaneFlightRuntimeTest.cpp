#if WITH_DEV_AUTOMATION_TESTS
#include "Flight/SeaplaneFlightModelComponent.h"
#include "Flight/SeaplaneAircraftBodyComponent.h"
#include "Flight/SeaplaneAircraftDataAsset.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "GameFramework/Actor.h"
#include "Misc/AutomationTest.h"
#include "Physics/Experimental/PhysScene_Chaos.h"
#include "PhysicsEngine/PhysicsSettings.h"

// Real component -> real solver -> completed body readback. Explicit pre/scene/post
// boundaries make failures independent of editor render timing; desktop WorldTick
// and player/input asset integration remain a separate client smoke.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneFlightRuntimeTest, "SeaplaneVR.Physics.FlightComponent",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FSeaplaneFlightRuntimeTest::RunTest(const FString&)
{
    const auto Init = UWorld::InitializationValues().AllowAudioPlayback(false).RequiresHitProxies(false)
        .CreatePhysicsScene(true).ShouldSimulatePhysics(true).CreateNavigation(false)
        .CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
    UWorld* World = UWorld::CreateWorld(EWorldType::Game, false, NAME_None, nullptr, true, ERHIFeatureLevel::Num, &Init);
    if (!TestNotNull(TEXT("Transient integration world"), World)) return false;
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    AActor* Actor = World->SpawnActor<AActor>();
    auto* Body = NewObject<USeaplaneAircraftBodyComponent>(Actor);
    Actor->SetRootComponent(Body); Actor->AddInstanceComponent(Body);
    Body->InitBoxExtent(FVector(50,25,10)); Body->SetMobility(EComponentMobility::Movable);
    Body->SetCollisionProfileName(TEXT("PhysicsActor")); Body->RegisterComponent();
    Body->SetEnableGravity(false); Body->SetSimulatePhysics(true);
    Body->SetLinearDamping(0); Body->SetAngularDamping(0);
    Body->SetMassOverrideInKg(NAME_None,1000,true);
    Body->SetWorldLocation(FVector(0,0,10000)); // dry: default-flat provider is far below
    auto* Data = NewObject<USeaplaneAircraftDataAsset>(Actor);
    Data->MassKg=1000; Data->ThrustMaxN=1000; Data->ThrustFalloff=0;
    Data->CL0=0; Data->CD0=0; Data->InducedK=0; Data->Cm0=0;
    auto* Router = NewObject<UFlightInputRouterComponent>(Actor);
    Actor->AddInstanceComponent(Router); Router->RegisterComponent();
    auto* Flight = NewObject<USeaplaneFlightModelComponent>(Actor);
    Actor->AddInstanceComponent(Flight); Flight->RegisterComponent();
    Flight->Configure(Body,Data,Router,nullptr);
    auto* Scene=World->GetPhysicsScene(); const auto* Settings=GetDefault<UPhysicsSettings>();
    const auto Tick=[&](float Dt=1.0f/60.0f)
    {
        Flight->TickComponent(Dt,LEVELTICK_All,nullptr);
        const FVector Gravity=FVector::ZeroVector;
        Scene->SetUpForFrame(&Gravity,Dt,0,Dt,Settings->MaxSubstepDeltaTime,Settings->MaxSubsteps,true);
        Scene->StartFrame(); Scene->WaitPhysScenes(); Scene->EndFrame();
        Flight->PublishAfterPhysics();
    };
    Tick();
    TestTrue(TEXT("Initial reset has completed neutral acknowledgement"),
        Flight->GetTelemetry().bCompletedPhysicsValid && !Flight->GetTelemetry().bControlsReady);
    Tick();
    TestTrue(TEXT("Only subsequent frame resumes neutral controls"),Flight->GetTelemetry().bControlsReady);
    const auto Initial=Flight->GetCompletedPhysicsStep();
    const double InitialCompleted=Flight->GetTelemetry().CompletedSimulationTimeSeconds;
    Router->SetThrottle(1); Router->SetEngineRunning(true);
    const double V0=Body->GetPhysicsLinearVelocity().X;
    for(int I=0;I<12;++I) Tick();
    const auto& Running=Flight->GetTelemetry();
    const double ExpectedDelta=(Running.CompletedSimulationTimeSeconds-InitialCompleted)*100.0;
    TestTrue(TEXT("Actual component has exactly one 1000N force path on 1000kg"),
        FMath::Abs((Body->GetPhysicsLinearVelocity().X-V0)-ExpectedDelta)<0.001);
    TestTrue(TEXT("Completed presentation is pulled from the same current body"),
        Running.bCompletedPhysicsValid && Running.CompletedBodyWorld.Equals(Body->GetComponentTransform(),1e-6)
        && Running.VelocityWorldMps.Equals(Body->GetPhysicsLinearVelocity()*0.01,1e-6));
    Flight->RequestNeutralReset(); Tick();
    const auto Reset=Flight->GetCompletedPhysicsStep();
    TestTrue(TEXT("Reset keeps body generation, advances epoch, clears engine, and holds controls"),
        Reset.BodyGeneration==Initial.BodyGeneration && Reset.Epoch>Initial.Epoch
        && !Flight->GetTelemetry().bControlsReady && !Router->IsEngineRunning() && Router->GetThrottle()==0);
    Tick();
    Body->SetPhysicsLinearVelocity(FVector::ZeroVector); Body->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
    Body->PutRigidBodyToSleep();
    for(int I=0;I<8;++I) Tick();
    TestTrue(TEXT("Sleeping neutral body has valid completed records and remains stationary"),
        Flight->GetTelemetry().bCompletedPhysicsValid && Flight->GetTelemetry().bSleeping
        && Body->GetPhysicsLinearVelocity().IsNearlyZero(1e-6));
    Router->SetThrottle(1); Router->SetEngineRunning(true); Tick();
    TestTrue(TEXT("Fresh command wakes a real sleeping body and accelerates"),
        Flight->GetTelemetry().bCompletedPhysicsValid && !Flight->GetTelemetry().bSleeping
        && Body->GetPhysicsLinearVelocity().X>1.0);
    // The managed body invokes retirement BEFORE TermBody. Its replacement must
    // start a new identity and cannot inherit the previous throttle/engine command.
    Body->RecreatePhysicsState();
    Body->SetMassOverrideInKg(NAME_None,1000,true);
    Tick();
    const auto Recreated=Flight->GetCompletedPhysicsStep();
    TestTrue(TEXT("Body recreation publishes a new generation under neutral reset"),
        Recreated.BodyGeneration>Reset.BodyGeneration && Flight->GetTelemetry().bCompletedPhysicsValid
        && !Flight->GetTelemetry().bControlsReady && Flight->GetTelemetry().ThrustN==0);
    TestTrue(TEXT("Component retirement detaches synchronously before world teardown"),Flight->RetirePhysics());
    Actor->Destroy();
    GEngine->DestroyWorldContext(World);
    World->DestroyWorld(false); World->ReleasePhysicsScene();
    return !HasAnyErrors();
}
#endif
