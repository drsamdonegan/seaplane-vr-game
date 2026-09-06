#if WITH_DEV_AUTOMATION_TESTS
#include "Flight/SeaplaneChaosAdapter.h"
#include "Flight/SeaplaneAircraftDataAsset.h"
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
constexpr double TestMassKg = 1000.0, TestThrustN = 1000.0;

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
    explicit FAdapterWorld(FAutomationTestBase& InTest) : Test(InTest)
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
        Body = NewObject<UBoxComponent>(Actor, TEXT("AdapterProbeBody"));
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
        Tuning.MassKg = TestMassKg; Tuning.ThrustMaxN = TestThrustN; Tuning.ThrustFalloff = 0;
        Tuning.CL0 = 0; Tuning.CD0 = 0; Tuning.InducedK = 0; Tuning.Cm0 = 0;
        Water.Kind = Kernel::EWaterKind::Disabled;
        Test.TestTrue(TEXT("Isolated constant-thrust tuning is valid"), Kernel::ValidateTuning(Tuning));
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
    for (int32 I = 0; I < 12 && !Test.HasAnyErrors(); ++I)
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
            Test.TestTrue(TEXT("Pure SI wrench is exactly the configured forward thrust"),
                FMath::IsNearlyEqual(Output.Kernel.ForceWorldN.X, TestThrustN, 0.001)
                && FMath::Abs(Output.Kernel.ForceWorldN.Y) < 0.001 && FMath::Abs(Output.Kernel.ForceWorldN.Z) < 0.001);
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
            Steps.Add(MakeShared<FJsonValueObject>(Step));
        }
        IntegratedTime += FrameTime; ExpectedTime += AcceptedDt;
        // Independent semi-implicit integration of the configured force, using the
        // requested/capped interval rather than trusting a callback's own delta.
        for (int32 Step = 0; Step < ExpectedSteps; ++Step)
        {
            ExpectedVelocityX += 100.0 * TestThrustN / TestMassKg * AcceptedDt / ExpectedSteps;
            ExpectedPositionX += ExpectedVelocityX * AcceptedDt / ExpectedSteps;
        }
        const FVector Velocity = Probe.Body->GetPhysicsLinearVelocity();
        const double ExpectedVx = InitialVelocity.X + 100.0 * TestThrustN / TestMassKg * ExpectedTime;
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
        Probe.Tick(1.0f / 60.0f);
        Test.TestTrue(TEXT("Recreated body consumes the new generation and moves under force"),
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
    return !HasAnyErrors();
}
#endif
