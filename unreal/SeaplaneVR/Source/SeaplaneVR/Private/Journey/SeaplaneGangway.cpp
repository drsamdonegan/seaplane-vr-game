#include "Journey/SeaplaneGangway.h"
#include "Journey/SeaplaneIslandLayout.h"
#include "Journey/SeaplaneGangwayMath.h"
#include "Journey/SeaplaneGangwayPose.h"
#include "Journey/SeaplaneJourneyAircraft.h"
#include "Journey/SeaplaneSeatMath.h"
#include "Journey/VRExplorerCharacter.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Engine/OverlapResult.h"
#include "EngineUtils.h"
#include "MotionControllerComponent.h"
#include "PhysicsEngine/BodySetup.h"

DEFINE_LOG_CATEGORY_STATIC(LogSeaplaneGangway,Log,All);
namespace
{
using namespace SeaplaneGangwayMath;
using SeaplaneGangwayPose::SamePose;
const FVector SourceHingeCm(8065.000152587891,-15219.999694824219,120.00000476837158);
const TCHAR* MeshNames[]={TEXT("SM_NAV_Dock_Crossarm"),TEXT("COLQ_SM_NAV_Dock_Crossarm"),TEXT("COLV_SM_NAV_Dock_Crossarm"),
    TEXT("SM_NAV_Dock_BoardingStep_Proposed"),TEXT("COLQ_SM_NAV_Dock_BoardingStep_Proposed"),TEXT("COLV_SM_NAV_Dock_BoardingStep_Proposed")};
FBounds Convert(const FBox& B) { return {{B.Min.X,B.Min.Y,B.Min.Z},{B.Max.X,B.Max.Y,B.Max.Z}}; }
}

ASeaplaneGangway::ASeaplaneGangway()
{
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.TickGroup=TG_PrePhysics;
    HingeRoot=CreateDefaultSubobject<USceneComponent>(TEXT("HingeRoot"));
    SetRootComponent(HingeRoot);
    HingeRoot->SetMobility(EComponentMobility::Movable);
    MovingRoot=CreateDefaultSubobject<USceneComponent>(TEXT("MovingRoot"));
    MovingRoot->SetupAttachment(HingeRoot);
    MovingRoot->SetMobility(EComponentMobility::Movable);
    auto Part=[&](const TCHAR* Name,int32 Index)
    {
        auto* C=CreateDefaultSubobject<UStaticMeshComponent>(FName(Name));
        C->SetupAttachment(MovingRoot); C->SetMobility(EComponentMobility::Movable);
        C->BodyInstance.bAutoWeld=false;
        C->SetSimulatePhysics(false); C->SetGenerateOverlapEvents(false);
        C->SetCanEverAffectNavigation(false);
        C->ComponentTags.Add(FName(*FString::Printf(TEXT("navruntime-part:%s"),MeshNames[Index])));
        if (Index%3==0) C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        else
        {
            C->SetCollisionProfileName(Index%3==1?TEXT("IslandTraversalQuery"):TEXT("IslandAircraftSafety"));
            C->SetHiddenInGame(true); C->SetVisibility(false);
        }
        return C;
    };
    CrossarmRender=Part(TEXT("CrossarmRender"),0); CrossarmQuery=Part(TEXT("CrossarmQuery"),1); CrossarmVehicle=Part(TEXT("CrossarmVehicle"),2);
    BoardingStepRender=Part(TEXT("BoardingStepRender"),3); BoardingStepQuery=Part(TEXT("BoardingStepQuery"),4); BoardingStepVehicle=Part(TEXT("BoardingStepVehicle"),5);
}

FQuat ASeaplaneGangway::RotationAt(double Degrees)
{
    // Exact source matrix axes: X->+Z, Y->+Y, Z->-X. Quaternion shortest arc
    // between the authored X axes preserves Y; interpolation never uses Rotator signs.
    const FQuat Stow=FQuat::FindBetweenNormals(FVector::ForwardVector,FVector::UpVector);
    return FQuat::Slerp(FQuat::Identity,Stow,Degrees/90.0).GetNormalized();
}

