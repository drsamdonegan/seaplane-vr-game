#include "Journey/SeaplaneCockpitInteractionComponent.h"
#include "Journey/SeaplaneJourneyAircraft.h"
#include "Journey/SeaplaneCockpitControlMath.h"
#include "Journey/SeaplaneSeatMath.h"
#include "Journey/SeaplaneGangway.h"
#include "SeaplaneCockpitHardwareMesh.h"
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
    if(Id==ECockpitControl::Stick) return TEXT("FLIGHT STICK - hold grip to fly; squeeze this hand's front trigger to fire both guns.");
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
    using namespace SeaplaneCockpitHardware;
    if(bReady)return;
    auto* A=Cast<ASeaplaneJourneyAircraft>(GetOwner());Aircraft=A;if(!A)return;
    auto* Parent=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/SeaplaneVR/Aircraft/CockpitClose_V1/M_Cockpit_PanelPaint.M_Cockpit_PanelPaint"));
    if(!Parent){UE_LOG(LogCockpitHardware,Error,TEXT("Cockpit PBR material missing"));return;}
    const FLinearColor Cream(.72f,.65f,.43f);
    const auto Finish=[&](FLinearColor Color,float Metallic,float Roughness)
    {
        auto* M=UMaterialInstanceDynamic::Create(Parent,this);
        M->SetVectorParameterValue(TEXT("BaseColor"),Color);
        M->SetScalarParameterValue(TEXT("Metallic"),Metallic);M->SetScalarParameterValue(TEXT("Roughness"),Roughness);return M;
    };
    const TArray<UMaterialInterface*> Finishes={Finish(FLinearColor(.065f,.085f,.08f),.35f,.55f),
        Finish(FLinearColor(.46f,.50f,.53f),.8f,.28f),Finish(FLinearColor(.019f,.024f,.023f),0,.8f),
        Finish(Cream,0,.5f),Finish(FLinearColor(.38f,.035f,.022f),.25f,.42f),
        Finish(FLinearColor(.42f,.23f,.065f),.65f,.35f),Finish(Cream,0,.42f)};
    int32 Triangles=0,Sections=0;
    const auto Mesh=[&](const FMesh& Shape,const FTransform& Pose,UMaterialInterface* CueOverride=nullptr)
    {
        auto* C=NewObject<UProceduralMeshComponent>(A);C->SetupAttachment(A->PhysicsBody);
        C->SetMobility(EComponentMobility::Movable);C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        C->BodyInstance.bAutoWeld=false;C->SetGenerateOverlapEvents(false);C->SetCastShadow(false);C->SetCanEverAffectNavigation(false);
        auto Materials=Finishes;if(CueOverride)Materials[Cue]=CueOverride;
        Triangles+=Shape.Apply(C,Materials);for(const auto& S:Shape.Sections)Sections+=!S.Indices.IsEmpty();
        C->SetRelativeTransform(Pose);C->ComponentTags.Add(TEXT("cockpit-hardware"));
        C->RegisterComponent();Hardware.Add(C);return C;
    };
    const FVector Eye=A->SeatEyeInPhysics.GetLocation().IsNearlyZero()?FVector(90,0,90):A->SeatEyeInPhysics.GetLocation();
    const auto Facing=[&](FVector P)
    {return FTransform(FRotationMatrix::MakeFromXZ((P-Eye).GetSafeNormal(),FVector::UpVector).ToQuat(),P);};
    // Labels are paint on the local control housing, never a head-following prompt.
    const auto Label=[&](const FString& Text,const FTransform& Frame,const FVector& Local,float Size=1.f)
    {
        auto* C=NewObject<UTextRenderComponent>(A);C->SetupAttachment(A->PhysicsBody);
        C->SetRelativeLocation(Frame.TransformPosition(Local));
        C->SetRelativeRotation((Frame.GetRotation()*FQuat(FVector::UpVector,PI)).Rotator());
        C->SetHorizontalAlignment(EHTA_Center);C->SetVerticalAlignment(EVRTA_TextCenter);C->SetWorldSize(Size);
        C->SetText(FText::FromString(Text));C->SetTextRenderColor(FColor(209,202,172));C->SetCastShadow(false);
        C->SetCollisionEnabled(ECollisionEnabled::NoCollision);C->RegisterComponent();Hardware.Add(C);
    };
    FMesh Fixed;
    // One continuous metal rail sits below the existing analogue instruments.
    Fixed.Plate(Metal,FVector(151.4,0,57),FVector(.65,38,7.2),.8);
    Fixed.Plate(Paint,FVector(150.65,0,57),FVector(.25,37.6,6.8),.6);
    for(double Y:{-36.,36.})for(double Z:{51.7,62.3})Fixed.Screw(FVector(150.35,Y,Z));
    for(double Y:{-19.,0.,19.})Fixed.Rod(Metal,FVector(150.35,Y,52),FVector(150.35,Y,62),.045,6);
    const auto Moving=[&](FControl& C,const FMesh& Shape)
    {
        C.CueMaterial=Finish(Cream,0,.42f);C.Moving=Mesh(Shape,C.Rest,C.CueMaterial.Get());
        C.Moving->ComponentTags.Add(FName(*(FString(TEXT("cockpit-control:"))+Name(C.Id))));
    };
    for(const auto Id:{ECockpitControl::Engine,ECockpitControl::Mooring,ECockpitControl::Ramp,ECockpitControl::Exit})
    {
        FControl C;C.Id=Id;const double Y=Id==ECockpitControl::Engine?-28:Id==ECockpitControl::Mooring?-10:Id==ECockpitControl::Ramp?10:28;
        C.Position=FVector(148,Y,57);C.Rest=FTransform(C.Position);Fixed.Frame=C.Rest;FMesh Handle;
        Label(Name(Id),C.Rest,FVector(2.28,0,5.15),1.15f);
        if(Id==ECockpitControl::Engine)
        {
            // Hex mounting nut, engraved selector scale, ribbed pointer knob.
            Fixed.Lathe(Metal,FVector(1.7,0,0),-FVector::XAxisVector,{{0,0},{0,2.7},{.45,2.7},{.6,2.5},{.6,0}});
            Fixed.Lathe(Rubber,FVector(1.05,0,0),-FVector::XAxisVector,{{0,0},{0,2.35},{.12,2.35},{.12,0}});
            Fixed.Lathe(Brass,FVector(.82,0,0),-FVector::XAxisVector,{{0,0},{0,1.15},{.35,1.15},{.35,0}},6);
            for(double Angle:{-40.,40.})
            {
                const double T=FMath::DegreesToRadians(Angle);
                Fixed.Rod(Ivory,FVector(.9,FMath::Sin(T)*1.95,FMath::Cos(T)*1.95),FVector(.9,FMath::Sin(T)*2.28,FMath::Cos(T)*2.28),.07,6);
            }
            Handle.Lathe(Rubber,FVector(.4,0,0),-FVector::XAxisVector,{{0,0},{0,1.18},{1.2,1.18},{1.5,.95},{1.5,0}});
            Handle.Plate(Rubber,FVector(-1.35,0,.3),FVector(.45,.65,1.7),.4);
            Handle.Plate(Cue,FVector(-1.83,0,1),FVector(.025,.17,.8),.05);
            Label(TEXT("OFF     RUN"),C.Rest,FVector(2.28,0,-4.6),.85f);
        }
        else if(Id==ECockpitControl::Mooring)
        {
            Fixed.Lathe(Metal,FVector(1.7,0,0),-FVector::XAxisVector,{{0,0},{0,1.9},{.45,1.9},{.65,1.4},{.65,0}},24);
            Handle.Rod(Brass,FVector(2,0,0),FVector(-.6,0,0),.38);
            Handle.Lathe(Rubber,FVector(-.65,0,0),FVector::YAxisVector,{{-3.3,0},{-3.3,.6},{-2.9,.95},{2.9,.95},{3.3,.6},{3.3,0}});
            for(double YBand:{-2.6,2.6})Handle.Ring(Cue,FVector(-.65,YBand,0),FVector::YAxisVector,.96,.13,20);
            for(double YRib:{-1.8,-1.1,-.4,.4,1.1,1.8})Handle.Ring(Rubber,FVector(-.65,YRib,0),FVector::YAxisVector,.94,.065,16);
            Label(TEXT("LOCK / FREE"),C.Rest,FVector(2.28,0,-4.6),.8f);
        }
        else if(Id==ECockpitControl::Ramp)
        {
            Fixed.Lathe(Metal,FVector(1.7,0,0),-FVector::XAxisVector,{{0,0},{0,1.4},{.5,1.4},{.5,0}},6);
            Fixed.Ring(Rubber,FVector(.95,0,0),FVector::XAxisVector,.72,.22,20);
            for(double YGuard:{-2.6,2.6})
            {
                Fixed.Rod(Metal,FVector(2,YGuard,-2.3),FVector(-1.8,YGuard,-2.3),.25);
                Fixed.Rod(Metal,FVector(-1.8,YGuard,-2.3),FVector(-1.8,YGuard,2.3),.25);
                Fixed.Rod(Metal,FVector(-1.8,YGuard,2.3),FVector(2,YGuard,2.3),.25);
            }
            Handle.Rod(Metal,FVector(1,0,-.7),FVector(-1.25,0,.7),.3);
            Handle.Lathe(Cue,FVector(-1.25,0,.8),FVector::UpVector,{{-.8,0},{-.8,.45},{-.5,.62},{.65,.62},{.85,.35},{.85,0}},20);
            Label(TEXT("DOWN    UP"),C.Rest,FVector(2.28,0,-4.6),.85f);
        }
        else
        {
            Fixed.Lathe(Metal,FVector(1.6,-1.5,0),-FVector::XAxisVector,{{0,0},{0,1.05},{.5,1.05},{.5,0}});
            Handle.Rod(Metal,FVector(1.2,-1.5,0),FVector(-.3,-1.5,0),.42);
            Handle.Plate(Red,FVector(-.55,.6,0),FVector(.45,3.1,.8),.6);
            Handle.Plate(Cue,FVector(-1.03,2.35,0),FVector(.03,.23,.61),.08);
            Fixed.Screw(FVector(.95,-1.5,0));Label(TEXT("LATCH"),C.Rest,FVector(2.28,0,-4.6),.85f);
        }
        Moving(C,Handle);Controls.Add(C);
    }
    // A single two-sided trim rocker: long, rounded thumb lands and a visible
    // central hinge, rather than two unrelated square buttons. Input stays hold.
    // Keep both rocker ends coplanar with the same upright console face.
    const FTransform TrimFrame(FRotationMatrix::MakeFromXZ(FVector(35,38,0).GetSafeNormal(),FVector::UpVector).ToQuat(),FVector(125,38,60));Fixed.Frame=TrimFrame;
    Fixed.Plate(Metal,FVector(2,0,0),FVector(.75,4.8,10),.8);
    Fixed.Plate(Paint,FVector(1.15,0,0),FVector(.2,4.4,9.6),.6);
    Fixed.Rod(Metal,FVector(.1,-3.5,0),FVector(.1,3.5,0),.65);
    Fixed.Rod(Metal,TrimFrame.InverseTransformPosition(FVector(125,38,54)),
        TrimFrame.InverseTransformPosition(FVector(125,38,66)),.42);
    for(double Z:{-8.6,8.6})Fixed.Screw(FVector(.85,3.5,Z));
    Label(TEXT("PITCH TRIM"),TrimFrame,FVector(.9,0,8.3),.9f);
    for(const auto Id:{ECockpitControl::TrimUp,ECockpitControl::TrimDown})
    {
        const double Sign=Id==ECockpitControl::TrimUp?1:-1;
        FControl C;C.Id=Id;C.Position=FVector(125,38,60+Sign*6);C.Rest=FTransform(TrimFrame.GetRotation(),C.Position);
        FMesh Handle;Handle.Plate(Rubber,FVector(0,0,-Sign*1.8),FVector(.7,2.65,2.8),.8);
        for(double Z:{-1.,0.,1.})Handle.Rod(Cue,FVector(-.75,-1.7,Z),FVector(-.75,1.7,Z),.075,8);
        Moving(C,Handle);Controls.Add(C);
        Label(Sign>0?TEXT("+"):TEXT("-"),C.Rest,FVector(-.75,3.6,0),1.15f);
    }
    {
        FControl C;C.Id=ECockpitControl::Recenter;C.Position=FVector(108,38,41);C.Rest=Facing(C.Position);Fixed.Frame=C.Rest;
        Fixed.Plate(Paint,FVector(2,0,0),FVector(1,5.3,5.6),.9);
        Fixed.Lathe(Metal,FVector(1,0,0),-FVector::XAxisVector,{{0,0},{0,2.1},{.8,2.1},{.8,0}});
        FMesh Handle;Handle.Ring(Rubber,FVector(-.3,0,0),-FVector::XAxisVector,2.65,.65,40);
        Handle.Lathe(Metal,FVector(.1,0,0),-FVector::XAxisVector,{{0,0},{0,.9},{.6,.9},{.6,0}});
        for(int32 I=0;I<3;++I)
        {
            const double T=2*PI*I/3;const FVector R(0,FMath::Sin(T),FMath::Cos(T));
            Handle.Rod(Metal,FVector(-.3,0,0)+R*.8,FVector(-.3,0,0)+R*2.55,.22);
        }
        for(int32 I=0;I<20;++I)
        {
            const double T=2*PI*I/20;Handle.Rod(Cue,FVector(-.87,FMath::Sin(T)*2.65,FMath::Cos(T)*2.65),
                FVector(-.87,FMath::Sin(T)*2.88,FMath::Cos(T)*2.88),.09,6);
        }
        Label(TEXT("SEAT"),C.Rest,FVector(.98,0,4.5),1.05f);Moving(C,Handle);Controls.Add(C);
    }
    for(const auto Id:{ECockpitControl::Throttle,ECockpitControl::Stick,ECockpitControl::Rudder})
    {
        FControl C;C.Id=Id;C.Position=GripInPhysics(Id).GetLocation();C.Extent=FVector(7);C.Rest=FTransform(C.Position);
        Fixed.Frame=FTransform::Identity;FMesh Handle;
        if(Id==ECockpitControl::Rudder)
        {
            // Compact grip bounds still leave the natural hand-to-throttle ray clear.
            C.Extent=FVector(4);const FVector Base=C.Position-FVector(0,0,16);
            const FTransform Deck(FRotator(-90,0,0),Base);Fixed.Frame=Deck;
            Fixed.Plate(Metal,FVector(0,0,0),FVector(.6,14,6),.8);
            Fixed.Plate(Paint,FVector(-.7,0,0),FVector(.15,13.5,5.5),.6);
            Fixed.Plate(Rubber,FVector(-.88,0,0),FVector(.02,11.2,.7),.4);
            for(int32 I=-5;I<=5;++I)Fixed.Rod(Ivory,FVector(-.91,I*2,-2),FVector(-.91,I*2,I==0?-3.3:-2.8),.055,6);
            for(double Y:{-12.,12.})for(double Z:{-4.3,4.3})Fixed.Screw(FVector(-.9,Y,Z));
            Label(TEXT("RUDDER"),Deck,FVector(-.92,0,4),1.1f);
            Label(TEXT("L"),Deck,FVector(-.92,-11.5,-3.6),.9f);Label(TEXT("R"),Deck,FVector(-.92,11.5,-3.6),.9f);
            Handle.Lathe(Rubber,FVector::ZeroVector,FVector::YAxisVector,{{-3.4,0},{-3.4,.75},{-2.7,1.2},{2.7,1.2},{3.4,.75},{3.4,0}},24);
            for(double Y:{-2.3,2.3})Handle.Ring(Cue,FVector(0,Y,0),FVector::YAxisVector,1.19,.16,24);
            Handle.Plate(Brass,FVector(0,0,1.18),FVector(.5,1.5,.08),.2);
            Moving(C,Handle);
            FMesh Shaft;Shaft.Rod(Metal,FVector(0,0,0),FVector(0,0,1),.38);
            C.Stem=Mesh(Shaft,FTransform(FQuat::Identity,Base,FVector(1,1,16)));
        }
        else
        {
            // Keep the reviewed animated stick and throttle. Tactile collars are
            // children of those parts, so visual cues cannot lag behind the grip.
            if(Id==ECockpitControl::Stick)
            {
                // Curved finger trigger on the forward face; rides with the grip.
                Handle.Ring(Metal,FVector(1.7,0,1.6),FVector::YAxisVector,2.4,.35,16,-1.2,1.65);
                Handle.Plate(Red,FVector(1.75,0,2.6),FVector(.5,.85,.7),.25);
                Handle.Lathe(Rubber,FVector::ZeroVector,FVector::UpVector,
                    {{-3.2,0},{-3.2,1.9},{-2,2.05},{.5,2.05},{2.5,1.65},{3,1.55},{3,0}},32);
                Handle.Ring(Cue,FVector(0,0,-3),FVector::UpVector,2.02,.16,32);
                for(double Z:{-2.,-1.,0.,1.,2.})Handle.Ring(Rubber,FVector(0,0,Z),FVector::UpVector,
                    Z<=.5?2.05:2.05-(Z-.5)*.2,.075,32);
            }
            else
            {
                Handle.Lathe(Cue,FVector(0,0,2.1),FVector::UpVector,{{0,0},{0,1.6},{.3,1.6},{.55,1.25},{.55,0}},24);
                const FTransform Deck(FRotator(-90,0,0),C.Position-FVector(0,0,9));Fixed.Frame=Deck;
                // Imported throttle travels along its authored local X rail.
                Fixed.Plate(Metal,FVector(0,0,9),FVector(.7,4.5,15),.8);
                Fixed.Plate(Paint,FVector(-.8,0,9),FVector(.15,4.15,14.6),.65);
                Fixed.Plate(Rubber,FVector(-.98,0,9),FVector(.025,.65,10.8),.3);
                for(int32 I=0;I<=6;++I)Fixed.Rod(Ivory,FVector(-1.01,1.6,I*3),FVector(-1.01,I%3==0?3.4:2.7,I*3),.055,6);
                Label(TEXT("THROTTLE"),Deck,FVector(-1.02,0,22),.9f);
                Label(TEXT("IDLE"),Deck,FVector(-1.02,0,-3),.85f);Label(TEXT("FULL"),Deck,FVector(-1.02,0,20),.85f);
            }
            Moving(C,Handle);
            const FName Tag=Id==ECockpitControl::Stick?TEXT("seaplane-part:Stick"):TEXT("seaplane-part:Throttle");
            TInlineComponentArray<UStaticMeshComponent*> Parts(A);
            for(auto* Part:Parts)if(Part->ComponentHasTag(Tag))
            {
                const FTransform PartInBody=Part->GetComponentTransform().GetRelativeTransform(A->PhysicsBody->GetComponentTransform());
                C.Moving->AttachToComponent(Part,FAttachmentTransformRules::KeepWorldTransform);
                C.Moving->SetRelativeTransform(C.Rest.GetRelativeTransform(PartInBody));C.bFollowsImportedHandle=true;break;
            }
        }
        Controls.Add(C);
    }
    Fixed.Frame=FTransform::Identity;Mesh(Fixed,FTransform::Identity);
    bReady=true;UpdateVisuals(false,0,0,0,ECockpitControl::None,ECockpitControl::None);
    UE_LOG(LogCockpitHardware,Display,TEXT("COCKPIT_HARDWARE_READY switches=7 handles=3 triangles=%d sections=%d flight_shortcuts=disabled"),Triangles,Sections);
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
        const bool Hover=C.Id==LeftHover||C.Id==RightHover;
        if(C.CueMaterial.IsValid()&&Hover!=C.bHovered)C.CueMaterial->SetVectorParameterValue(TEXT("BaseColor"),
            Hover?FLinearColor(.24f,.85f,.63f):FLinearColor(.72f,.65f,.43f));
        C.bHovered=Hover;
        FTransform Pose=C.Rest;
        // Display actual latched/commanded state. Pointing never operates hardware.
        if(C.Id==ECockpitControl::Engine)Pose.SetRotation(FQuat(FVector::XAxisVector,FMath::DegreesToRadians(EngineCommand?-40.:40.)));
        else if(C.Id==ECockpitControl::Mooring)Pose.AddToTranslation(FVector(A->DockFixture&&!A->DockFixture->IsBroken()?0:-1.4,0,0));
        else if(C.Id==ECockpitControl::Ramp)
        {
            const bool Up=A->Gangway&&(A->Gangway->GetGangwayState()==ESeaplaneGangwayState::Stowed||A->Gangway->GetGangwayState()==ESeaplaneGangwayState::MovingToStow);
            Pose.SetRotation(FQuat(FVector::YAxisVector,FMath::DegreesToRadians(Up?28.:-28.)));
        }
        else if(C.Id==ECockpitControl::TrimUp||C.Id==ECockpitControl::TrimDown)
        {
            const bool Pressed=C.Id==ECockpitControl::TrimUp?TrimRate>0:TrimRate<0;
            if(Pressed)Pose.AddToTranslation(C.Rest.TransformVectorNoScale(FVector(.65,0,0)));
        }
        else if(IsGrabbable(C.Id))Pose.SetLocation(GripInPhysics(C.Id,Throttle,Rudder).GetLocation());
        if(C.Moving.IsValid()&&!C.bFollowsImportedHandle&&!C.Moving->GetRelativeTransform().Equals(Pose,1.e-5))C.Moving->SetRelativeTransform(Pose);
        if(C.Stem.IsValid())
        {
            const FVector Base=C.Position-FVector(0,0,16),Tip=GripInPhysics(C.Id,Throttle,Rudder).GetLocation(),Delta=Tip-Base;
            const FTransform ShaftPose(FQuat::FindBetweenNormals(FVector::UpVector,Delta.GetSafeNormal()),Base,FVector(1,1,Delta.Size()));
            if(!C.Stem->GetRelativeTransform().Equals(ShaftPose,1.e-5))C.Stem->SetRelativeTransform(ShaftPose);
        }
    }
}
