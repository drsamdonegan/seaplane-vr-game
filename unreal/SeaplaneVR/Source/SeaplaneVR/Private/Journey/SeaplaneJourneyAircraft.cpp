#include "Journey/SeaplaneJourneyAircraft.h"

#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Flight/SeaplaneAircraftDataAsset.h"
#include "Flight/SeaplaneFlightModelComponent.h"
#include "Flight/SeaplaneAircraftBodyComponent.h"
#include "Journey/SeaplaneSeatMath.h"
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
    DockFixture = CreateDefaultSubobject<UPhysicsConstraintComponent>(TEXT("DockTransitionFixture"));
    DockFixture->SetupAttachment(PhysicsBody);
    DockFixture->SetLinearXLimit(LCM_Locked, 0);
    DockFixture->SetLinearYLimit(LCM_Locked, 0);
    DockFixture->SetLinearZLimit(LCM_Locked, 0);
    DockFixture->SetAngularSwing1Limit(ACM_Locked, 0);
    DockFixture->SetAngularSwing2Limit(ACM_Locked, 0);
    DockFixture->SetAngularTwistLimit(ACM_Locked, 0);
}

void ASeaplaneJourneyAircraft::BeginPlay()
{
    Super::BeginPlay();
    if (!Data || Data->HullHalfExtentM.ContainsNaN() || Data->HullHalfExtentM.GetMin() <= 0
        || !FMath::IsFinite(Data->MassKg) || Data->MassKg <= 0)
    {
        UE_LOG(LogJourneyAircraft, Error, TEXT("JOURNEY_NOT_READY missing/invalid authored aircraft data"));
        PhysicsBody->SetSimulatePhysics(false);
        return;
    }
    // One shared kernel and measured solver adapter; traversal collision never welds
    // into the force body. There is no legacy pawn/second flight path in this actor.
    PhysicsBody->SetBoxExtent(Data->HullHalfExtentM * 100.0f, true);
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
    }
    if (!IsSetupReady(Reason)) UE_LOG(LogJourneyAircraft, Error, TEXT("JOURNEY_NOT_READY %s"), *Reason);
}

void ASeaplaneJourneyAircraft::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    // TG_PostPhysics completes after Chaos; the explorer's PostPhysics follow component
    // explicitly depends on this actor tick, not the old PrePhysics telemetry snapshot.
    CompletedPhysicsWorld = PhysicsBody->GetComponentTransform();
    CompletedPhysicsFrame = GFrameCounter;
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
        || TraversalCollision->GetCollisionEnabled() != ECollisionEnabled::QueryOnly
        || TraversalCollision->BodyInstance.bAutoWeld
        || TraversalCollision->GetCollisionResponseToChannel(ECC_Pawn) != ECR_Block
        || PhysicsBody->GetCollisionResponseToChannel(ECC_Pawn) != ECR_Ignore)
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
    if (InputRouter->IsEngineRunning() || InputRouter->GetThrottle() > 0.001f)
    { Reason = TEXT("Stop engine and return throttle to zero before transition"); return false; }
    Reason.Reset(); return true;
}

FVector ASeaplaneJourneyAircraft::ApproachWorld() const
{
    return SeaplaneSeatMath::Compose(PhysicsBody->GetComponentTransform(), ApproachInPhysics).GetLocation();
}

uint64 ASeaplaneJourneyAircraft::ClaimControls(AVRExplorerCharacter* ControlProducer)
{
    check(IsInGameThread());
    if (!ControlProducer || (ControlOwner.IsValid() && ControlOwner.Get() != ControlProducer)) return 0;
    ControlOwner = ControlProducer;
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
        || !FMath::IsFinite(Frame.Yaw) || !FMath::IsFinite(Frame.Throttle)) return false;
    LastSequence = Frame.Sequence;
    InputRouter->SetPitch(Frame.Pitch);
    InputRouter->SetRoll(Frame.Roll);
    InputRouter->SetYaw(Frame.Yaw);
    InputRouter->SetThrottle(Frame.Throttle);
    InputRouter->SetEngineRunning(Frame.bEngine);
    return true;
}
void ASeaplaneJourneyAircraft::Neutralize()
{
    InputRouter->SetPitch(0); InputRouter->SetRoll(0); InputRouter->SetYaw(0);
    InputRouter->SetThrottle(0); InputRouter->SetEngineRunning(false);
}
void ASeaplaneJourneyAircraft::AddInputPrerequisite(AActor* ControlProducer) { FlightModel->AddTickPrerequisiteActor(ControlProducer); }
void ASeaplaneJourneyAircraft::RemoveInputPrerequisite(AActor* ControlProducer) { FlightModel->RemoveTickPrerequisiteActor(ControlProducer); }
