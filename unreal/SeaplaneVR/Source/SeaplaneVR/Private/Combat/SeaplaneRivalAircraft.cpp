#include "Combat/SeaplaneRivalAircraft.h"
#include "Combat/SeaplaneGunsComponent.h"
#include "Journey/SeaplaneJourneyAircraft.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Materials/MaterialInterface.h"

DEFINE_LOG_CATEGORY_STATIC(LogSeaplaneRival,Log,All);

ASeaplaneRivalAircraft::ASeaplaneRivalAircraft()
{
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.TickGroup=TG_PostPhysics;
    Body=CreateDefaultSubobject<UBoxComponent>(TEXT("RivalBody"));
    SetRootComponent(Body); Body->InitBoxExtent(FVector(410,64,100));
    Body->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Body->SetCollisionObjectType(ECC_WorldDynamic);
    Body->SetCollisionResponseToAllChannels(ECR_Ignore);
    Body->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);
    Body->SetGenerateOverlapEvents(false); Body->SetCanEverAffectNavigation(false);
    // Wing and floats are also bullet targets without adding a broad empty box.
    const FVector Extents[]={FVector(106,525,16),FVector(280,40,35),FVector(280,40,35)};
    const FVector Centers[]={FVector(0,0,8),FVector(30,-125,-160),FVector(30,125,-160)};
    for(int32 I=0;I<3;++I)
    {
        auto* Shape=CreateDefaultSubobject<UBoxComponent>(*FString::Printf(TEXT("RivalHitShape%d"),I));
        Shape->SetupAttachment(Body); Shape->InitBoxExtent(Extents[I]); Shape->SetRelativeLocation(Centers[I]);
        Shape->SetCollisionEnabled(ECollisionEnabled::QueryOnly); Shape->SetCollisionResponseToAllChannels(ECR_Ignore);
        Shape->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block); Shape->SetGenerateOverlapEvents(false);
        Shape->SetCanEverAffectNavigation(false);
    }
    Guns=CreateDefaultSubobject<USeaplaneGunsComponent>(TEXT("Guns"));
    Guns->DamagePerBullet=2.5f;
}
void ASeaplaneRivalAircraft::BeginPlay()
{
    Super::BeginPlay();
    CopyAppearance();
}
void ASeaplaneRivalAircraft::InitializeFrom(ASeaplaneJourneyAircraft* PlayerAircraft)
{
    Target=PlayerAircraft;
    if(Target) AddTickPrerequisiteActor(Target);
    const FVector P=PatrolPoint(PatrolPhase);
    SetActorLocationAndRotation(P,(PatrolPoint(PatrolPhase+.01)-P).Rotation());
    Velocity=GetActorForwardVector()*CruiseSpeedCmPerSecond;
    CopyAppearance();
}
void ASeaplaneRivalAircraft::CopyAppearance()
{
    if(!Target || bVisualsInitialized || !HasActorBegunPlay()) return;
    auto* Livery=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/SeaplaneVR/Combat/M_RivalSurface.M_RivalSurface"));
    TInlineComponentArray<UStaticMeshComponent*> Source(Target);
    for(auto* Part:Source)
    {
        if(!Part->GetStaticMesh() || !Part->IsVisible() || Part->bHiddenInGame || Part->GetCollisionEnabled()!=ECollisionEnabled::NoCollision) continue;
        // Copy authored aircraft pieces, not runtime instruments/cues or collision.
        bool bAircraftPart=false;
        for(const auto& Tag:Part->ComponentTags) bAircraftPart|=Tag.ToString().StartsWith(TEXT("seaplane-part:"));
        if(!bAircraftPart) continue;
        auto* Copy=NewObject<UStaticMeshComponent>(this);
        Copy->SetupAttachment(Body); Copy->SetStaticMesh(Part->GetStaticMesh());
        Copy->SetRelativeTransform(Part->GetComponentTransform().GetRelativeTransform(Target->GetActorTransform()));
        Copy->SetCollisionEnabled(ECollisionEnabled::NoCollision); Copy->SetCanEverAffectNavigation(false);
        Copy->SetCastShadow(Part->CastShadow);
        for(int32 M=0;M<Part->GetNumMaterials();++M)
        {
            auto* Material=Part->GetMaterial(M);
            Copy->SetMaterial(M,Livery && Material && Material->GetName()==TEXT("M_Reference_Surface")?Livery:Material);
        }
        Copy->RegisterComponent(); VisualParts.Add(Copy);
        if(Part->ComponentHasTag(TEXT("seaplane-part:PropHub"))) Propeller=Copy;
    }
    bVisualsInitialized=true;
    UE_LOG(LogSeaplaneRival,Display,TEXT("RIVAL_READY parts=%d airborne=true patrol_center=%s"),VisualParts.Num(),*PatrolCenterCm.ToCompactString());
}
FVector ASeaplaneRivalAircraft::PatrolPoint(double Phase) const
{
    const FVector Local(PatrolRadiiCm.X*FMath::Cos(Phase),PatrolRadiiCm.Y*FMath::Sin(Phase),0);
    return PatrolCenterCm+FRotator(0,PatrolHeadingDegrees,0).RotateVector(Local);
}
FVector ASeaplaneRivalAircraft::InterceptPoint(const FVector& From,const FVector& Position,const FVector& TargetVelocity,float Speed)
{
    const FVector D=Position-From;
    const double A=TargetVelocity.SizeSquared()-Speed*Speed, B=2*FVector::DotProduct(D,TargetVelocity), C=D.SizeSquared();
    double Time=Speed>0?D.Size()/Speed:0;
    const double Discriminant=B*B-4*A*C;
    if(FMath::Abs(A)>UE_SMALL_NUMBER && Discriminant>=0)
    {
        const double Root=FMath::Sqrt(Discriminant);
        const double T1=(-B-Root)/(2*A),T2=(-B+Root)/(2*A);
        if(T1>0) Time=T1;
        if(T2>0 && (T1<=0 || T2<T1)) Time=T2;
    }
    return Position+TargetVelocity*FMath::Clamp(Time,0.,3.);
}
bool ASeaplaneRivalAircraft::CanSeeTarget() const
{
    if(!IsValid(Target) || !Target->IsCombatTarget()) return false;
    const FVector Delta=Target->GetActorLocation()-GetActorLocation();
    if(Delta.SizeSquared()>FMath::Square(SpottingRangeCm) || FVector::DotProduct(GetActorForwardVector(),Delta.GetSafeNormal())<FMath::Cos(FMath::DegreesToRadians(ViewHalfAngleDegrees))) return false;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(RivalSight),false,this);
    FHitResult Hit;
    return !GetWorld()->LineTraceSingleByChannel(Hit,GetActorLocation()+GetActorForwardVector()*420,Target->GetActorLocation(),ECC_Visibility,Query) || Hit.GetActor()==Target;
}
void ASeaplaneRivalAircraft::SetState(ESeaplaneRivalState Next)
{
    if(State==Next) return;
    State=Next; StateSeconds=0; BurstClock=0; Guns->SetFiring(false);
    UE_LOG(LogSeaplaneRival,Display,TEXT("RIVAL_STATE %s"),*UEnum::GetValueAsString(State));
}
float ASeaplaneRivalAircraft::TakeDamage(float Damage,const FDamageEvent&,AController*,AActor*)
{
    const float Applied=Guns->ReceiveDamage(Damage);
    if(Guns->Health<=0 && State!=ESeaplaneRivalState::ShotDown)
    { SetState(ESeaplaneRivalState::ShotDown); SetLifeSpan(15); }
    return Applied;
}
void ASeaplaneRivalAircraft::StepFlight(float Dt,const FVector& Destination)
{
    FVector Aim=Destination;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(RivalAvoidance),false,this);
    if(Target) Query.AddIgnoredActor(Target);
    FHitResult Ground,Obstacle;
    float Floor=MinimumAltitudeCm;
    const FVector Position=GetActorLocation();
    if(GetWorld()->LineTraceSingleByChannel(Ground,Position+FVector(0,0,10000),Position-FVector(0,0,100000),ECC_WorldStatic,Query))
        Floor=FMath::Max(Floor,float(Ground.ImpactPoint.Z+6000));
    const FVector Ahead=Position+GetActorForwardVector()*CruiseSpeedCmPerSecond*5;
    const bool bObstacle=GetWorld()->SweepSingleByChannel(Obstacle,Position,Ahead,FQuat::Identity,ECC_WorldStatic,FCollisionShape::MakeSphere(900),Query);
    if(bObstacle)
    { Aim=Position+GetActorForwardVector()*20000+GetActorRightVector()*25000+FVector(0,0,18000); Guns->SetFiring(false); }
    Aim.Z=FMath::Max(double(Floor),Aim.Z);
    FRotator Rotation=GetActorRotation(); const FRotator Desired=(Aim-Position).Rotation();
    const float Turn=FMath::Clamp(FMath::FindDeltaAngleDegrees(Rotation.Yaw,Desired.Yaw),-TurnRateDegrees*Dt,TurnRateDegrees*Dt);
    Rotation.Yaw+=Turn;
    const float Pitch=FMath::Clamp(Desired.Pitch,-18.,22.);
    Rotation.Pitch=FMath::FInterpConstantTo(Rotation.Pitch,Pitch,Dt,12);
    Rotation.Roll=FMath::FInterpTo(Rotation.Roll,-Turn/FMath::Max(Dt,.001f)*2,Dt,2);
    Velocity=Rotation.Vector()*CruiseSpeedCmPerSecond;
    SetActorLocationAndRotation(Position+Velocity*Dt,Rotation);
}
void ASeaplaneRivalAircraft::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if(!FMath::IsFinite(DeltaSeconds) || DeltaSeconds<=0) return;
    const float Dt=FMath::Min(DeltaSeconds,.1f);
    if(Propeller.IsValid()) Propeller->AddLocalRotation(FRotator(0,0,Dt*1800));
    StateSeconds+=Dt; Guns->SetFiring(false);
    if(State==ESeaplaneRivalState::ShotDown)
    {
        Velocity.Z-=600*Dt;
        AddActorWorldOffset(Velocity*Dt); AddActorLocalRotation(FRotator(-12*Dt,0,30*Dt));
        if(GetActorLocation().Z<=-300) Destroy();
        return;
    }
    const bool Seen=CanSeeTarget();
    if(Seen)
    {
        LastSeenPosition=Target->GetActorLocation(); LastSeenVelocity=Target->PhysicsBody->GetPhysicsLinearVelocity(); UnseenSeconds=0;
        if(State==ESeaplaneRivalState::Patrol || State==ESeaplaneRivalState::Search) SetState(ESeaplaneRivalState::Attack);
    }
    else UnseenSeconds+=Dt;
    if(!Seen && State==ESeaplaneRivalState::Attack) SetState(ESeaplaneRivalState::Search);
    if((State==ESeaplaneRivalState::Search || State==ESeaplaneRivalState::BreakAway) && UnseenSeconds>ForgetAfterSeconds)
        SetState(ESeaplaneRivalState::Patrol);
    FVector Destination;
    if(State==ESeaplaneRivalState::Patrol)
    {
        const FVector Local=FRotator(0,-PatrolHeadingDegrees,0).RotateVector(GetActorLocation()-PatrolCenterCm);
        PatrolPhase=FMath::Atan2(Local.Y/PatrolRadiiCm.Y,Local.X/PatrolRadiiCm.X);
        Destination=PatrolPoint(PatrolPhase+.20);
    }
    else if(State==ESeaplaneRivalState::BreakAway)
    {
        Destination=EscapePoint;
        if(StateSeconds>=5) SetState(Seen?ESeaplaneRivalState::Attack:ESeaplaneRivalState::Search);
    }
    else
    {
        Destination=InterceptPoint(GetActorLocation(),LastSeenPosition+LastSeenVelocity*FMath::Min(UnseenSeconds,3.f),LastSeenVelocity,Guns->BulletSpeedCmPerSecond);
        const FVector Delta=Destination-GetActorLocation();
        if(Delta.Size()<BreakAwayDistanceCm || GetActorLocation().Z<MinimumAltitudeCm+1000)
        {
            EscapePoint=GetActorLocation()+GetActorForwardVector()*60000+GetActorRightVector()*45000;
            EscapePoint.Z=FMath::Max(PatrolCenterCm.Z,GetActorLocation().Z+8000);
            SetState(ESeaplaneRivalState::BreakAway); Destination=EscapePoint;
        }
        else if(Seen && Delta.Size()<FiringRangeCm && FVector::DotProduct(GetActorForwardVector(),Delta.GetSafeNormal())>FMath::Cos(FMath::DegreesToRadians(FiringHalfAngleDegrees)))
        {
            // Only accumulate the burst cycle while a shot is lined up.
            BurstClock=FMath::Fmod(BurstClock+Dt,BurstSeconds+BurstRestSeconds);
            Guns->SetFiring(BurstClock<BurstSeconds);
        }
    }
    StepFlight(Dt,Destination);
}