bool ASeaplaneGangway::ReadDefinition(FString& Reason) const
{
    const bool bCompactIsland = GetWorld() && GetWorld()->GetOutermost()->GetName().EndsWith(TEXT("L_IslandJourney_V1"));
    const FVector LayoutOffset(bCompactIsland ? SeaplaneIslandLayout::BerthTranslationXcm : 0.0, 0, 0);
    const FTransform Pinned(FQuat::Identity,SourceHingeCm + LayoutOffset);
    if (!GetWorld()||!IsValid(Aircraft)||!IsValid(HingeRoot)||!IsValid(MovingRoot)||Aircraft->Gangway!=this||GetRootComponent()!=HingeRoot
        ||!SamePose(GetActorTransform(),Pinned)||!SamePose(GetActorTransform(),InitialHingeWorld)
        ||MovingRoot->GetAttachParent()!=HingeRoot)
    { Reason=TEXT("Pinned hinge and bidirectional aircraft binding required"); return false; }
    TArray<UStaticMeshComponent*> Actual; GetComponents(Actual);
    UStaticMeshComponent* Parts[]={CrossarmRender,CrossarmQuery,CrossarmVehicle,BoardingStepRender,BoardingStepQuery,BoardingStepVehicle};
    if (Actual.Num()!=UE_ARRAY_COUNT(Parts)) { Reason=TEXT("Gangway must contain exactly six authored meshes"); return false; }
    // The clearance derivative changes only the underside. All three step roles
    // must use the same revision; crossarm geometry keeps its original contract.
    const bool bClearanceStep=IsValid(BoardingStepRender)&&BoardingStepRender->GetStaticMesh()
        &&BoardingStepRender->GetStaticMesh()->GetPathName()==TEXT("/Game/SeaplaneVR/Island/GangwayClearance_V1/SM_NAV_Dock_BoardingStep_Proposed.SM_NAV_Dock_BoardingStep_Proposed");
    for (int32 I=0;I<UE_ARRAY_COUNT(Parts);++I)
    {
        auto* C=Parts[I]; const UStaticMesh* Mesh=IsValid(C)?C->GetStaticMesh():nullptr;
        const FString Asset=FString::Printf(TEXT("/Game/SeaplaneVR/Island/%s/%s.%s"),
            I>=3&&bClearanceStep?TEXT("GangwayClearance_V1"):TEXT("NavRuntime_V1"),MeshNames[I],MeshNames[I]);
        if (!C||!C->IsRegistered()||!Mesh||Mesh->GetPathName()!=Asset||C->GetAttachParent()!=MovingRoot
            ||!SamePose(C->GetRelativeTransform(),FTransform::Identity)||C->IsSimulatingPhysics()||C->BodyInstance.bAutoWeld
            ||C->Mobility!=EComponentMobility::Movable||C->GetGenerateOverlapEvents()
            ||!C->ComponentHasTag(FName(*FString::Printf(TEXT("navruntime-part:%s"),MeshNames[I])))
            ||!PreservesHingeHalfSpace(Convert(Mesh->GetBoundingBox())))
        { Reason=FString::Printf(TEXT("Gangway authored mesh/frame contract differs: %s"),MeshNames[I]); return false; }
        if (I%3==0)
        {
            if (C->GetCollisionEnabled()!=ECollisionEnabled::NoCollision||C->bHiddenInGame||!C->IsVisible())
            { Reason=TEXT("Gangway render visibility/collision differs"); return false; }
        }
        else
        {
            const UBodySetup* Body=Mesh->GetBodySetup();
            const FName Profile=I%3==1?TEXT("IslandTraversalQuery"):TEXT("IslandAircraftSafety");
            if (!Body||Body->AggGeom.GetElementCount()!=0||Body->GetCollisionTraceFlag()!=CTF_UseComplexAsSimple
                ||!C->IsPhysicsStateCreated()||!C->BodyInstance.IsValidBodyInstance()||C->GetCollisionProfileName()!=Profile
                ||C->GetCollisionEnabled()!=(I%3==1?ECollisionEnabled::QueryOnly:ECollisionEnabled::QueryAndPhysics)
                ||!C->bHiddenInGame||C->IsVisible())
            { Reason=TEXT("Gangway actual query/vehicle body is unavailable or differs"); return false; }
            const bool bTraversal=I%3==1;
            if (C->GetCollisionObjectType()!=ECC_WorldStatic
                ||C->GetCollisionResponseToChannel(ECC_Pawn)!=(bTraversal?ECR_Block:ECR_Ignore)
                ||C->GetCollisionResponseToChannel(ECC_Visibility)!=(bTraversal?ECR_Block:ECR_Ignore)
                ||C->GetCollisionResponseToChannel(ECC_GameTraceChannel1)!=(bTraversal?ECR_Block:ECR_Ignore)
                ||C->GetCollisionResponseToChannel(ECC_PhysicsBody)!=(bTraversal?ECR_Ignore:ECR_Block)
                ||C->GetCollisionResponseToChannel(ECC_GameTraceChannel2)!=(bTraversal?ECR_Ignore:ECR_Block)
                ||C->GetCollisionResponseToChannel(ECC_Camera)!=ECR_Ignore)
            { Reason=TEXT("Gangway live collision channels differ from traversal/vehicle contract"); return false; }
            const FBox B=Mesh->GetBoundingBox(),Render=Parts[I-I%3]->GetStaticMesh()->GetBoundingBox();
            if (!B.Min.Equals(Render.Min,0.02)||!B.Max.Equals(Render.Max,0.02))
            { Reason=TEXT("Gangway render/query/vehicle bounds differ"); return false; }
        }
    }
    Reason.Reset(); return true;
}

