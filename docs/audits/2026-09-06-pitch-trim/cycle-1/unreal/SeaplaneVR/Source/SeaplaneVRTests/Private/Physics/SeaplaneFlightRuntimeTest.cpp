#if WITH_DEV_AUTOMATION_TESTS
#include "Flight/SeaplaneFlightModelComponent.h"
#include "Flight/SeaplaneAircraftBodyComponent.h"
#include "Flight/SeaplaneAircraftDataAsset.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Flight/SeaplaneFlightSnapshots.h"
#include <limits>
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
    Data->MaxPitchTrim=0.2f; Data->PitchTrimPerSecond=0.04f;
    namespace Kernel = SeaplaneFlightKernel;
    Kernel::FTuningSnapshot Tuning; FString TuningError;
    TestTrue(TEXT("Trim limits copied from the aircraft data snapshot"),
        SeaplaneFlightSnapshots::CopyTuningOnGameThread(*Data,Tuning,TuningError)
        && Tuning.MaxPitchTrim==0.2f && Tuning.PitchTrimPerSecond==0.04f);
    Kernel::FControlState TrimState; Kernel::FCommand TrimInput, Applied;
    TrimInput.PitchTrimRate=1;
    TestTrue(TEXT("Trim helper advances a neutral elevator bias"),
        Kernel::AdvanceControls(TrimInput,Tuning,1.0,TrimState,Applied) && FMath::Abs(Applied.Pitch-0.04f)<1e-6);
    Kernel::FRigidState DryState; DryState.LinearVelocityWorldMps={40,0,0};
    Kernel::FWaterSnapshot DryWater; DryWater.Kind=Kernel::EWaterKind::Disabled;
    Kernel::FOutput NeutralForce, TrimForce;
    TestTrue(TEXT("Nose-up trim changes the aerodynamic pitch moment, with no camera/pose change"),
        Kernel::Evaluate(DryState,{},Tuning,DryWater,0,0.01,NeutralForce)
        && Kernel::Evaluate(DryState,Applied,Tuning,DryWater,0,0.01,TrimForce)
        && TrimForce.TorqueWorldNm.Y<NeutralForce.TorqueWorldNm.Y);
    const double HeldTrim=TrimState.PitchTrim;
    TrimInput.PitchTrimRate=std::numeric_limits<float>::quiet_NaN();
    TestFalse(TEXT("Invalid trim cannot alter persistent state"), Kernel::AdvanceControls(TrimInput,Tuning,0.01,TrimState,Applied));
    TestTrue(TEXT("Failed trim update is atomic"), TrimState.PitchTrim==HeldTrim && Applied.Pitch==0);
    TrimInput={};
    TestFalse(TEXT("Invalid solver delta rejected"), Kernel::AdvanceControls(TrimInput,Tuning,0,TrimState,Applied));
    TestTrue(TEXT("Trim tuning refuses negative limits"), [&]() { auto Bad=Tuning; Bad.MaxPitchTrim=-1; return !Kernel::ValidateTuning(Bad); }());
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
    // Real router -> POD packet -> solver-owned trim, measured against completed
    // Chaos time across three frame intervals (never game/wall time).
    Router->SetThrottle(0); Router->SetEngineRunning(false); Router->SetPitchTrimRate(1);
    const double TrimStart=Flight->GetTelemetry().CompletedSimulationTimeSeconds;
    for (const float Dt : {1.0f/30.0f,1.0f/60.0f,1.0f/120.0f})
        for (int I=0;I<12;++I) Tick(Dt);
    const float ActualTrim=Flight->GetTelemetry().PitchTrim;
    TestTrue(TEXT("Actual trim integrates configured rate once per completed solver delta"),
        FMath::Abs(ActualTrim-(Flight->GetTelemetry().CompletedSimulationTimeSeconds-TrimStart)*0.04)<1e-5
        && ActualTrim>0.02f && Flight->GetTelemetry().EffectivePitch==ActualTrim);
    Router->SetPitchTrimRate(0);
    for (int I=0;I<30;++I) Tick();
    TestEqual(TEXT("Releasing trim holds the mechanical setting"),Flight->GetTelemetry().PitchTrim,ActualTrim);
    Router->SetPitch(-1); Tick();
    TestEqual(TEXT("Full opposite stick overrides nose-up trim"),Flight->GetTelemetry().EffectivePitch,-1.0f);
    Router->SetPitch(1); Tick();
    TestEqual(TEXT("Full nose-up stick retains full authority"),Flight->GetTelemetry().EffectivePitch,1.0f);
    Router->SetPitch(0); Router->SetPitchTrimRate(1);
    for (int I=0;I<360;++I) Tick();
    TestEqual(TEXT("Trim stops at configured upper limit"),Flight->GetTelemetry().PitchTrim,Data->MaxPitchTrim);
    Flight->RequestNeutralReset(); Tick();
    TestTrue(TEXT("Focus/control reset stops trim rate but preserves mechanical trim"),
        Router->GetPitchTrimRate()==0 && !Flight->GetTelemetry().bControlsReady
        && Flight->GetTelemetry().PitchTrim==Data->MaxPitchTrim);
    Tick(); for (int I=0;I<30;++I) Tick();
    TestEqual(TEXT("Neutral resumed commands do not restart held trim"),Flight->GetTelemetry().PitchTrim,Data->MaxPitchTrim);
    Router->SetPitchTrimRate(-1);
    for (int I=0;I<660;++I) Tick();
    TestEqual(TEXT("Trim moves nose down and stops at lower limit"),Flight->GetTelemetry().PitchTrim,-Data->MaxPitchTrim);
    AddInfo(FString::Printf(TEXT("TRIM_SOLVER_PASS mixed_delta_trim=%.6f limits=+/-%.3f rate=%.3f focus_retains=true"),
        ActualTrim,Data->MaxPitchTrim,Data->PitchTrimPerSecond));
    // The managed body invokes retirement BEFORE TermBody. Its replacement must
    // start a new identity and cannot inherit the previous throttle/engine command.
    Body->RecreatePhysicsState();
    Body->SetMassOverrideInKg(NAME_None,1000,true);
    Tick();
    const auto Recreated=Flight->GetCompletedPhysicsStep();
    TestTrue(TEXT("Body recreation publishes a new generation under neutral reset"),
        Recreated.BodyGeneration>Reset.BodyGeneration && Flight->GetTelemetry().bCompletedPhysicsValid
        && !Flight->GetTelemetry().bControlsReady && Flight->GetTelemetry().ThrustN==0
        && Flight->GetTelemetry().PitchTrim==0 && Router->GetPitchTrimRate()==0);
    TestTrue(TEXT("Component retirement detaches synchronously before world teardown"),Flight->RetirePhysics());
    Actor->Destroy();
    GEngine->DestroyWorldContext(World);
    World->DestroyWorld(false); World->ReleasePhysicsScene();
    return !HasAnyErrors();
}
#endif
