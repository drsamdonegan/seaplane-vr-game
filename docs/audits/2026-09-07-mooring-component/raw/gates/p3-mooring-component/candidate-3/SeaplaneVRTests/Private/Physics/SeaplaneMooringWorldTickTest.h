#pragma once
#include "Components/SphereComponent.h"
#include "GameFramework/WorldSettings.h"
#include "Journey/SeaplaneMooringPhysics.h"
#include "Misc/CoreDelegates.h"

// One real UWorld::Tick per automation/engine frame. No manual flight pre/post
// calls, scene advancement, external-frame injection, or GFrameCounter changes.
class FSeaplaneMooringWorldTickTest final : public IAutomationLatentCommand
{
    using FToken = SeaplanePhysicsBridge::FGameThreadTransitionToken;
    using EKind = SeaplanePhysicsBridge::EGameThreadTransition;
    FAutomationTestBase& Test;
    UWorld* World = nullptr;
    AActor* Plane = nullptr;
    AActor* Pier = nullptr;
    USeaplaneAircraftBodyComponent* Body = nullptr;
    USeaplaneAircraftDataAsset* Data = nullptr;
    UFlightInputRouterComponent* Router = nullptr;
    USeaplaneFlightModelComponent* Flight = nullptr;
    UActorComponent* Requester = nullptr;
    USphereComponent* Dock = nullptr;
    UPhysicsConstraintComponent* Joint = nullptr;
    const FVector Bow = FVector(390,0,5);
    FToken Pending;
    int32 Case = 0, Frames = 0, Validations = 0, Applications = 0, Completions = 0, Cancellations = 0, Unverified = 0;
    int32 CaseApplications = 0, JointId = 0;
    uint64 LastEngineFrame = MAX_uint64, AckEngineFrame = 0, AppliedEngineFrame = 0, AppliedCallback = 0;
    uint64 LastSequence = 0, GenerationBefore = 0;
    double StartWall = FPlatformTime::Seconds();
    bool bFinished = false, bIntervened = false, bFocusSuspended = false, bOwnsWorld = false;

