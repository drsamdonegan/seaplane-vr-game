#include "Journey/SeaplaneJourneyAircraft.h"
#include "Combat/SeaplaneGunsComponent.h"
#include "Journey/SeaplaneCockpitInteractionComponent.h"

#include "Components/BoxComponent.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Flight/SeaplaneAircraftDataAsset.h"
#include "Flight/SeaplaneFlightModelComponent.h"
#include "Flight/SeaplaneAircraftBodyComponent.h"
#include "Journey/SeaplaneSeatMath.h"
#include "Journey/SeaplaneMooringPolicy.h"
#include "Journey/SeaplaneGangway.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Journey/VRExplorerCharacter.h"
#include "PhysicsEngine/BodySetup.h"
#include "PhysicsEngine/PhysicsConstraintComponent.h"
#include "Water/SeaplaneHydrodynamicsComponent.h"

DEFINE_LOG_CATEGORY_STATIC(LogJourneyAircraft, Log, All);

ASeaplaneJourneyAircraft::ASeaplaneJourneyAircraft()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickGroup = TG_PostPhysics;
    PhysicsBody = CreateDefaultSubobject<USeaplaneAircraftBodyComponent>(TEXT("PhysicsBody"));
    SetRootComponent(PhysicsBody);
    PhysicsBody->InitBoxExtent(FVector(410, 60, 70));
    PhysicsBody->SetCollisionProfileName(TEXT("PhysicsActor"));
    PhysicsBody->SetMobility(EComponentMobility::Movable);
    // The broad physical hull is NOT traversable cockpit geometry. Separate query-only
    // collision must supply the actual opening/seat/foot clearance before boarding is ready.
    // Only Pawn and Camera queries bypass the force body; all other physical contacts remain.
    PhysicsBody->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);
    PhysicsBody->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
    PhysicsBody->SetGenerateOverlapEvents(false);
    PhysicsBody->SetSimulatePhysics(true);
    PhysicsBody->SetEnableGravity(true);
    PhysicsBody->SetLinearDamping(0);
    PhysicsBody->SetAngularDamping(0.05f);

    TraversalCollision = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("BoardingTraversalCollision"));
    TraversalCollision->SetupAttachment(PhysicsBody);
    // StaticMeshComponent defaults bAutoWeld=true in UE 5.8. Explicitly disable it;
    // disabling simulation alone does not keep a child collider out of the parent body.
    TraversalCollision->BodyInstance.bAutoWeld = false;
    TraversalCollision->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    TraversalCollision->SetCollisionObjectType(ECC_WorldDynamic);
    TraversalCollision->SetCollisionResponseToAllChannels(ECR_Ignore);
    TraversalCollision->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
    TraversalCollision->SetCollisionResponseToChannel(ECC_Camera, ECR_Block);
    TraversalCollision->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
    TraversalCollision->SetHiddenInGame(true);
    TraversalCollision->SetGenerateOverlapEvents(false);
    TraversalCollision->SetSimulatePhysics(false);
    TraversalCollision->SetCanEverAffectNavigation(false);

    InputRouter = CreateDefaultSubobject<UFlightInputRouterComponent>(TEXT("InputRouter"));
    FlightModel = CreateDefaultSubobject<USeaplaneFlightModelComponent>(TEXT("FlightModel"));
    Hydrodynamics = CreateDefaultSubobject<USeaplaneHydrodynamicsComponent>(TEXT("Hydrodynamics"));
    CockpitControls = CreateDefaultSubobject<USeaplaneCockpitInteractionComponent>(TEXT("CockpitControls"));
    Guns = CreateDefaultSubobject<USeaplaneGunsComponent>(TEXT("Guns"));
    DockFixture = CreateDefaultSubobject<UPhysicsConstraintComponent>(TEXT("DockTransitionFixture"));
    DockFixture->SetupAttachment(PhysicsBody);
    DockFixture->SetLinearXLimit(LCM_Locked, 0);
    DockFixture->SetLinearYLimit(LCM_Locked, 0);
    DockFixture->SetLinearZLimit(LCM_Locked, 0);
    DockFixture->SetAngularSwing1Limit(ACM_Locked, 0);
    DockFixture->SetAngularSwing2Limit(ACM_Locked, 0);
    DockFixture->SetAngularTwistLimit(ACM_Locked, 0);
    GangwayClearanceVolume = CreateDefaultSubobject<UBoxComponent>(TEXT("GangwayClearanceVolume"));
    GangwayClearanceVolume->SetupAttachment(PhysicsBody);
    GangwayClearanceVolume->BodyInstance.bAutoWeld = false;
    GangwayClearanceVolume->InitBoxExtent(FVector(100,60,120));
    GangwayClearanceVolume->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    GangwayClearanceVolume->SetHiddenInGame(true);
}

