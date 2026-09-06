#if WITH_DEV_AUTOMATION_TESTS
#include "Flight/SeaplaneChaosAdapter.h"
#include <limits>
#include "Flight/SeaplaneAircraftDataAsset.h"
#include "Flight/SeaplaneAircraftBodyComponent.h"
#include "Flight/SeaplaneFlightSnapshots.h"
#include "Components/BoxComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "HAL/FileManager.h"
#include "Misc/AutomationTest.h"
#include "Misc/CommandLine.h"
#include "Misc/EngineVersion.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Misc/SecureHash.h"
#include "Modules/ModuleManager.h"
#include "Physics/Experimental/PhysScene_Chaos.h"
#include "Physics/Experimental/PhysInterface_Chaos.h"
#include "PhysicsProxy/SingleParticlePhysicsProxy.h"
#include "PhysicsEngine/BodyInstance.h"
#include "PhysicsEngine/PhysicsSettings.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "PBDRigidsSolver.h"

namespace
{
using namespace SeaplanePhysicsBridge;
namespace Kernel = SeaplaneFlightKernel;
constexpr double TestMassKg = 1000.0;

TSharedRef<FJsonObject> VectorJson(const FVector& V)
{
    auto O = MakeShared<FJsonObject>();
    O->SetNumberField(TEXT("x"), V.X); O->SetNumberField(TEXT("y"), V.Y); O->SetNumberField(TEXT("z"), V.Z);
    return O;
}
FString HashBytes(const FString& Path)
{
    TArray<uint8> Bytes;
    if (!FFileHelper::LoadFileToArray(Bytes, *Path)) return TEXT("MISSING");
    return FSHA1::HashBuffer(Bytes.GetData(), Bytes.Num()).ToString().ToLower();
}
TSharedRef<FJsonObject> SourceIdentity()
{
    auto O = MakeShared<FJsonObject>();
    for (const TCHAR* File : {
        TEXT("Source/SeaplaneVR/Public/Flight/SeaplanePhysicsCommandBridge.h"),
        TEXT("Source/SeaplaneVR/Public/Flight/SeaplaneChaosAdapter.h"),
        TEXT("Source/SeaplaneVR/Private/Flight/SeaplaneChaosAdapter.cpp"),
        TEXT("Source/SeaplaneVR/Public/Flight/SeaplanePowerplant.h"),
        TEXT("Source/SeaplaneVR/Private/Flight/SeaplanePowerplant.cpp"),
        TEXT("Source/SeaplaneVR/Public/Flight/SeaplaneFlightKernel.h"),
        TEXT("Source/SeaplaneVR/Private/Flight/SeaplaneFlightKernel.cpp"),
        TEXT("Source/SeaplaneVR/Public/Flight/SeaplaneFlightSnapshots.h"),
        TEXT("Source/SeaplaneVR/Private/Flight/SeaplaneFlightSnapshots.cpp"),
        TEXT("Source/SeaplaneVR/Public/Flight/SeaplaneAircraftDataAsset.h"),
        TEXT("Source/SeaplaneVR/SeaplaneVR.Build.cs"),
        TEXT("Source/SeaplaneVRTests/SeaplaneVRTests.Build.cs"),
        TEXT("Source/SeaplaneVRTests/Private/Physics/SeaplaneChaosAdapterSpikeTest.cpp"),
        TEXT("Config/DefaultEngine.ini")})
        O->SetStringField(File, HashBytes(FPaths::Combine(FPaths::ProjectDir(), File)));
#if !IS_MONOLITHIC
    for (const FName Module : {FName(TEXT("SeaplaneVR")), FName(TEXT("SeaplaneVRTests"))})
    {
        const FString Path = FModuleManager::Get().GetModuleFilename(Module);
        O->SetStringField(Module.ToString() + TEXT("_module_path"), Path);
        O->SetStringField(Module.ToString() + TEXT("_module_sha1"), HashBytes(Path));
    }
#endif
    return O;
}

// The world is not registered as a gameplay context and has no game mode, map assets
// or flight actor. We drive only its real synchronous physics scene at explicit frame
// intervals. This measures solver behavior, not render pacing or headset performance.
class FAdapterWorld
{
public:
    explicit FAdapterWorld(FAutomationTestBase& InTest, bool bManagedBody=false) : Test(InTest)
    {
        const auto* Settings = GetDefault<UPhysicsSettings>();
        MaxStep = Settings->MaxSubstepDeltaTime; MaxSteps = Settings->MaxSubsteps;
        Test.TestTrue(TEXT("Project uses finite positive synchronous substep settings"),
            Settings->bSubstepping && !Settings->bTickPhysicsAsync && !Settings->bSubsteppingAsync
            && FMath::IsFinite(MaxStep) && MaxStep > 0 && MaxSteps > 0 && MaxSteps <= 16);
        if (Test.HasAnyErrors()) return;
        const auto Init = UWorld::InitializationValues().AllowAudioPlayback(false).RequiresHitProxies(false)
            .CreatePhysicsScene(true).ShouldSimulatePhysics(true).CreateNavigation(false)
            .CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
        World = UWorld::CreateWorld(EWorldType::Game, false, NAME_None, nullptr, true,
            ERHIFeatureLevel::Num, &Init);
        if (!World || !World->GetPhysicsScene()) { Test.AddError(TEXT("Isolated physics world creation failed")); return; }
        Scene = World->GetPhysicsScene();
        Actor = World->SpawnActor<AActor>();
        if (!Actor) { Test.AddError(TEXT("Isolated probe actor creation failed")); return; }
        Body = bManagedBody ? static_cast<UBoxComponent*>(NewObject<USeaplaneAircraftBodyComponent>(Actor, TEXT("AdapterProbeBody")))
            : NewObject<UBoxComponent>(Actor, TEXT("AdapterProbeBody"));
        Actor->SetRootComponent(Body); Actor->AddInstanceComponent(Body);
        Body->InitBoxExtent(FVector(50, 25, 10));
        Body->SetMobility(EComponentMobility::Movable);
        Body->SetCollisionProfileName(TEXT("PhysicsActor"));
        Body->SetGenerateOverlapEvents(false);
        Body->RegisterComponent();
        PrepareBody();
        FString Error;
        if (!SeaplaneFlightSnapshots::CopyTuningOnGameThread(*GetDefault<USeaplaneAircraftDataAsset>(), Tuning, Error))
        { Test.AddError(Error); return; }
        Tuning.MassKg = TestMassKg; Tuning.PropellerStationM={}; // pure forward impulse, free roll reaction
        Tuning.CL0 = 0; Tuning.CD0 = 0; Tuning.InducedK = 0; Tuning.Cm0 = 0;
        Water.Kind = Kernel::EWaterKind::Disabled;
        Test.TestTrue(TEXT("Isolated powerplant tuning is valid"), Kernel::ValidateTuning(Tuning));
        Tick(1.0f / 60.0f, false); // create internal body before adapter registration
        bReady = !Test.HasAnyErrors() && Body->GetBodyInstance() && Body->GetBodyInstance()->ActorHandle;
        Test.TestTrue(TEXT("The initialized probe has an actual Chaos body handle"), bReady);
    }
    ~FAdapterWorld()
    {
        if (World)
        {
            FSeaplaneRetirementTicket Ticket;
            if (Scene) Bridge.BeginRetirement_External(*Scene, Ticket);
            DestroyWorld(); // callback storage remains owned through normal solver destruction
        }
    }
    void PrepareBody()
    {
        Body->SetEnableGravity(false); Body->SetLinearDamping(0); Body->SetAngularDamping(0);
        Body->SetSimulatePhysics(true); Body->SetMassOverrideInKg(NAME_None, TestMassKg, true);
        // A dry zero-gravity timing fixture must not sleep during its neutral reset.
        // This setting is isolated to the test body; production sleep/wake remains
        // unsupported and the earlier sleeping-body failure is preserved separately.
        bool bNeverSleep = false;
        const bool bSetSleep = FPhysicsCommand::ExecuteWrite(Body->GetBodyInstance()->ActorHandle,
            [&](const FPhysicsActorHandle& PhysicsHandle)
            {
                PhysicsHandle->GetGameThreadAPI().SetSleepType(Chaos::ESleepType::NeverSleep);
                bNeverSleep = PhysicsHandle->GetGameThreadAPI().SleepType() == Chaos::ESleepType::NeverSleep;
            });
        Test.TestTrue(TEXT("Dry timing fixture explicitly reads back NeverSleep"), bSetSleep && bNeverSleep);
        Body->SetPhysicsLinearVelocity(FVector::ZeroVector);
        Body->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
        Body->WakeAllRigidBodies();
        Test.TestTrue(TEXT("Probe body mass readback is 1000 kg"), FMath::IsNearlyEqual(Body->GetMass(), TestMassKg, 0.01));
    }
    bool Register()
    {
        ++Generation; Sequence = 0;
        Test.TestTrue(TEXT("One adapter registers against the actual isolated body/solver"),
            Bridge.Register_External(*Scene, Body->GetBodyInstance()->ActorHandle, Generation, Tuning, Water, MaxStep, 0.25));
        return !Test.HasAnyErrors();
    }
    bool Publish(ECommandKind Kind, bool bThrust = false)
    {
        FCommandPacket P;
        P.BodyGeneration = Generation; P.Epoch = 1; P.Sequence = ++Sequence; P.Kind = Kind;
        P.SampleSimulationTimeSeconds = Scene->GetSolver()->GetSolverTime(); // after completion barrier
        P.ValidUntilSimulationTimeSeconds = P.SampleSimulationTimeSeconds + 0.2;
        P.Controls.Throttle = bThrust ? 1 : 0; P.Controls.bEngine = bThrust;
        Test.TestTrue(TEXT("Command publication accepted"), Bridge.Publish_External(P, Frame + 1));
        return !Test.HasAnyErrors();
    }
    bool Arm()
    {
        if (!Register() || !Publish(ECommandKind::Reset)) return false;
        Tick(1.0f / 60.0f);
        if (!Records.Num()) { Test.AddError(TEXT("Reset produced no callback acknowledgement")); return false; }
        Test.TestTrue(TEXT("Reset is observed after integration and remains neutral"),
            Records.Last().bPostIntegrateObserved && Records.Last().bWaitingForResume && !Records.Last().Faults);
        if (Test.HasAnyErrors()) return false;
        if (!Publish(ECommandKind::ResumeNeutral)) return false;
        Tick(1.0f / 60.0f);
        return !Test.HasAnyErrors();
    }
    void Tick(float RequestedDt, bool bDrain = true)
    {
        ++Frame;
        const FVector Gravity = FVector::ZeroVector;
        Scene->SetUpForFrame(&Gravity, RequestedDt, 0, RequestedDt, MaxStep, MaxSteps, true);
        Body->WakeAllRigidBodies();
        Scene->StartFrame(); Scene->WaitPhysScenes(); Scene->EndFrame();
        if (bDrain) Bridge.ReadAllAfterPhysics_External(Frame, Records);
        else Records.Reset();
    }
    void DestroyWorld()
    {
        if (Scene) Scene->WaitPhysScenes();
        // Public engine teardown API, also used by UWorld::FinishDestroy. This tests
        // pending removal during solver destruction without an invented future tick.
        if (World) { World->DestroyWorld(false); World->ReleasePhysicsScene(); }
        Scene = nullptr; World = nullptr; Body = nullptr; Actor = nullptr;
    }
    FAutomationTestBase& Test;
    UWorld* World = nullptr;
    FPhysScene* Scene = nullptr;
    AActor* Actor = nullptr;
    UBoxComponent* Body = nullptr;
    FSeaplaneChaosAdapter Bridge;
    Kernel::FTuningSnapshot Tuning{};
    Kernel::FWaterSnapshot Water{};
    TArray<FStepOutput> Records;
    uint64 Frame = 0, Generation = 0, Sequence = 0;
    float MaxStep = 0;
    int32 MaxSteps = 0;
    bool bReady = false;
};

TSharedRef<FJsonObject> RunCase(FAutomationTestBase& Test, float Hz, bool bHitch)
{
    auto Case = MakeShared<FJsonObject>();
    Case->SetNumberField(TEXT("frame_hz"), Hz); Case->SetBoolField(TEXT("hitch"), bHitch);
    FAdapterWorld Probe(Test);
    if (!Probe.bReady || !Probe.Arm())
    {
        Case->SetStringField(TEXT("status"), TEXT("SETUP_FAILED"));
        Case->SetNumberField(TEXT("max_step_seconds"), Probe.MaxStep);
        Case->SetNumberField(TEXT("max_substeps"), Probe.MaxSteps);
        if (Probe.Scene) Case->SetNumberField(TEXT("setup_solver_time"), Probe.Scene->GetSolver()->GetSolverTime());
        if (Probe.Body) Case->SetBoolField(TEXT("setup_body_awake"), Probe.Body->IsAnyRigidBodyAwake());
        TArray<TSharedPtr<FJsonValue>> SetupRecords;
        for (const auto& Output : Probe.Records)
        {
            auto Step = MakeShared<FJsonObject>();
            Step->SetNumberField(TEXT("callback"), Output.CallbackSequence);
            Step->SetNumberField(TEXT("generation"), Output.BodyGeneration);
            Step->SetNumberField(TEXT("epoch"), Output.Epoch);
            Step->SetNumberField(TEXT("input_sequence"), Output.InputSequence);
            Step->SetNumberField(TEXT("reset_ack_sequence"), Output.ResetAckSequence);
            Step->SetNumberField(TEXT("time"), Output.SimulationTimeSeconds);
            Step->SetNumberField(TEXT("dt"), Output.DeltaSeconds);
            Step->SetNumberField(TEXT("faults"), Output.Faults);
            Step->SetBoolField(TEXT("post_integrate"), Output.bPostIntegrateObserved);
            Step->SetBoolField(TEXT("waiting"), Output.bWaitingForResume);
            Step->SetBoolField(TEXT("applied_force"), Output.bAppliedForce);
            Step->SetBoolField(TEXT("on_game_thread"), Output.bOnGameThread);
            Step->SetBoolField(TEXT("in_physics_context"), Output.bInPhysicsContext);
            SetupRecords.Add(MakeShared<FJsonValueObject>(Step));
        }
        Case->SetArrayField(TEXT("setup_records"), SetupRecords);
        return Case;
    }
    Case->SetNumberField(TEXT("max_step_seconds"), Probe.MaxStep);
    Case->SetNumberField(TEXT("max_substeps"), Probe.MaxSteps);
    Case->SetStringField(TEXT("fixture_sleep_type"), TEXT("NeverSleep"));
    const FVector InitialVelocity = Probe.Body->GetPhysicsLinearVelocity();
    double IntegratedTime = 0, ExpectedTime = 0;
    double ExpectedPositionX = Probe.Body->GetComponentLocation().X, ExpectedVelocityX = InitialVelocity.X;
    uint64 LastCallback = Probe.Records.Num() ? Probe.Records.Last().CallbackSequence : 0;
    TArray<TSharedPtr<FJsonValue>> Frames;
    bool bObservedCrank=false, bObservedThrust=false;
    for (int32 I = 0; I < 360 && !Test.HasAnyErrors(); ++I)
    {
        const float RequestedDt = bHitch && I == 6 ? 0.2f : 1.0f / Hz;
        const double AcceptedDt = FMath::Min(RequestedDt, Probe.MaxStep * Probe.MaxSteps);
        const int32 ExpectedSteps = FMath::Clamp(FMath::CeilToInt(AcceptedDt / Probe.MaxStep), 1, Probe.MaxSteps);
        const double BeforeTime = Probe.Scene->GetSolver()->GetSolverTime();
        if (!Probe.Publish(ECommandKind::Continuous, true)) break;
        // A no-force immediate callback captures the old API's actual multiplicity.
        int32 ImmediateCount = 0; double ImmediateDt = 0; bool bImmediateOnGT = false;
        FCalculateCustomPhysics Immediate;
        Immediate.BindLambda([&](float Dt, FBodyInstance*) { ++ImmediateCount; ImmediateDt = Dt; bImmediateOnGT = IsInGameThread(); });
        const FVector Gravity = FVector::ZeroVector;
        Probe.Scene->SetUpForFrame(&Gravity, RequestedDt, 0, RequestedDt, Probe.MaxStep, Probe.MaxSteps, true);
        Probe.Body->GetBodyInstance()->AddCustomPhysics(Immediate);
        Test.TestTrue(TEXT("Old custom delegate runs once immediately on GT"), ImmediateCount == 1 && bImmediateOnGT);
        Probe.Tick(RequestedDt);
        Test.TestEqual(TEXT("Callback count matches configured integration step split"), Probe.Records.Num(), ExpectedSteps);
        auto Frame = MakeShared<FJsonObject>();
        Frame->SetNumberField(TEXT("frame"), Probe.Frame);
        Frame->SetNumberField(TEXT("requested_dt"), RequestedDt);
        Frame->SetNumberField(TEXT("accepted_dt"), AcceptedDt);
        Frame->SetNumberField(TEXT("solver_before"), BeforeTime);
        Frame->SetNumberField(TEXT("solver_after"), Probe.Scene->GetSolver()->GetSolverTime());
        Frame->SetNumberField(TEXT("immediate_callback_count"), ImmediateCount);
        Frame->SetNumberField(TEXT("immediate_callback_dt"), ImmediateDt);
        Frame->SetBoolField(TEXT("immediate_callback_on_gt"), bImmediateOnGT);
        TArray<TSharedPtr<FJsonValue>> Steps;
        double FrameTime = 0;
        for (const auto& Output : Probe.Records)
        {
            Test.TestTrue(TEXT("Every callback is complete, current, fault-free and applies known force"),
                Output.bPostIntegrateObserved && !Output.Faults && Output.bAppliedForce && !Output.bWaitingForResume
                && Output.BodyGeneration == Probe.Generation && Output.Epoch == 1 && Output.InputSequence == Probe.Sequence
                && Output.CallbackSequence == ++LastCallback);
            Test.TestTrue(TEXT("Callback delta matches actual solver split"), FMath::IsNearlyEqual(Output.DeltaSeconds, AcceptedDt / ExpectedSteps, 1.0e-6));
            Test.TestTrue(TEXT("Callback time follows the integrated sequence"), FMath::IsNearlyEqual(Output.SimulationTimeSeconds, BeforeTime + FrameTime, 1.0e-5));
            Test.TestTrue(TEXT("Pure SI wrench contains the solved interval propeller load exactly once"),
                FMath::IsNearlyEqual(Output.Kernel.ForceWorldN.X, Output.Kernel.Powerplant.AppliedThrustN, 0.001)
                && FMath::Abs(Output.Kernel.ForceWorldN.Y) < 0.001 && FMath::Abs(Output.Kernel.ForceWorldN.Z) < 0.001);
            bObservedCrank|=Output.Kernel.Powerplant.Mode==SeaplanePowerplant::EMode::Crank;
            bObservedThrust|=Output.Kernel.ThrustN>100;
            // Independent body impulse from every applied SI load. Use requested
            // interval/split; count/time assertions detect missing or duplicate callbacks.
            ExpectedVelocityX += 100.0*Output.Kernel.Powerplant.AppliedThrustN/TestMassKg*AcceptedDt/ExpectedSteps;
            ExpectedPositionX += ExpectedVelocityX*AcceptedDt/ExpectedSteps;
            FrameTime += Output.DeltaSeconds;
            auto Step = MakeShared<FJsonObject>();
            Step->SetNumberField(TEXT("callback"), Output.CallbackSequence);
            Step->SetNumberField(TEXT("input_sequence"), Output.InputSequence);
            Step->SetNumberField(TEXT("body_generation"), Output.BodyGeneration);
            Step->SetNumberField(TEXT("epoch"), Output.Epoch);
            Step->SetNumberField(TEXT("time"), Output.SimulationTimeSeconds);
            Step->SetNumberField(TEXT("dt"), Output.DeltaSeconds);
            Step->SetNumberField(TEXT("faults"), Output.Faults);
            Step->SetBoolField(TEXT("on_game_thread"), Output.bOnGameThread);
            Step->SetBoolField(TEXT("physics_context_known"), Output.bPhysicsContextKnown);
            Step->SetBoolField(TEXT("in_physics_context"), Output.bInPhysicsContext);
            Step->SetBoolField(TEXT("post_integrate"), Output.bPostIntegrateObserved);
            Step->SetNumberField(TEXT("force_x_n"), Output.Kernel.ForceWorldN.X);
            Step->SetNumberField(TEXT("shaft_rpm"),Output.Kernel.Powerplant.Rpm);
            Step->SetNumberField(TEXT("engine_mode"),int32(Output.Kernel.Powerplant.Mode));
            Steps.Add(MakeShared<FJsonValueObject>(Step));
        }
        IntegratedTime += FrameTime; ExpectedTime += AcceptedDt;
        // Native body readback below is independent of the force producer.
        const FVector Velocity = Probe.Body->GetPhysicsLinearVelocity();
        const double ExpectedVx = ExpectedVelocityX;
        Test.TestTrue(TEXT("Completed body velocity proves the known force impulse and SI conversion"),
            FMath::Abs(Velocity.X - ExpectedVx) <= 0.02 && FMath::Abs(Velocity.Y) <= 0.01 && FMath::Abs(Velocity.Z) <= 0.01);
        Test.TestTrue(TEXT("Callback time sum equals the accepted simulated interval"), FMath::IsNearlyEqual(IntegratedTime, ExpectedTime, 1.0e-5));
        Test.TestTrue(TEXT("Completed GT component pose follows the just-integrated body"),
            FMath::Abs(Probe.Body->GetComponentLocation().X - ExpectedPositionX) <= 0.02);
        Frame->SetObjectField(TEXT("completed_velocity_cm_s"), VectorJson(Velocity));
        Frame->SetObjectField(TEXT("completed_position_cm"), VectorJson(Probe.Body->GetComponentLocation()));
        Frame->SetNumberField(TEXT("expected_velocity_x_cm_s"), ExpectedVx);
        Frame->SetNumberField(TEXT("expected_position_x_cm"), ExpectedPositionX);
        Frame->SetArrayField(TEXT("steps"), Steps);
        Frames.Add(MakeShared<FJsonValueObject>(Frame));
    }
    Test.TestTrue(TEXT("Timing fixture actually cranked and produced nonzero impulse"),bObservedCrank&&bObservedThrust);
    Case->SetArrayField(TEXT("frames"), Frames);
    Case->SetNumberField(TEXT("integrated_time"), IntegratedTime);
    // Repeated body recreation after explicit detachment and actual retirement.
    int32 Recreated = 0;
    for (int32 I = 0; I < 2 && !Test.HasAnyErrors(); ++I)
    {
        FSeaplaneRetirementTicket Ticket;
        const FVector Before = Probe.Body->GetPhysicsLinearVelocity();
        Test.TestTrue(TEXT("Component teardown detaches body without waiting a future frame"), Probe.Bridge.BeginRetirement_External(*Probe.Scene, Ticket));
        Test.TestTrue(TEXT("Detached ticket permits body release"), Ticket.CanReleaseBody());
        Probe.Tick(1.0f / 60.0f, false);
        Test.TestTrue(TEXT("Normal scene step acknowledges solver-owned retirement"), Ticket.IsRetired());
        Test.TestTrue(TEXT("Retired force does not persist on the old body"), Probe.Body->GetPhysicsLinearVelocity().Equals(Before, 0.02));
        Probe.Body->RecreatePhysicsState(); Probe.PrepareBody(); Probe.Tick(1.0f / 60.0f, false);
        if (!Probe.Arm()) break;
        if (!Probe.Publish(ECommandKind::Continuous, true)) break;
        for(int32 StartFrame=0;StartFrame<90;++StartFrame)
        {
            if(!Probe.Publish(ECommandKind::Continuous,true)) break;
            Probe.Tick(1.0f/60.0f);
        }
        Test.TestTrue(TEXT("Recreated body consumes the new generation, starts and moves under force"),
            Probe.Records.Num() > 0 && Probe.Records.Last().BodyGeneration == Probe.Generation
            && !Probe.Records.Last().Faults && Probe.Body->GetPhysicsLinearVelocity().X > 0);
        ++Recreated;
    }
    Case->SetNumberField(TEXT("body_recreations"), Recreated);
    FSeaplaneRetirementTicket Teardown;
    const bool Detached = Probe.Bridge.BeginRetirement_External(*Probe.Scene, Teardown);
    Test.TestTrue(TEXT("World teardown body detaches before scene destruction"), Detached);
    Case->SetBoolField(TEXT("retired_before_world_destroy"), Teardown.IsRetired());
    Probe.DestroyWorld();
    Test.TestTrue(TEXT("World/scene destruction acknowledges queued callback deletion without another frame"), Teardown.IsRetired());
    Case->SetBoolField(TEXT("retired_after_world_destroy"), Teardown.IsRetired());
    Case->SetStringField(TEXT("status"), Test.HasAnyErrors() ? TEXT("FAIL") : TEXT("PASS"));
    return Case;
}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneChaosAdapterExecutionTest,
    "SeaplaneVR.Physics.AdapterExecution",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)