bool ASeaplaneGangway::ReadPose(double Degrees,FString& Reason) const
{
    if (!ReadDefinition(Reason)) return false;
    const FTransform Relative(RotationAt(Degrees));
    if (!SamePose(MovingRoot->GetRelativeTransform(),Relative))
    { Reason=FString::Printf(TEXT("Gangway scene rotation does not match measured progress %.9fdeg (stored pitch %.9fdeg)"),Degrees,MovingRoot->GetRelativeRotation().Pitch); return false; }
    const FTransform Expected=Relative*InitialHingeWorld;
    for (UStaticMeshComponent* C : {CrossarmQuery.Get(),CrossarmVehicle.Get(),BoardingStepQuery.Get(),BoardingStepVehicle.Get()})
        if (!SamePose(C->GetComponentTransform(),Expected)||!SamePose(C->BodyInstance.GetUnrealWorldTransform(false,true),Expected))
        { Reason=TEXT("Gangway native collision pose has not reached its scene pose"); return false; }
    Reason.Reset(); return true;
}

bool ASeaplaneGangway::ArcIsClear(double From,double To,FString& Reason) const
{
    if (!ReadDefinition(Reason)||!FMath::IsFinite(From)||!FMath::IsFinite(To)||FMath::Abs(To-From)>0.500001
        ||From<0||To<0||From>90||To>90) return false;
    const FTransform Mid(RotationAt((From+To)*0.5),InitialHingeWorld.GetLocation());
    for (const UStaticMeshComponent* Part : {CrossarmRender.Get(),BoardingStepRender.Get()})
    {
        FBox Box=Part->GetStaticMesh()->GetBoundingBox();
        const double Padding=ArcPadding(RadiusFromHinge(Convert(Box)),FMath::Abs(To-From));
        if (Padding<0) { Reason=TEXT("Invalid gangway angular sweep interval"); return false; }
        Box=Box.ExpandBy(Padding);
        FCollisionQueryParams Query(SCENE_QUERY_STAT(GangwaySweptVolume),true,this);
        TArray<FOverlapResult> Hits;
        GetWorld()->OverlapMultiByObjectType(Hits,Mid.TransformPosition(Box.GetCenter()),Mid.GetRotation(),
            FCollisionObjectQueryParams(FCollisionObjectQueryParams::AllObjects),FCollisionShape::MakeBox(Box.GetExtent()),Query);
        for (const FOverlapResult& Hit : Hits)
        {
            const UPrimitiveComponent* C=Hit.Component.Get();
            if (!C) { Reason=TEXT("Gangway overlap has no live component"); return false; }
            // Geometric joint exception only: the entire fixed component lies behind
            // the hinge plane, while the true moving solids remain in front for every
            // 0..90 pose. Inflation can cross that shared plane. Never exempt an actor
            // by name, nor a movable body, aircraft, occupant or protruding structure.
            if (C->Mobility==EComponentMobility::Static&&!C->IsSimulatingPhysics())
            {
                const FBox Fixed=C->Bounds.GetBox().TransformBy(InitialHingeWorld.Inverse().ToMatrixWithScale());
                if (Fixed.IsValid&&Fixed.Max.X<=JointToleranceCm) continue;
            }
            Reason=FString::Printf(TEXT("Gangway swept path blocked by %s"),*C->GetPathName()); return false;
        }
        for (TActorIterator<AVRExplorerCharacter> It(GetWorld());It;++It)
        {
            auto SphereClear=[&](const FVector& World,double Radius)
            {
                const FVector P=Mid.InverseTransformPosition(World);
                return !SphereOverlaps(Convert(Box),{P.X,P.Y,P.Z},Radius);
            };
            if (!It->HMD||!SphereClear(It->HMD->GetComponentLocation(),15))
            { Reason=TEXT("Gangway swept path occupied by a head"); return false; }
            if (!It->IsFlatDevelopmentMode())
                for (const UMotionControllerComponent* Hand : {It->LeftGrip.Get(),It->RightGrip.Get()})
                    if (!Hand||!Hand->IsTracked()||!SphereClear(Hand->GetComponentLocation(),4))
                    { Reason=TEXT("Gangway requires tracked hands clear of the swept path"); return false; }
        }
    }
    Reason.Reset(); return true;
}

