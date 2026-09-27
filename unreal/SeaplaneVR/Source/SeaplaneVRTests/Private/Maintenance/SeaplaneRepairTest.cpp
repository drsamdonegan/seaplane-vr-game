#if WITH_DEV_AUTOMATION_TESTS
#include "Maintenance/SeaplaneRepairState.h"
#include "Maintenance/SeaplaneMaintenanceBay.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Misc/AutomationTest.h"
#include "Journey/VRExplorerCharacter.h"
#include "Journey/JourneyInputConfig.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneRepairRulesTest,"SeaplaneVR.Maintenance.RepairSequence",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneRepairRulesTest::RunTest(const FString&)
{
    using namespace SeaplaneRepair;FState S;
    TestTrue(TEXT("Initial fault is a complete assembled old plug"),S.Assembled()&&S.Installed[2]&&!S.Complete);
    TestTrue(TEXT("Closed latches prevent cowling removal"),S.Grab(0,0)==EBlock::Latches);
    TestTrue(TEXT("Cowling prevents lead removal"),S.Grab(1,0)==EBlock::Cowling);
    S.ToggleTest();for(int I=0;I<100;++I)S.Advance(.05);
    TestTrue(TEXT("Fault remains after a test; engine prevents work"),!S.Complete&&S.Rpm>300&&S.Grab(3,1)==EBlock::Running);
    S.ToggleTest();TestTrue(TEXT("Coasting still prevents work"),S.ToggleLatch(0)==EBlock::Running);
    for(int I=0;I<100;++I)S.Advance(.05);
    S.ToggleLatch(0);S.ToggleLatch(1);
    TestTrue(TEXT("Both latches release panel"),S.Grab(0,0)==EBlock::None);
    TestTrue(TEXT("Second hand cannot duplicate held panel"),S.Grab(0,1)==EBlock::Held);
    TestTrue(TEXT("Occupied hand cannot take another piece"),S.Grab(3,0)==EBlock::Held);
    TestFalse(TEXT("Release away from socket parks panel"),S.Release(0,false));
    TestTrue(TEXT("Lead prevents plug removal"),S.Grab(2,0)==EBlock::Lead);
    S.Grab(1,1);S.Release(1,false);S.Grab(2,0);S.Release(0,false);
    TestTrue(TEXT("Empty engine blocks test"),S.ToggleTest()==EBlock::MissingAssembly);
    S.Grab(1,0);TestFalse(TEXT("Lead cannot refit without plug"),S.Release(0,true));
    S.Grab(2,0);TestTrue(TEXT("Old plug can refit for meaningful wrong repair"),S.Release(0,true));
    S.Grab(3,1);TestFalse(TEXT("Second plug cannot occupy same socket"),S.Release(1,true));
    S.Grab(1,1);S.Release(1,true);S.Grab(0,0);S.Release(0,true);S.ToggleLatch(0);S.ToggleLatch(1);S.ToggleTest();
    for(int I=0;I<140;++I)S.Advance(.05);
    TestFalse(TEXT("Reinstalling bad plug cannot complete repair"),S.Complete);
    S.ToggleTest();for(int I=0;I<100;++I)S.Advance(.05);
    S.ToggleLatch(0);S.ToggleLatch(1);S.Grab(0,0);S.Release(0,false);S.Grab(1,1);S.Release(1,false);
    S.Grab(2,0);S.Release(0,false);S.Grab(3,1);
    TestTrue(TEXT("New plug fits empty socket"),S.Release(1,true));
    S.Grab(1,0);TestTrue(TEXT("Lead reconnects"),S.Release(0,true));
    S.Grab(0,1);TestTrue(TEXT("Cowling refits"),S.Release(1,true));
    TestTrue(TEXT("Unlatched panel still blocks test"),S.ToggleTest()==EBlock::MissingAssembly);
    S.ToggleLatch(0);S.ToggleLatch(1);S.ToggleTest();
    for(int I=0;I<20;++I)S.Advance(.05);
    TestFalse(TEXT("Repair requires actual settled test duration"),S.Complete);
    for(int I=0;I<120;++I)S.Advance(.05);
    TestTrue(TEXT("Complete assembled new plug passes steady test"),S.Complete&&S.Assembled()&&S.Rpm>599);
    return !HasAnyErrors();
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneRepairPlacementTest,"SeaplaneVR.Maintenance.NativePlacement",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneRepairPlacementTest::RunTest(const FString&)
{
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).CreatePhysicsScene(true)
        .RequiresHitProxies(false).CreateNavigation(false).CreateAISystem(false).CreateFXSystem(false)
        .ShouldSimulatePhysics(false).SetTransactional(false);
    UWorld* World=UWorld::CreateWorld(EWorldType::Game,false,FName(TEXT("RepairAutomation")),nullptr,true,ERHIFeatureLevel::Num,&Init);
    if(!TestNotNull(TEXT("Repair test world"),World))return false;
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    auto* Bay=World->SpawnActor<ASeaplaneMaintenanceBay>();
    Bay->SetActorTransform(FTransform(FRotator(0,37,0),FVector(150,220,180)));
    Bay->Cowling->SetRelativeLocation(FVector(330,-50,15));
    Bay->IgnitionLead->SetRelativeLocation(FVector(344,-43,22));
    Bay->OldPlug->SetRelativeLocation(FVector(344,-40,22));
    Bay->NewPlug->SetRelativeLocation(FVector(300,-165,-44));
    Bay->DispatchBeginPlay();FString Why;
    Bay->Use(4,Why);Bay->Use(5,Why);
    const FTransform Panel=Bay->PartPose(0);
    TestTrue(TEXT("Native grab succeeds with open latches"),Bay->TryGrab(0,0,Panel,Why));
    FTransform Away=Panel;Away.AddToTranslation(FVector(60,0,0));Bay->MoveHeld(0,Away);
    TestTrue(TEXT("Held mesh follows hand delta"),Bay->PartPose(0).GetLocation().Equals(Away.GetLocation(),.001));
    Bay->Release(0,Why);
    TestTrue(TEXT("Missed placement returns to the tray in bay space"),Bay->PartPose(0).Equals(Bay->TrayPoses[0]*Bay->GetActorTransform(),.001));
    Bay->TryGrab(1,1,Bay->PartPose(1),Why);Bay->CancelInteraction();
    TestTrue(TEXT("Pause returns part and releases ownership"),Bay->HeldBy(1)<0&&Bay->PartPose(1).Equals(Bay->TrayPoses[1]*Bay->GetActorTransform(),.001));
    Bay->TryGrab(2,0,Bay->PartPose(2),Why);Bay->CancelInteraction();
    Bay->TryGrab(3,1,Bay->PartPose(3),Why);
    TestTrue(TEXT("New plug shares the actual old-plug socket"),Bay->TargetPose(2).Equals(Bay->TargetPose(3),.001));
    FTransform Wrong=Bay->TargetPose(3);Wrong.AddToTranslation(FVector(40,0,0));
    TestFalse(TEXT("Distant release cannot install"),Bay->CanSnap(3,Wrong));
    Wrong=Bay->TargetPose(3);Wrong.ConcatenateRotation(FQuat(FVector::UpVector,PI));
    TestFalse(TEXT("Backwards plug does not silently snap"),Bay->CanSnap(3,Wrong));
    Bay->MoveHeld(1,Bay->TargetPose(3));Bay->Release(1,Why);
    TestTrue(TEXT("Aligned native new plug installs"),Bay->GetRepairState().Installed[3]);
    Bay->ResetJob();TestTrue(TEXT("Repeat job restores old plug and spare"),Bay->GetRepairState().Installed[2]&&!Bay->GetRepairState().Installed[3]);
    GEngine->DestroyWorldContext(World);World->DestroyWorld(false);World->ReleasePhysicsScene();
    return !HasAnyErrors();
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneRepairInputTest,"SeaplaneVR.Maintenance.GripReleaseBarrier",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneRepairInputTest::RunTest(const FString&)
{
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).CreatePhysicsScene(true)
        .CreateNavigation(false).CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    auto* Bay=World->SpawnActor<ASeaplaneMaintenanceBay>();Bay->DispatchBeginPlay();
    auto* E=World->SpawnActor<AVRExplorerCharacter>();E->MaintenanceBay=Bay;
    E->State=EExplorerState::OnFoot;E->bFlatDevelopment=false;E->bInputReady=true;
    E->HandleAction(FInputActionValue(.9f),EJourneyAction::GrabLeft);
    E->HandleAction(FInputActionValue(.8f),EJourneyAction::GrabRight);
    TestEqual(TEXT("Existing left grip action reaches on-foot maintenance"),E->GripValues[0],.9f);
    TestEqual(TEXT("Existing right grip action reaches on-foot maintenance"),E->GripValues[1],.8f);
    FString Why;Bay->TryGrab(3,0,Bay->PartPose(3),Why);E->ClearControls();
    TestTrue(TEXT("Focus/control clear parks held repair part"),Bay->HeldBy(0)<0&&Bay->PartPose(3).Equals(Bay->TrayPoses[3]*Bay->GetActorTransform(),.001));
    TestTrue(TEXT("Both repair hands require a fresh release"),E->bAnalogReleaseRequired[uint8(EJourneyAction::GrabLeft)]&&E->bAnalogReleaseRequired[uint8(EJourneyAction::GrabRight)]);
    E->HandleAction(FInputActionValue(.9f),EJourneyAction::GrabLeft);
    TestEqual(TEXT("Held grip after reset cannot reacquire"),E->GripValues[0],0.f);
    E->HandleReleasedAction(FInputActionValue(0.f),EJourneyAction::GrabLeft);
    TestTrue(TEXT("Canceled callback is not physical release proof"),E->bAnalogReleaseRequired[uint8(EJourneyAction::GrabLeft)]);
    TestFalse(TEXT("Missing tracking/focus cannot operate workshop switches"),E->UseMaintenance(1));
    E->Destroy();Bay->Destroy();GEngine->DestroyWorldContext(World);World->DestroyWorld(false);World->ReleasePhysicsScene();
    return !HasAnyErrors();
}
#endif