void ASeaplaneJourneyAircraft::BeginPlay()
{
    Super::BeginPlay();
    bRequiresPhysicalGangway = Gangway != nullptr;
    if (!Data || Data->HullHalfExtentM.ContainsNaN() || Data->HullHalfExtentM.GetMin() <= 0
        || !FMath::IsFinite(Data->MassKg) || Data->MassKg <= 0)
    {
        UE_LOG(LogJourneyAircraft, Error, TEXT("JOURNEY_NOT_READY missing/invalid authored aircraft data"));
        PhysicsBody->SetSimulatePhysics(false);
        return;
    }
    // One shared kernel and measured solver adapter; traversal collision never welds
    // into the force body. There is no legacy pawn/second flight path in this actor.
    FString CollisionError;
    auto* ManagedBody=Cast<USeaplaneAircraftBodyComponent>(PhysicsBody);
    if (!ManagedBody || !ManagedBody->ConfigureCollisionGeometry(Data->PhysicsCollisionMesh, Data->HullHalfExtentM*100.0f, CollisionError))
    {
        UE_LOG(LogJourneyAircraft, Error, TEXT("JOURNEY_NOT_READY %s"), *CollisionError);
        PhysicsBody->SetSimulatePhysics(false);
        return;
    }
    PhysicsBody->SetMassOverrideInKg(NAME_None, Data->MassKg, true);
    FlightModel->Configure(PhysicsBody, Data, InputRouter, Hydrodynamics);
    FlightModel->AddPresentationPrerequisite(this);
    bConfigured = true;
    CompletedPhysicsWorld = PhysicsBody->GetComponentTransform();
    FString Reason;
    if (IsSetupReady(Reason) && bStartWithDockFixture)
    {
        DockFixture->SetWorldTransform(CompletedPhysicsWorld);
        DockFixture->SetConstrainedComponents(PhysicsBody, NAME_None, nullptr, NAME_None);
        bFixtureInstalled = DockFixture->ConstraintInstance.IsValidConstraintInstance() && !DockFixture->IsBroken();
        if (bFixtureInstalled)
        {
            OriginalBerthWorld = CompletedPhysicsWorld;
            bBerthKnown = ReadReviewedMooringSocket(OriginalBerthSocketWorld);
        }
    }
    if (!IsSetupReady(Reason)) UE_LOG(LogJourneyAircraft, Error, TEXT("JOURNEY_NOT_READY %s"), *Reason);
}

void ASeaplaneJourneyAircraft::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    // TG_PostPhysics completes after Chaos; the explorer's PostPhysics follow component
    // explicitly depends on this actor tick, not the old PrePhysics telemetry snapshot.
    const auto& Completed = FlightModel->GetTelemetry();
    if (Completed.bCompletedPhysicsValid)
    {
        CompletedPhysicsWorld = Completed.CompletedBodyWorld;
        CompletedPhysicsFrame = GFrameCounter;
    }
    else CompletedPhysicsFrame = 0; // seat follower suspends instead of accepting stale/failed physics
    if (!ControlOwner.IsValid()) Neutralize();
}