bool FSeaplaneChaosAdapterExecutionTest::RunTest(const FString& Parameters)
{
    auto Report = MakeShared<FJsonObject>();
    const FString RunId = FGuid::NewGuid().ToString(EGuidFormats::Digits);
    Report->SetStringField(TEXT("run_id"), RunId);
    Report->SetStringField(TEXT("started_utc"), FDateTime::UtcNow().ToIso8601());
    Report->SetStringField(TEXT("test"), TEXT("SeaplaneVR.Physics.AdapterExecution"));
    Report->SetStringField(TEXT("engine"), FEngineVersion::Current().ToString());
    Report->SetStringField(TEXT("scope"), TEXT("Isolated real physics scene; explicit frame intervals; inactive flight adapter spike"));
    Report->SetStringField(TEXT("limitations"), TEXT("NeverSleep dry timing fixture only; production sleeping-body activation remains unsupported. No live FlightModel activation, rendered frame pacing, torque impulse, allocation trace, headset or production map acceptance. Source SHA1/current module hashes require a matching build receipt."));
    const auto Before = SourceIdentity();
    Report->SetObjectField(TEXT("source_and_modules_sha1_before"), Before);
    for (const auto& Pair : Before->Values)
        TestFalse(FString::Printf(TEXT("Required source/module exists: %s"), *Pair.Key), Pair.Value->AsString() == TEXT("MISSING"));
    TArray<TSharedPtr<FJsonValue>> Cases;
    for (const float Hz : {60.0f, 90.0f, 120.0f})
        if (!HasAnyErrors()) Cases.Add(MakeShared<FJsonValueObject>(RunCase(*this, Hz, false)));
    if (!HasAnyErrors()) Cases.Add(MakeShared<FJsonValueObject>(RunCase(*this, 60.0f, true)));
    Report->SetArrayField(TEXT("cases"), Cases);
    TestEqual(TEXT("All four requested frame-interval scenarios executed"), Cases.Num(), 4);
    // Real solver/queue token proof. This exercises the adapter's scene boundary,
    // not a player fade, geometry sweep or actual mooring joint application.
    if (!HasAnyErrors())
    {
        FAdapterWorld Probe(*this);
        if (Probe.bReady && Probe.Arm())
        {
            uint64 Epoch=1, Events=0, Completed=0;
            const auto PublishEdge=[&](EGameThreadTransition Kind)
            {
                FCommandPacket P;P.BodyGeneration=Probe.Generation;P.Epoch=++Epoch;P.Sequence=++Probe.Sequence;
                P.Kind=ECommandKind::Reset;P.TransitionKind=Kind;
                P.TransitionSequence=Kind==EGameThreadTransition::None?0:++Events;
                P.SampleSimulationTimeSeconds=Probe.Scene->GetSolver()->GetSolverTime();
                P.ValidUntilSimulationTimeSeconds=P.SampleSimulationTimeSeconds+.2;
                TestTrue(TEXT("Actual semantic edge enters the bounded native queue"),Probe.Bridge.Publish_External(P,Probe.Frame+1));
                return FGameThreadTransitionToken{Probe.Generation,Epoch,P.TransitionSequence,Kind};
            };
            for(int Event=0;Event<100&&!HasAnyErrors();++Event)
            {
                const auto Token=PublishEdge(Event%2?EGameThreadTransition::MooringRelease:EGameThreadTransition::MooringCapture);
                TestFalse(TEXT("Queued edge alone is not a solver acknowledgement"),Probe.Bridge.CanApplyTransition_External(Token,Probe.Frame+1));
                Probe.Tick(1.f/60.f);
                TestTrue(TEXT("Semantic acknowledgement has actual integration observations"),Probe.Records.Num()>1);
                for(const auto& Ack:Probe.Records)
                    TestTrue(TEXT("Every native substep repeats one acknowledged event without replay"),
                        Ack.bPostIntegrateObserved&&!Ack.Faults&&Ack.bWaitingForResume
                        &&Ack.Transition.Matches(Token)&&Ack.TransitionCount==Events
                        &&Ack.Kernel.Powerplant.Mode==SeaplanePowerplant::EMode::Off&&Ack.Kernel.Powerplant.Rpm==0);
                TestFalse(TEXT("Native token cannot apply in its acknowledgement frame"),Probe.Bridge.CompleteTransition_External(Token,Probe.Frame));
                auto Wrong=Token;++Wrong.BodyGeneration;
                TestFalse(TEXT("Native token cannot cross body generations"),Probe.Bridge.CanApplyTransition_External(Wrong,Probe.Frame+1));
                TestTrue(TEXT("Following external boundary accepts the exact token once"),Probe.Bridge.CompleteTransition_External(Token,Probe.Frame+1));
                TestFalse(TEXT("Native completion cannot be replayed"),Probe.Bridge.CompleteTransition_External(Token,Probe.Frame+1));
                FCommandPacket Resume;Resume.BodyGeneration=Probe.Generation;Resume.Epoch=Epoch;Resume.Sequence=++Probe.Sequence;
                Resume.Kind=ECommandKind::ResumeNeutral;Resume.SampleSimulationTimeSeconds=Probe.Scene->GetSolver()->GetSolverTime();
                Resume.ValidUntilSimulationTimeSeconds=Resume.SampleSimulationTimeSeconds+.2;
                TestTrue(TEXT("Native neutral resume follows explicit GT token completion"),Probe.Bridge.Publish_External(Resume,Probe.Frame+1));
                Probe.Tick(1.f/60.f);
                TestTrue(TEXT("Resumed native callbacks retain exactly one event per request"),
                    Probe.Records.Num()>0&&!Probe.Records.Last().Faults&&!Probe.Records.Last().bWaitingForResume
                    &&Probe.Records.Last().TransitionCount==Events);
                if(!HasAnyErrors())++Completed;
            }
            const auto Cancelled=PublishEdge(EGameThreadTransition::MooringCapture);
            Probe.Tick(1.f/60.f);
            TestTrue(TEXT("Cancellation negative control starts with an applicable token"),Probe.Bridge.CanApplyTransition_External(Cancelled,Probe.Frame+1));
            PublishEdge(EGameThreadTransition::None);
            TestFalse(TEXT("New reset publication immediately cancels stale transition permission"),Probe.Bridge.CanApplyTransition_External(Cancelled,Probe.Frame+1));
            Probe.Tick(1.f/60.f);
            TestTrue(TEXT("Solver observes cancellation without another semantic event"),
                Probe.Records.Num()>0&&!Probe.Records.Last().Faults&&!Probe.Records.Last().Transition.IsValid()
                &&Probe.Records.Last().TransitionCount==101);
            const auto Faulted=PublishEdge(EGameThreadTransition::MooringCapture);
            Probe.Tick(1.f/60.f);
            TestTrue(TEXT("Producer-fault negative control starts with permission"),Probe.Bridge.CanApplyTransition_External(Faulted,Probe.Frame+1));
            FCommandPacket Early;Early.BodyGeneration=Probe.Generation;Early.Epoch=Epoch;Early.Sequence=++Probe.Sequence;
            Early.Kind=ECommandKind::ResumeNeutral;Early.SampleSimulationTimeSeconds=Probe.Scene->GetSolver()->GetSolverTime();
            Early.ValidUntilSimulationTimeSeconds=Early.SampleSimulationTimeSeconds+.2;
            TestFalse(TEXT("Native producer rejects resume before scene completion"),Probe.Bridge.Publish_External(Early,Probe.Frame+1));
            TestFalse(TEXT("Rejected publication immediately revokes transition permission"),Probe.Bridge.CanApplyTransition_External(Faulted,Probe.Frame+1));
            PublishEdge(EGameThreadTransition::None);Probe.Tick(1.f/60.f);
            const auto Retired=PublishEdge(EGameThreadTransition::MooringRelease);
            Probe.Tick(1.f/60.f);
            TestTrue(TEXT("Retirement negative control starts with fresh permission"),Probe.Bridge.CanApplyTransition_External(Retired,Probe.Frame+1));
            FSeaplaneRetirementTicket Ticket;
            TestTrue(TEXT("Pending semantic operation permits normal callback retirement"),Probe.Bridge.BeginRetirement_External(*Probe.Scene,Ticket));
            TestFalse(TEXT("Detached callback cannot authorize pending scene work"),Probe.Bridge.CanApplyTransition_External(Retired,Probe.Frame+1));
            Probe.DestroyWorld();
            TestTrue(TEXT("Semantic callback lifetime completes during scene destruction"),Ticket.IsRetired());
            Report->SetNumberField(TEXT("semantic_transitions_completed"),Completed);
            Report->SetNumberField(TEXT("semantic_transitions_cancelled"),1);
            Report->SetNumberField(TEXT("semantic_transitions_producer_fault"),1);
            Report->SetNumberField(TEXT("semantic_transitions_retired"),1);
            AddInfo(FString::Printf(TEXT("MOORING_NATIVE_BRIDGE completed=%llu observed_events=%llu cancelled=1 producer_fault=1 retired=1 no_scene_application=true"),Completed,Events));
        }
    }
    // Queue register+remove before any callback has run, then destroy the world.
    if (!HasAnyErrors())
    {
        FAdapterWorld Probe(*this);
        if (Probe.bReady && Probe.Register())
        {
            FSeaplaneRetirementTicket Ticket;
            TestTrue(TEXT("Immediate retirement before first callback detaches successfully"), Probe.Bridge.BeginRetirement_External(*Probe.Scene, Ticket));
            Probe.DestroyWorld();
            TestTrue(TEXT("Register/remove in the same queued interval retires during world destruction"), Ticket.IsRetired());
            Report->SetBoolField(TEXT("immediate_registration_teardown"), Ticket.IsRetired());
        }
    }
    const auto After = SourceIdentity();
    Report->SetObjectField(TEXT("source_and_modules_sha1_after"), After);
    TestEqual(TEXT("Source/module identity inventory is unchanged"), After->Values.Num(), Before->Values.Num());
    for (const auto& Pair : Before->Values)
    {
        FString Current;
        TestTrue(FString::Printf(TEXT("Required source/module stayed unchanged: %s"), *Pair.Key),
            After->TryGetStringField(Pair.Key, Current) && Current == Pair.Value->AsString());
    }
    Report->SetStringField(TEXT("status"), HasAnyErrors() ? TEXT("FAIL") : TEXT("PASS"));
    Report->SetStringField(TEXT("completed_utc"), FDateTime::UtcNow().ToIso8601());
    FString Path;
    if (!FParse::Value(FCommandLine::Get(), TEXT("SeaplaneAdapterEvidence="), Path))
        Path = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Automation"), TEXT("ChaosAdapterSpike-") + RunId + TEXT(".json"));
    IFileManager::Get().MakeDirectory(*FPaths::GetPath(Path), true);
    FString Json;
    const auto Writer = TJsonWriterFactory<>::Create(&Json);
    TestTrue(TEXT("Complete spike evidence serializes and saves"),
        FJsonSerializer::Serialize(Report, Writer) && FFileHelper::SaveStringToFile(Json, *Path, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM));
    AddInfo(FString::Printf(TEXT("SEAPLANE_ADAPTER_EVIDENCE path=%s status=%s"), *Path, HasAnyErrors() ? TEXT("FAIL") : TEXT("PASS")));
    return !HasAnyErrors();
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneChaosTorqueComTest, "SeaplaneVR.Physics.TorqueComImpulse",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FSeaplaneChaosTorqueComTest::RunTest(const FString&)
{
    FAdapterWorld Probe(*this);
    if (!Probe.bReady) return false;
    Probe.Tuning.PanelCount = 1;
    Probe.Tuning.Panels[0] = {{1,0,0},0.001f,1.0f,0.001f,false};
    Probe.Tuning.ProbeDampingNsPerM = 0;
    Probe.Tuning.WaterLinearDragNsPerM = 0;
    Probe.Tuning.WaterQuadDragCdA = 0;
    Probe.Tuning.PlaningSkinFrictionCd = 0;
    Probe.Water.Kind = Kernel::EWaterKind::Flat; Probe.Water.HeightM = 0.5;
    Probe.Body->SetCenterOfMass(FVector(10,0,0));
    if (!Probe.Arm()) return false;
    Probe.Body->SetWorldLocationAndRotation(FVector::ZeroVector, FRotator::ZeroRotator, false, nullptr, ETeleportType::TeleportPhysics);
    Probe.Body->SetPhysicsLinearVelocity(FVector::ZeroVector);
    Probe.Body->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
    const FVector Inertia = Probe.Body->GetInertiaTensor();
    const FVector ComCm = Probe.Body->GetCenterOfMass();
    TestTrue(TEXT("The test has a measured nonzero 10cm COM offset"), ComCm.Equals(FVector(10,0,0),0.001));
    if (!Probe.Publish(ECommandKind::Continuous)) return false;
    constexpr float Dt = 0.001f;
    Probe.Tick(Dt);
    if (!TestEqual(TEXT("Single bounded torque measurement step"),Probe.Records.Num(),1)) return false;
    const auto& Step=Probe.Records.Last();
    // A GT teleport request is not evidence of the precise pre-step PT pose.
    // Derive the independent pressure/lever-arm expectation from the measured
    // rigid-state input, authored panel, known density/gravity, and actual inertia.
    const auto& Rigid=Step.Kernel.RigidState;
    const auto& Q=Rigid.RotationBodyToWorld;
    const FQuat Rotation(Q.X,Q.Y,Q.Z,Q.W);
    const FVector OriginM(Rigid.PositionWorldM.X,Rigid.PositionWorldM.Y,Rigid.PositionWorldM.Z);
    const FVector CenterM(Rigid.CenterOfMassWorldM.X,Rigid.CenterOfMassWorldM.Y,Rigid.CenterOfMassWorldM.Z);
    const FVector PanelM=OriginM+Rotation.RotateVector(FVector(1,0,0));
    const double Depth=FMath::Clamp(0.5-PanelM.Z,0.0,1.0);
    const double ForceN=1000.0*9.81*static_cast<double>(Probe.Tuning.Panels[0].VolumeM3)*Depth;
    const FVector TorqueNmVector=FVector::CrossProduct(PanelM-CenterM,FVector(0,0,ForceN));
    const double TorqueNm=TorqueNmVector.Y;
    const FVector TorqueLocalUE=Rotation.UnrotateVector(TorqueNmVector*10000.0);
    const FVector AccelerationWorld=Rotation.RotateVector(TorqueLocalUE/Inertia);
    const double ExpectedVz=Rigid.LinearVelocityWorldMps.Z*100.0+ForceN*100.0/TestMassKg*static_cast<double>(Dt);
    const double ExpectedWy=Rigid.AngularVelocityWorldRadps.Y+AccelerationWorld.Y*static_cast<double>(Dt);
    const FVector V=Probe.Body->GetPhysicsLinearVelocity();
    const FVector W=Probe.Body->GetPhysicsAngularVelocityInRadians();
    TestTrue(TEXT("Panel lever arm is measured from actual COM, not body origin"),
        (CenterM-OriginM).Equals(Rotation.RotateVector(FVector(0.1,0,0)),1e-6)
        && FMath::Abs(Step.Kernel.HydroTorqueWorldNm.Y-TorqueNm)<1e-5);
    TestTrue(TEXT("Actual SI force impulse converts N to kg cm/s squared once"),FMath::Abs(V.Z-ExpectedVz)<1e-6);
    TestTrue(TEXT("Actual SI torque impulse converts Nm to kg cm squared/s squared once"),
        FMath::Abs(W.Y-ExpectedWy)<1e-7 && W.Y<0 && FMath::Abs(W.X)<1e-8 && FMath::Abs(W.Z)<1e-8);
    TestTrue(TEXT("Torque callback completes without fault"),Step.bPostIntegrateObserved && Step.bAppliedForce && !Step.Faults);
    AddInfo(FString::Printf(TEXT("TORQUE_COM dt_s=%.12g com_x_cm=%.12g inertia_y_kg_cm2=%.12g force_n=%.12g torque_nm=%.12g expected_vz_cm_s=%.12g actual_vz_cm_s=%.12g expected_wy_rad_s=%.12g actual_wy_rad_s=%.12g"),
        static_cast<double>(Dt),ComCm.X,Inertia.Y,ForceN,TorqueNm,ExpectedVz,V.Z,ExpectedWy,W.Y));
    // Independent actual-axis powerplant check. Warm only far enough to crank;
    // then measure a free body at rest with a known live COM offset. This is a
    // test fixture pose reset, not a production assist or a flight acceptance.
    FAdapterWorld EngineProbe(*this);
    if(!EngineProbe.bReady) return false;
    EngineProbe.Tuning.PropellerStationM={-1.05,0,1.95};
    EngineProbe.Body->SetCenterOfMass(FVector(10,0,20));
    if(!EngineProbe.Arm()) return false;
    for(int32 I=0;I<60;++I)
    {
        if(!EngineProbe.Publish(ECommandKind::Continuous,true)) return false;
        EngineProbe.Tick(1.f/60.f);
    }
    EngineProbe.Body->SetWorldLocationAndRotation(FVector::ZeroVector,FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
    EngineProbe.Body->SetPhysicsLinearVelocity(FVector::ZeroVector);
    EngineProbe.Body->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
    const FVector EngineInertia=EngineProbe.Body->GetInertiaTensor();
    if(!EngineProbe.Publish(ECommandKind::Continuous,true)) return false;
    EngineProbe.Tick(Dt);
    if(!TestEqual(TEXT("One native engine torque measurement step"),EngineProbe.Records.Num(),1)) return false;
    const auto& E=EngineProbe.Records.Last(); const auto& S=E.Kernel.RigidState; const auto& Plant=E.Kernel.Powerplant;
    const FQuat EQ(S.RotationBodyToWorld.X,S.RotationBodyToWorld.Y,S.RotationBodyToWorld.Z,S.RotationBodyToWorld.W);
    const FVector EC(S.CenterOfMassWorldM.X,S.CenterOfMassWorldM.Y,S.CenterOfMassWorldM.Z);
    const FVector EX(S.PositionWorldM.X,S.PositionWorldM.Y,S.PositionWorldM.Z);
    const FVector EV(S.LinearVelocityWorldMps.X,S.LinearVelocityWorldMps.Y,S.LinearVelocityWorldMps.Z);
    const FVector EW(S.AngularVelocityWorldRadps.X,S.AngularVelocityWorldRadps.Y,S.AngularVelocityWorldRadps.Z);
    TestTrue(TEXT("Engine axis fixture measures zero initial motion and actual COM"),
        EV.IsNearlyZero(1e-8)&&EW.IsNearlyZero(1e-8)&&(EC-EX).Equals(EQ.RotateVector(FVector(.1,0,.2)),1e-6));
    const FVector PropArm=FVector(-1.05,0,1.95)-EQ.UnrotateVector(EC-EX);
    const FVector EngineMoment=FVector::CrossProduct(PropArm,FVector(Plant.AppliedThrustN,0,0))
        +FVector(Plant.MountReactionNm,0,0);
    const FVector PredictedW=EQ.RotateVector(EngineMoment*10000./EngineInertia)*double(Dt);
    const FVector ActualW=EngineProbe.Body->GetPhysicsAngularVelocityInRadians();
    const FVector PredictedV=EQ.RotateVector(FVector(Plant.AppliedThrustN*100./TestMassKg*double(Dt),0,0));
    TestTrue(TEXT("Actual Chaos engine thrust and reaction match measured mass/inertia impulse"),
        !E.Faults&&E.bAppliedForce&&Plant.Rpm>100&&Plant.AppliedThrustN>10
        &&EngineProbe.Body->GetPhysicsLinearVelocity().Equals(PredictedV,1e-6)&&ActualW.Equals(PredictedW,1e-6));
    TestTrue(TEXT("Elevated positive thrust physically pitches nose down; negative-X rotor reacts positive X"),
        EngineMoment.Y>0&&ActualW.Y>0&&EngineMoment.X>0&&ActualW.X>0);
    AddInfo(FString::Printf(TEXT("POWERPLANT_NATIVE_IMPULSE rpm=%.6f thrust_n=%.6f arm_z_m=%.6f torque_x_nm=%.6f torque_y_nm=%.6f actual_wx=%.9f actual_wy=%.9f"),
        Plant.Rpm,Plant.AppliedThrustN,PropArm.Z,EngineMoment.X,EngineMoment.Y,ActualW.X,ActualW.Y));
    // Blender-derived full mass candidate. Independent golden tensor entries below
    // detect a lost principal rotation, misplaced CG or squared-unit conversion.
    FAdapterWorld MassProbe(*this,true);
    if (!MassProbe.bReady) return false;
    auto* Managed=CastChecked<USeaplaneAircraftBodyComponent>(MassProbe.Body);
    FSeaplaneMassProperties Mass;
    Mass.bEnabled=true; Mass.ReferenceMassKg=1400;
    Mass.CenterOfMassBodyM=FVector(.007243640932828624,2.9021501274460107e-7,.7497549441650512);
    Mass.PrincipalInertiaKgm2=FVector(4015.065698683796,4387.91998499452,6604.241237327269);
    Mass.PrincipalAxesBody=FQuat(.7056216482735272,-.7056183866359198,-.0458289186676855,.04583112635341877);
    FString MassError;
    const FVector HullExtent=Managed->GetUnscaledBoxExtent();
    TestTrue(TEXT("Full authored mass applies to a live native body"),Managed->ConfigureMassProperties(Mass,1400,MassError));
    const auto Native=Managed->GetNativeMassProperties();
    TestTrue(TEXT("Native mass frame is independent of collision hull"),Native.bValid
        && FMath::Abs(Native.MassKg-1400)<.01 && Managed->GetUnscaledBoxExtent()==HullExtent
        && Native.MassFrameLocal.GetLocation().Equals(Mass.CenterOfMassBodyM*100.,.0002));
    const auto TensorProduct=[&](const FVector& V)
    { return Native.MassFrameLocal.GetRotation().RotateVector(Native.PrincipalInertiaKgm2
        *Native.MassFrameLocal.GetRotation().UnrotateVector(V)); };
    TestTrue(TEXT("Native principal frame preserves the measured full body inertia and products"),
        TensorProduct(FVector(1,0,0)).Equals(FVector(4425.004672161357,.002770596434355986,284.282089299212),.002)
        && TensorProduct(FVector(0,1,0)).Equals(FVector(.002770596434355986,4015.065698721206,.008554314962920079),.002)
        && TensorProduct(FVector(0,0,1)).Equals(FVector(284.282089299212,.008554314962920079,6567.156550123025),.002));
    for (int32 BadIndex=0;BadIndex<7;++BadIndex)
    {
        auto Bad=Mass;
        if(BadIndex==0) Bad.PrincipalInertiaKgm2.X=0;
        if(BadIndex==1) Bad.PrincipalInertiaKgm2.Z=1e6; // impossible triangle
        if(BadIndex==2) Bad.PrincipalAxesBody.W+=.1;
        if(BadIndex==3) Bad.ReferenceMassKg=1300;
        if(BadIndex==4) Bad.CenterOfMassBodyM.Z=std::numeric_limits<double>::quiet_NaN();
        if(BadIndex==5) Bad.PrincipalInertiaKgm2.Y=std::numeric_limits<double>::infinity();
        if(BadIndex==6) Bad.Version=2;
        TestFalse(TEXT("Invalid authored mass refuses before native mutation"),Managed->ConfigureMassProperties(Bad,1400,MassError));
        TestTrue(TEXT("Refused candidate retains prior valid native mass"),Managed->VerifyMassProperties(1400,MassError));
    }
    for (int32 Pose=0;Pose<3;++Pose)
    {
        const FQuat BodyQ=FRotator(17*Pose,53*Pose,-29*Pose).Quaternion();
        Managed->SetWorldLocationAndRotation(FVector(300,-500,10000),BodyQ,false,nullptr,ETeleportType::TeleportPhysics);
        Managed->SetPhysicsLinearVelocity(FVector::ZeroVector);
        Managed->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
        MassProbe.Tick(.001f,false);
        const FVector LiveCom=Managed->GetCenterOfMass();
        TestTrue(TEXT("Native COM follows a rotated body without changing its component datum"),
            LiveCom.Equals(Managed->GetComponentTransform().TransformPosition(Mass.CenterOfMassBodyM*100.),.002));
        const FVector MassForceN(710,-390,520),MassTorqueNm(950,-640,430);
        const FQuat MassQ=BodyQ*Mass.PrincipalAxesBody;
        const FVector ExpectedAcceleration=MassQ.RotateVector(MassQ.UnrotateVector(MassTorqueNm)/Mass.PrincipalInertiaKgm2);
        Managed->AddForce(MassForceN*100.);
        Managed->AddTorqueInRadians(MassTorqueNm*10000.);
        MassProbe.Tick(Dt,false);
        const FVector MeasuredV=Managed->GetPhysicsLinearVelocity();
        const FVector MeasuredW=Managed->GetPhysicsAngularVelocityInRadians();
        TestTrue(TEXT("Native one-step force and full-tensor torque impulses match independent SI expectations"),
            MeasuredV.Equals(MassForceN*(100.*double(Dt)/1400.),1e-6)
            && MeasuredW.Equals(ExpectedAcceleration*double(Dt),1e-7));
        const FVector IncorrectW=BodyQ.RotateVector(BodyQ.UnrotateVector(MassTorqueNm)/Mass.PrincipalInertiaKgm2)*double(Dt);
        TestTrue(TEXT("Ignoring principal rotation is a detected negative control"),!MeasuredW.Equals(IncorrectW,1e-6));
        AddInfo(FString::Printf(TEXT("MASS_NATIVE_IMPULSE pose=%d mass_kg=%.6f actual_w=%s expected_w=%s"),
            Pose,Managed->GetMass(),*MeasuredW.ToString(),*(ExpectedAcceleration*double(Dt)).ToString()));
        Managed->RecreatePhysicsState();
        TestTrue(TEXT("Body recreation restores full mass frame"),Managed->VerifyMassProperties(1400,MassError));
        Managed->SetMassOverrideInKg(NAME_None,1400,true);
        TestTrue(TEXT("Ordinary engine mass recalculation preserves full mass frame"),Managed->VerifyMassProperties(1400,MassError));
    }
    FSeaplaneMassProperties Disabled;
    TestTrue(TEXT("Disabling authored mass restores engine-computed collision mass properties"),
        Managed->ConfigureMassProperties(Disabled,1400,MassError)
        && Managed->GetNativeMassProperties().MassFrameLocal.GetLocation().IsNearlyZero(.0002)
        && !Managed->GetNativeMassProperties().PrincipalInertiaKgm2.Equals(Mass.PrincipalInertiaKgm2,.1));
    return !HasAnyErrors();
}
#endif
