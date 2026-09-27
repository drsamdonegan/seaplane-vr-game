#include "Combat/SeaplaneGunsComponent.h"
#include "../Journey/SeaplaneCockpitHardwareMesh.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Sound/SoundBase.h"
#include "Sound/SoundAttenuation.h"

DEFINE_LOG_CATEGORY_STATIC(LogSeaplaneCombat,Log,All);

USeaplaneGunsComponent::USeaplaneGunsComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.TickGroup = TG_PostPhysics;
}
void USeaplaneGunsComponent::BeginPlay()
{
    Super::BeginPlay();
    Health = MaxHealth;
    AddTickPrerequisiteActor(GetOwner());
    InitializeVisuals();
}
void USeaplaneGunsComponent::SetFiring(bool bHeld)
{
    // Never reset the cooldown on release: tapping cannot exceed the fire rate.
    bTriggerHeld = bHeld && bEnabled && Health > 0;
}
void USeaplaneGunsComponent::IgnoreActor(AActor* Actor)
{
    if (Actor) IgnoredActors.AddUnique(Actor);
}
float USeaplaneGunsComponent::ReceiveDamage(float Amount)
{
    if (!bEnabled || !FMath::IsFinite(Amount) || Amount <= 0) return 0;
    const float Applied = FMath::Min(Health, Amount);
    Health -= Applied;
    if (Health <= 0) SetFiring(false);
    return Applied;
}
void USeaplaneGunsComponent::Repair()
{
    Health = MaxHealth; SetFiring(false); Bullets.Reset(); Flashes.Reset();
    Cooldown = MuzzleFlashSeconds = 0;
}
FVector USeaplaneGunsComponent::MuzzleWorld(int32 Side) const
{
    return GetOwner()->GetActorTransform().TransformPosition(Side == 0 ? MuzzleLeftCm : MuzzleRightCm);
}
void USeaplaneGunsComponent::InitializeVisuals()
{
    auto* Owner = GetOwner();
    auto* Parent = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/SeaplaneVR/Aircraft/CockpitClose_V1/M_Cockpit_PanelPaint.M_Cockpit_PanelPaint"));
    auto* Glow = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/SeaplaneVR/Combat/M_Tracer.M_Tracer"));
    auto* Sphere = LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    Gunshot = LoadObject<USoundBase>(nullptr,TEXT("/Game/SeaplaneVR/Combat/S_Gunshot.S_Gunshot"));
    GunAttenuation=NewObject<USoundAttenuation>(this);
    GunAttenuation->Attenuation.bAttenuate=true;
    GunAttenuation->Attenuation.bSpatialize=true;
    GunAttenuation->Attenuation.AttenuationShapeExtents=FVector(1000,0,0);
    GunAttenuation->Attenuation.FalloffDistance=80000;
    if (Parent)
    {
        using namespace SeaplaneCockpitHardware;
        auto* Steel = UMaterialInstanceDynamic::Create(Parent,this);
        Steel->SetVectorParameterValue(TEXT("BaseColor"),FLinearColor(.035f,.045f,.05f));
        Steel->SetScalarParameterValue(TEXT("Metallic"),.8f);
        Steel->SetScalarParameterValue(TEXT("Roughness"),.32f);
        auto* Dark = UMaterialInstanceDynamic::Create(Parent,this);
        Dark->SetVectorParameterValue(TEXT("BaseColor"),FLinearColor(.004f,.004f,.005f));
        TArray<UMaterialInterface*> Materials; Materials.Init(Steel,FinishCount); Materials[Rubber]=Dark;
        FMesh Shape;
        for (const auto& Muzzle : {MuzzleLeftCm,MuzzleRightCm})
        {
            Shape.Plate(Metal,Muzzle-FVector(115,0,0),FVector(28,7,7),1.4);
            Shape.Plate(Metal,Muzzle-FVector(120,0,9),FVector(34,10,3),1);
            Shape.Rod(Metal,Muzzle-FVector(90,0,0),Muzzle,3.2,16);
            for (int32 I=0;I<9;++I) Shape.Ring(Rubber,Muzzle-FVector(12+I*8,0,0),FVector::ForwardVector,3.22,.4,16);
            Shape.Lathe(Metal,Muzzle,FVector::ForwardVector,{{-7,3.2},{-5,4},{0,4},{0,2.5},{-4,2.5}},20);
            Shape.Rod(Rubber,Muzzle-FVector(4,0,0),Muzzle-FVector(3.8,0,0),2.5,16);
        }
        GunMesh=NewObject<UProceduralMeshComponent>(Owner,TEXT("TwinForwardGuns"));
        GunMesh->SetupAttachment(Owner->GetRootComponent());
        GunMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        GunMesh->SetCanEverAffectNavigation(false);
        GunMesh->BodyInstance.bAutoWeld=false;
        Shape.Apply(GunMesh,Materials); GunMesh->RegisterComponent();
    }
    if (Sphere && Glow)
    {
        Tracers=NewObject<UInstancedStaticMeshComponent>(Owner,TEXT("GunTracers"));
        Tracers->SetupAttachment(Owner->GetRootComponent());
        Tracers->SetStaticMesh(Sphere); Tracers->SetMaterial(0,Glow);
        Tracers->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Tracers->SetCastShadow(false); Tracers->SetCanEverAffectNavigation(false);
        Tracers->RegisterComponent();
    }
}
void USeaplaneGunsComponent::FirePair()
{
    if (Bullets.Num()>126) return;
    const FVector Direction=GetOwner()->GetActorForwardVector();
    for (int32 Side=0;Side<2;++Side)
        Bullets.Add({MuzzleWorld(Side),Direction,RangeCm});
    RoundsFired+=2; MuzzleFlashSeconds=.045f;
    if (Gunshot) UGameplayStatics::PlaySoundAtLocation(this,Gunshot,(MuzzleWorld(0)+MuzzleWorld(1))*.5f,.55f,1.f,0.f,GunAttenuation);
}
void USeaplaneGunsComponent::TickComponent(float Dt,ELevelTick Type,FActorComponentTickFunction* Function)
{
    Super::TickComponent(Dt,Type,Function);
    if (!GetWorld() || !FMath::IsFinite(Dt) || Dt<=0) return;
    const float Interval=1.f/FMath::Clamp(RoundsPerSecond,1.f,20.f);
    Cooldown-=Dt; MuzzleFlashSeconds=FMath::Max(0.f,MuzzleFlashSeconds-Dt);
    for (int32 I=Flashes.Num()-1;I>=0;--I)
        if ((Flashes[I].Seconds-=Dt)<=0) Flashes.RemoveAtSwap(I);
    // Swept travel handles low frame rates. Never release a backlog of shots after
    // a hitch or while the trigger was idle.
    if (IsFiring() && Cooldown<=0) { FirePair(); Cooldown=FMath::Max(Cooldown+Interval,0.f); }
    else if (!IsFiring()) Cooldown=FMath::Max(Cooldown,0.f);
    FCollisionQueryParams Query(SCENE_QUERY_STAT(SeaplaneBullet),false,GetOwner());
    for (const auto& Actor:IgnoredActors) if (Actor.IsValid()) Query.AddIgnoredActor(Actor.Get());
    for (int32 I=Bullets.Num()-1;I>=0;--I)
    {
        auto& B=Bullets[I]; const float Travel=FMath::Min(B.RemainingCm,BulletSpeedCmPerSecond*Dt);
        const FVector End=B.Position+B.Direction*Travel;
        FHitResult Hit;
        // A 13 mm round has volume. A sphere sweep also makes grazing wing hits
        // independent of floating-point rounding at a collision face.
        bool bHit=GetWorld()->SweepSingleByChannel(Hit,B.Position,End,FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(.65f),Query);
        // The ocean material is intentionally non-colliding. Stop rounds at sea level.
        if (!bHit && End.Z<=0 && B.Position.Z>0)
        { Hit.ImpactPoint=FMath::Lerp(B.Position,End,B.Position.Z/(B.Position.Z-End.Z)); bHit=true; }
        if (bHit)
        {
            if (auto* Victim=Hit.GetActor())
            {
                const float Applied=UGameplayStatics::ApplyPointDamage(Victim,DamagePerBullet,B.Direction,Hit,
                    GetOwner()->GetInstigatorController(),GetOwner(),nullptr);
                if (Applied>0) ++Hits;
            }
            if (Flashes.Num()<32) Flashes.Add({Hit.ImpactPoint,.12f,18.f});
        }
        B.Position=End; B.RemainingCm-=Travel;
        if (bHit || B.RemainingCm<=0) Bullets.RemoveAtSwap(I);
    }
    DrawProjectiles();
}
void USeaplaneGunsComponent::DrawProjectiles()
{
    if (!Tracers) return;
    TArray<FTransform> Poses;
    for (const auto& B:Bullets) Poses.Emplace(B.Direction.Rotation(),B.Position,FVector(2.8,.035,.035));
    for (const auto& F:Flashes) Poses.Emplace(FQuat::Identity,F.Position,FVector(F.SizeCm/100.f));
    if (MuzzleFlashSeconds>0)
        for (int32 Side=0;Side<2;++Side) Poses.Emplace(GetOwner()->GetActorQuat(),MuzzleWorld(Side)+GetOwner()->GetActorForwardVector()*12,FVector(.45,.1,.1));
    // Reuse instance storage; only resize when the bounded live count changes.
    while (Tracers->GetInstanceCount()>Poses.Num()) Tracers->RemoveInstance(Tracers->GetInstanceCount()-1);
    for (int32 I=0;I<Poses.Num();++I)
        if (I<Tracers->GetInstanceCount()) Tracers->UpdateInstanceTransform(I,Poses[I],true,false,true);
        else Tracers->AddInstance(Poses[I],true);
    Tracers->MarkRenderStateDirty();
}