bool ASeaplaneJourneyAircraft::IsSetupReady(FString& Reason) const
{
    if (!bConfigured || !Data || !bReviewedAnchorsAndCockpitClearance)
    { Reason = TEXT("Data and reviewed socket/cockpit clearance contract required"); return false; }
    if (!SeaplaneSeatMath::IsRigid(GetActorTransform()) || Data->HullHalfExtentM.ContainsNaN()
        || Data->HullHalfExtentM.GetMin() <= 0 || !FMath::IsFinite(Data->MassKg) || Data->MassKg <= 0)
    { Reason = TEXT("Aircraft transform, hull extents and mass must be finite, positive and unit scale"); return false; }
    const UStaticMesh* Mesh = TraversalCollision->GetStaticMesh();
    const UBodySetup* Setup = Mesh ? Mesh->GetBodySetup() : nullptr;
    if (!Setup || Setup->AggGeom.GetElementCount() == 0
        || Setup->GetCollisionTraceFlag() == CTF_UseComplexAsSimple
        || TraversalCollision->GetCollisionEnabled() != ECollisionEnabled::QueryOnly
        || TraversalCollision->BodyInstance.bAutoWeld
        || TraversalCollision->GetCollisionResponseToChannel(ECC_Pawn) != ECR_Block
        || TraversalCollision->GetCollisionResponseToChannel(ECC_Camera) != ECR_Block
        || PhysicsBody->GetCollisionResponseToChannel(ECC_Pawn) != ECR_Ignore
        || PhysicsBody->GetCollisionResponseToChannel(ECC_Camera) != ECR_Ignore)
    { Reason = TEXT("Requires separate query-only simple cockpit/hull collision with an opening; broad solid physics box is not traversal collision"); return false; }
    for (const FTransform* Pose : {&SeatBaseInPhysics, &SeatEyeInPhysics, &ApproachInPhysics,
        &ExitLeftInPhysics, &ExitRightInPhysics, &StickGripInPhysics, &ThrottleGripInPhysics})
    {
        if (!SeaplaneSeatMath::IsRigid(*Pose))
        { Reason = TEXT("Socket transforms must be finite, rigid, physics-relative centimetres"); return false; }
    }
    if (SeatEyeInPhysics.GetLocation().Equals(SeatBaseInPhysics.GetLocation(), 1.0f)
        || ExitLeftInPhysics.GetLocation().Equals(ExitRightInPhysics.GetLocation(), 1.0f))
    { Reason = TEXT("Distinct reviewed seat base/eye and left/right floor exits required"); return false; }
    Reason.Reset(); return true;
}

bool ASeaplaneJourneyAircraft::CanTransition(FString& Reason) const
{
    if (!IsSetupReady(Reason)) return false;
    if (!bFixtureInstalled || !DockFixture->ConstraintInstance.IsValidConstraintInstance() || DockFixture->IsBroken())
    { Reason = TEXT("No fixed-world dock transition fixture; production mooring proof is not implemented"); return false; }
    if (!PhysicsBody->IsSimulatingPhysics() || PhysicsBody->GetPhysicsLinearVelocity().Size() > 20.0f
        || PhysicsBody->GetPhysicsAngularVelocityInDegrees().Size() > 3.0f
        || FVector::DotProduct(PhysicsBody->GetUpVector(), FVector::UpVector) < FMath::Cos(FMath::DegreesToRadians(8.0f)))
    { Reason = TEXT("Aircraft moving or outside docked attitude limit"); return false; }
    if (InputRouter->IsEngineRunning() || InputRouter->GetThrottle() > 0.001f || FlightModel->HasPropellerHazard())
    { Reason = TEXT("Stop engine, return throttle to zero and wait for the propeller before transition"); return false; }
    Reason.Reset(); return true;
}

FVector ASeaplaneJourneyAircraft::ApproachWorld(float CapsuleHalfHeightCm) const
{
    if (IsValid(Gangway))
    {
        const auto Access=Gangway->GetDockAccess();
        if (Access.bValid) return Access.ApproachFloorWorld.GetLocation()+FVector(0,0,CapsuleHalfHeightCm);
    }
    // Retained nondeparting fixtures without a physical gangway use their legacy
    // authored capsule-centre marker. CanUseBoardingAccess rejects invalid live docks.
    return SeaplaneSeatMath::Compose(PhysicsBody->GetComponentTransform(), ApproachInPhysics).GetLocation();
}