bool ASeaplaneGangway::HasMotionAuthority(FString& Reason) const
{
    if (!IsValid(Aircraft)||!Requester.IsValid()) { Reason=TEXT("Gangway operator/aircraft was removed"); return false; }
    return Aircraft->CanOperateGangway(Requester.Get(),Reason);
}
void ASeaplaneGangway::Stop(ESeaplaneGangwayState Next,const FString& Reason)
{
    State=Next; Message=Reason;
    if (Requester.IsValid())
    {
        Requester->OnJourneyPrompt(Requester->GetJourneyState(),Reason);
        RemoveTickPrerequisiteActor(Requester.Get());
    }
    Requester.Reset();
    UE_LOG(LogSeaplaneGangway,Display,TEXT("GANGWAY_STATE state=%d progress_deg=%.6f reason=%s"),static_cast<int32>(State),ProgressDegrees,*Reason);
}
void ASeaplaneGangway::BeginPlay()
{
    Super::BeginPlay(); InitialHingeWorld=GetActorTransform();
    FString Reason;
    if (!ReadPose(0,Reason)) { Stop(ESeaplaneGangwayState::Fault,Reason); return; }
    Stop(ESeaplaneGangwayState::Board,TEXT("Ramp lowered; select it from the cockpit to raise it"));
}
void ASeaplaneGangway::EndPlay(const EEndPlayReason::Type Reason)
{
    Stop(ESeaplaneGangwayState::Fault,TEXT("Gangway ended; departure unavailable"));
    Super::EndPlay(Reason);
}
bool ASeaplaneGangway::RequestToggle(AVRExplorerCharacter* Producer,FString& Reason)
{
    check(IsInGameThread());
    if (State==ESeaplaneGangwayState::Fault||State==ESeaplaneGangwayState::MovingToBoard||State==ESeaplaneGangwayState::MovingToStow)
    { Reason=TEXT("Gangway unavailable or already moving"); return false; }
    if (!IsValid(Aircraft)||!Aircraft->CanOperateGangway(Producer,Reason)||!ReadPose(ProgressDegrees,Reason)) return false;
    const double Target=State==ESeaplaneGangwayState::Blocked?TargetDegrees:(State==ESeaplaneGangwayState::Board?90:0);
    const double First=Target>ProgressDegrees?FMath::Min(Target,ProgressDegrees+0.5):FMath::Max(Target,ProgressDegrees-0.5);
    if (!ArcIsClear(ProgressDegrees,First,Reason)) return false;
    Requester=Producer; AddTickPrerequisiteActor(Producer); TargetDegrees=Target;
    State=Target==90?ESeaplaneGangwayState::MovingToStow:ESeaplaneGangwayState::MovingToBoard;
    Reason=Message=Target==90
        ?(Producer->IsFlatDevelopmentMode()?TEXT("Raising ramp; keep hands clear. M releases mooring after it is stowed."):TEXT("Raising ramp; keep hands clear. Select the cockpit MOORING control after it is stowed."))
        :(Producer->IsFlatDevelopmentMode()?TEXT("Lowering ramp; wait until lowered before X exits."):TEXT("Lowering ramp; wait until lowered before selecting the cockpit EXIT control."));
    return true;
}
void ASeaplaneGangway::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (State!=ESeaplaneGangwayState::MovingToBoard&&State!=ESeaplaneGangwayState::MovingToStow) return;
    FString Reason;
    const bool Desktop=Requester.IsValid()&&Requester->IsFlatDevelopmentMode();
    const TCHAR* Retry=Desktop?TEXT("; restore safe conditions and left-click again"):TEXT("; restore safe conditions, select the cockpit RAMP switch again");
    if (!HasMotionAuthority(Reason)) { Stop(ESeaplaneGangwayState::Blocked,TEXT("Ramp stopped: ")+Reason+Retry); return; }
    if (!ReadPose(ProgressDegrees,Reason)) { Stop(ESeaplaneGangwayState::Fault,Reason); return; }
    if (ProgressDegrees==TargetDegrees)
    {
        // Native collision readback occurs on the following tick, after the preceding
        // synchronous scene step. An assigned transform alone never establishes STOW.
        if (!ArcIsClear(ProgressDegrees,ProgressDegrees,Reason)) { Stop(ESeaplaneGangwayState::Blocked,Reason); return; }
        Stop(TargetDegrees==90?ESeaplaneGangwayState::Stowed:ESeaplaneGangwayState::Board,
            TargetDegrees==90
                ?(Desktop?TEXT("Ramp stowed. M releases mooring; I starts the engine."):TEXT("Ramp stowed. Select MOORING to release; select ENGINE to start."))
                :(Desktop?TEXT("Ramp lowered. X exits when the path is clear."):TEXT("Ramp lowered. Select EXIT when the path is clear.")));
        return;
    }
    const auto Step=Advance(ProgressDegrees,TargetDegrees,DeltaSeconds,true,true);
    if (Step.bStop) { Stop(ESeaplaneGangwayState::Fault,TEXT("Invalid gangway tick interval")); return; }
    const int32 Segments=FMath::Max(1,FMath::CeilToInt(FMath::Abs(Step.Degrees-ProgressDegrees)/0.5));
    const double Start=ProgressDegrees;
    for (int32 I=0;I<Segments;++I)
    {
        const double From=FMath::Lerp(Start,Step.Degrees,static_cast<double>(I)/Segments);
        const double To=FMath::Lerp(Start,Step.Degrees,static_cast<double>(I+1)/Segments);
        if (!ArcIsClear(From,To,Reason)) { Stop(ESeaplaneGangwayState::Blocked,Reason+Retry); return; }
    }
    if (Step.bMove)
    {
    SeaplaneGangwayPose::SetHingeRotation(*MovingRoot,Step.Degrees);
        ProgressDegrees=Step.Degrees;
    }
}
bool ASeaplaneGangway::IsBoardPoseReady(FString& Reason) const
{
    if (State!=ESeaplaneGangwayState::Board) { Reason=TEXT("Lower the actual gangway to BOARD before boarding/exit"); return false; }
    return ReadPose(0,Reason);
}
FSeaplaneDockAccess ASeaplaneGangway::GetDockAccess() const
{
    FSeaplaneDockAccess Access;
    if (!bReviewedDockAccess)
    { Access.Reason=TEXT("Reviewed dock-frame approach and exit floors are required"); return Access; }
    if (!IsBoardPoseReady(Access.Reason)) return Access;
    for (const FTransform* Floor:{&ApproachFloorInHinge,&ExitLeftFloorInHinge,&ExitRightFloorInHinge})
        if (!SeaplaneSeatMath::IsRigid(*Floor))
        { Access.Reason=TEXT("Dock floor anchors must be finite, rigid and unit scale"); return Access; }
    if (ExitLeftFloorInHinge.GetLocation().Equals(ExitRightFloorInHinge.GetLocation(),1.0))
    { Access.Reason=TEXT("Distinct dock exit floors are required"); return Access; }
    Access.ApproachFloorWorld=ApproachFloorInHinge*InitialHingeWorld;
    Access.ExitLeftFloorWorld=ExitLeftFloorInHinge*InitialHingeWorld;
    Access.ExitRightFloorWorld=ExitRightFloorInHinge*InitialHingeWorld;
    Access.Support=CrossarmQuery;
    Access.bValid=true;return Access;
}
bool ASeaplaneGangway::IsStowedAndClear(FString& Reason) const
{
    if (State!=ESeaplaneGangwayState::Stowed) { Reason=TEXT("Raise the actual gangway and wait for STOW before M"); return false; }
    return ReadPose(90,Reason)&&ArcIsClear(90,90,Reason);
}
