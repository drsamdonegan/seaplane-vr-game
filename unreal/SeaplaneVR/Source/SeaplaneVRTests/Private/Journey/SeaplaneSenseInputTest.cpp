#if WITH_DEV_AUTOMATION_TESTS
#include "Journey/VRExplorerCharacter.h"
#include "Journey/JourneyInputConfig.h"
#include "Journey/SeaplaneTeleportComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "EnhancedPlayerInput.h"
#include "GameFramework/PlayerController.h"
#include "InputAction.h"
#include "InputKeyEventArgs.h"
#include "InputMappingContext.h"
#include "KeyState.h"
#include "Misc/AutomationTest.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneSenseReleaseTest,"SeaplaneVR.Journey.Sense.ReleaseWhileLooking",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneSenseReleaseTest::RunTest(const FString&)
{
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).CreatePhysicsScene(true)
        .CreateNavigation(false).CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    auto* PC=World->SpawnActor<APlayerController>();auto* E=World->SpawnActor<AVRExplorerCharacter>();PC->Possess(E);
    PC->PlayerInput=NewObject<UEnhancedPlayerInput>(PC);
    E->bInputReady=true;E->bFlatDevelopment=false;E->StableSeconds=0;E->State=EExplorerState::OnFoot;
    E->AnalogReleaseBarrierFrame=GFrameCounter-1;
    const uint8 Index=uint8(EJourneyAction::UseLeft);E->bAnalogReleaseRequired[Index]=true;
    const FKey Trigger(TEXT("OculusTouch_Left_Trigger_Axis"));
    PC->PlayerInput->InputKey(FInputKeyEventArgs::CreateSimulated(Trigger,IE_Axis,1));
    auto* Raw=PC->PlayerInput->GetKeyState(Trigger);
    if(TestNotNull(TEXT("Real mapped Sense L2 raw key exists"),Raw))
    {
        Raw->RawValue=FVector(1,0,0);Raw->bWasJustFlushed=false;
        E->PollAnalogReleaseGuards();TestTrue(TEXT("Held L2 stays blocked after focus/context reset"),E->bAnalogReleaseRequired[Index]);
        Raw->RawValue=FVector::ZeroVector;Raw->bWasJustFlushed=true;
        E->PollAnalogReleaseGuards();TestTrue(TEXT("A flushed zero is still not a release"),E->bAnalogReleaseRequired[Index]);
        Raw->bWasJustFlushed=false;
        PC->PlayerInput->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::LeftMouseButton,IE_Pressed,1));
        PC->PlayerInput->GetKeyState(EKeys::LeftMouseButton)->RawValue=FVector(1,0,0);
        E->PollAnalogReleaseGuards();TestFalse(TEXT("Released L2 re-arms while head moves even if desktop mouse capture is held"),E->bAnalogReleaseRequired[Index]);
        E->HandleAction(FInputActionValue(.9f),EJourneyAction::UseLeft);
        TestTrue(TEXT("Next deliberate L2 press engages teleport"),E->Teleport->IsEngaged());
        E->HandleReleasedAction(FInputActionValue(0.f),EJourneyAction::UseLeft);
        TestTrue(TEXT("Full L2 release reaches teleport commit recheck"),E->Teleport->IsReleasePending());
        E->ClearControls();E->HandleReleasedAction(FInputActionValue(0.f),EJourneyAction::UseLeft);
        TestFalse(TEXT("Focus reset cannot release-commit an old arc"),E->Teleport->IsReleasePending());
    }
    PC->UnPossess();E->Destroy();PC->Destroy();GEngine->DestroyWorldContext(World);World->DestroyWorld(false);World->ReleasePhysicsScene();
    return !HasAnyErrors();
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneSenseMappedInputTest,"SeaplaneVR.Journey.Sense.MappedTriggerReplay",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneSenseMappedInputTest::RunTest(const FString&)
{
    auto* GI=NewObject<UGameInstance>(GEngine);GI->InitializeStandalone();auto* World=GI->GetWorld();
    GEngine->GetWorldContextFromWorldChecked(World).GameViewport=NewObject<UGameViewportClient>(GEngine);
    FString Error;auto* LP=GI->CreateLocalPlayer(0,Error,false);
    if(!TestNotNull(TEXT("Local player for real Enhanced Input replay"),LP))return false;
    auto* PC=World->SpawnActor<APlayerController>();PC->SetPlayer(LP);
    PC->PlayerInput=NewObject<UEnhancedPlayerInput>(PC);auto* PlayerInput=CastChecked<UEnhancedPlayerInput>(PC->PlayerInput);
    auto* E=World->SpawnActor<AVRExplorerCharacter>();PC->Possess(E);
    auto* Input=NewObject<UEnhancedInputComponent>(E);Input->RegisterComponent();E->SetupPlayerInputComponent(Input);
    E->State=EExplorerState::OnFoot;E->ApplyContexts();E->StableSeconds=0;E->AnalogReleaseBarrierFrame=GFrameCounter-1;
    auto* Sub=LP->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>();
    FModifyContextOptions Options;Options.bIgnoreAllPressedKeysUntilRelease=false;Options.bForceImmediately=true;
    Sub->RequestRebuildControlMappings(Options,EInputMappingRebuildType::RebuildWithFlush);
    TestTrue(TEXT("Actual serialized global/on-foot mappings installed"),PlayerInput->GetEnhancedActionMappingsView().Num()>20);
    const FKey L2(TEXT("OculusTouch_Left_Trigger_Axis"));
    const TArray<UInputComponent*> Stack={Input};
    const auto Tick=[&](float Value)
    {
        PC->InputKey(FInputKeyEventArgs::CreateSimulated(L2,IE_Axis,Value));
        PlayerInput->ProcessInputStack(Stack,1.f/90,false);E->PollAnalogReleaseGuards();
    };
    Tick(0);Tick(0);Tick(.9f);
    TestTrue(TEXT("Serialized L2 mapping dispatches UseLeft through Enhanced Input to the arc"),E->Teleport->IsEngaged());
    Tick(.9f);TestFalse(TEXT("Held mapped trigger does not commit"),E->Teleport->IsReleasePending());
    Tick(0);TestTrue(TEXT("Mapped trigger Completed event requests teleport on release"),E->Teleport->IsReleasePending());
    E->ClearControls();Tick(0);TestFalse(TEXT("Clear followed by mapped release never teleports"),E->Teleport->IsReleasePending());
    E->State=EExplorerState::Seated;E->bEnableDesktopFlightFallback=true;E->ApplyContexts();
    TestFalse(TEXT("Legacy cockpit shortcut context is never installed in VR"),E->OwnedContexts.Contains(EJourneyContext::VRCockpit));
    TestFalse(TEXT("Serialized desktop fallback cannot enable VR aircraft shortcuts"),E->OwnedContexts.Contains(EJourneyContext::DesktopFlight));
    Sub->RequestRebuildControlMappings(Options,EInputMappingRebuildType::RebuildWithFlush);
    E->AnalogReleaseBarrierFrame=GFrameCounter-1;
    const auto Send=[&](const TCHAR* Name,float Value,bool Digital=false)
    {
        PC->InputKey(FInputKeyEventArgs::CreateSimulated(FKey(Name),Digital?(Value>0?IE_Pressed:IE_Released):IE_Axis,Value));
        PlayerInput->ProcessInputStack(Stack,1.f/90,false);E->PollAnalogReleaseGuards();
    };
    Send(TEXT("OculusTouch_Right_A_Click"),0,true);Send(TEXT("OculusTouch_Right_A_Click"),1,true);
    TestFalse(TEXT("Cross cannot start the engine in physical cockpit mode"),E->bCommandEngine);
    PlayerInput->ProcessInputStack(Stack,1.f/90,false);
    TestFalse(TEXT("Holding Cross has no flight action"),E->bCommandEngine);
    Send(TEXT("OculusTouch_Right_A_Click"),0,true);Send(TEXT("OculusTouch_Right_A_Click"),1,true);
    TestFalse(TEXT("Repeated Cross presses cannot change the engine command"),E->bCommandEngine);
    Send(TEXT("OculusTouch_Right_A_Click"),0,true);
    for(int32 Hand=0;Hand<2;++Hand)
    {
        const TCHAR* Key=Hand?TEXT("OculusTouch_Right_Grip_Axis"):TEXT("OculusTouch_Left_Grip_Axis");
        Send(Key,0);Send(Key,.9f);
        TestTrue(TEXT("L1/R1 cockpit grip arrives at the native hand controls"),E->GripValues[Hand]>.85f);
        Send(Key,0);TestEqual(TEXT("Releasing grip neutralizes the hand control"),E->GripValues[Hand],0.f);
    }
    for(const auto& Trim: {TPair<EJourneyAction,const TCHAR*>(EJourneyAction::TrimUp,TEXT("OculusTouch_Right_B_Click")),
        TPair<EJourneyAction,const TCHAR*>(EJourneyAction::TrimDown,TEXT("OculusTouch_Left_Y_Click"))})
    {
        Send(Trim.Value,0,true);Send(Trim.Value,1,true);
        TestFalse(TEXT("Circle/Triangle cannot operate cockpit trim"),E->bActionDown[uint8(Trim.Key)]);
        Send(Trim.Value,0,true);TestFalse(TEXT("Releasing a trim button stops the trim command"),E->bActionDown[uint8(Trim.Key)]);
    }
    Send(TEXT("OculusTouch_Left_Thumbstick_X"),.8f);TestEqual(TEXT("Left thumbstick cannot command rudder"),E->YawAxis,0.f);
    Send(TEXT("OculusTouch_Left_Thumbstick_X"),0);
    Send(TEXT("OculusTouch_Left_Thumbstick_Y"),.8f);TestEqual(TEXT("Left thumbstick cannot command throttle"),E->ThrottleRate,0.f);
    Send(TEXT("OculusTouch_Left_Thumbstick_Y"),0);
    Send(TEXT("OculusTouch_Right_Thumbstick_X"),.8f);TestEqual(TEXT("Right thumbstick cannot command bank"),E->FlightAxis.X,0.0);
    Send(TEXT("OculusTouch_Right_Thumbstick_X"),0);
    Send(TEXT("OculusTouch_Right_Thumbstick_Y"),-.8f);TestEqual(TEXT("Right thumbstick cannot command pitch"),E->FlightAxis.Y,0.0);
    Send(TEXT("OculusTouch_Right_Thumbstick_Y"),0);
    E->HandleAction(FInputActionValue(FVector2D(1,1)),EJourneyAction::FlightPitchRoll);
    E->HandleAction(FInputActionValue(1.f),EJourneyAction::Throttle);
    E->HandleAction(FInputActionValue(1.f),EJourneyAction::FlightYaw);
    E->HandleAction(FInputActionValue(true),EJourneyAction::QuickStart);
    TestTrue(TEXT("Direct stale shortcut callbacks also cannot change VR flight commands"),E->FlightAxis.IsZero()&&E->ThrottleRate==0&&E->YawAxis==0&&!E->bCommandEngine);
    Tick(0);Tick(.9f);TestFalse(TEXT("L2 in cockpit cannot start teleport"),E->Teleport->IsEngaged());Tick(0);
    // Preserve the serialized compatibility inventory, including the legacy
    // cockpit context that the native VR player deliberately never installs.
    const TPair<EJourneyAction,const TCHAR*> Expected[]={
        {EJourneyAction::UseLeft,TEXT("OculusTouch_Left_Trigger_Axis")},{EJourneyAction::UseRight,TEXT("OculusTouch_Right_Trigger_Axis")},
        {EJourneyAction::GrabLeft,TEXT("OculusTouch_Left_Grip_Axis")},{EJourneyAction::GrabRight,TEXT("OculusTouch_Right_Grip_Axis")},
        {EJourneyAction::QuickStart,TEXT("OculusTouch_Right_A_Click")},{EJourneyAction::MoorToggle,TEXT("OculusTouch_Left_X_Click")},
        {EJourneyAction::TrimUp,TEXT("OculusTouch_Right_B_Click")},{EJourneyAction::TrimDown,TEXT("OculusTouch_Left_Y_Click")},
        {EJourneyAction::Recenter,TEXT("OculusTouch_Left_Thumbstick_Click")},{EJourneyAction::ExitVehicle,TEXT("OculusTouch_Right_Thumbstick_Click")}};
    for(const auto& Pair:Expected)
    {
        int32 Found=0;for(const auto& Context:E->InputConfig->Contexts)for(const auto& Mapping:Context.Value->GetMappings())
            if(Mapping.Action==E->InputConfig->Action(Pair.Key)&&Mapping.Key==FKey(Pair.Value))++Found;
        TestEqual(FString::Printf(TEXT("Serialized compatibility mapping exists exactly once: %s"),Pair.Value),Found,1);
    }
    PC->UnPossess();E->Destroy();PC->Destroy();GI->RemoveLocalPlayer(LP);GI->Shutdown();
    GEngine->DestroyWorldContext(World);World->DestroyWorld(false);World->ReleasePhysicsScene();
    return !HasAnyErrors();
}
#endif