bool ASeaplaneJourneyAircraft::CanUseBoardingAccess(FString& Reason) const
{
    if (!CanTransition(Reason)) return false;
    // The original boarding-only fixture has a fixed, query-tested floor and no
    // moving mechanism. It cannot depart. A bound moving gangway must actually be down.
    if (!Gangway && !bRequiresPhysicalGangway) return true;
    if (!IsValid(Gangway)) { Reason=TEXT("Bound gangway was removed"); return false; }
    const auto Access=Gangway->GetDockAccess();Reason=Access.Reason;return Access.bValid;
}
bool ASeaplaneJourneyAircraft::CanOperateGangway(AVRExplorerCharacter* Producer,FString& Reason) const
{
    if (!IsValid(Producer)||ControlOwner.Get()!=Producer||!Producer->IsGangwayOperatorReady())
    { Reason=TEXT("Seated owner, actual focus/tracking and released neutral controls required"); return false; }
    if (!IsValid(Gangway)||Gangway->Aircraft!=this||!CanTransition(Reason))
    { if (Reason.IsEmpty()) Reason=TEXT("Bound gangway and stable moored aircraft required"); return false; }
    const auto& T=FlightModel->GetTelemetry();
    if (!T.bCompletedPhysicsValid||!T.bControlsReady||!CompletedPhysicsFrame||CompletedPhysicsFrame+1<GFrameCounter
        ||!GetWorld()||GetWorld()->IsPaused())
    { Reason=TEXT("Fresh completed neutral aircraft physics required"); return false; }
    Reason.Reset(); return true;
}
bool ASeaplaneJourneyAircraft::ToggleGangway(AVRExplorerCharacter* Producer,FString& Reason)
{
    check(IsInGameThread());
    if (!IsValid(Gangway)) { Reason=TEXT("No physical lifting gangway is bound"); return false; }
    return Gangway->RequestToggle(Producer,Reason);
}

