#include "Journey/SeaplanePointerComponent.h"
#include "Journey/SeaplaneSeatMath.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInstanceDynamic.h"

USeaplanePointerComponent::USeaplanePointerComponent() { PrimaryComponentTick.bCanEverTick=false; }
void USeaplanePointerComponent::BeginPlay()
{
    Super::BeginPlay();
    auto* Cylinder=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
    auto* Sphere=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    auto* Parent=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/SeaplaneVR/Locomotion/M_TeleportPreview.M_TeleportPreview"));
    if (!Cylinder||!Sphere||!Parent) return;
    Material=UMaterialInstanceDynamic::Create(Parent,this);
    Ray=NewObject<UStaticMeshComponent>(GetOwner(),FName(*(GetName()+TEXT("Ray"))));
    Dot=NewObject<UStaticMeshComponent>(GetOwner(),FName(*(GetName()+TEXT("Dot"))));
    Ray->SetStaticMesh(Cylinder);Dot->SetStaticMesh(Sphere);
    for (auto* C : {Ray.Get(),Dot.Get()})
    {
        C->SetupAttachment(GetOwner()->GetRootComponent());C->SetAbsolute(true,true,true);
        C->SetMobility(EComponentMobility::Movable);C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        C->SetGenerateOverlapEvents(false);C->SetCastShadow(false);C->SetOnlyOwnerSee(true);
        C->SetCanEverAffectNavigation(false);C->SetMaterial(0,Material);C->SetVisibility(false);
        C->RegisterComponent();
    }
}
bool USeaplanePointerComponent::TraceSelectable(UWorld* World,AActor* Owner,const FTransform& Aim,
    AActor* Target,float RangeCm,FHitResult& Hit)
{
    Hit=FHitResult();
    if (!World||!IsValid(Owner)||!SeaplaneSeatMath::IsRigid(Aim)
        ||!FMath::IsFinite(RangeCm)||RangeCm<=0||RangeCm>1000) return false;
    const FVector Start=Aim.GetLocation(),End=Start+Aim.GetRotation().GetForwardVector()*RangeCm;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(JourneySelection),false,Owner);
    // The nearest visibility blocker wins. Never select through terrain or cockpit walls.
    World->LineTraceSingleByChannel(Hit,Start,End,ECC_Visibility,Query);
    if (!IsValid(Target)) return false;
    if (Hit.bBlockingHit&&!Hit.bStartPenetrating&&Hit.GetActor()==Target) return true;
    // Visual wings and trim deliberately have no physical collision. Give each
    // visible mesh its own oriented selection box without adding physics shapes.
    // Existing world blockers still win in front of that visible part.
    float Nearest=Hit.bBlockingHit?Hit.Time:1.0f;
    UStaticMeshComponent* Selected=nullptr;FVector Position,Normal;
    TInlineComponentArray<UStaticMeshComponent*> Meshes(Target);
    for (auto* Mesh : Meshes)
    {
        if (!Mesh->GetStaticMesh()||!Mesh->IsVisible()||Mesh->bHiddenInGame||!Mesh->IsRegistered()) continue;
        const FTransform Transform=Mesh->GetComponentTransform();
        if (Transform.ContainsNaN()||Transform.GetScale3D().GetAbsMin()<SMALL_NUMBER) continue;
        FVector LocalHit,LocalNormal;float Time=1;
        if (FMath::LineExtentBoxIntersection(Mesh->GetStaticMesh()->GetBoundingBox(),
            Transform.InverseTransformPosition(Start),Transform.InverseTransformPosition(End),FVector::ZeroVector,LocalHit,LocalNormal,Time)
            &&Time>0&&Time<Nearest)
        {
            Nearest=Time;Selected=Mesh;Position=Transform.TransformPosition(LocalHit);
            Normal=Transform.TransformVectorNoScale(LocalNormal).GetSafeNormal();
        }
    }
    if (!Selected) return false;
    Hit=FHitResult(Target,Selected,Position,Normal);Hit.bBlockingHit=true;Hit.Time=Nearest;
    Hit.Distance=RangeCm*Nearest;Hit.TraceStart=Start;Hit.TraceEnd=End;
    return true;
}
bool USeaplanePointerComponent::UpdateRay(const FTransform& Aim,AActor* Target,float RangeCm)
{
    FHitResult Hit;
    const bool bSelected=TraceSelectable(GetWorld(),GetOwner(),Aim,Target,RangeCm,Hit);
    UpdateHitRay(Aim,Hit,bSelected,RangeCm);return bSelected;
}
void USeaplanePointerComponent::UpdateHitRay(const FTransform& Aim,const FHitResult& Hit,bool bSelected,float RangeCm)
{
    if (!Ray||!Dot||!Material||!SeaplaneSeatMath::IsRigid(Aim)) { Hide();return; }
    const FVector Start=Aim.GetLocation();
    const FVector End=Hit.bBlockingHit?FVector(Hit.ImpactPoint):Start+Aim.GetRotation().GetForwardVector()*RangeCm;
    const FVector Delta=End-Start;const double Length=Delta.Size();
    if (Length<1) { Hide();return; }
    Material->SetVectorParameterValue(TEXT("Color"),bSelected?FLinearColor(.02f,.9f,.6f):IdleColor);
    Ray->SetWorldTransform(FTransform(FQuat::FindBetweenNormals(FVector::UpVector,Delta/Length),
        (Start+End)*.5,FVector(.004,.004,Length/100)));
    Dot->SetWorldTransform(FTransform(FQuat::Identity,End-Delta.GetSafeNormal(),FVector(.025)));
    Ray->SetVisibility(true);Dot->SetVisibility(Hit.bBlockingHit);
}
void USeaplanePointerComponent::Hide()
{
    if (Ray) Ray->SetVisibility(false);
    if (Dot) Dot->SetVisibility(false);
}
