#include "Environment/SeaplaneFloatingJetty.h"
#include "Environment/SeaplaneJettyPose.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Water/WaterSurfaceSubsystem.h"

ASeaplaneFloatingJetty::ASeaplaneFloatingJetty()
{
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.TickGroup=TG_PrePhysics;
    AnchorRoot=CreateDefaultSubobject<USceneComponent>(TEXT("AnchorRoot"));
    SetRootComponent(AnchorRoot);
    AnchorRoot->SetMobility(EComponentMobility::Static);
    FloatingDeck=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("FloatingDeck"));
    FloatingDeck->SetupAttachment(AnchorRoot);
    ShoreLink=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("ShoreLink"));
    ShoreLink->SetupAttachment(AnchorRoot);
    for (UStaticMeshComponent* Component : {FloatingDeck.Get(),ShoreLink.Get()})
    {
        Component->SetMobility(EComponentMobility::Movable);
        Component->SetCollisionProfileName(TEXT("BlockAll"));
        Component->SetSimulatePhysics(false);
        Component->SetGenerateOverlapEvents(false);
        Component->SetCanEverAffectNavigation(false);
    }
}

void ASeaplaneFloatingJetty::OnConstruction(const FTransform& Transform)
{
    Super::OnConstruction(Transform);
    RefreshEditorPose();
}

bool ASeaplaneFloatingJetty::RefreshEditorPose()
{
    if (HasActorBegunPlay()) return false;
    AnchorWorld=GetActorTransform();
    // Editor preview is the authored flat-water resting pose. Runtime asks the
    // active shared provider; it does not install another water provider.
    return ApplyPose(0,0,FVector::UpVector);
}

void ASeaplaneFloatingJetty::BeginPlay()
{
    Super::BeginPlay();
    AnchorWorld=GetActorTransform();
    Tick(0);
}

bool ASeaplaneFloatingJetty::ApplyPose(double TimeSeconds, double WaterHeightCm, const FVector& Normal)
{
    SeaplaneJettyPose::FMotion Motion;
    Motion.BobAmplitudeCm=BobAmplitudeCm; Motion.BobPeriodSeconds=BobPeriodSeconds;
    Motion.RollAmplitudeDegrees=RollAmplitudeDegrees; Motion.RollPeriodSeconds=RollPeriodSeconds;
    Motion.MaxSurfaceTiltDegrees=MaxSurfaceTiltDegrees;
    FTransform DeckPose,LinkPose;
    if (!SeaplaneJettyPose::Floating(AnchorWorld,WaterHeightCm,Normal,TimeSeconds,Motion,DeckPose)
        || !SeaplaneJettyPose::ShoreLink(AnchorWorld.TransformPosition(ShoreHingeLocalCm),
            DeckPose.TransformPosition(DeckContactLocalCm),ShoreLinkLengthCm,LinkPose)) return false;
    // Render and collision share each actual component transform. Validate both
    // before publishing either so a bad sample cannot split the assembly.
    FloatingDeck->SetWorldTransform(DeckPose,false,nullptr,ETeleportType::None);
    ShoreLink->SetWorldTransform(LinkPose,false,nullptr,ETeleportType::None);
    return true;
}

void ASeaplaneFloatingJetty::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    const UWorld* World=GetWorld();
    const UWaterSurfaceSubsystem* Water=World?World->GetSubsystem<UWaterSurfaceSubsystem>():nullptr;
    bWaterSampleValid=false;
    if (!Water) return;
    const FVector Anchor=AnchorWorld.GetLocation();
    const FWaterSurfaceSample Sample=Water->Sample(FVector2D(Anchor.X,Anchor.Y));
    if (ApplyPose(World->GetTimeSeconds(),Sample.Z,Sample.Normal))
    {
        LastWaterHeightCm=Sample.Z;
        bWaterSampleValid=true;
    }
}