    bool Initialize()
    {
        const auto Init = UWorld::InitializationValues().AllowAudioPlayback(false).RequiresHitProxies(false)
            .CreatePhysicsScene(true).ShouldSimulatePhysics(true).CreateNavigation(false)
            .CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
        World = UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
        if (!Test.TestNotNull(TEXT("Mooring scheduled world"),World)) return false;
        GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World); bOwnsWorld = true;
        Plane = World->SpawnActor<AActor>(); Pier = World->SpawnActor<AActor>();
        Body = NewObject<USeaplaneAircraftBodyComponent>(Plane); Plane->SetRootComponent(Body); Plane->AddInstanceComponent(Body);
        Body->InitBoxExtent(FVector(410,60,70)); Body->SetMobility(EComponentMobility::Movable);
        Body->SetCollisionProfileName(TEXT("PhysicsActor")); Body->RegisterComponent();
        Body->SetSimulatePhysics(true); Body->SetEnableGravity(false);
        Body->SetLinearDamping(0); Body->SetAngularDamping(0); Body->SetWorldLocation(FVector(0,0,10000));
        Data = LoadObject<USeaplaneAircraftDataAsset>(nullptr,TEXT("/Game/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.DA_JourneyFixtureAircraft"));
        if (!Test.TestNotNull(TEXT("Scheduled mooring uses current saved mass/tuning"),Data)) return false;
        Router = NewObject<UFlightInputRouterComponent>(Plane); Plane->AddInstanceComponent(Router); Router->RegisterComponent();
        Flight = NewObject<USeaplaneFlightModelComponent>(Plane); Plane->AddInstanceComponent(Flight); Flight->RegisterComponent();
        Requester = NewObject<USceneComponent>(Plane); Plane->AddInstanceComponent(Requester); Requester->RegisterComponent();
        Flight->Configure(Body,Data,Router,nullptr);
        Dock = NewObject<USphereComponent>(Pier); Pier->SetRootComponent(Dock); Pier->AddInstanceComponent(Dock);
        Dock->InitSphereRadius(1); Dock->SetMobility(EComponentMobility::Movable);
        Dock->SetCollisionEnabled(ECollisionEnabled::PhysicsOnly); Dock->SetCollisionResponseToAllChannels(ECR_Ignore);
        Dock->SetHiddenInGame(true); Dock->SetSimulatePhysics(false); Dock->RegisterComponent();
        Dock->SetWorldLocation(Body->GetComponentTransform().TransformPosition(Bow));
        Joint = NewObject<UPhysicsConstraintComponent>(Plane); Plane->AddInstanceComponent(Joint); Joint->RegisterComponent();
        JointId = Joint->GetUniqueID();
        World->InitializeActorsForPlay(FURL()); World->BeginPlay();
        // This isolated world deliberately has no game mode/player. Dispatch the
        // normal actor/component BeginPlay registration through its world settings.
        World->GetWorldSettings()->NotifyBeginPlay();
        Test.TestTrue(TEXT("Flight pre/post ticks are registered through real BeginPlay"),Flight->PrimaryComponentTick.IsTickFunctionRegistered());
        return true;
    }
    FSeaplaneMooringOperation Validator()
    {
        return FSeaplaneMooringOperation::CreateLambda([this](const FToken& Token,FString& Reason)
        {
            ++Validations;
            const auto& T = Flight->GetTelemetry();
            const auto Step = Flight->GetCompletedPhysicsStep();
            Test.TestTrue(TEXT("Validation sees matching fresh neutral completed physics"),
                Token.Matches(Pending) && T.bCompletedPhysicsValid && !T.bControlsReady
                && Step.BodyGeneration == Token.BodyGeneration && Step.Epoch == Token.Epoch
                && T.EngineTorqueNm == 0 && T.ThrustN == 0 && !Router->IsEngineRunning() && Router->GetThrottle() == 0);
            if (Validations == 1)
            {
                AckEngineFrame = GFrameCounter;
                Test.TestEqual(TEXT("First revalidation runs in actual PostPhysics"),World->TickGroup,TG_PostPhysics);
                if (Case == 206) { Flight->RequestNeutralReset(); Reason=TEXT("Reentrant validation cancellation"); return true; }
            }
            else
            {
                Test.TestEqual(TEXT("Second revalidation runs in actual PrePhysics"),World->TickGroup,TG_PrePhysics);
                Test.TestTrue(TEXT("Scene eligibility is rechecked in a later real engine frame"),GFrameCounter > AckEngineFrame);
                if (Case == 202) { Reason=TEXT("Clearance changed between physics boundaries"); return false; }
            }
            FString MassReason;
            return Body->VerifyMassProperties(Data->MassKg,MassReason) && !Flight->HasPropellerHazard();
        });
    }
    FSeaplaneMooringOperation Application()
    {
        return FSeaplaneMooringOperation::CreateLambda([this](const FToken& Token,FString& Reason)
        {
            ++Applications; ++CaseApplications; AppliedEngineFrame=GFrameCounter;
            AppliedCallback=Flight->GetCompletedPhysicsStep().CallbackSequence;
            Test.TestTrue(TEXT("Scene operation enters once only after both revalidations"),
                Token.Matches(Pending) && Validations==2 && CaseApplications==1 && GFrameCounter>AckEngineFrame
                && World->TickGroup==TG_PrePhysics && !Flight->GetTelemetry().bControlsReady);
            if (Case==207) { Reason=TEXT("Injected scene operation failure"); return false; }
            if (Case==208) { Flight->RequestNeutralReset(); return true; }
            namespace M=SeaplaneMooringPhysics;
            if (Token.Kind==EKind::MooringCapture)
            {
                M::FCapturePlan Plan;
                if (!M::PlanCapture(Body->GetComponentTransform(),Dock->GetComponentTransform(),Bow,Body->GetNativeMassProperties(),
                    Body->GetPhysicsLinearVelocity(),Body->GetPhysicsAngularVelocityInRadians(),{},Plan,Reason)) return false;
                Test.TestTrue(TEXT("Scheduled capture removes no negative energy"),Plan.EnergyAfterJ<=Plan.EnergyBeforeJ+1e-9);
                Body->SetWorldTransform(Plan.BodyWorld,false,nullptr,ETeleportType::TeleportPhysics);
                Body->SetPhysicsLinearVelocity(Plan.VelocityCmS); Body->SetPhysicsAngularVelocityInRadians(Plan.AngularVelocityRadS);
                return M::BindTether(*Body,*Dock,*Joint,Bow,Dock->GetComponentTransform(),{},Reason);
            }
            const auto Pose=Body->GetComponentTransform(); const auto V=Body->GetPhysicsLinearVelocity(), W=Body->GetPhysicsAngularVelocityInRadians();
            const bool bReleased=M::ReleaseTether(*Joint,Reason);
            Test.TestTrue(TEXT("Scheduled release preserves the actual pose and both velocities"),
                Body->GetComponentTransform().Equals(Pose,1e-10) && Body->GetPhysicsLinearVelocity().Equals(V,1e-10)
                && Body->GetPhysicsAngularVelocityInRadians().Equals(W,1e-10));
            return bReleased;
        });
    }
    FSeaplaneMooringFinished Completion()
    {
        return FSeaplaneMooringFinished::CreateLambda([this](const FToken& Token,ESeaplaneMooringResult Result,const FString&)
        {
            Test.TestTrue(TEXT("Completion is once with original token and cleared pending ownership"),
                !bFinished && Token.Matches(Pending) && !Flight->HasPendingMooringTransition());
            bFinished=true;
            if (Result==ESeaplaneMooringResult::Completed)
            {
                ++Completions;
                const auto& T=Flight->GetTelemetry();
                Test.TestTrue(TEXT("Success arrives in the resulting PostPhysics group/frame"),
                    Case<200 && World->TickGroup==TG_PostPhysics && GFrameCounter==AppliedEngineFrame);
                Test.TestTrue(TEXT("Success has newer completed solver output and ready controls"),
                    Flight->GetCompletedPhysicsStep().CallbackSequence>AppliedCallback && T.bControlsReady);
                Test.TestTrue(TEXT("Success presents the current native pose"),T.CompletedBodyWorld.Equals(Body->GetComponentTransform(),1e-6));
                Test.TestTrue(TEXT("Success clears the live router"),!Router->IsEngineRunning() && Router->GetThrottle()==0 && Router->GetPitchTrimRate()==0);
                Test.TestTrue(TEXT("Success retains neutral forces and trim"),T.EngineTorqueNm==0 && T.ThrustN==0 && T.PitchTrim==0);
                Test.TestEqual(TEXT("Success reuses the original joint component"),Joint->GetUniqueID(),uint32(JointId));
                if (Test.HasAnyErrors()) Test.AddInfo(FString::Printf(TEXT("MOORING_COMPLETION_DIAGNOSTIC case=%d group=%d engine_frame=%llu applied_frame=%llu callback=%llu applied_after=%llu ready=%d torque=%.12f thrust=%.12f trim=%.12f pose_equal=%d"),
                    Case,int32(World->TickGroup),GFrameCounter,AppliedEngineFrame,Flight->GetCompletedPhysicsStep().CallbackSequence,AppliedCallback,T.bControlsReady,T.EngineTorqueNm,T.ThrustN,T.PitchTrim,T.CompletedBodyWorld.Equals(Body->GetComponentTransform(),1e-6)));
                Test.TestEqual(TEXT("Completed state reflects the single native joint"),
                    Joint->ConstraintInstance.IsValidConstraintInstance()&&!Joint->IsBroken(),Token.Kind==EKind::MooringCapture);
            }
            else if (Result==ESeaplaneMooringResult::Cancelled)
            {
                ++Cancellations;
                Test.TestTrue(TEXT("Cancelled request never entered scene application"),Case>=200 && Case!=207 && Case!=208 && CaseApplications==0);
                // Reentrant reset must not deliver this callback twice.
                Flight->RequestNeutralReset();
            }
            else
            {
                ++Unverified;
                Test.TestTrue(TEXT("Entered scene failure is reported as uncertain, never ordinary cancellation"),
                    (Case==207 || Case==208) && CaseApplications==1 && !Flight->GetTelemetry().bControlsReady);
            }
            FToken Reentrant; FString Reason;
            Test.TestFalse(TEXT("Finished callback cannot replace pending operation reentrantly"),
                Flight->RequestMooringTransition(Requester,EKind::MooringCapture,Validator(),Application(),Completion(),Reentrant,Reason));
        });
    }
    bool Cleanup()
    {
        if (bFocusSuspended) { FCoreDelegates::ApplicationHasReactivatedDelegate.Broadcast(); bFocusSuspended=false; }
        if (World)
        {
            FString Reason;
            if (Joint && Joint->ConstraintInstance.IsValidConstraintInstance()&&!Joint->IsBroken()) Joint->BreakConstraint();
            if (Flight) Test.TestTrue(TEXT("Scheduled world retires callback before destruction"),Flight->RetirePhysics());
            if (bOwnsWorld) GEngine->DestroyWorldContext(World);
            World->EndPlay(EEndPlayReason::Quit); World->DestroyWorld(false); World->ReleasePhysicsScene(); World=nullptr;
        }
        return true;
    }
