#if WITH_DEV_AUTOMATION_TESTS
#include "Journey/VRExplorerCharacter.h"
#include "Journey/SeaplaneVRStartup.h"
#include "Journey/SeaplaneSeatMath.h"
#include "Journey/SeaplaneTeleportComponent.h"
#include "Components/BoxComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "EnhancedPlayerInput.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "KeyState.h"
#include "Misc/AutomationTest.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneStartupTest,"SeaplaneVR.Journey.Sense.AutomaticStartup",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneStartupTest::RunTest(const FString&)
{
    TestTrue(TEXT("Focused VR remains usable with an inactive desktop mirror"),SeaplaneVRStartup::HasFocus(false,true,true));
    TestFalse(TEXT("An open dashboard cannot inherit desktop focus"),SeaplaneVRStartup::HasFocus(true,true,false));
    TestFalse(TEXT("Runtimes without VR focus still require application focus"),SeaplaneVRStartup::HasFocus(false,false,false));
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).CreatePhysicsScene(true)
        .CreateNavigation(false).CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    auto* PC=World->SpawnActor<APlayerController>();auto* E=World->SpawnActor<AVRExplorerCharacter>();PC->Possess(E);
    PC->PlayerInput=NewObject<UEnhancedPlayerInput>(PC);
    E->bInputReady=true;E->bFlatDevelopment=false;E->State=EExplorerState::Suspended;
    E->bFloorReady=true;E->bInitialVRStartPending=true;E->ClearControls();
    E->AnalogReleaseBarrierFrame=GFrameCounter-1;
    const FKey Trigger(TEXT("OculusTouch_Right_Trigger_Axis"));
    PC->PlayerInput->InputKey(FInputKeyEventArgs::CreateSimulated(Trigger,IE_Axis,1));
    auto* Raw=PC->PlayerInput->GetKeyState(Trigger);
    if(TestNotNull(TEXT("Actual R2 raw input exists"),Raw))
    {
        Raw->RawValue=FVector(1,0,0);Raw->bWasJustFlushed=false;
        E->Tick(.016f);
        TestTrue(TEXT("A held trigger stays guarded when tracking is missing"),E->bAnalogReleaseRequired[uint8(EJourneyAction::UseRight)]);
        Raw->RawValue=FVector::ZeroVector;Raw->bWasJustFlushed=true;E->Tick(.016f);
        TestTrue(TEXT("Input flush during interruption is not a physical release"),E->bAnalogReleaseRequired[uint8(EJourneyAction::UseRight)]);
        Raw->bWasJustFlushed=false;E->Tick(.016f);
        TestFalse(TEXT("Actual Tick accepts released R2 even without headset/controller tracking"),E->bAnalogReleaseRequired[uint8(EJourneyAction::UseRight)]);
        TestTrue(TEXT("Tracking loss still prevents entry despite release"),E->State==EExplorerState::Suspended);
    }
    const FTransform Head(FRotator(-18,65,12),FVector(30,-20,160));
    E->bHasLastWorldHead=true;E->LastTrackingWorld=E->VROrigin->GetComponentTransform();
    E->LastWorldHead=SeaplaneSeatMath::Compose(E->LastTrackingWorld,FTransform(FRotator(55,10,-25),FVector(5,12,30)));
    const FTransform BeforeWake=E->VROrigin->GetComponentTransform();
    E->HandleReferenceSpaceReset(true);
    TestTrue(TEXT("Headset wake retains the runtime's existing floor"),E->bFloorReady&&E->TrackingFloorZ==0);
    TestFalse(TEXT("Initial wake never schedules a reset against an old off-head pose"),E->bReferenceResetPending);
    TestTrue(TEXT("Initial floor refresh preserves the authored tracking basis"),E->VROrigin->GetComponentTransform().Equals(BeforeWake));
    E->TryInitialVRStart(Head,true,.1f);E->TryInitialVRStart(Head,false,.1f);
    TestEqual(TEXT("Interrupted readiness resets automatic entry"),E->InitialReadySeconds,0.f);
    auto* Blocker=World->SpawnActor<AActor>();auto* Box=NewObject<UBoxComponent>(Blocker);
    Blocker->SetRootComponent(Box);Box->SetBoxExtent(FVector(20));Box->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Box->SetCollisionResponseToAllChannels(ECR_Block);Box->RegisterComponent();
    Box->SetWorldLocation(E->VROrigin->GetComponentTransform().TransformPosition(Head.GetLocation()));
    for(int I=0;I<5;++I)E->TryInitialVRStart(Head,true,.1f);
    TestTrue(TEXT("Head obstruction still prevents automatic entry"),E->State==EExplorerState::Suspended);
    Blocker->Destroy();
    // No confirmation button. A held command is discarded rather than replayed
    // into the world when the startup gate opens.
    E->GripValues[0]=1;E->bCommandEngine=true;E->CommandThrottle=1;
    TestTrue(TEXT("Ready initial shore session enters without pressing any buttons"),E->TryInitialVRStart(Head,true,.016f));
    TestTrue(TEXT("Player enters on foot"),E->State==EExplorerState::OnFoot);
    TestTrue(TEXT("Automatic entry clears stale commands and re-arms release protection"),
        E->GripValues[0]==0&&!E->bCommandEngine&&E->CommandThrottle==0&&E->bAnalogReleaseRequired[uint8(EJourneyAction::UseRight)]&&!E->Teleport->IsEngaged());
    E->Suspend(TEXT("Test later pause"));
    for(int I=0;I<10;++I)E->TryInitialVRStart(Head,true,.1f);
    TestTrue(TEXT("Automatic startup never silently resumes a later pause"),E->State==EExplorerState::Suspended);
    E->bHasLastWorldHead=true;E->LastTrackingWorld=E->VROrigin->GetComponentTransform();
    E->LastWorldHead=SeaplaneSeatMath::Compose(E->LastTrackingWorld,Head);
    const FVector FloorUp=E->LastTrackingWorld.GetUnitAxis(EAxis::Z);
    E->HandleReferenceSpaceReset(true);
    const FTransform MovedHead(FRotator(25,-30,-9),FVector(-40,50,174));
    TestTrue(TEXT("Later recenter resolves while the user changes head pitch, roll and height"),E->ResolveReferenceSpaceReset(MovedHead,true));
    TestTrue(TEXT("Recenter keeps the SteamVR floor valid and level"),E->bFloorReady&&E->TrackingFloorZ==0&&E->VROrigin->GetComponentTransform().GetUnitAxis(EAxis::Z).Equals(FloorUp,.0001));
    TestFalse(TEXT("Resolved reset cannot leave an entry-blocking pending flag"),E->bReferenceResetPending);
    TestTrue(TEXT("Later recenter still waits for deliberate resume"),E->State==EExplorerState::Suspended);
    E->bInitialVRStartPending=true;E->SetState(EExplorerState::Recovering,TEXT("Explicit recovery during startup"));
    TestFalse(TEXT("Explicit recovery also ends the initial automatic-entry opportunity"),E->bInitialVRStartPending);
    PC->UnPossess();E->Destroy();PC->Destroy();GEngine->DestroyWorldContext(World);World->DestroyWorld(false);World->ReleasePhysicsScene();
    return !HasAnyErrors();
}
#endif
