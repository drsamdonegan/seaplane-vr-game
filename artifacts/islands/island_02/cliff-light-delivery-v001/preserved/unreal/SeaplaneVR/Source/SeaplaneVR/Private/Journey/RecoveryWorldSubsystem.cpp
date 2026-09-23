#include "Journey/RecoveryWorldSubsystem.h"
#include "Combat/SeaplaneGunsComponent.h"
#include "Journey/VRExplorerCharacter.h"
#include "Journey/SeaplaneJourneyAircraft.h"
#include "Journey/SeaplaneGangway.h"
#include "Journey/SeaplaneSeatMath.h"
#include "Journey/SeaplaneTeleportComponent.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/TargetPoint.h"
#include "Engine/OverlapResult.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Flight/SeaplaneFlightModelComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/WorldSettings.h"
#include "PhysicsEngine/PhysicsConstraintComponent.h"
#include "UObject/UObjectIterator.h"
#include "Water/WaterSurfaceSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogSeaplaneRecovery,Log,All);
namespace
{
const FName ShoreTag(TEXT("seaplane-recovery:shore"));
bool SafeFloor(const FHitResult& Hit,const UCharacterMovementComponent* Move,const UPrimitiveComponent* DockSupport=nullptr)
{
    const UPrimitiveComponent* C=Hit.GetComponent();
    return Hit.bBlockingHit&&!Hit.bStartPenetrating&&Move&&Move->IsWalkable(Hit)
        &&IsValid(C)&&C->IsRegistered()&&!C->IsSimulatingPhysics()
        &&(DockSupport?C==DockSupport:C->Mobility==EComponentMobility::Static)
        &&C->GetCollisionProfileName()==TEXT("IslandTraversalQuery")
        &&C->GetCollisionResponseToChannel(ECC_Pawn)==ECR_Block;
}
bool SameRigidPose(const FTransform& A,const FTransform& B,double Cm)
{
    return SeaplaneSeatMath::IsRigid(A)&&SeaplaneSeatMath::IsRigid(B)
        &&A.GetLocation().Equals(B.GetLocation(),Cm)
        &&A.GetRotation().GetNormalized().AngularDistance(B.GetRotation().GetNormalized())<1e-4;
}
}
bool URecoveryWorldSubsystem::DoesSupportWorldType(EWorldType::Type Type) const
{ return Type==EWorldType::Game||Type==EWorldType::PIE; }
bool URecoveryWorldSubsystem::IsActiveFor(const AVRExplorerCharacter* E) const
{ return Phase!=ESeaplaneRecoveryPhase::Idle&&Owner.Get()==E; }

