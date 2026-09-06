#if WITH_DEV_AUTOMATION_TESTS
#include "Journey/VRExplorerCharacter.h"
#include "Journey/SeaplaneTeleportComponent.h"
#include "Journey/SeaplaneJourneyAircraft.h"
#include "Journey/SeaplaneJourneyGameMode.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerInput.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformProcess.h"
#include "HAL/PlatformTime.h"
#include "InputKeyEventArgs.h"
#include "InputMappingContext.h"
#include "Misc/App.h"
#include "Misc/AutomationTest.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "UnrealClient.h"
#include "Water/WaterSurfaceSubsystem.h"
#include "Water/FlatWaterProvider.h"
#include "Widgets/SWindow.h"

namespace
{
const FString TeleportMap=TEXT("/Game/SeaplaneVR/Maps/L_IslandJourney_V1");
bool TeleportFocus(UWorld* W)
{
    const auto* C=W?W->GetGameViewport():nullptr;const auto* V=C?C->Viewport:nullptr;
    return FApp::CanEverRender()&&V&&V->HasFocus()&&V->IsForegroundWindow();
}
bool FootState(AVRExplorerCharacter* E)
{ return E&&(E->GetJourneyState()==EExplorerState::OnFoot||E->GetJourneyState()==EExplorerState::Approaching); }
struct FTeleportProbe
{
    TWeakObjectPtr<UWorld> World;TWeakObjectPtr<AVRExplorerCharacter> Explorer;
    TWeakObjectPtr<APlayerController> Controller;TWeakObjectPtr<AActor> Obstacle;
    TArray<TWeakObjectPtr<USceneComponent>> Rig;
    FString Directory,Failure;int32 Phase=0;double Start=FPlatformTime::Seconds(),PhaseStart=Start;
    FVector InitialPosition,ExpectedDestination;FTransform InitialHead;
    bool SawFullFade=false;uint64 StopFrame=0;int32 StopFrames=0;
    TArray<TSharedPtr<FJsonValue>> Events;
    void Record(const FString& Event)
    {
        const auto Row=MakeShared<FJsonObject>();Row->SetStringField(TEXT("event"),Event);
        Row->SetNumberField(TEXT("wall_elapsed_s"),FPlatformTime::Seconds()-Start);
        Row->SetNumberField(TEXT("phase"),Phase);Row->SetNumberField(TEXT("game_frame"),GFrameCounter);
        Row->SetBoolField(TEXT("actual_client_focus"),TeleportFocus(World.Get()));
        if (auto* E=Explorer.Get())
        {
            Row->SetStringField(TEXT("capsule_world"),E->GetActorTransform().ToString());
            Row->SetStringField(TEXT("head_tracking"),E->HMD->GetRelativeTransform().ToString());
            Row->SetStringField(TEXT("head_world"),E->HMD->GetComponentTransform().ToString());
            Row->SetNumberField(TEXT("state"),int32(E->GetJourneyState()));
            Row->SetNumberField(TEXT("teleport_phase"),E->Teleport->GetPhase());
            Row->SetNumberField(TEXT("transfers"),E->Teleport->GetCompletedTransfers());
            Row->SetNumberField(TEXT("preview_segments"),E->Teleport->GetPreviewSegments());
            Row->SetBoolField(TEXT("destination_valid"),E->Teleport->HasValidDestination());
            Row->SetStringField(TEXT("destination"),E->Teleport->GetDestination().ToString());
            Row->SetStringField(TEXT("prompt"),E->Teleport->GetMessage());
            Row->SetBoolField(TEXT("grounded"),E->GetCharacterMovement()->IsMovingOnGround());
            Row->SetBoolField(TEXT("walkable_floor"),E->GetCharacterMovement()->CurrentFloor.IsWalkableFloor());
            if (auto* PC=Controller.Get())
            {
                Row->SetNumberField(TEXT("fade"),PC->PlayerCameraManager->FadeAmount);
                Row->SetBoolField(TEXT("T_raw_held"),PC->IsInputKeyDown(EKeys::T));
                Row->SetBoolField(TEXT("Enter_raw_held"),PC->IsInputKeyDown(EKeys::Enter));
                Row->SetBoolField(TEXT("aim_sources_released"),E->InputConfig->AreBoundKeysReleased(PC->PlayerInput,EJourneyAction::TeleportAim,.25f));
            }
        }
        Events.Add(MakeShared<FJsonValueObject>(Row));
    }
    void Key(const FKey& Key,bool Down)
    {
        if (auto* PC=Controller.Get()) PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key,
            Down?IE_Pressed:IE_Released,Down?1.0f:0.0f,-1,INPUTDEVICEID_NONE,false,World->GetGameViewport()->Viewport));
    }
    void Next(int32 Value,const TCHAR* Event) { Phase=Value;PhaseStart=FPlatformTime::Seconds();Record(Event); }
    bool Finish(FAutomationTestBase* Test,bool Pass)
    {
        for (const FKey K : {EKeys::F,EKeys::T,EKeys::Enter,EKeys::Escape}) Key(K,false);
        if (Obstacle.IsValid()) Obstacle->Destroy();
        if (!Failure.IsEmpty()) Test->AddError(Failure);
        if (Pass) Record(TEXT("PASS_mapped_teleport_obstruction_fade_tracking_release_menu_and_actual_focus_stop"));
        else Record(TEXT("FAIL"));
        const auto R=MakeShared<FJsonObject>();R->SetStringField(TEXT("test"),TEXT("SeaplaneVR.Journey.ClientTeleport"));
        R->SetStringField(TEXT("result"),Pass?TEXT("PASS"):TEXT("FAIL"));R->SetStringField(TEXT("failure"),Failure);
        R->SetStringField(TEXT("map"),TeleportMap);R->SetNumberField(TEXT("pid"),FPlatformProcess::GetCurrentProcessId());
        R->SetNumberField(TEXT("wall_elapsed_s"),FPlatformTime::Seconds()-Start);
        for (const TCHAR* K : {TEXT("whole_game_acceptance"),TEXT("physical_keyboard_or_psvr2_proof"),
            TEXT("prompt_pixel_or_headset_legibility_proof"),TEXT("shore_navigation_or_moor_exit_loop_proof")}) R->SetBoolField(K,false);
        R->SetArrayField(TEXT("events"),Events);R->SetStringField(TEXT("preview_screenshot"),Directory/TEXT("teleport-preview.png"));
        FString Json;auto Writer=TJsonWriterFactory<>::Create(&Json);
        if (!FJsonSerializer::Serialize(R,Writer)||!FFileHelper::SaveStringToFile(Json,*(Directory/TEXT("result.json")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
            Test->AddError(TEXT("Could not save teleport evidence"));
        Test->AddInfo(FString::Printf(TEXT("JOURNEY_TELEPORT_COMPLETE result=%s evidence=%s"),Pass?TEXT("PASS"):TEXT("FAIL"),*Directory));return true;
    }
};
}
DEFINE_LATENT_AUTOMATION_COMMAND_TWO_PARAMETER(FRunJourneyTeleport,FAutomationTestBase*,Test,TSharedRef<FTeleportProbe>,S);
bool FRunJourneyTeleport::Update()
{
    const double Now=FPlatformTime::Seconds(),Since=Now-S->PhaseStart;
    auto Fail=[&](const TCHAR* Reason) { S->Failure=Reason;return S->Finish(Test,false); };
    if (Now-S->Start>60) return Fail(TEXT("Teleport campaign watchdog expired"));
    if (S->Phase==0)
    {
        UWorld* W=nullptr;
        for (const FWorldContext& C : GEngine->GetWorldContexts()) if (C.WorldType==EWorldType::Game&&C.World()&&C.World()->GetNetMode()==NM_Standalone) W=C.World();
        if (!W||!W->HasBegunPlay()||!TeleportFocus(W))
        { if (Since>20)return Fail(TEXT("Actual rendered production window must be foreground and focused"));return false; }
        if (W->GetOutermost()->GetName()!=TeleportMap||!Cast<ASeaplaneJourneyGameMode>(W->GetAuthGameMode())) return Fail(TEXT("Production shore map and JourneyGameMode required"));
        TArray<AVRExplorerCharacter*> Players;int32 Aircraft=0;
        for(TActorIterator<AActor> It(W);It;++It) { if(auto* E=Cast<AVRExplorerCharacter>(*It)) Players.Add(E);if(Cast<ASeaplaneJourneyAircraft>(*It)) ++Aircraft; }
        if(Players.Num()!=1||Aircraft!=1) return Fail(TEXT("One persistent explorer and production aircraft required"));
        auto* E=Players[0];auto* PC=Cast<APlayerController>(E->GetController());
        if(!PC||PC->GetPawn()!=E||!E->Teleport||!E->IsFlatDevelopmentMode()||E->GetJourneyState()!=EExplorerState::Suspended)
            return Fail(TEXT("Explicit flat suspended explorer required"));
        auto* Water=W->GetSubsystem<UWaterSurfaceSubsystem>();auto* Flat=Water?Cast<UFlatWaterProvider>(Water->GetActiveProviderObject()):nullptr;
        if(!Flat||Flat->SeaLevelCm!=0) return Fail(TEXT("Actual active flat sea level must be zero"));
        S->World=W;S->Explorer=E;S->Controller=PC;
        S->Rig={E->HMD.Get(),E->VROrigin.Get(),E->GetCapsuleComponent()};S->InitialHead=E->HMD->GetRelativeTransform();
        S->Record(TEXT("active_flat_water_provider_zero_cm_verified"));
        for(const FKey K : {EKeys::F,EKeys::T,EKeys::Enter,EKeys::Escape})S->Key(K,false);
        S->Next(1,TEXT("public_initial_releases_sent"));return false;
    }
    auto* E=S->Explorer.Get();auto* PC=S->Controller.Get();auto* W=S->World.Get();
    if(!W||!E||!PC||PC->GetPawn()!=E||W->IsPaused()||(S->Phase<19&&!TeleportFocus(W))) return Fail(TEXT("World, possession or actual focus changed"));
    if(S->Rig[0].Get()!=E->HMD||S->Rig[1].Get()!=E->VROrigin||S->Rig[2].Get()!=E->GetCapsuleComponent()) return Fail(TEXT("Persistent rig replaced"));
    auto* T=E->Teleport.Get();
    switch(S->Phase)
    {
    case 1: if(Since>=1) { S->Key(EKeys::F,true);S->Next(2,TEXT("mapped_resume_press")); }break;
    case 2: if(Since>=.25) { S->Key(EKeys::F,false);S->Next(3,TEXT("mapped_resume_release")); }break;
    case 3: if(Since>=.7)
        {
            if(!FootState(E)||!E->GetCharacterMovement()->IsMovingOnGround()||PC->PlayerCameraManager->FadeAmount>.01)
                return Fail(TEXT("Resume did not restore grounded visible on-foot state"));
            S->InitialPosition=E->GetActorLocation();S->Key(EKeys::T,true);S->Next(4,TEXT("mapped_T_aim_press"));
        }break;
    case 4: if(Since>=.6)
        {
            if(!T->HasValidDestination()||T->GetPreviewSegments()<2||T->GetCompletedTransfers()!=0) return Fail(TEXT("Mapped aim did not produce a valid visible shore destination"));
            S->ExpectedDestination=T->GetDestination();
            FScreenshotRequest::RequestScreenshot(S->Directory/TEXT("teleport-preview.png"),false,false);
            S->Next(5,TEXT("valid_actual_arc_and_destination_screenshot_requested"));
        }break;
    case 5: if(Since>=.3)
        {
            auto* A=W->SpawnActor<AActor>();auto* Box=NewObject<UBoxComponent>(A);A->SetRootComponent(Box);A->AddInstanceComponent(Box);
            Box->SetBoxExtent(FVector(40,40,85));Box->SetCollisionProfileName(TEXT("BlockAll"));Box->SetWorldLocation(S->ExpectedDestination);Box->RegisterComponent();
            if(!Box->IsPhysicsStateCreated()) return Fail(TEXT("Test obstruction lacks native collision"));
            S->Obstacle=A;S->Next(6,TEXT("actual_destination_obstruction_inserted"));
        }break;
    case 6: if(Since>=.3) { if(T->HasValidDestination())return Fail(TEXT("Inserted body did not invalidate preview"));S->Key(EKeys::Enter,true);S->Next(7,TEXT("mapped_commit_into_obstruction")); }break;
    case 7: if(Since>=.3)
        {
            if(T->GetCompletedTransfers()!=0||T->IsTransitioning()||FVector::Dist(E->GetActorLocation(),S->InitialPosition)>3) return Fail(TEXT("Blocked commit moved player"));
            S->Key(EKeys::Enter,false);S->Obstacle->Destroy();S->Obstacle.Reset();S->Next(8,TEXT("blocked_commit_refused_control_removed_and_released"));
        }break;
    case 8: if(Since>=.5)
        {
            if(!T->HasValidDestination()||T->GetCompletedTransfers()!=0) return Fail(TEXT("Removed obstruction left invalid destination or deferred commit"));
            S->ExpectedDestination=T->GetDestination();S->Key(EKeys::Enter,true);S->Next(9,TEXT("fresh_mapped_commit_to_clear_surface"));
        }break;
    case 9:
        S->SawFullFade|=PC->PlayerCameraManager->FadeAmount>=.95;
        if(Since>=1)
        {
            if(T->GetCompletedTransfers()!=1||T->IsTransitioning()||!S->SawFullFade||!FootState(E)
                ||!E->GetCharacterMovement()->CurrentFloor.IsWalkableFloor()||FVector::Dist(E->GetActorLocation(),S->ExpectedDestination)>3
                ||!E->HMD->GetRelativeTransform().Equals(S->InitialHead,.001)||PC->PlayerCameraManager->FadeAmount>.01)
                return Fail(TEXT("Mapped transfer failed fade, native floor, position or unchanged tracked pose verification"));
            S->Key(EKeys::Enter,false);S->Next(10,TEXT("actual_transfer_fade_floor_and_tracking_verified"));
        }break;
    case 10: if(Since>=.6) { S->Key(EKeys::Enter,true);S->Next(11,TEXT("repress_confirm_while_aim_physically_held")); }break;
    case 11: if(Since>=.4)
        {
            if(T->GetCompletedTransfers()!=1||T->GetPreviewSegments()!=0||!PC->IsInputKeyDown(EKeys::T)) return Fail(TEXT("Held aim bypassed post-transfer release barrier"));
            S->Key(EKeys::Enter,false);S->Key(EKeys::T,false);S->Next(12,TEXT("held_aim_barrier_verified_actual_release_sent"));
        }break;
    case 12: if(Since>=.7) { S->Key(EKeys::T,true);S->Next(13,TEXT("fresh_aim_after_release")); }break;
    case 13: if(Since>=.4)
        {
            if(T->GetPreviewSegments()<2) return Fail(TEXT("Fresh physical release/press did not rearm preview"));
            S->Key(EKeys::Escape,true);S->Next(14,TEXT("mapped_menu_during_aim"));
        }break;
    case 14: if(Since>=.5)
        {
            if(E->GetJourneyState()!=EExplorerState::Suspended||T->GetPreviewSegments()!=0||T->GetCompletedTransfers()!=1) return Fail(TEXT("Menu failed to cancel aim"));
            S->Key(EKeys::Escape,false);S->Key(EKeys::F,true);S->Next(15,TEXT("mapped_resume_with_aim_still_held"));
        }break;
    case 15: if(Since>=.25) { S->Key(EKeys::F,false);S->Next(16,TEXT("resume_release")); }break;
    case 16: if(Since>=.7)
        {
            if(!FootState(E)||T->GetPreviewSegments()!=0||T->GetCompletedTransfers()!=1) return Fail(TEXT("Held aim bypassed menu/resume release barrier"));
            S->Key(EKeys::T,false);S->Next(17,TEXT("menu_resume_barrier_verified_actual_release"));
        }break;
    case 17: if(Since>=.7) { S->Key(EKeys::T,true);S->Next(18,TEXT("fresh_aim_before_actual_focus_loss")); }break;
    case 18: if(Since>=.4)
        {
            if(T->GetPreviewSegments()<2) return Fail(TEXT("Actual focus control requires a live preview"));
            if(IFileManager::Get().FileSize(*(S->Directory/TEXT("teleport-preview.png")))<1000) return Fail(TEXT("Actual preview screenshot missing"));
            auto Window=W->GetGameViewport()->GetWindow();if(!Window.IsValid())return Fail(TEXT("Owned game window unavailable"));
            S->InitialPosition=E->GetActorLocation();S->Next(19,TEXT("actual_own_window_minimize_requested"));Window->Minimize();
        }break;
    case 19:
        if(Since>5)return Fail(TEXT("Actual focus loss did not suspend explorer"));
        if(!TeleportFocus(W)&&E->GetJourneyState()==EExplorerState::Suspended)
        {S->StopFrame=GFrameCounter;S->Next(20,TEXT("actual_focus_loss_cancelled_teleport"));}break;
    case 20:
        if(TeleportFocus(W)||E->GetJourneyState()!=EExplorerState::Suspended||T->GetPreviewSegments()!=0
            ||T->GetCompletedTransfers()!=1||FVector::Dist(E->GetActorLocation(),S->InitialPosition)>3)
            return Fail(TEXT("Focus-lost teleport state or capsule moved"));
        if(S->StopFrame!=GFrameCounter){S->StopFrame=GFrameCounter;++S->StopFrames;}
        if(Since>=1.5&&S->StopFrames>=3)return S->Finish(Test,true);break;
    default:return Fail(TEXT("Unknown teleport test phase"));
    }
    return false;
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FJourneyClientTeleportTest,"SeaplaneVR.Journey.ClientTeleport",
    EAutomationTestFlags::ClientContext|EAutomationTestFlags::ProductFilter)
bool FJourneyClientTeleportTest::RunTest(const FString&)
{
    auto S=MakeShared<FTeleportProbe>();FString Run,Map;
    if(!FParse::Param(FCommandLine::Get(),TEXT("flat"))||FParse::Param(FCommandLine::Get(),TEXT("NullRHI"))
        ||!FParse::Value(FCommandLine::Get(),TEXT("SeaplaneJourneyFixtureMap="),Map)||Map!=TeleportMap
        ||!FParse::Value(FCommandLine::Get(),TEXT("SeaplaneJourneyRunId="),Run)||Run.IsEmpty()||Run.Len()>80)
    {AddError(TEXT("Rendered flat production map and fresh run ID required"));return false;}
    for(TCHAR C:Run)if(!FChar::IsAlnum(C)&&C!='-'&&C!='_'){AddError(TEXT("Unsafe run ID"));return false;}
    S->Directory=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Automation/JourneyClientTeleport")/Run);
    if(IFileManager::Get().DirectoryExists(*S->Directory)||!IFileManager::Get().MakeDirectory(*S->Directory,true))
    {AddError(TEXT("Preserve prior native teleport evidence"));return false;}
    ADD_LATENT_AUTOMATION_COMMAND(FRunJourneyTeleport(this,S));return true;
}
#endif