public:
    explicit FSeaplaneMooringWorldTickTest(FAutomationTestBase& InTest):Test(InTest) {}
    virtual bool Update() override
    {
        if (Test.HasAnyErrors()) return Cleanup();
        if (FPlatformTime::Seconds()-StartWall>45 || Frames>700)
        { Test.AddError(FString::Printf(TEXT("Mooring world tick deadline: case=%d frames=%d validations=%d pending=%d"),Case,Frames,Validations,Flight&&Flight->HasPendingMooringTransition())); return Cleanup(); }
        if (LastEngineFrame==GFrameCounter) return false;
        LastEngineFrame=GFrameCounter;
        if (!World && !Initialize()) return Cleanup();
        if (bFinished)
        {
            if (Case==203) Requester->RegisterComponent();
            if (Case==205) { FCoreDelegates::ApplicationHasReactivatedDelegate.Broadcast(); bFocusSuspended=false; }
            if (Case==204) Test.TestTrue(TEXT("Recreated body no longer publishes old completed generation"),!Flight->GetTelemetry().bCompletedPhysicsValid);
            if (Case==207) Flight->Configure(Body,Data,Router,nullptr);
            ++Case; bFinished=false; Pending={}; Validations=CaseApplications=0; bIntervened=false;
            if (Case==210)
            {
                Test.TestEqual(TEXT("One hundred complete capture/release pairs through world scheduling"),Completions,200);
                Test.TestEqual(TEXT("Eight pre-application cancellations"),Cancellations,8);
                Test.TestEqual(TEXT("Two scene-state uncertainty paths"),Unverified,2);
                Test.AddInfo(FString::Printf(TEXT("MOORING_WORLD_TICK completed=%d physical_pairs=100 applications=%d cancelled=%d uncertain=%d frames=%d joint_count=1 actual_tick_groups=true player_fade=false buoyancy_soak=false"),
                    Completions,Applications,Cancellations,Unverified,Frames));
                return Cleanup();
            }
        }
        if (!Pending.IsValid() && Flight->GetTelemetry().bControlsReady)
        {
            FString Reason;
            GenerationBefore=Flight->GetCompletedPhysicsStep().BodyGeneration;
            const auto Kind=Case<200&&Case%2 ? EKind::MooringRelease : EKind::MooringCapture;
            Test.TestTrue(TEXT("Real flight component accepts registered mooring request"),
                Flight->RequestMooringTransition(Requester,Kind,Validator(),Application(),Completion(),Pending,Reason));
            Test.TestTrue(TEXT("Accepted request has monotonic sequence and next epoch"),
                Pending.Sequence>LastSequence && Pending.BodyGeneration==GenerationBefore
                && Pending.Epoch==Flight->GetCompletedPhysicsStep().Epoch+1 && !Flight->GetTelemetry().bControlsReady);
            LastSequence=Pending.Sequence;
            FToken Duplicate;
            Test.TestFalse(TEXT("Second request cannot replace pending token"),
                Flight->RequestMooringTransition(Requester,Kind,Validator(),Application(),Completion(),Duplicate,Reason));
            if (Case==200) Test.TestTrue(TEXT("Cancel before publication succeeds"),Flight->CancelMooringTransition(Requester));
        }
        if (Pending.IsValid() && !bFinished && Validations==1 && !bIntervened)
        {
            bIntervened=true;
            if (Case==201) Flight->CancelMooringTransition(Requester);
            if (Case==203) Requester->UnregisterComponent();
            if (Case==204) Body->RecreatePhysicsState();
            if (Case==205) { bFocusSuspended=true; FCoreDelegates::ApplicationWillDeactivateDelegate.Broadcast(); }
            if (Case==209) World->BeginTearingDown();
        }
        if (Test.HasAnyErrors()) return Cleanup();
        if (bFinished) return false; // observe cancellation before advancing/recreating this world
        if (Pending.IsValid())
        { Router->SetThrottle(1); Router->SetEngineRunning(true); Router->SetPitch(1); Router->SetPitchTrimRate(1); }
        const float Dt=Frames%3==0 ? 1.f/30.f : (Frames%3==1 ? 1.f/90.f : 1.f/120.f);
        World->Tick(LEVELTICK_All,Dt); ++Frames;
        if (Case<200 && Pending.IsValid() && !bFinished)
            Test.TestTrue(TEXT("Awaiting scene operation holds controls despite injected stale input"),
                !Flight->GetTelemetry().bControlsReady && CaseApplications==0 && Flight->HasPendingMooringTransition());
        return false;
    }
};