uint64 ASeaplaneJourneyAircraft::ClaimControls(AVRExplorerCharacter* ControlProducer)
{
    check(IsInGameThread());
    if (!ControlProducer || (ControlOwner.IsValid() && ControlOwner.Get() != ControlProducer)) return 0;
    ControlOwner = ControlProducer;
    Guns->IgnoreActor(ControlProducer);
    ++ControlEpoch;
    LastSequence = 0;
    Neutralize();
    FlightModel->RequestNeutralReset();
    return ControlEpoch;
}
void ASeaplaneJourneyAircraft::ReleaseControls(AVRExplorerCharacter* ControlProducer)
{
    check(IsInGameThread());
    if (ControlOwner.Get() != ControlProducer) return;
    ++ControlEpoch;
    LastSequence = 0;
    ControlOwner.Reset();
    Neutralize();
    FlightModel->RequestNeutralReset();
}
bool ASeaplaneJourneyAircraft::SubmitControls(AVRExplorerCharacter* ControlProducer, const FJourneyControlFrame& Frame)
{
    check(IsInGameThread());
    if (ControlOwner.Get() != ControlProducer || !ControlProducer || Frame.Epoch != ControlEpoch
        || Frame.Sequence <= LastSequence || !FMath::IsFinite(Frame.Pitch) || !FMath::IsFinite(Frame.Roll)
        || !FMath::IsFinite(Frame.Yaw) || !FMath::IsFinite(Frame.Throttle)
        || !FMath::IsFinite(Frame.PitchTrimRate) || FMath::Abs(Frame.PitchTrimRate)>1) return false;
    LastSequence = Frame.Sequence;
    InputRouter->SetPitch(Frame.Pitch);
    InputRouter->SetRoll(Frame.Roll);
    InputRouter->SetYaw(Frame.Yaw);
    InputRouter->SetThrottle(Frame.Throttle);
    InputRouter->SetEngineRunning(Frame.bEngine && Guns->Health>0);
    InputRouter->SetPitchTrimRate(Frame.PitchTrimRate);
    Guns->SetFiring(Frame.bFireHeld);
    return true;
}
void ASeaplaneJourneyAircraft::Neutralize()
{
    Guns->SetFiring(false);
    InputRouter->SetPitch(0); InputRouter->SetRoll(0); InputRouter->SetYaw(0);
    InputRouter->SetThrottle(0); InputRouter->SetEngineRunning(false); InputRouter->SetPitchTrimRate(0);
}
bool ASeaplaneJourneyAircraft::IsCombatTarget() const
{
    return ControlOwner.IsValid() && ControlOwner->GetJourneyState()==EExplorerState::Seated && Guns->Health>0;
}
float ASeaplaneJourneyAircraft::TakeDamage(float Damage,const FDamageEvent&,AController*,AActor*)
{
    // Keep shore exploration, boarding and interrupted tracking free from attacks.
    if(!IsCombatTarget()) return 0;
    const float Applied=Guns->ReceiveDamage(Damage);
    if(Guns->Health<=0)
    {
        InputRouter->SetEngineRunning(false);
        ControlOwner->OnJourneyPrompt(EExplorerState::Seated,TEXT("Aircraft disabled. Open the menu and hold Reset to return to shore for repairs."));
    }
    return Applied;
}
UStaticMeshComponent* ASeaplaneJourneyAircraft::ResolveMooringSocketSource() const
{
    check(IsInGameThread());
    if (!IsValid(PhysicsBody)) return nullptr;
    const FName HullName(TEXT("Hull")), HullTag(TEXT("seaplane-part:Hull"));
    TArray<UStaticMeshComponent*> Parts;
    GetComponents(Parts);
    UStaticMeshComponent* Source=nullptr;
    for (UStaticMeshComponent* Part : Parts)
    {
        if (!IsValid(Part) || !Part->ComponentHasTag(HullTag)) continue;
        // Any second canonical tag is ambiguous, even on a differently named part.
        if (Source || Part->GetOwner()!=this || Part->GetFName()!=HullName || !Part->IsRegistered()
            || Part->GetAttachParent()!=PhysicsBody || Part->GetCollisionEnabled()!=ECollisionEnabled::NoCollision
            || Part->IsSimulatingPhysics() || Part->BodyInstance.bAutoWeld) return nullptr;
        Source=Part;
    }
    return Source;
}

