#include "Journey/SeaplaneTeleportComponent.h"
#include "Journey/VRExplorerCharacter.h"
#include "Journey/SeaplaneGangway.h"
#include "Journey/SeaplaneSeatMath.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "MotionControllerComponent.h"
#include "Water/WaterSurfaceSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogSeaplaneTeleport,Log,All);
namespace
{
bool SurfaceAllowed(UPrimitiveComponent* C)
{
    if (!IsValid(C)||!C->IsRegistered()||C->IsSimulatingPhysics()
        ||C->GetCollisionProfileName()!=TEXT("IslandTraversalQuery")
        ||C->GetCollisionResponseToChannel(ECC_Pawn)!=ECR_Block) return false;
    if (C->Mobility==EComponentMobility::Static) return true;
    FString Reason;
    const auto* Gangway=Cast<ASeaplaneGangway>(C->GetOwner());
    return Gangway&&Gangway->IsBoardPoseReady(Reason);
}
}
bool FSeaplaneTeleportSettings::IsValid() const
{
    for (float Value : {LaunchSpeedCmS,MaxRangeCm,MaxRiseCm,MaxDropCm,MaxWadeDepthCm,
        ArcDurationS,ClearanceCm,HeadRadiusCm,PreviewRadiusCm,MarkerRadiusCm})
        if (!FMath::IsFinite(Value)||Value<0) return false;
    return LaunchSpeedCmS>=100&&LaunchSpeedCmS<=1500&&MaxRangeCm>=100&&MaxRangeCm<=1000
        &&ArcDurationS>=0.25f&&ArcDurationS<=3&&ArcSegments>=16&&ArcSegments<=64
        &&ClearanceCm>=1&&ClearanceCm<=5&&HeadRadiusCm>=5&&HeadRadiusCm<=20
        &&PreviewRadiusCm>=0.1f&&PreviewRadiusCm<=2&&MarkerRadiusCm>=5&&MarkerRadiusCm<=30;
}
USeaplaneTeleportComponent::USeaplaneTeleportComponent() { PrimaryComponentTick.bCanEverTick=false; }
void USeaplaneTeleportComponent::BeginPlay()
{
    Super::BeginPlay(); Explorer=Cast<AVRExplorerCharacter>(GetOwner());
    if (!Explorer.IsValid()) return;
    auto* Cylinder=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
    auto* Sphere=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    auto* Parent=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/SeaplaneVR/Locomotion/M_TeleportPreview.M_TeleportPreview"));
    if (!Cylinder||!Sphere||!Parent) { Message=TEXT("Teleport preview assets unavailable"); return; }
    Material=UMaterialInstanceDynamic::Create(Parent,this);
    Arc=NewObject<UInstancedStaticMeshComponent>(GetOwner(),TEXT("TeleportArc"));
    Marker=NewObject<UStaticMeshComponent>(GetOwner(),TEXT("TeleportDestination"));
    for (UStaticMeshComponent* C : {static_cast<UStaticMeshComponent*>(Arc.Get()),Marker.Get()})
    {
        C->SetupAttachment(GetOwner()->GetRootComponent());C->SetAbsolute(true,true,true);
        C->SetMobility(EComponentMobility::Movable);C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        C->SetGenerateOverlapEvents(false);C->SetCastShadow(false);C->SetOnlyOwnerSee(true);
        C->SetCanEverAffectNavigation(false);C->SetMaterial(0,Material);C->SetVisibility(false);
        C->RegisterComponent();
    }
    Arc->SetStaticMesh(Cylinder);Marker->SetStaticMesh(Sphere);
}
void USeaplaneTeleportComponent::SetAim(const FVector2D& Value)
{
    if (bTriggerAim || Phase!=0) return;
    Aim=Value.ContainsNaN()?FVector2D::ZeroVector:Value.GetClampedToMaxSize(1);
    if (Aim.Y<=0.5f) { bValidDestination=false;HidePreview(); }
}
void USeaplaneTeleportComponent::SetTriggerHold(float Value)
{
    if (!FMath::IsFinite(Value)) { Cancel();return; }
    if (Phase!=0 || bTriggerRelease) return;
    if (!bTriggerAim && Value>=.75f)
    {
        bTriggerAim=true;Aim=FVector2D(0,1);
    }
    else if (bTriggerAim && Value<=.25f)
    {
        // Keep aim alive until Update rechecks the landing using the latest hand pose.
        bTriggerRelease=true;
    }
}
void USeaplaneTeleportComponent::RequestCommit() { if (Phase==0&&Aim.Y>0.5f) bCommitRequested=true; }
void USeaplaneTeleportComponent::HidePreview()
{
    if (Arc) { Arc->ClearInstances();Arc->SetVisibility(false); }
    if (Marker) Marker->SetVisibility(false);
}
void USeaplaneTeleportComponent::Cancel()
{
    Aim=FVector2D::ZeroVector;bCommitRequested=false;bValidDestination=false;Phase=0;PhaseSeconds=0;
    bTriggerAim=false;bTriggerRelease=false;
    PendingHit=FHitResult();HidePreview();
}
int32 USeaplaneTeleportComponent::GetPreviewSegments() const { return Arc?Arc->GetInstanceCount():0; }
FTransform USeaplaneTeleportComponent::TrackingOriginAtLanding(const FQuat& Basis,const FVector& Head,
    double Floor,double HalfHeight)
{
    const FVector Offset=Basis.RotateVector(Head),FloorOffset=Basis.RotateVector(FVector(0,0,Floor));
    return FTransform(Basis,FVector(-Offset.X,-Offset.Y,-HalfHeight-FloorOffset.Z));
}
bool USeaplaneTeleportComponent::ResolveLanding(UWorld* World,ACharacter* Character,const FHitResult& Hit,
    const FVector& HeadOffset,const FSeaplaneTeleportSettings& Limits,FVector& Center,FString& Reason)
{
    auto Reject=[&](const TCHAR* Text) { Reason=Text;return false; };
    if (!World||!IsValid(Character)||!Limits.IsValid()||HeadOffset.ContainsNaN()
        ||!Hit.bBlockingHit||Hit.bStartPenetrating||Hit.ImpactPoint.ContainsNaN()
        ||!SurfaceAllowed(Hit.GetComponent())) return Reject(TEXT("Aim at the beach or a stationary walking surface"));
    auto* Move=Character->GetCharacterMovement();auto* Capsule=Character->GetCapsuleComponent();
    if (!Move||!Capsule||!Move->IsWalkable(Hit)) return Reject(TEXT("That surface is too steep"));
    const float Half=Capsule->GetScaledCapsuleHalfHeight(),Radius=Capsule->GetScaledCapsuleRadius();
    const FVector Foot=Character->GetActorLocation()-FVector(0,0,Half);
    const double Height=Hit.ImpactPoint.Z-Foot.Z;
    if (FVector::Dist2D(Foot,Hit.ImpactPoint)>Limits.MaxRangeCm||Height>Limits.MaxRiseCm||Height< -Limits.MaxDropCm)
        return Reject(TEXT("Choose a closer destination at a reachable height"));
    auto* Water=World->GetSubsystem<UWaterSurfaceSubsystem>();
    if (!Water) return Reject(TEXT("Water depth is unavailable"));
    const float WaterZ=Water->Sample(FVector2D(Hit.ImpactPoint)).Z;
    if (!FMath::IsFinite(WaterZ)||WaterZ-Hit.ImpactPoint.Z>Limits.MaxWadeDepthCm)
        return Reject(TEXT("That water is too deep"));
    FCollisionQueryParams Query(SCENE_QUERY_STAT(TeleportLanding),false,Character);
    const auto Shape=FCollisionShape::MakeCapsule(Radius,Half);
    const FVector Above=Hit.ImpactPoint+FVector(0,0,Half+Limits.ClearanceCm+10);
    FHitResult Floor;
    if (!World->SweepSingleByChannel(Floor,Above,Above-FVector(0,0,25),FQuat::Identity,ECC_Pawn,Shape,Query)
        ||Floor.bStartPenetrating||!Move->IsWalkable(Floor)||!SurfaceAllowed(Floor.GetComponent()))
        return Reject(TEXT("There is not enough stable footing"));
    Center=Floor.Location+FVector(0,0,Limits.ClearanceCm);
    if (World->OverlapBlockingTestByChannel(Center,FQuat::Identity,ECC_Pawn,Shape,Query)
        ||World->OverlapBlockingTestByChannel(Center+HeadOffset,FQuat::Identity,ECC_Pawn,
            FCollisionShape::MakeSphere(Limits.HeadRadiusCm),Query)
        ||World->OverlapBlockingTestByChannel(Center+HeadOffset,FQuat::Identity,ECC_Camera,
            FCollisionShape::MakeSphere(Limits.HeadRadiusCm),Query))
        return Reject(TEXT("The destination is obstructed"));
    // Five independent sole samples reject ledges and unsupported narrow corners.
    for (const FVector2D Offset : {FVector2D(0,0),FVector2D(Radius*.7,0),FVector2D(-Radius*.7,0),
        FVector2D(0,Radius*.7),FVector2D(0,-Radius*.7)})
    {
        const FVector Start=Center+FVector(Offset.X,Offset.Y,-Half+10);
        FHitResult Sole;
        if (!World->LineTraceSingleByChannel(Sole,Start,Start-FVector(0,0,40),ECC_Pawn,Query)
            ||!Move->IsWalkable(Sole)||!SurfaceAllowed(Sole.GetComponent()))
            return Reject(TEXT("Keep the destination fully on the walking surface"));
    }
    Reason=TEXT("Press teleport confirm to travel");return true;
}
void USeaplaneTeleportComponent::Preview(const TArray<FVector>& Points,const FHitResult& Hit,bool Valid)
{
    if (!Arc||!Marker||!Material) return;
    Material->SetVectorParameterValue(TEXT("Color"),Valid?FLinearColor(.02f,.75f,.9f):FLinearColor(1,.12f,.025f));
    Arc->ClearInstances();
    for (int32 I=1;I<Points.Num();++I)
    {
        // Keep the visual tube outside the physical head clearance. The collision
        // arc still starts at the true aim pose; no obstacle query is skipped.
        if (Explorer.IsValid()&&FVector::Dist(Points[I-1],Explorer->HMD->GetComponentLocation())<Settings.HeadRadiusCm*2) continue;
        const FVector Delta=Points[I]-Points[I-1];const double Length=Delta.Size();
        if (Length<=0.01) continue;
        Arc->AddInstance(FTransform(FQuat::FindBetweenNormals(FVector::UpVector,Delta/Length),
            (Points[I]+Points[I-1])*.5,FVector(Settings.PreviewRadiusCm/50,Settings.PreviewRadiusCm/50,Length/100)),true);
    }
    Arc->SetVisibility(true);Marker->SetVisibility(Hit.bBlockingHit);
    if (Hit.bBlockingHit) Marker->SetWorldTransform(FTransform(
        FQuat::FindBetweenNormals(FVector::UpVector,Hit.ImpactNormal.GetSafeNormal()),
        Hit.ImpactPoint+Hit.ImpactNormal,FVector(Settings.MarkerRadiusCm/50,Settings.MarkerRadiusCm/50,.008)));
}

