#include "Journey/SeaplaneCockpitInteractionComponent.h"
#include "Journey/SeaplaneJourneyAircraft.h"
#include "Journey/SeaplaneCockpitControlMath.h"
#include "Journey/SeaplaneSeatMath.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "PhysicsEngine/PhysicsConstraintComponent.h"

DEFINE_LOG_CATEGORY_STATIC(LogCockpitHardware,Log,All);
USeaplaneCockpitInteractionComponent::USeaplaneCockpitInteractionComponent(){PrimaryComponentTick.bCanEverTick=false;}
void USeaplaneCockpitInteractionComponent::BeginPlay(){Super::BeginPlay();Initialize();}
bool USeaplaneCockpitInteractionComponent::IsGrabbable(ECockpitControl Id)
{return Id==ECockpitControl::Throttle||Id==ECockpitControl::Stick||Id==ECockpitControl::Rudder;}
const TCHAR* USeaplaneCockpitInteractionComponent::Name(ECockpitControl Id)
{
    switch(Id)
    {
    case ECockpitControl::Engine:return TEXT("ENGINE");case ECockpitControl::Mooring:return TEXT("MOORING");
    case ECockpitControl::Ramp:return TEXT("RAMP");case ECockpitControl::TrimUp:return TEXT("TRIM UP");
    case ECockpitControl::TrimDown:return TEXT("TRIM DOWN");case ECockpitControl::Exit:return TEXT("EXIT");
    case ECockpitControl::Recenter:return TEXT("SEAT POSITION");case ECockpitControl::Throttle:return TEXT("THROTTLE");
    case ECockpitControl::Stick:return TEXT("FLIGHT STICK");case ECockpitControl::Rudder:return TEXT("RUDDER");default:return TEXT("free");
    }
}
FString USeaplaneCockpitInteractionComponent::Instruction(ECockpitControl Id)
{
    if(IsGrabbable(Id))return FString::Printf(TEXT("%s - hold this hand's grip button and move the control."),Name(Id));
    if(Id==ECockpitControl::TrimUp||Id==ECockpitControl::TrimDown)return FString::Printf(TEXT("%s - hold the front trigger while pointing; release to stop."),Name(Id));
    return Id==ECockpitControl::None?TEXT("Point at a cockpit control, or reach for a handle."):
        FString::Printf(TEXT("%s - click the front trigger to operate."),Name(Id));
}
FTransform USeaplaneCockpitInteractionComponent::GripInPhysics(ECockpitControl Id,float Throttle,float Rudder) const
{
    const auto* A=Aircraft.Get();
    if(A&&Id==ECockpitControl::Throttle)return SeaplaneCockpitControls::ThrottlePose(A->ThrottleGripInPhysics,Throttle,18);
    if(A&&Id==ECockpitControl::Stick)return A->StickGripInPhysics;
    if(Id==ECockpitControl::Rudder)return FTransform(FVector(94,-28+FMath::Clamp(Rudder,-1.f,1.f)*RudderTravelCm,58));
    return FTransform::Identity;
}
void USeaplaneCockpitInteractionComponent::Initialize()
{
    if(bReady)return;
    auto* A=Cast<ASeaplaneJourneyAircraft>(GetOwner());Aircraft=A;
    auto* Cube=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube"));
    auto* Sphere=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    auto* Cylinder=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
    auto* Parent=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/SeaplaneVR/Locomotion/M_TeleportPreview.M_TeleportPreview"));
    if(!A||!Cube||!Sphere||!Cylinder||!Parent)return;
    const auto Mesh=[&](UStaticMesh* Shape,const FVector& Position,const FVector& Scale,const FLinearColor& Color)
    {
        auto* C=NewObject<UStaticMeshComponent>(A);C->SetupAttachment(A->PhysicsBody);C->SetStaticMesh(Shape);
        C->SetMobility(EComponentMobility::Movable);C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        C->BodyInstance.bAutoWeld=false;C->SetGenerateOverlapEvents(false);C->SetCastShadow(false);C->SetCanEverAffectNavigation(false);
        auto* M=UMaterialInstanceDynamic::Create(Parent,C);M->SetVectorParameterValue(TEXT("Color"),Color);C->SetMaterial(0,M);
        C->SetRelativeLocation(Position);C->SetRelativeScale3D(Scale);C->RegisterComponent();Hardware.Add(C);return C;
    };
    const auto Label=[&](const FString& Text,const FVector& Position,float Size=1.6f)
    {
        auto* C=NewObject<UTextRenderComponent>(A);C->SetupAttachment(A->PhysicsBody);C->SetRelativeLocation(Position);
        const FVector Eye=A->SeatEyeInPhysics.GetLocation().IsNearlyZero()?FVector(90,0,110):A->SeatEyeInPhysics.GetLocation();
        C->SetRelativeRotation((Eye-Position).Rotation());C->SetHorizontalAlignment(EHTA_Center);C->SetVerticalAlignment(EVRTA_TextCenter);
        C->SetWorldSize(Size);C->SetText(FText::FromString(Text));C->SetTextRenderColor(FColor(240,240,218));C->SetCastShadow(false);
        C->SetCollisionEnabled(ECollisionEnabled::NoCollision);C->RegisterComponent();Hardware.Add(C);return C;
    };
    const auto Button=[&](ECockpitControl Id,const FVector& P)
    {
        FControl C;C.Id=Id;C.Position=P;
        Mesh(Cube,P+FVector(2,0,0),FVector(.035,.15,.10),FLinearColor(.025,.035,.04));
        C.Moving=Mesh(Cube,P,FVector(.04,.06,.035),FLinearColor(.25,.32,.3));
        C.Moving->ComponentTags.Add(FName(*(FString(TEXT("cockpit-control:"))+Name(Id))));
        C.Material=Cast<UMaterialInstanceDynamic>(C.Moving->GetMaterial(0));
        C.Label=Label(Name(Id),P+FVector(-3,0,3.8));Controls.Add(C);
    };
    // The existing reviewed panel is x=160,z=70. These switch plates are below
    // its gauges, facing the seated pilot, with no changes to the imported panel.
    Button(ECockpitControl::Engine,FVector(148,-28,57));
    Button(ECockpitControl::Mooring,FVector(148,-10,57));
    Button(ECockpitControl::Ramp,FVector(148,10,57));
    Button(ECockpitControl::Exit,FVector(148,28,57));
    Button(ECockpitControl::TrimUp,FVector(125,38,66));
    Button(ECockpitControl::TrimDown,FVector(125,38,54));
    Button(ECockpitControl::Recenter,FVector(108,38,41));
    for(const auto Id:{ECockpitControl::Throttle,ECockpitControl::Stick,ECockpitControl::Rudder})
    {
        FControl C;C.Id=Id;C.Position=GripInPhysics(Id).GetLocation();C.Extent=FVector(7);
        if(Id==ECockpitControl::Rudder)
        {
            // Keep ray selection close to the knob. A larger box intercepts the
            // natural seated hand-to-throttle ray even though the knob is clear.
            C.Extent=FVector(4);
            Mesh(Cube,C.Position-FVector(0,0,16),FVector(.12,.28,.035),FLinearColor(.035,.045,.05));
            C.Stem=Mesh(Cylinder,C.Position-FVector(0,0,8),FVector(.014,.014,.16),FLinearColor(.55,.57,.59));
            C.Moving=Mesh(Sphere,C.Position,FVector(.065),FLinearColor(.8,.55,.12));
            C.Moving->ComponentTags.Add(TEXT("cockpit-control:RUDDER"));
            C.Material=Cast<UMaterialInstanceDynamic>(C.Moving->GetMaterial(0));
        }
        C.Label=Label(Name(Id),C.Position+FVector(-7,0,-9));Controls.Add(C);
    }
    bReady=true;UE_LOG(LogCockpitHardware,Display,TEXT("COCKPIT_HARDWARE_READY switches=7 handles=3 flight_shortcuts=disabled"));
}
ECockpitControl USeaplaneCockpitInteractionComponent::Pick(AActor* Player,const FTransform& Aim,const FVector& HandWorld,
    float Throttle,float Rudder,FHitResult& Hit,bool GrabsOnly) const
{
    Hit=FHitResult();const auto* A=Aircraft.Get();
    if(!bReady||!A||!IsValid(Player)||!SeaplaneSeatMath::IsRigid(Aim)||HandWorld.ContainsNaN())return ECockpitControl::None;
    const FTransform Body=A->PhysicsBody->GetComponentTransform();const FVector Start=Aim.GetLocation(),End=Start+Aim.GetUnitAxis(EAxis::X)*150;
    FCollisionQueryParams Q(SCENE_QUERY_STAT(CockpitSelection),false,Player);Q.AddIgnoredComponent(A->PhysicsBody.Get());
    if(GetWorld()->OverlapBlockingTestByChannel(HandWorld,FQuat::Identity,ECC_Camera,FCollisionShape::MakeSphere(4),Q))return ECockpitControl::None;
    FHitResult Blocker;GetWorld()->LineTraceSingleByChannel(Blocker,Start,End,ECC_Visibility,Q);
    double Nearest=Blocker.bBlockingHit?Blocker.Time:1;ECockpitControl Result=ECockpitControl::None;
    const FVector LocalStart=Body.InverseTransformPosition(Start),LocalEnd=Body.InverseTransformPosition(End);
    for(const auto& C:Controls)
    {
        if(GrabsOnly&&!IsGrabbable(C.Id))continue;
        const FVector P=IsGrabbable(C.Id)?GripInPhysics(C.Id,Throttle,Rudder).GetLocation():C.Position;
        const FVector WorldP=Body.TransformPosition(P);
        const double NearDistance=FVector::Dist(HandWorld,WorldP);
        FHitResult NearBlock;
        if(NearDistance<=(IsGrabbable(C.Id)?12:5)&&!GetWorld()->LineTraceSingleByChannel(NearBlock,HandWorld,WorldP,ECC_Camera,Q))
        {
            Hit=FHitResult(GetOwner(),C.Moving.Get(),WorldP,-Aim.GetUnitAxis(EAxis::X));Hit.bBlockingHit=true;Hit.Distance=NearDistance;
            return C.Id;
        }
        FVector Point,Normal;float Time=1;
        if(FMath::LineExtentBoxIntersection(FBox(P-C.Extent,P+C.Extent),LocalStart,LocalEnd,FVector::ZeroVector,Point,Normal,Time)
            &&Time>0&&Time<Nearest)
        {
            Nearest=Time;Result=C.Id;Hit=FHitResult(GetOwner(),C.Moving.Get(),Body.TransformPosition(Point),Body.TransformVectorNoScale(Normal));
            Hit.bBlockingHit=true;Hit.Time=Time;Hit.Distance=150*Time;
        }
    }
    if(Result==ECockpitControl::None)Hit=Blocker;
    return Result;
}
void USeaplaneCockpitInteractionComponent::UpdateVisuals(bool EngineCommand,float Throttle,float Rudder,float TrimRate,ECockpitControl LeftHover,ECockpitControl RightHover)
{
    const auto* A=Aircraft.Get();if(!bReady||!A)return;
    for(auto& C:Controls)
    {
        bool Active=C.Id==ECockpitControl::Engine?EngineCommand:C.Id==ECockpitControl::Mooring?A->DockFixture&&!A->DockFixture->IsBroken():
            C.Id==ECockpitControl::TrimUp?TrimRate>0:C.Id==ECockpitControl::TrimDown?TrimRate<0:false;
        if(C.Material.IsValid())C.Material->SetVectorParameterValue(TEXT("Color"),C.Id==LeftHover||C.Id==RightHover?FLinearColor(.02,.9,.6):
            Active?FLinearColor(.15,.65,.22):C.Id==ECockpitControl::Rudder?FLinearColor(.8,.55,.12):FLinearColor(.25,.32,.3));
        if(C.Moving.IsValid())C.Moving->SetRelativeLocation(C.Id==ECockpitControl::Rudder?GripInPhysics(C.Id,Throttle,Rudder).GetLocation():
            C.Position+FVector(Active?1:0,0,0));
        if(C.Stem.IsValid())
        {
            const FVector Base=C.Position-FVector(0,0,16),Tip=GripInPhysics(C.Id,Throttle,Rudder).GetLocation(),Delta=Tip-Base;
            C.Stem->SetRelativeTransform(FTransform(FQuat::FindBetweenNormals(FVector::UpVector,Delta.GetSafeNormal()),
                (Base+Tip)*.5,FVector(.014,.014,Delta.Size()/100)));
        }
    }
}
