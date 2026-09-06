#if WITH_DEV_AUTOMATION_TESTS
#include "Flight/SeaplaneFlightModelComponent.h"
#include "Flight/SeaplaneAircraftBodyComponent.h"
#include "Flight/SeaplaneAircraftDataAsset.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Flight/SeaplaneFlightSnapshots.h"
#include "SeaplanePowerplantTest.h"
#include "SeaplaneBuoyancyGeometryTest.h"
#include "SeaplaneKeelPressureTest.h"
#include <limits>
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "GameFramework/Actor.h"
#include "Misc/AutomationTest.h"
#include "Physics/Experimental/PhysScene_Chaos.h"
#include "PhysicsEngine/PhysicsSettings.h"
#include "PhysicsEngine/PhysicsConstraintComponent.h"
#include "SeaplaneMooringWorldTickTest.h"

// Real component -> real solver -> completed body readback. Explicit pre/scene/post
// boundaries make failures independent of editor render timing; desktop WorldTick
// and player/input asset integration remain a separate client smoke.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneFlightRuntimeTest, "SeaplaneVR.Physics.FlightComponent",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FSeaplaneFlightRuntimeTest::RunTest(const FString&)
{
    if (!TestSeaplanePowerplant(*this)) return false;
    if (!TestSeaplaneBuoyancyGeometry(*this)) return false;
    if (!TestSeaplaneKeelPressure(*this)) return false;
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
    Data->MassKg=1000; Data->PropellerStationM=FVector::ZeroVector; // isolate forward impulse from pitch offset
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
    const SeaplanePowerplant::FOutput StoppedProp;
    SeaplanePowerplant::FOutput LoadedProp; LoadedProp.AppliedThrustN=250;
    Kernel::FOutput NeutralForce, TrimForce;
    TestTrue(TEXT("Nose-up trim changes the aerodynamic pitch moment, with no camera/pose change"),
        Kernel::Evaluate(DryState,{},StoppedProp,Tuning,DryWater,0,0.01,NeutralForce)
        && Kernel::Evaluate(DryState,Applied,StoppedProp,Tuning,DryWater,0,0.01,TrimForce)
        && TrimForce.TorqueWorldNm.Y<NeutralForce.TorqueWorldNm.Y);
    const double HeldTrim=TrimState.PitchTrim;
    TrimInput.PitchTrimRate=std::numeric_limits<float>::quiet_NaN();
    TestFalse(TEXT("Invalid trim cannot alter persistent state"), Kernel::AdvanceControls(TrimInput,Tuning,0.01,TrimState,Applied));
    TestTrue(TEXT("Failed trim update is atomic"), TrimState.PitchTrim==HeldTrim && Applied.Pitch==0);
    TrimInput={};
    TestFalse(TEXT("Invalid solver delta rejected"), Kernel::AdvanceControls(TrimInput,Tuning,0,TrimState,Applied));
    TestTrue(TEXT("Trim tuning refuses negative limits"), [&]() { auto Bad=Tuning; Bad.MaxPitchTrim=-1; return !Kernel::ValidateTuning(Bad); }());
    // Regression for native powered taxi: free-stream-only rudder had essentially
    // no low-speed authority. Exercise the same immutable POD kernel as Chaos.
    TestTrue(TEXT("Propwash data reaches the solver snapshot"),
        Tuning.PropDiameterM==2.4f && Tuning.RudderPropwashFraction==0.7f);
    Kernel::FRigidState RestState;
    Kernel::FCommand WashCommand; WashCommand.bEngine=true; WashCommand.Throttle=.25f; WashCommand.Yaw=1;
    Kernel::FOutput WashRight,WashLeft,WashOff,WashIdle,WashNeutral,WashDisabled,WashRotated;
    TestTrue(TEXT("Powered rudder produces finite yaw moment at zero forward speed"),
        Kernel::Evaluate(RestState,WashCommand,LoadedProp,Tuning,DryWater,0,.01,WashRight)
        && WashRight.TorqueWorldNm.Z>0);
    // Independent expected pressure from momentum theory; N/m2 * m2 * m is Nm.
    const double ExpectedWash=double(Tuning.RudderPropwashFraction)*250.0
        /(PI*1.2*1.2)*Tuning.WingAreaM2*Tuning.WingSpanM*Tuning.CnDeltaR
        *FMath::DegreesToRadians(double(Tuning.MaxControlDeflectionDeg));
    TestTrue(TEXT("Static propwash torque has the expected SI magnitude and no extra thrust"),
        FMath::Abs(WashRight.TorqueWorldNm.Z-ExpectedWash)<.001
        && FMath::Abs(WashRight.ForceWorldN.X-250)<1e-6);
    WashCommand.Yaw=-1;
    TestTrue(TEXT("Opposite rudder reverses the same moment"),
        Kernel::Evaluate(RestState,WashCommand,LoadedProp,Tuning,DryWater,0,.01,WashLeft)
        && FMath::Abs(WashLeft.TorqueWorldNm.Z+WashRight.TorqueWorldNm.Z)<1e-6);
    WashCommand.bEngine=false;
    TestTrue(TEXT("A stopped unloaded prop gives no static rudder authority"),
        Kernel::Evaluate(RestState,WashCommand,StoppedProp,Tuning,DryWater,0,.01,WashOff)
        && WashOff.TorqueWorldNm.Z==0);
    WashCommand.bEngine=true; WashCommand.Throttle=0;
    TestTrue(TEXT("Zero thrust gives no propwash authority"),
        Kernel::Evaluate(RestState,WashCommand,StoppedProp,Tuning,DryWater,0,.01,WashIdle)
        && WashIdle.TorqueWorldNm.Z==0);
    WashCommand.Throttle=.25f; WashCommand.Yaw=0;
    TestTrue(TEXT("Powered neutral rudder cannot steer the body"),
        Kernel::Evaluate(RestState,WashCommand,LoadedProp,Tuning,DryWater,0,.01,WashNeutral)
        && WashNeutral.TorqueWorldNm.Z==0);
    WashCommand.Yaw=1; auto DisabledWash=Tuning; DisabledWash.RudderPropwashFraction=0;
    TestTrue(TEXT("Explicit zero coverage preserves the prior at-rest model"),
        Kernel::Evaluate(RestState,WashCommand,LoadedProp,DisabledWash,DryWater,0,.01,WashDisabled)
        && WashDisabled.TorqueWorldNm.Z==0);
    const FQuat Banked=FRotator(20,70,35).Quaternion();
    RestState.RotationBodyToWorld={Banked.X,Banked.Y,Banked.Z,Banked.W};
    const FVector ExpectedRotated=Banked.RotateVector(FVector(0,0,WashRight.TorqueWorldNm.Z));
    TestTrue(TEXT("Propwash moment follows a banked body basis, not world up"),
        Kernel::Evaluate(RestState,WashCommand,LoadedProp,Tuning,DryWater,0,.01,WashRotated)
        && FVector(WashRotated.TorqueWorldNm.X,WashRotated.TorqueWorldNm.Y,WashRotated.TorqueWorldNm.Z).Equals(ExpectedRotated,.001));
    RestState={}; RestState.LinearVelocityWorldMps={40,0,0};
    Kernel::FOutput CruiseWash,CruiseBase;
    TestTrue(TEXT("Flight retains free-stream forces and adds only rudder wash torque"),
        Kernel::Evaluate(RestState,WashCommand,LoadedProp,Tuning,DryWater,0,.01,CruiseWash)
        && Kernel::Evaluate(RestState,WashCommand,LoadedProp,DisabledWash,DryWater,0,.01,CruiseBase)
        && FMath::Abs(CruiseWash.TorqueWorldNm.Z-CruiseBase.TorqueWorldNm.Z-ExpectedWash)<.001
        && CruiseWash.ForceWorldN.X==CruiseBase.ForceWorldN.X
        && CruiseWash.ForceWorldN.Y==CruiseBase.ForceWorldN.Y
        && CruiseWash.ForceWorldN.Z==CruiseBase.ForceWorldN.Z
        && CruiseWash.TorqueWorldNm.X==CruiseBase.TorqueWorldNm.X
        && CruiseWash.TorqueWorldNm.Y==CruiseBase.TorqueWorldNm.Y);
    for (float BadFraction : {-1.f,1.01f,std::numeric_limits<float>::quiet_NaN()})
    {
        auto Bad=Tuning; Bad.RudderPropwashFraction=BadFraction;
        TestFalse(TEXT("Invalid wake fraction is rejected"),Kernel::ValidateTuning(Bad));
    }
    for (float BadDiameter : {0.f,.01f,std::numeric_limits<float>::infinity()})
    {
        auto Bad=Tuning; Bad.PropDiameterM=BadDiameter;
        TestFalse(TEXT("Enabled wake requires a finite physical disc"),Kernel::ValidateTuning(Bad));
    }
    AddInfo(FString::Printf(TEXT("RUDDER_PROPWASH_KERNEL_PASS diameter_m=%.3f coverage=%.3f static_yaw_nm=%.6f"),
        Tuning.PropDiameterM,Tuning.RudderPropwashFraction,WashRight.TorqueWorldNm.Z));
    // Moment reference identity with lift, drag, sideforce, thrust and a rotated body.
    // Moving only the COM changes torque by -deltaCOM cross total force; moving
    // only the aerodynamic reference changes torque by deltaReference cross aero force.
    auto ReferenceTuning=Tuning; ReferenceTuning.CL0=.2f; ReferenceTuning.CD0=.035f;
    ReferenceTuning.InducedK=.06f; ReferenceTuning.Cm0=.02f;
    const FQuat ReferenceQ=FRotator(19,47,-23).Quaternion();
    Kernel::FRigidState ReferenceState;
    ReferenceState.RotationBodyToWorld={ReferenceQ.X,ReferenceQ.Y,ReferenceQ.Z,ReferenceQ.W};
    ReferenceState.PositionWorldM={10,20,100}; ReferenceState.CenterOfMassWorldM=ReferenceState.PositionWorldM;
    const FVector ReferenceV=ReferenceQ.RotateVector(FVector(40,3,-4));
    ReferenceState.LinearVelocityWorldMps={ReferenceV.X,ReferenceV.Y,ReferenceV.Z};
    const auto Vec=[](const Kernel::FVec3& V){return FVector(V.X,V.Y,V.Z);};
    Kernel::FOutput AboutDatum,AboutCom,AboutOtherReference;
    TestTrue(TEXT("Reference baseline evaluates with lift, drag, side force and thrust"),
        Kernel::Evaluate(ReferenceState,{},LoadedProp,ReferenceTuning,DryWater,0,.01,AboutDatum));
    const FVector DeltaComWorld=ReferenceQ.RotateVector(FVector(.3,-.2,.75));
    ReferenceState.CenterOfMassWorldM={10+DeltaComWorld.X,20+DeltaComWorld.Y,100+DeltaComWorld.Z};
    TestTrue(TEXT("Live COM shift applies physical cross product exactly once to all fixed-reference forces"),
        Kernel::Evaluate(ReferenceState,{},LoadedProp,ReferenceTuning,DryWater,0,.01,AboutCom)
        && Vec(AboutCom.ForceWorldN).Equals(Vec(AboutDatum.ForceWorldN),1e-8)
        && (Vec(AboutCom.TorqueWorldNm)-Vec(AboutDatum.TorqueWorldNm)).Equals(
            -FVector::CrossProduct(DeltaComWorld,Vec(AboutDatum.ForceWorldN)),1e-7));
    ReferenceTuning.AeroMomentReferenceM={.1,.4,1.2};
    const FVector DeltaReferenceWorld=ReferenceQ.RotateVector(FVector(.1,.4,1.2));
    const FVector AeroForceWorld=Vec(AboutDatum.ForceWorldN)-ReferenceQ.RotateVector(FVector(250,0,0));
    TestTrue(TEXT("Aerodynamic reference shift excludes propulsion and hydrostatics"),
        Kernel::Evaluate(ReferenceState,{},LoadedProp,ReferenceTuning,DryWater,0,.01,AboutOtherReference)
        && (Vec(AboutOtherReference.TorqueWorldNm)-Vec(AboutCom.TorqueWorldNm)).Equals(
            FVector::CrossProduct(DeltaReferenceWorld,AeroForceWorld),1e-7));
    ReferenceTuning.AeroMomentReferenceM.X=std::numeric_limits<double>::infinity();
    TestFalse(TEXT("Nonfinite aerodynamic reference rejected"),Kernel::ValidateTuning(ReferenceTuning));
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
    TestFalse(TEXT("Completed initially stopped shaft is safe"),Flight->HasPropellerHazard());
    // Advance the real solver while deliberately withholding its GT publication.
    // Retained telemetry still says zero RPM; access must fail closed on its age.
    const FVector StallGravity=FVector::ZeroVector;
    Scene->SetUpForFrame(&StallGravity,1.f/60.f,0,1.f/60.f,Settings->MaxSubstepDeltaTime,Settings->MaxSubsteps,true);
    Scene->StartFrame();Scene->WaitPhysScenes();Scene->EndFrame();
    TestTrue(TEXT("Stalled zero-RPM publication cannot authorize propeller access"),
        Flight->GetTelemetry().bCompletedPhysicsValid&&Flight->GetTelemetry().EngineRpm==0&&Flight->HasPropellerHazard());
    Flight->PublishAfterPhysics();
    TestFalse(TEXT("Fresh stopped-shaft publication restores access eligibility"),Flight->HasPropellerHazard());
    Router->SetThrottle(1); Router->SetEngineRunning(true);
    const double V0=Body->GetPhysicsLinearVelocity().X;
    for(int I=0;I<12;++I) Tick();
    const auto& Running=Flight->GetTelemetry();
    TestTrue(TEXT("Start command primes before cranking; no instantaneous full-thrust shortcut"),
        Running.EngineMode==int32(SeaplanePowerplant::EMode::Prime) && Running.EngineRpm==0
        && Running.ThrustN==0 && FMath::Abs(Body->GetPhysicsLinearVelocity().X-V0)<.001
        && Flight->HasPropellerHazard());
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
    TestTrue(TEXT("Fresh command wakes a real sleeping body before startup"),
        Flight->GetTelemetry().bCompletedPhysicsValid && !Flight->GetTelemetry().bSleeping
        && Flight->GetTelemetry().EngineMode==int32(SeaplanePowerplant::EMode::Prime));
    for(int I=0;I<480;++I) Tick();
    const double RunningRpm=Flight->GetTelemetry().EngineRpm;
    TestTrue(TEXT("Actual solver starts, develops shaft speed, thrust and forward motion"),
        Flight->GetTelemetry().bCompletedPhysicsValid && RunningRpm>1000
        && Flight->GetTelemetry().EngineMode==int32(SeaplanePowerplant::EMode::Run)
        && Flight->GetTelemetry().ThrustN>1000 && Body->GetPhysicsLinearVelocity().X>100);
    Flight->RequestNeutralReset(); Tick();
    TestTrue(TEXT("Neutral epoch cuts drive but retains hazardous shaft momentum and coast loads"),
        !Flight->GetTelemetry().bControlsReady && !Router->IsEngineRunning()
        && Flight->GetTelemetry().EngineMode==int32(SeaplanePowerplant::EMode::Stop)
        && Flight->GetTelemetry().EngineTorqueNm==0 && Flight->GetTelemetry().EngineRpm>RunningRpm*.9
        && Flight->HasPropellerHazard());
    Tick();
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
    FString RecoveryReason;
    const FTransform BeforeRecovery=Body->GetComponentTransform();
    const uint64 BeforeGeneration=Flight->GetCompletedPhysicsStep().BodyGeneration;
    Router->SetThrottle(.8f); Router->SetEngineRunning(true);
    FTransform InvalidRecovery=BeforeRecovery; InvalidRecovery.SetScale3D(FVector(2));
    TestFalse(TEXT("Scaled recovery destination rejected before mutating physics"),
        Flight->ResetRigidStateForRecovery(InvalidRecovery,RecoveryReason));
    InvalidRecovery=BeforeRecovery;
    InvalidRecovery.SetLocation(FVector(std::numeric_limits<double>::quiet_NaN(),0,0));
    TestFalse(TEXT("Nonfinite recovery destination rejected before mutating physics"),
        Flight->ResetRigidStateForRecovery(InvalidRecovery,RecoveryReason));
    TestTrue(TEXT("Rejected recovery preserves pose, completed generation and original command"),
        Body->GetComponentTransform().Equals(BeforeRecovery,1e-6)
        && Flight->GetCompletedPhysicsStep().BodyGeneration==BeforeGeneration
        && Flight->GetTelemetry().bCompletedPhysicsValid && Router->GetThrottle()==.8f && Router->IsEngineRunning());
    AActor* Anchor=World->SpawnActor<AActor>();
    auto* Constraint=NewObject<UPhysicsConstraintComponent>(Anchor);
    Anchor->SetRootComponent(Constraint); Anchor->AddInstanceComponent(Constraint);
    Constraint->RegisterComponent(); Constraint->SetWorldTransform(BeforeRecovery);
    Constraint->SetConstrainedComponents(Body,NAME_None,nullptr,NAME_None);
    TestTrue(TEXT("Recovery refusal control has a real live native constraint owned elsewhere"),
        Constraint->ConstraintInstance.IsValidConstraintInstance()&&!Constraint->IsBroken());
    TestFalse(TEXT("Actual attached constraint blocks spatial reset before retirement"),
        Flight->ResetRigidStateForRecovery(BeforeRecovery,RecoveryReason));
    TestTrue(TEXT("Constrained refusal retains the running body/command"),
        Flight->GetCompletedPhysicsStep().BodyGeneration==BeforeGeneration && Router->GetThrottle()==.8f);
    Constraint->BreakConstraint();
    const int32 ComponentCount=Actor->GetComponents().Num();
    for (int32 Cycle=0;Cycle<12;++Cycle)
    {
        const float Dt=1.0f/(Cycle%3==0?60.0f:(Cycle%3==1?90.0f:120.0f));
        Router->SetThrottle(1); Router->SetEngineRunning(true); Router->SetPitchTrimRate(1); Tick(Dt);
        const uint64 OldGeneration=Flight->GetCompletedPhysicsStep().BodyGeneration;
        Body->SetPhysicsLinearVelocity(FVector(500,-200,50));
        Body->SetPhysicsAngularVelocityInRadians(FVector(.3,.4,.5));
        // Pending native force/torque must disappear with the old body too.
        Body->AddForce(FVector(1e8,2e8,3e8)); Body->AddTorqueInRadians(FVector(3e8,2e8,1e8));
        const FTransform Target(FRotator(0,30*Cycle,0),FVector(1000+200*Cycle,-800,10000));
        const bool AppliedRecovery=Flight->ResetRigidStateForRecovery(Target,RecoveryReason);
        TestTrue(*FString::Printf(TEXT("Recovery cycle%d accepted after constraint release: %s"),Cycle,*RecoveryReason),AppliedRecovery);
        if (!AppliedRecovery) break;
        TestTrue(TEXT("Recovery preserves actor/components while invalidating old telemetry and commands"),
            Actor->GetRootComponent()==Body && Actor->GetComponents().Num()==ComponentCount
            && !Flight->GetTelemetry().bCompletedPhysicsValid && !Flight->GetTelemetry().bControlsReady
            && !Router->IsEngineRunning() && Router->GetThrottle()==0 && Router->GetPitchTrimRate()==0
            && FMath::Abs(Body->GetMass()-1000)<.01 && Body->GetUnscaledBoxExtent().Equals(FVector(50,25,10),1e-6)
            && !Body->IsGravityEnabled() && Body->GetCollisionProfileName()==TEXT("PhysicsActor"));
        Tick(Dt);
        TestTrue(TEXT("New body begins at explicit pose with neutral acknowledged physics and zero inherited forces"),
            Flight->GetCompletedPhysicsStep().BodyGeneration==OldGeneration+1
            && Flight->GetTelemetry().bCompletedPhysicsValid && !Flight->GetTelemetry().bControlsReady
            && Flight->GetTelemetry().ThrustN==0 && Flight->GetTelemetry().PitchTrim==0
            && Body->GetComponentTransform().Equals(Target,.001)
            && Body->GetPhysicsLinearVelocity().IsNearlyZero(.001)
            && Body->GetPhysicsAngularVelocityInRadians().IsNearlyZero(1e-6));
        Tick(Dt); Tick(Dt);
        TestTrue(TEXT("Later neutral resume has no latched engine/trim, force or pending callback retirement"),
            Flight->GetTelemetry().bControlsReady && Flight->GetTelemetry().ThrustN==0
            && Flight->GetTelemetry().PitchTrim==0 && Flight->GetPendingPhysicsRetirementCount()==0
            && Body->GetPhysicsLinearVelocity().IsNearlyZero(.001)
            && Body->GetPhysicsAngularVelocityInRadians().IsNearlyZero(1e-6));
    }
    Anchor->Destroy();
    AddInfo(TEXT("RECOVERY_PHYSICS_CORE twelve_cycles_requested rates=60,90,120 native_forces_constraints_and_retirement_observed"));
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
    // Actual component configuration and subsequent native body replacement must
    // retain authored mass, retire the prior callback and require neutral acknowledgement.
    Data->MassProperties.bEnabled=true; Data->MassProperties.ReferenceMassKg=1000;
    Data->MassProperties.CenterOfMassBodyM=FVector(.1,-.2,.3);
    Data->MassProperties.PrincipalInertiaKgm2=FVector(100,150,200);
    Data->MassProperties.PrincipalAxesBody=FRotator(15,30,25).Quaternion();
    Body->SetPhysicsLinearVelocity(FVector::ZeroVector);
    Body->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
    Flight->Configure(Body,Data,Router,nullptr);
    FString MassError;
    TestTrue(TEXT("Flight Configure applies the data asset mass model"),Body->VerifyMassProperties(1000,MassError));
    Tick(); Tick();
    for(int32 Cycle=0;Cycle<3;++Cycle)
    {
        const uint64 Old=Flight->GetCompletedPhysicsStep().BodyGeneration;
        if(Cycle==0) Body->RecreatePhysicsState();
        else if(Cycle==1) Body->SetMassOverrideInKg(NAME_None,1000,true);
        else TestTrue(TEXT("Spatial recovery supports an authored principal mass frame"),
            Flight->ResetRigidStateForRecovery(FTransform(FRotator(0,65,0),FVector(400,-300,10000)),RecoveryReason));
        TestTrue(TEXT("Mass change retires completed telemetry before another solver step"),
            !Flight->GetTelemetry().bCompletedPhysicsValid && !Flight->GetTelemetry().bControlsReady
            && Body->VerifyMassProperties(1000,MassError));
        Tick();
        TestTrue(TEXT("Full mass survives replacement with a new neutral completed generation"),
            Flight->GetCompletedPhysicsStep().BodyGeneration==Old+1 && Flight->GetTelemetry().bCompletedPhysicsValid
            && !Flight->GetTelemetry().bControlsReady && Flight->GetTelemetry().ThrustN==0);
        Tick(); Tick();
        TestTrue(TEXT("Full mass resumes without pending callback retirement or inherited motion"),
            Flight->GetTelemetry().bControlsReady && Flight->GetPendingPhysicsRetirementCount()==0
            && Body->VerifyMassProperties(1000,MassError)
            && Body->GetPhysicsLinearVelocity().IsNearlyZero(.001)
            && Body->GetPhysicsAngularVelocityInRadians().IsNearlyZero(1e-6));
    }
    AddInfo(TEXT("MASS_COMPONENT_LIFETIME_PASS configure recreate recalculate spatial_recovery neutral_ack"));
    // Real component/solver impulse with geometry as the sole water-force owner.
    // A centred one-metre cube displaces 0.5 m3 at rest; gravity is still disabled.
    Data->BuoyancyGeometryVersion=1;
    Data->BuoyancyVerticesM={FVector(-.5,-.5,-.5),FVector(.5,-.5,-.5),FVector(.5,.5,-.5),FVector(-.5,.5,-.5),
        FVector(-.5,-.5,.5),FVector(.5,-.5,.5),FVector(.5,.5,.5),FVector(-.5,.5,.5)};
    Data->BuoyancyTriangles={FIntVector(0,2,1),FIntVector(0,3,2),FIntVector(4,5,6),FIntVector(4,6,7),
        FIntVector(0,1,5),FIntVector(0,5,4),FIntVector(1,2,6),FIntVector(1,6,5),
        FIntVector(2,3,7),FIntVector(2,7,6),FIntVector(3,0,4),FIntVector(3,4,7)};
    for (auto& Panel : Data->WaterPanels) Panel.OffsetM.Z=10;
    Data->MassProperties.CenterOfMassBodyM=FVector::ZeroVector;
    Data->MassProperties.PrincipalAxesBody=FQuat::Identity;
    Router->SetEngineRunning(false); Router->SetThrottle(0);
    Body->SetWorldTransform(FTransform::Identity,false,nullptr,ETeleportType::TeleportPhysics);
    Body->SetPhysicsLinearVelocity(FVector::ZeroVector); Body->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
    Flight->Configure(Body,Data,Router,nullptr);
    Tick(.001f); Tick(.001f); Tick(.001f);
    const double WaterV0=Body->GetPhysicsLinearVelocity().Z*.01;
    const double WaterZ0=Body->GetComponentLocation().Z*.01;
    Tick(.01f);
    const double WaterDeltaV=Body->GetPhysicsLinearVelocity().Z*.01-WaterV0;
    const double ExpectedWaterDeltaV=9810*(.5-WaterZ0)/1000*.01;
    TestTrue(TEXT("Native unlocked body receives one geometry buoyancy impulse in SI units"),
        Flight->GetTelemetry().bCompletedPhysicsValid && Flight->GetTelemetry().BuoyancyN>4800
        && FMath::Abs(WaterDeltaV-ExpectedWaterDeltaV)<.002*ExpectedWaterDeltaV
        && Body->GetPhysicsAngularVelocityInRadians().IsNearlyZero(1e-6));
    AddInfo(FString::Printf(TEXT("BUOYANCY_NATIVE_IMPULSE actual_delta_mps=%.12f expected_start_force_delta_mps=%.12f"),WaterDeltaV,ExpectedWaterDeltaV));
    TestTrue(TEXT("Component retirement detaches synchronously before world teardown"),Flight->RetirePhysics());
    Actor->Destroy();
    GEngine->DestroyWorldContext(World);
    World->DestroyWorld(false); World->ReleasePhysicsScene();
    if (!HasAnyErrors()) ADD_LATENT_AUTOMATION_COMMAND(FSeaplaneMooringWorldTickTest(*this));
    return !HasAnyErrors();
}
#endif