bool USeaplaneTeleportComponent::Update(float DeltaSeconds,const FTransform& Head)
{
    AVRExplorerCharacter* Owner=Explorer.Get();
    if (!Owner||!Settings.IsValid()||!SeaplaneSeatMath::IsRigid(Head)
        ||!SeaplaneSeatMath::IsRigid(Owner->GetActorTransform())||!SeaplaneSeatMath::IsRigid(Owner->VROrigin->GetRelativeTransform())
        ||!FMath::IsFinite(Owner->TrackingFloorZ)
        ||!FMath::IsFinite(DeltaSeconds)||DeltaSeconds<0)
    { Cancel();return false; }
    const FQuat Basis=Owner->VROrigin->GetRelativeTransform().GetRotation();
    const FTransform Origin=TrackingOriginAtLanding(Basis,Head.GetLocation(),Owner->TrackingFloorZ,
        Owner->GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight());
    const FVector HeadOffset=Owner->GetActorQuat().RotateVector(Origin.TransformPosition(Head.GetLocation()));
    auto Prompt=[&](const FString& Text)
    {
        if (Text!=Message) { Message=Text;Owner->OnJourneyPrompt(Owner->GetJourneyState(),Text); }
    };
    const float FadeDuration=FMath::Clamp(Owner->FadeSeconds,.15f,.3f);
    if (Phase!=0)
    {
        Owner->GetCharacterMovement()->StopMovementImmediately();
        PhaseSeconds+=DeltaSeconds;
        if (PhaseSeconds<FadeDuration) return true;
        if (Phase==1)
        {
            UPrimitiveComponent* Surface=PendingHit.GetComponent();
            FVector Checked;FString Reason;
            const bool bSameSurface=IsValid(Surface)
                &&Surface->GetComponentLocation().Equals(PendingSurfaceWorld.GetLocation(),.02)
                &&Surface->GetComponentQuat().GetNormalized().AngularDistance(PendingSurfaceWorld.GetRotation().GetNormalized())<1e-4;
            if (!bSameSurface||!ResolveLanding(GetWorld(),Owner,PendingHit,HeadOffset,Settings,Checked,Reason))
            {
                Cancel();Owner->FadeTo(0);Prompt(TEXT("Destination changed; aim and confirm again"));return true;
            }
            const FTransform Before=Owner->GetActorTransform(),BeforeOrigin=Owner->VROrigin->GetRelativeTransform();
            Owner->SetActorLocation(Checked,false,nullptr,ETeleportType::TeleportPhysics);
            Owner->VROrigin->SetRelativeTransform(Origin);
            auto* Move=Owner->GetCharacterMovement();Move->StopMovementImmediately();
            Move->bJustTeleported=true;Move->bForceNextFloorCheck=true;
            FFindFloorResult Floor;Move->FindFloor(Checked,Floor,false);
            if (!Floor.IsWalkableFloor())
            {
                Owner->SetActorTransform(Before,false,nullptr,ETeleportType::TeleportPhysics);
                Owner->VROrigin->SetRelativeTransform(BeforeOrigin);
                Cancel();Owner->FadeTo(0);Prompt(TEXT("Footing changed; stayed at the previous position"));return true;
            }
            Move->CurrentFloor=Floor;Move->SetBaseFromFloor(Floor);
            Destination=Checked;++CompletedTransfers;
            UE_LOG(LogSeaplaneTeleport,Display,TEXT("TELEPORT_TRANSFER count=%u from=%s to=%s head_tracking=%s"),
                CompletedTransfers,*Before.GetLocation().ToString(),*Checked.ToString(),*Head.GetLocation().ToString());
            Phase=2;PhaseSeconds=0;Owner->FadeTo(0);Prompt(TEXT("Arrived. Aim again for another teleport."));
        }
        else { Phase=0;PhaseSeconds=0; }
        return true;
    }
    if (Aim.Y<=.5f) { bCommitRequested=false;bValidDestination=false;HidePreview();return false; }
    Owner->GetCharacterMovement()->StopMovementImmediately();
    if (!Arc||!Marker||!Material||!Owner->GetCharacterMovement()->IsMovingOnGround())
    { bCommitRequested=false;bValidDestination=false;if(bTriggerRelease)Cancel();HidePreview();Prompt(TEXT("Teleport requires stable footing and a visible preview"));return true; }
    const auto* Hand=bTriggerAim?Owner->LeftAim.Get():Owner->RightAim.Get();
    const FTransform AimWorld=Owner->IsFlatDevelopmentMode()?Owner->HMD->GetComponentTransform():Hand->GetComponentTransform();
    if (!SeaplaneSeatMath::IsRigid(AimWorld)||(!Owner->IsFlatDevelopmentMode()&&!Hand->IsTracked()))
    { Cancel();return true; }
    const FVector Velocity=AimWorld.GetRotation().GetForwardVector()*Settings.LaunchSpeedCmS;
    TArray<FVector> Points;Points.Reserve(Settings.ArcSegments+1);Points.Add(AimWorld.GetLocation());
    FHitResult Hit;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(TeleportArc),false,Owner);
    for (int32 I=1;I<=Settings.ArcSegments;++I)
    {
        const double T=double(I)*Settings.ArcDurationS/Settings.ArcSegments;
        const FVector End=AimWorld.GetLocation()+Velocity*T+FVector(0,0,.5*GetWorld()->GetGravityZ()*T*T);
        if (FVector::Dist2D(Owner->GetActorLocation(),End)>Settings.MaxRangeCm) break;
        const bool bHit=GetWorld()->SweepSingleByChannel(Hit,Points.Last(),End,FQuat::Identity,ECC_Pawn,
            FCollisionShape::MakeSphere(Settings.ClearanceCm),Query);
        Points.Add(bHit?Hit.Location:End);
        if (bHit) break;
    }
    FString Reason;
    bValidDestination=ResolveLanding(GetWorld(),Owner,Hit,HeadOffset,Settings,Destination,Reason);
    Preview(Points,Hit,bValidDestination);Prompt(bValidDestination
        ?(Owner->IsFlatDevelopmentMode()?TEXT("Press Enter to teleport; release T to cancel"):TEXT("Release L2 to teleport here. Aim at red to cancel.")):Reason);
    const bool bCommit=bCommitRequested||bTriggerRelease;bCommitRequested=false;
    if (bCommit&&bValidDestination)
    {
        const FHitResult Accepted=Hit;const FTransform SurfaceWorld=Hit.GetComponent()->GetComponentTransform();
        // Clear all held actions and require fresh actual releases after transfer.
        // ClearControls also cancels this component, so install the accepted target afterwards.
        Owner->ClearControls();PendingHit=Accepted;PendingSurfaceWorld=SurfaceWorld;
        Phase=1;PhaseSeconds=0;HidePreview();Owner->FadeTo(1);
        Prompt(TEXT("Teleporting"));
    }
    else if (bTriggerRelease) { Cancel();Prompt(Reason); }
    return true;
}
