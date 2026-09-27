#include "Maintenance/SeaplaneMaintenanceBay.h"
#include "Audio/SeaplaneEngineSynthComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Journey/VRExplorerCharacter.h"
#include "Journey/SeaplaneJourneyGameMode.h"
#include "Journey/JourneyPromptPresentation.h"

DEFINE_LOG_CATEGORY_STATIC(LogSeaplaneRepair,Log,All);
using namespace SeaplaneRepair;

ASeaplaneWorkshopGameMode::ASeaplaneWorkshopGameMode()
{
    DefaultPawnClass=AVRExplorerCharacter::StaticClass();
    PlayerControllerClass=ASeaplaneVRPlayerController::StaticClass();
    HUDClass=AJourneyPromptHUD::StaticClass();
}

ASeaplaneMaintenanceBay::ASeaplaneMaintenanceBay()
{
    PrimaryActorTick.bCanEverTick=true;
    BayRoot=CreateDefaultSubobject<USceneComponent>(TEXT("BayRoot"));SetRootComponent(BayRoot);
    const auto Mesh=[this](const TCHAR* Name)
    {
        auto* C=CreateDefaultSubobject<UStaticMeshComponent>(Name);C->SetupAttachment(BayRoot);
        C->SetMobility(EComponentMobility::Movable);C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        C->SetGenerateOverlapEvents(false);C->SetCanEverAffectNavigation(false);return C;
    };
    Cowling=Mesh(TEXT("Cowling"));IgnitionLead=Mesh(TEXT("IgnitionLead"));
    OldPlug=Mesh(TEXT("OldPlug"));NewPlug=Mesh(TEXT("NewPlug"));
    LatchA=Mesh(TEXT("LatchA"));LatchB=Mesh(TEXT("LatchB"));
    TestButton=Mesh(TEXT("TestButton"));ResetButton=Mesh(TEXT("ResetButton"));
    Propeller=Mesh(TEXT("Propeller"));SocketGuide=Mesh(TEXT("SocketGuide"));
    SocketGuide->SetVisibility(false);SocketGuide->SetCastShadow(false);
    Instructions=CreateDefaultSubobject<UTextRenderComponent>(TEXT("Instructions"));
    Instructions->SetupAttachment(BayRoot);Instructions->SetWorldSize(3.5f);
    Instructions->SetHorizontalAlignment(EHTA_Center);Instructions->SetTextRenderColor(FColor(235,223,194));
    EngineSound=CreateDefaultSubobject<USeaplaneEngineSynthComponent>(TEXT("EngineSound"));
    EngineSound->SetupAttachment(BayRoot);EngineSound->SetRelativeLocation(FVector(335,0,8));
    EngineSound->SetVolumeMultiplier(.9f);
    TrayPoses={FTransform(FRotator(0,0,75),FVector(210,-115,0)),
               FTransform(FVector(255,-172,8)),FTransform(FVector(278,-172,8)),FTransform(FVector(300,-172,8))};
}
UStaticMeshComponent* ASeaplaneMaintenanceBay::Part(int I) const
{
    switch(I){case 0:return Cowling;case 1:return IgnitionLead;case 2:return OldPlug;case 3:return NewPlug;default:return nullptr;}
}
const TCHAR* ASeaplaneMaintenanceBay::PartName(int I)
{
    switch(I){case 0:return TEXT("cowling panel");case 1:return TEXT("ignition lead");
        case 2:return TEXT("fouled plug");case 3:return TEXT("new plug");default:return TEXT("part");}
}
void ASeaplaneMaintenanceBay::BeginPlay()
{
    Super::BeginPlay();
    for(int I=0;I<4;++I)Sockets[I]=Part(I)->GetRelativeTransform();
    Sockets[3]=Sockets[2];LatchClosed[0]=LatchA->GetRelativeTransform();LatchClosed[1]=LatchB->GetRelativeTransform();
    if(TrayPoses.Num()!=4){UE_LOG(LogSeaplaneRepair,Error,TEXT("REPAIR_SETUP_INVALID tray poses"));SetActorTickEnabled(false);return;}
    ResetJob();EngineSound->Start();
    UE_LOG(LogSeaplaneRepair,Display,TEXT("REPAIR_READY separate_parts=4 latches=2 fault=fouled_plug"));
}
void ASeaplaneMaintenanceBay::ResetJob()
{
    State=FState();
    SocketGuide->SetVisibility(false);
    for(int I=0;I<4;++I)Part(I)->SetRelativeTransform(State.Installed[I]?Sockets[I]:TrayPoses[I]);
    LastStep.Reset();RefreshPresentation();
}
FTransform ASeaplaneMaintenanceBay::TargetPose(int I) const { return I>=0&&I<4?Sockets[I]*GetActorTransform():FTransform::Identity; }
FTransform ASeaplaneMaintenanceBay::PartPose(int I) const { const auto* C=Part(I);return C?C->GetComponentTransform():FTransform::Identity; }
FString ASeaplaneMaintenanceBay::BlockText(EBlock B)
{
    switch(B)
    {
    case EBlock::Running:return TEXT("Stop the engine and wait for the propeller.");
    case EBlock::Latches:return TEXT("Release both cowling latches first.");
    case EBlock::Cowling:return TEXT("Remove the cowling panel first.");
    case EBlock::Lead:return TEXT("Disconnect the ignition lead first.");
    case EBlock::Plug:return TEXT("Fit a spark plug before reconnecting the lead.");
    case EBlock::Occupied:return TEXT("Remove the fitted plug before installing another.");
    case EBlock::Held:return TEXT("That part or hand is already occupied.");
    case EBlock::MissingAssembly:return TEXT("Fit the plug, lead and panel, then secure both latches.");
    default:return FString();
    }
}
int ASeaplaneMaintenanceBay::Pick(const FTransform& Aim,const FVector& Hand,bool GrabsOnly,FHitResult& Hit) const
{
    Hit=FHitResult();if(Aim.ContainsNaN()||Hand.ContainsNaN())return -1;
    UStaticMeshComponent* Candidates[]={Cowling,IgnitionLead,OldPlug,NewPlug,LatchA,LatchB,TestButton,ResetButton};
    const float Radius[]={23,9,5,5,5,5,9,9};
    const FVector Start=Aim.GetLocation(),Dir=Aim.GetRotation().GetForwardVector();
    float Best=PointerReachCm;int Chosen=-1;
    FHitResult Blocker;FCollisionQueryParams Query(SCENE_QUERY_STAT(RepairPick),false,this);
    GetWorld()->LineTraceSingleByChannel(Blocker,Start,Start+Dir*PointerReachCm,ECC_Visibility,Query);
    if(Blocker.bBlockingHit)Best=Blocker.Distance;
    for(int I=GrabsOnly?0:4;I<(GrabsOnly?4:8);++I)
    {
        if(!Candidates[I]||!Candidates[I]->IsVisible()||(I<4&&State.Holder[I]>=0))continue;
        if(I==1&&State.Installed[0]&&State.Installed[1])continue;
        if(I>=2&&I<4&&State.Installed[I]&&(State.Installed[0]||State.Installed[1]))continue;
        if((I==4||I==5)&&!State.Installed[0])continue;
        const FVector P=Candidates[I]->GetComponentLocation();const FVector Delta=P-Start;
        const float Along=FVector::DotProduct(Delta,Dir);
        const float Near=FVector::Dist(P,Hand);
        const bool Direct=GrabsOnly&&Near<GrabReachCm;
        if(!Direct&&(Along<0||Along>Best||FVector::DistSquared(P,Start+Dir*Along)>FMath::Square(Radius[I])))continue;
        const float Score=Direct?Near*.1f:Along;
        if(Score<Best){Best=Score;Chosen=I;Hit=FHitResult(const_cast<ASeaplaneMaintenanceBay*>(this),Candidates[I],P,-Dir);
            Hit.bBlockingHit=true;Hit.Distance=FVector::Dist(Start,P);}
    }
    return Chosen;
}
bool ASeaplaneMaintenanceBay::TryGrab(int I,int Hand,const FTransform& Pose,FString& Message)
{
    if(Pose.ContainsNaN())return false;
    const auto Why=State.Grab(I,Hand);if(Why!=EBlock::None){Message=BlockText(Why);return false;}
    if(FVector::Dist(PartPose(I).GetLocation(),Pose.GetLocation())>GrabReachCm)
        Part(I)->SetWorldLocation(Pose.GetLocation());
    HoldOffsets[Hand]=PartPose(I).GetRelativeTransform(Pose);
    Message=FString::Printf(TEXT("Holding %s. Release near its socket to fit, or away to park it."),PartName(I));
    UE_LOG(LogSeaplaneRepair,Display,TEXT("REPAIR_GRAB part=%d hand=%d"),I,Hand);RefreshPresentation();return true;
}
void ASeaplaneMaintenanceBay::MoveHeld(int Hand,const FTransform& Pose,const FTransform* PointerAim)
{
    const int I=State.HeldBy(Hand);if(I<0||Pose.ContainsNaN())return;
    Part(I)->SetWorldTransform(HoldOffsets[Hand]*Pose);
    if(PointerAim&&State.CanInstall(I)==EBlock::None)
    {
        const FVector Delta=TargetPose(I).GetLocation()-PointerAim->GetLocation();
        const FVector Direction=PointerAim->GetRotation().GetForwardVector();
        const float Along=FVector::DotProduct(Delta,Direction);
        if(Along>25&&Along<PointerReachCm&&(Delta-Direction*Along).Size()<SnapReachCm)
            Part(I)->SetWorldTransform(TargetPose(I));
    }
    if(SocketGuide->GetStaticMesh())
    {
        SocketGuide->SetWorldTransform(TargetPose(I));SocketGuide->SetWorldScale3D(FVector(I==0?.32:.10));
        SocketGuide->SetVisibility(State.CanInstall(I)==EBlock::None);
    }
}
bool ASeaplaneMaintenanceBay::CanSnap(int I,const FTransform& Pose) const
{
    if(I<0||I>=4||Pose.ContainsNaN()||State.CanInstall(I)!=EBlock::None)return false;
    const FTransform Target=TargetPose(I);
    return FVector::Dist(Pose.GetLocation(),Target.GetLocation())<SnapReachCm+(I==0?8:0)
        &&FMath::RadiansToDegrees(Pose.GetRotation().AngularDistance(Target.GetRotation()))<SnapAngleDegrees;
}
bool ASeaplaneMaintenanceBay::Release(int Hand,FString& Message)
{
    const int I=State.HeldBy(Hand);if(I<0)return false;
    const bool Fit=State.Release(Hand,CanSnap(I,PartPose(I)));
    Part(I)->SetRelativeTransform(Fit?Sockets[I]:TrayPoses[I]);
    Message=FString::Printf(TEXT("%s %s. %s"),PartName(I),Fit?TEXT("fitted"):TEXT("parked in the tray"),*StepText());
    SocketGuide->SetVisibility(false);RefreshPresentation();
    UE_LOG(LogSeaplaneRepair,Display,TEXT("REPAIR_RELEASE part=%d fitted=%d state=%s"),I,Fit,*RepairSnapshot());return true;
}
bool ASeaplaneMaintenanceBay::Use(int Target,FString& Message)
{
    EBlock Why=EBlock::None;
    if(Target==4||Target==5)Why=State.ToggleLatch(Target-4);
    else if(Target==6)Why=State.ToggleTest();
    else if(Target==7)
    {
        if(State.Hazard()){Message=TEXT("Stop the engine before resetting the repair.");return true;}
        ResetJob();Message=TEXT("New job: rough idle. Replace the fouled spark plug.");return true;
    }
    else return false;
    Message=Why==EBlock::None?StepText():BlockText(Why);RefreshPresentation();
    UE_LOG(LogSeaplaneRepair,Display,TEXT("REPAIR_USE target=%d accepted=%d state=%s"),Target,Why==EBlock::None,*RepairSnapshot());return true;
}
void ASeaplaneMaintenanceBay::CancelInteraction()
{
    State.Running=false;
    for(int Hand=0;Hand<2;++Hand)
    {
        const int I=State.HeldBy(Hand);if(I<0)continue;
        State.Release(Hand,false);Part(I)->SetRelativeTransform(TrayPoses[I]);
    }
    SocketGuide->SetVisibility(false);
    RefreshPresentation();
}
FString ASeaplaneMaintenanceBay::StepText() const
{
    if(State.Complete)return TEXT("REPAIR COMPLETE\nSteady idle. The new plug fixed it.\nStop engine, then RESET JOB to play again.");
    if(State.Running)return State.Installed[2]?TEXT("ROUGH IDLE - FOULED PLUG\nStop TEST ENGINE to begin the repair.")
        :TEXT("TESTING REPAIR\nListen for a steady idle...");
    if(State.Rpm>20)return TEXT("ENGINE STOPPING\nWait for the propeller to stop.");
    if(State.Installed[0])
    {
        if(State.Installed[3]&&State.Latched[0]&&State.Latched[1])return TEXT("TEST THE REPAIR\nUse TEST ENGINE and listen to the idle.");
        if(State.Latched[0]||State.Latched[1])return State.Installed[3]?TEXT("SECURE THE COWLING\nClose both latches, then TEST ENGINE.")
            :TEXT("JOB: REPLACE THE FOULED PLUG\nUse both latches to release the cowling.\nTEST ENGINE lets you hear the fault.");
        return State.Installed[3]?TEXT("SECURE THE COWLING\nClose both latches, then TEST ENGINE.")
            :TEXT("OPEN THE ENGINE\nGrip the red side panel and lift it away.");
    }
    if(State.Installed[1])return State.Installed[3]?TEXT("REPLACE THE COWLING\nTake the panel from its stand and fit it.")
        :TEXT("DISCONNECT THE LEAD\nGrip the black connector over the plug.");
    if(State.Installed[2])return TEXT("REMOVE THE FOULED PLUG\nGrip the dark plug and lift it out.");
    if(State.Installed[3])return TEXT("RECONNECT THE LEAD\nFit the black connector over the new plug.");
    return TEXT("FIT THE NEW PLUG\nTake the clean spare from the tray.\nRelease near the empty socket.");
}
void ASeaplaneMaintenanceBay::RefreshPresentation()
{
    UStaticMeshComponent* Latches[]={LatchA,LatchB};
    for(int I=0;I<2;++I){FTransform Pose=LatchClosed[I];if(!State.Latched[I])Pose.ConcatenateRotation(FQuat(FVector::UpVector,PI/2));
        Latches[I]->SetRelativeTransform(Pose);Latches[I]->SetVisibility(State.Installed[0]);}
    const FString Step=StepText();if(Step!=LastStep){LastStep=Step;Instructions->SetText(FText::FromString(Step));}
}
void ASeaplaneMaintenanceBay::Tick(float Dt)
{
    Super::Tick(Dt);const bool Before=State.Complete;State.Advance(Dt);
    EngineSound->SetParameters({State.Rpm,State.Running?1.:0.,State.Running?.35:0.,0,0,State.Installed[2]?1.:.65});
    // Audible stumble is a workshop symptom, not a change to flight-engine physics.
    const double Stumble=State.Running&&State.Installed[2]?.35*std::pow(.5+.5*std::sin(State.Seconds*7),8):0;
    EngineSound->SetVolumeMultiplier(.9f*(1-Stumble));
    PropellerAngle=FMath::Fmod(PropellerAngle+State.Rpm*6*Dt,360.0);
    Propeller->SetRelativeRotation(FQuat(FVector::ForwardVector,FMath::DegreesToRadians(PropellerAngle)));
    RefreshPresentation();
    if(!Before&&State.Complete)UE_LOG(LogSeaplaneRepair,Display,TEXT("REPAIR_COMPLETE new_plug=true assembled=true steady_test_seconds=%.3f"),State.GoodTestSeconds);
}
FString ASeaplaneMaintenanceBay::RepairSnapshot() const
{
    return FString::Printf(TEXT("{\"panel\":%s,\"lead\":%s,\"old_plug\":%s,\"new_plug\":%s,\"latch_a\":%s,\"latch_b\":%s,\"running\":%s,\"rpm\":%.2f,\"complete\":%s}"),
        State.Installed[0]?TEXT("true"):TEXT("false"),State.Installed[1]?TEXT("true"):TEXT("false"),
        State.Installed[2]?TEXT("true"):TEXT("false"),State.Installed[3]?TEXT("true"):TEXT("false"),
        State.Latched[0]?TEXT("true"):TEXT("false"),State.Latched[1]?TEXT("true"):TEXT("false"),
        State.Running?TEXT("true"):TEXT("false"),State.Rpm,State.Complete?TEXT("true"):TEXT("false"));
}