static bool ResolveLanding(const ACharacter* E,const FTransform& Marker,
    const FTransform& Head,const FQuat& Basis,double TrackingFloorZ,
    FTransform& CapsuleWorld,FTransform& Origin,FString& Reason,UPrimitiveComponent* DockSupport)
{
    auto Reject=[&](const TCHAR* Text) { Reason=Text;return false; };
    if (!IsValid(E)||!E->GetWorld()||!SeaplaneSeatMath::IsRigid(Marker)||!SeaplaneSeatMath::IsRigid(Head)
        ||Basis.ContainsNaN()||!Basis.IsNormalized()||!FMath::IsFinite(TrackingFloorZ))
        return Reject(TEXT("Recovery needs a valid authored shore and tracking floor"));
    auto* World=E->GetWorld();auto* Move=E->GetCharacterMovement();auto* Capsule=E->GetCapsuleComponent();
    if (!Move||!Capsule) return Reject(TEXT("Standing capsule unavailable"));
    const float Radius=Capsule->GetScaledCapsuleRadius(),Half=Capsule->GetScaledCapsuleHalfHeight();
    if (!FMath::IsNearlyEqual(E->GetActorScale3D().GetMin(),1.0)||!E->GetActorScale3D().Equals(FVector::OneVector))
        return Reject(TEXT("Recovery requires canonical player scale"));
    FCollisionQueryParams Query(SCENE_QUERY_STAT(RecoveryShore),false,E);
    const auto Shape=FCollisionShape::MakeCapsule(Radius,Half);
    FHitResult Floor;
    const FVector Above=Marker.GetLocation()+FVector(0,0,10);
    if (!World->SweepSingleByChannel(Floor,Above,Above-FVector(0,0,25),FQuat::Identity,ECC_Pawn,Shape,Query)
        ||!SafeFloor(Floor,Move,DockSupport)) return Reject(TEXT("Destination has no safe standing floor"));
    auto* Water=World->GetSubsystem<UWaterSurfaceSubsystem>();
    if (!Water) return Reject(TEXT("Recovery shore water is unavailable"));
    const float WaterZ=Water->Sample(FVector2D(Floor.ImpactPoint)).Z;
    if (!FMath::IsFinite(WaterZ)||WaterZ-Floor.ImpactPoint.Z>10)
        return Reject(TEXT("Recovery shore water is too deep or unavailable"));
    const FVector Center=Floor.Location+FVector(0,0,2);
    CapsuleWorld=FTransform(FRotator(0,Marker.Rotator().Yaw,0),Center);
    Origin=USeaplaneTeleportComponent::TrackingOriginAtLanding(Basis,Head.GetLocation(),TrackingFloorZ,Half);
    const FVector WorldHead=CapsuleWorld.TransformPosition(Origin.TransformPosition(Head.GetLocation()));
    if (World->OverlapBlockingTestByChannel(Center,FQuat::Identity,ECC_Pawn,Shape,Query)
        ||World->OverlapBlockingTestByChannel(WorldHead,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeSphere(10),Query)
        ||World->OverlapBlockingTestByChannel(WorldHead,FQuat::Identity,ECC_Camera,FCollisionShape::MakeSphere(10),Query))
        return Reject(TEXT("Recovery shore or head clearance is obstructed"));
    for (const FVector2D Offset : {FVector2D(0,0),FVector2D(Radius*.7,0),FVector2D(-Radius*.7,0),
        FVector2D(0,Radius*.7),FVector2D(0,-Radius*.7)})
    {
        FHitResult Sole;const FVector Start=Center+FVector(Offset.X,Offset.Y,-Half+10);
        if (!World->LineTraceSingleByChannel(Sole,Start,Start-FVector(0,0,40),ECC_Pawn,Query)||!SafeFloor(Sole,Move,DockSupport))
            return Reject(TEXT("Recovery shore footing is incomplete"));
    }
    Reason.Reset();return true;
}
bool URecoveryWorldSubsystem::ResolveShore(ACharacter* E,const FTransform& Marker,
    const FTransform& Head,const FQuat& Basis,double TrackingFloorZ,
    FTransform& CapsuleWorld,FTransform& Origin,FString& Reason)
{
    return ResolveLanding(E,Marker,Head,Basis,TrackingFloorZ,CapsuleWorld,Origin,Reason,nullptr);
}
bool URecoveryWorldSubsystem::ResolveDock(const ACharacter* E,UPrimitiveComponent* Support,const FTransform& FloorMarker,
    const FTransform& Head,const FQuat& Basis,double TrackingFloorZ,
    FTransform& CapsuleWorld,FTransform& Origin,FString& Reason)
{
    if (!IsValid(E)||!E->GetWorld()||!E->GetCapsuleComponent()||!IsValid(Support)||Support->GetWorld()!=E->GetWorld()
        ||!Support->IsRegistered()||Support->IsSimulatingPhysics()||!Support->IsQueryCollisionEnabled()
        ||Support->GetCollisionProfileName()!=TEXT("IslandTraversalQuery")
        ||Support->GetCollisionResponseToChannel(ECC_Pawn)!=ECR_Block
        ||!SeaplaneSeatMath::IsRigid(FloorMarker))
    { Reason=TEXT("The reviewed dock support is unavailable");return false; }
    FTransform Marker=FloorMarker;
    Marker.AddToTranslation(FVector(0,0,E->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+2));
    return ResolveLanding(E,Marker,Head,Basis,TrackingFloorZ,CapsuleWorld,Origin,Reason,Support);
}
bool URecoveryWorldSubsystem::Validate(AVRExplorerCharacter* E,FTransform& Capsule,FTransform& Origin,FString& Reason) const
{
    auto Reject=[&](const TCHAR* Text) { Reason=Text;return false; };
    FTransform Head;
    ASeaplaneJourneyAircraft* A=E?E->Aircraft.Get():nullptr;
    if (!IsValid(E)||!IsValid(A)||E->GetWorld()!=GetWorld()||!E->bInputReady||!E->bFloorReady
        ||!E->HasFocusAndControllers()||!E->ReadViewPose(Head)||E->bReferenceResetPending
        ||E->StableSeconds<.5f||!FMath::IsNearlyEqual(GetWorld()->GetWorldSettings()->WorldToMeters,100.0f))
        return Reject(TEXT("Restore focus and tracking, hold still, then hold Reset again"));
    ATargetPoint* Marker=nullptr;int32 Count=0;
    for (TActorIterator<ATargetPoint> It(GetWorld());It;++It)
        if (It->ActorHasTag(ShoreTag)) { Marker=*It;++Count; }
    if (Count!=1||!Marker||!SeaplaneSeatMath::IsRigid(Marker->GetActorTransform()))
        return Reject(TEXT("One authored recovery shore is required"));
    if (IsActiveFor(E)&&!SameRigidPose(Marker->GetActorTransform(),ShoreMarker,.001))
        return Reject(TEXT("Recovery marker moved during the transfer"));
    if (!ResolveShore(E,Marker->GetActorTransform(),Head,E->SavedFootOrigin.GetRotation(),E->TrackingFloorZ,Capsule,Origin,Reason)) return false;
    if (!A->bConfigured||!A->bBerthKnown||!SeaplaneSeatMath::IsRigid(A->OriginalBerthWorld)
        ||!IsValid(A->PhysicsBody)||!A->PhysicsBody->IsSimulatingPhysics()||!IsValid(A->DockFixture)
        ||!A->DockFixture->IsRegistered()||!IsValid(A->FlightModel)||!IsValid(A->InputRouter))
        return Reject(TEXT("The original aircraft berth or live physics body is unavailable"));
    for (TObjectIterator<UPhysicsConstraintComponent> It;It;++It)
    {
        if (!IsValid(*It)||It->GetWorld()!=GetWorld()||!It->IsRegistered()||*It==A->DockFixture
            ||!It->ConstraintInstance.IsValidConstraintInstance()||It->IsBroken()) continue;
        UPrimitiveComponent* First=nullptr;UPrimitiveComponent* Second=nullptr;FName BoneA,BoneB;
        It->GetConstrainedComponents(First,BoneA,Second,BoneB);
        if (First==A->PhysicsBody||Second==A->PhysicsBody) return Reject(TEXT("An external constraint still holds the aircraft"));
    }
    FComponentQueryParams Query(SCENE_QUERY_STAT(RecoveryBerth),A);Query.AddIgnoredActor(E);
    // Per-channel overrides make the real body profile "Custom", which is not a
    // registered profile name. Query with its actual object type and response table.
    TArray<FOverlapResult> Overlaps;
    if (A->PhysicsBody->ComponentOverlapMulti(Overlaps,GetWorld(),A->OriginalBerthWorld.GetLocation(),
        A->OriginalBerthWorld.GetRotation(),A->PhysicsBody->GetCollisionObjectType(),Query))
        return Reject(TEXT("The aircraft recovery berth is obstructed"));
    auto* G=A->Gangway.Get();
    if (!IsValid(G)||G->Aircraft!=A||!G->ReadDefinition(Reason)||!G->ArcIsClear(0,0,Reason)) return false;
    return true;
}
bool URecoveryWorldSubsystem::Request(AVRExplorerCharacter* E,FString& Reason)
{
    check(IsInGameThread());
    if (!IsValid(E)||(Phase!=ESeaplaneRecoveryPhase::Idle&&(!IsActiveFor(E)||Phase!=ESeaplaneRecoveryPhase::Held))
        ||(E->State!=EExplorerState::Suspended&&E->State!=EExplorerState::Recovering))
    { Reason=TEXT("Open the menu, then hold Reset to return to shore");return false; }
    FTransform Capsule,Origin;
    if (!Validate(E,Capsule,Origin,Reason)) return false;
    Owner=E;Plane=E->Aircraft;
    for (TActorIterator<ATargetPoint> It(GetWorld());It;++It) if (It->ActorHasTag(ShoreTag)) ShoreMarker=It->GetActorTransform();
    E->ClearControls();E->GetCharacterMovement()->StopMovementImmediately();
    E->GetCharacterMovement()->DisableMovement();E->GetCharacterMovement()->SetComponentTickEnabled(false);
    Phase=ESeaplaneRecoveryPhase::FadeOut;PhaseSeconds=0;bNeedsConfirmation=false;StableSamples=0;
    Message=Reason=TEXT("Returning you to shore and the aircraft to its berth");
    E->SetState(EExplorerState::Recovering,Message);E->FadeTo(1);
    UE_LOG(LogSeaplaneRecovery,Display,TEXT("RECOVERY_REQUEST owner=%s aircraft=%s"),*E->GetPathName(),*Plane->GetPathName());
    return true;
}
void URecoveryWorldSubsystem::HoldForInterruption(AVRExplorerCharacter* E,const FString& Reason)
{
    if (!IsActiveFor(E)) return;
    const bool Changed=!bNeedsConfirmation;bNeedsConfirmation=true;StableSamples=0;PhaseSeconds=0;
    E->ClearControls();E->GetCharacterMovement()->StopMovementImmediately();E->GetCharacterMovement()->DisableMovement();
    E->GetCharacterMovement()->SetComponentTickEnabled(false);
    if (Changed)
    {
        Message=Reason+TEXT("; restore focus, hold still and confirm to continue recovery");
        E->OnJourneyPrompt(EExplorerState::Recovering,Message);E->FadeTo(1);
    }
}
bool URecoveryWorldSubsystem::ConfirmAfterInterruption(AVRExplorerCharacter* E)
{
    FTransform Head;
    if (!IsActiveFor(E)||!bNeedsConfirmation||!E->HasFocusAndControllers()||!E->ReadViewPose(Head)
        ||!E->bFloorReady||!E->bInputReady||E->bReferenceResetPending||E->StableSeconds<.5f) return false;
    E->ClearControls();bNeedsConfirmation=false;PhaseSeconds=0;StableSamples=0;
    Message=TEXT("Continuing recovery; waiting for stable aircraft and shore");E->OnJourneyPrompt(EExplorerState::Recovering,Message);
    return true;
}
void URecoveryWorldSubsystem::FailHeld(AVRExplorerCharacter* E,const FString& Reason)
{
    Phase=ESeaplaneRecoveryPhase::Held;PhaseSeconds=0;StableSamples=0;E->ClearControls();E->FadeTo(1);
    Message=Reason+TEXT("; clear the obstruction, release Reset and hold it again");
    E->OnJourneyPrompt(EExplorerState::Recovering,Message);
    UE_LOG(LogSeaplaneRecovery,Display,TEXT("RECOVERY_HELD reason=%s"),*Reason);
}
bool URecoveryWorldSubsystem::Commit(AVRExplorerCharacter* E,const FTransform& Capsule,const FTransform& Origin,FString& Reason)
{
    ASeaplaneJourneyAircraft* A=Plane.Get();
    if (!A) { Reason=TEXT("Recovery aircraft disappeared");return false; }
    // The common seat/input teardown precedes any body or rig movement. HMD relative
    // pose is never assigned; the standing basis uses the measured tracking floor.
    E->EndSeatFollow();E->bSeatCalibrated=false;E->SeatCalibration=FTransform::Identity;
    E->SetActorTransform(Capsule,false,nullptr,ETeleportType::TeleportPhysics);E->VROrigin->SetRelativeTransform(Origin);
    E->GetCapsuleComponent()->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
    E->GetCharacterMovement()->bEnablePhysicsInteraction=false;
    E->GetCharacterMovement()->StopMovementImmediately();E->SetBase(static_cast<UPrimitiveComponent*>(nullptr));
    E->ResumeState=EExplorerState::OnFoot;ReturnedCapsule=Capsule;
    if (A->DockFixture->ConstraintInstance.IsValidConstraintInstance()&&!A->DockFixture->IsBroken()) A->DockFixture->BreakConstraint();
    if (A->DockFixture->ConstraintInstance.IsValidConstraintInstance()&&!A->DockFixture->IsBroken())
    { Reason=TEXT("Berth constraint did not release");return false; }
    A->bFixtureInstalled=false;A->ControlOwner.Reset();++A->ControlEpoch;A->LastSequence=0;A->Neutralize();
    PreviousGeneration=A->FlightModel->GetCompletedPhysicsStep().BodyGeneration;
    if (!A->FlightModel->ResetRigidStateForRecovery(A->OriginalBerthWorld,Reason)) return false;
    A->Guns->Repair();
    A->DockFixture->SetWorldTransform(A->OriginalBerthWorld);
    A->DockFixture->SetConstrainedComponents(A->PhysicsBody,NAME_None,nullptr,NAME_None);
    A->bFixtureInstalled=A->DockFixture->ConstraintInstance.IsValidConstraintInstance()&&!A->DockFixture->IsBroken();
    if (!A->bFixtureInstalled) { Reason=TEXT("Recovered aircraft could not be secured at the berth");return false; }
    auto* G=A->Gangway.Get();
    if (!G||!G->ReadDefinition(Reason)||!G->ArcIsClear(0,0,Reason)) return false;
    G->Stop(ESeaplaneGangwayState::Fault,TEXT("Recovery is verifying the native BOARD pose"));
    G->MovingRoot->SetRelativeRotation(ASeaplaneGangway::RotationAt(0),false,nullptr,ETeleportType::TeleportPhysics);
    G->ProgressDegrees=G->TargetDegrees=0;
    E->bHasLastWorldHead=false; // no stale pre-transfer reference-space fallback
    NewGeneration=0;LastCompletedSequence=0;StableSamples=0;FirstStableSimulationTime=0;
    Phase=ESeaplaneRecoveryPhase::Stabilizing;PhaseSeconds=0;
    UE_LOG(LogSeaplaneRecovery,Display,TEXT("RECOVERY_COMMIT shore=%s previous_generation=%llu tracked_pose_unmodified=true"),
        *Capsule.GetLocation().ToString(),PreviousGeneration);
    return true;
}
bool URecoveryWorldSubsystem::Advance(AVRExplorerCharacter* E,float DeltaSeconds)
{
    if (!IsActiveFor(E)) return false;
    check(IsInGameThread());
    FTransform Head;
    if (!FMath::IsFinite(DeltaSeconds)||DeltaSeconds<0||!E->HasFocusAndControllers()||!E->ReadViewPose(Head)
        ||!E->bInputReady||!E->bFloorReady||E->bReferenceResetPending
        ||!FMath::IsNearlyEqual(GetWorld()->GetWorldSettings()->WorldToMeters,100.0f))
    { HoldForInterruption(E,TEXT("Recovery paused for tracking or focus"));return true; }
    if (bNeedsConfirmation||Phase==ESeaplaneRecoveryPhase::Held) return true;
    PhaseSeconds+=DeltaSeconds;
    if (Phase==ESeaplaneRecoveryPhase::FadeOut)
    {
        const auto* PC=Cast<APlayerController>(E->GetController());
        if (PhaseSeconds<FMath::Clamp(E->FadeSeconds,.15f,.30f)||!PC||!PC->PlayerCameraManager
            ||PC->PlayerCameraManager->FadeAmount<.999f) return true;
        FTransform Capsule,Origin;FString Reason;
        if (!Validate(E,Capsule,Origin,Reason)||!Commit(E,Capsule,Origin,Reason)) FailHeld(E,Reason);
        return true;
    }
    ASeaplaneJourneyAircraft* A=Plane.Get();FString Reason;
    if (!A||!IsValid(A->Gangway)) { FailHeld(E,TEXT("Recovery world actors disappeared"));return true; }
    const auto& T=A->FlightModel->GetTelemetry();const auto Step=A->FlightModel->GetCompletedPhysicsStep();
    const double Time=Step.SimulationTimeSeconds+Step.DeltaSeconds;
    if (T.bCompletedPhysicsValid&&Step.BodyGeneration>PreviousGeneration&&!NewGeneration) NewGeneration=Step.BodyGeneration;
    const bool Neutral=T.bCompletedPhysicsValid&&T.bControlsReady&&!T.bSawNonFinite&&Step.BodyGeneration==NewGeneration
        &&NewGeneration>PreviousGeneration&&Step.bSceneCompletionObserved&&Step.bPostIntegrateObserved&&!Step.Faults
        &&Step.CallbackSequence==Step.ObservedLatestCompletedSequence&&Step.CallbackSequence>LastCompletedSequence
        &&FMath::IsFinite(Time)&&T.VelocityWorldMps.Size()<.01&&T.AngularVelocityWorldRadps.Size()<.001
        &&FMath::Abs(T.ThrustN)<.001&&FMath::Abs(T.PitchTrim)<.0001&&!A->InputRouter->IsEngineRunning()
        &&!A->FlightModel->HasPropellerHazard()
        &&A->InputRouter->GetThrottle()==0&&A->FlightModel->GetPendingPhysicsRetirementCount()==0
        &&SameRigidPose(T.CompletedBodyWorld,A->OriginalBerthWorld,.1)
        &&A->DockFixture->ConstraintInstance.IsValidConstraintInstance()&&!A->DockFixture->IsBroken()
        &&A->Gangway->ReadPose(0,Reason)&&A->Gangway->ArcIsClear(0,0,Reason);
    if (Neutral)
    {
        if (!StableSamples) FirstStableSimulationTime=Time;
        ++StableSamples;LastCompletedSequence=Step.CallbackSequence;
    }
    else StableSamples=0;
    if (PhaseSeconds>8) { FailHeld(E,TEXT("Recovered aircraft did not stabilize"));return true; }
    if (StableSamples<3||Time-FirstStableSimulationTime<.5||E->StableSeconds<.5f) return true;
    FTransform Capsule,Origin;
    if (!Validate(E,Capsule,Origin,Reason)||!SameRigidPose(E->GetActorTransform(),ReturnedCapsule,.1)
        ||!SameRigidPose(Capsule,ReturnedCapsule,.1))
    { FailHeld(E,Reason.IsEmpty()?TEXT("Recovered shore changed during stabilization"):Reason);return true; }
    auto* Move=E->GetCharacterMovement();FFindFloorResult Floor;Move->FindFloor(Capsule.GetLocation(),Floor,false);
    if (!Floor.IsWalkableFloor()) { FailHeld(E,TEXT("Native standing floor did not settle"));return true; }
    A->Gangway->Stop(ESeaplaneGangwayState::Board,TEXT("Gangway BOARD verified after recovery"));
    E->ClearControls();E->VROrigin->SetRelativeTransform(Origin);
    Move->StopMovementImmediately();Move->CurrentFloor=Floor;Move->SetBaseFromFloor(Floor);
    Move->bJustTeleported=true;Move->bForceNextFloorCheck=true;Move->SetMovementMode(MOVE_Walking);Move->SetComponentTickEnabled(true);
    E->SaveFootState();++CompletedRecoveries;Phase=ESeaplaneRecoveryPhase::Idle;Owner.Reset();Plane.Reset();
    Message=TEXT("Back on shore. The aircraft is secured with its engine off.");
    E->SetState(EExplorerState::OnFoot,Message);E->FadeTo(0);
    UE_LOG(LogSeaplaneRecovery,Display,TEXT("RECOVERY_COMPLETE count=%u generation=%llu stable_samples=%u stable_simulation_s=%.6f"),
        CompletedRecoveries,NewGeneration,StableSamples,Time-FirstStableSimulationTime);
    return true;
}