bool ASeaplaneJourneyAircraft::ReadReviewedMooringSocket(FTransform& WorldSocket) const
{
    const UStaticMeshComponent* Source=ResolveMooringSocketSource();
    if (!bReviewedMooringSocket || !IsValid(Source) || Source->GetOwner()!=this
        || Source->IsSimulatingPhysics() || MooringSocketName.IsNone()
        || !Source->DoesSocketExist(MooringSocketName)
        || !SeaplaneSeatMath::IsRigid(MooringSocketInPhysics)) return false;
    const FTransform ActualWorld=Source->GetSocketTransform(MooringSocketName,RTS_World);
    if (!SeaplaneSeatMath::IsRigid(ActualWorld)) return false;
    const FTransform ActualRelative=ActualWorld.GetRelativeTransform(PhysicsBody->GetComponentTransform());
    if (FVector::Dist(ActualRelative.GetLocation(),MooringSocketInPhysics.GetLocation())>0.1
        || ActualRelative.GetRotation().AngularDistance(MooringSocketInPhysics.GetRotation())>1e-4) return false;
    WorldSocket=ActualWorld;
    return true;
}
bool ASeaplaneJourneyAircraft::ToggleMooring(AVRExplorerCharacter* Producer, FString& Reason)
{
    check(IsInGameThread());
    using namespace SeaplaneMooring;
    FConditions C;
    C.bSeatedOwner=Producer && ControlOwner.Get()==Producer && Producer->GetJourneyState()==EExplorerState::Seated;
    const auto& T=FlightModel->GetTelemetry();
    C.bCompletedControls=T.bCompletedPhysicsValid && T.bControlsReady && PhysicsBody->IsSimulatingPhysics();
    FTransform CurrentSocketWorld;
    C.bBerthKnown=bBerthKnown && ReadReviewedMooringSocket(CurrentSocketWorld);
    FString GangwayReason;
    const bool bPhysicalStow=IsValid(Gangway)&&Gangway->Aircraft==this&&Gangway->IsStowedAndClear(GangwayReason);
    C.bReviewedStowedGangway=bPhysicalStow;
    C.bGangwayEmpty=bPhysicalStow;
    C.bEngineStopped=!InputRouter->IsEngineRunning() && !FlightModel->HasPropellerHazard(); C.Throttle=InputRouter->GetThrottle();
    C.LinearSpeedCmS=PhysicsBody->GetPhysicsLinearVelocity().Size();
    C.AngularSpeedDegS=PhysicsBody->GetPhysicsAngularVelocityInDegrees().Size();
    C.TiltDegrees=FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FVector::DotProduct(PhysicsBody->GetUpVector(),FVector::UpVector),-1.0,1.0)));
    C.MooringSocketDistanceCm=FVector::Dist(CurrentSocketWorld.GetLocation(),OriginalBerthSocketWorld.GetLocation());
    C.BerthHeadingErrorDeg=FRotator::NormalizeAxis(PhysicsBody->GetComponentRotation().Yaw-OriginalBerthWorld.Rotator().Yaw);
    const bool bCapture=!bFixtureInstalled || !DockFixture->ConstraintInstance.IsValidConstraintInstance() || DockFixture->IsBroken();
    const ERefusal Refusal=Check(C,bCapture);
    if (Refusal!=ERefusal::None)
    {
        Reason=Refusal==ERefusal::Gangway
            ? (GangwayReason.IsEmpty()?TEXT("Actual physical gangway STOW and live clearance required"):GangwayReason)
            : FString::Printf(TEXT("Mooring refused (%d): seated owner, completed controls, stopped level aircraft and zero throttle required; return also requires engine off near original berth"),static_cast<int32>(Refusal));
        UE_LOG(LogJourneyAircraft,Warning,TEXT("JOURNEY_MOOR_REFUSED reason=%d capture=%d"),static_cast<int32>(Refusal),bCapture);
        return false;
    }
    if (bCapture)
    {
        DockFixture->SetWorldTransform(OriginalBerthWorld);
        DockFixture->SetConstrainedComponents(PhysicsBody,NAME_None,nullptr,NAME_None);
        bFixtureInstalled=DockFixture->ConstraintInstance.IsValidConstraintInstance() && !DockFixture->IsBroken();
        if (!bFixtureInstalled) { Reason=TEXT("Fixed berth capture failed"); return false; }
    }
    else
    {
        DockFixture->BreakConstraint();
        if (!DockFixture->IsBroken()) { Reason=TEXT("Fixed berth release failed"); return false; }
        bFixtureInstalled=false;
    }
    FlightModel->RequestNeutralReset();
    Reason=bCapture ? TEXT("Mooring secured at berth") : TEXT("Mooring released");
    UE_LOG(LogJourneyAircraft,Display,TEXT("JOURNEY_MOOR_CHANGED captured=%d mooring_socket=%s socket_distance_cm=%.3f fixture_only=true"),
        bCapture,*MooringSocketName.ToString(),C.MooringSocketDistanceCm);
    return true;
}
void ASeaplaneJourneyAircraft::AddInputPrerequisite(AActor* ControlProducer) { FlightModel->AddTickPrerequisiteActor(ControlProducer); }
void ASeaplaneJourneyAircraft::RemoveInputPrerequisite(AActor* ControlProducer) { FlightModel->RemoveTickPrerequisiteActor(ControlProducer); }
