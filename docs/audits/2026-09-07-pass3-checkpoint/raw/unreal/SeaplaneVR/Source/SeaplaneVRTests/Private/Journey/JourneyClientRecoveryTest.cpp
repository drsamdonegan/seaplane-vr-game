#if WITH_DEV_AUTOMATION_TESTS
#include "Journey/RecoveryWorldSubsystem.h"
#include "Journey/VRExplorerCharacter.h"
#include "Journey/SeaplaneJourneyAircraft.h"
#include "Journey/SeaplaneJourneyGameMode.h"
#include "Journey/SeaplaneGangway.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/TargetPoint.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Flight/SeaplaneFlightModelComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformProcess.h"
#include "HAL/PlatformTime.h"
#include "InputKeyEventArgs.h"
#include "Misc/App.h"
#include "Misc/AutomationTest.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "PhysicsEngine/PhysicsConstraintComponent.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "UnrealClient.h"
#include "Water/FlatWaterProvider.h"
#include "Water/WaterSurfaceSubsystem.h"
#include "Widgets/SWindow.h"

namespace
{
const FString RecoveryMap=TEXT("/Game/SeaplaneVR/Maps/L_JourneyRecoveryFixture");
bool RecoveryFocus(UWorld* W)
{
    const auto* C=W?W->GetGameViewport():nullptr;const auto* V=C?C->Viewport:nullptr;
    return FApp::CanEverRender()&&V&&V->HasFocus()&&V->IsForegroundWindow();
}
struct FRecoveryProbe
{
    TWeakObjectPtr<UWorld> World;TWeakObjectPtr<AVRExplorerCharacter> Explorer;
    TWeakObjectPtr<ASeaplaneJourneyAircraft> Plane;TWeakObjectPtr<APlayerController> Controller;
    TWeakObjectPtr<AActor> Obstacle;TArray<TWeakObjectPtr<USceneComponent>> Rig;
    FTransform InitialHead,Berth,Shore;FVector BeforeRefusal;
    int32 ExplorerComponents=0,AircraftComponents=0,Phase=0,StableStopFrames=0;uint32 ExpectedCount=1;
    uint64 GenerationBefore=0,StopFrame=0;bool SawRecoveryFade=false;
    FString Directory,Failure;double Start=FPlatformTime::Seconds(),PhaseStart=Start;
    TArray<TSharedPtr<FJsonValue>> Events;
    void Key(const FKey& K,bool Down)
    {
        if (auto* PC=Controller.Get()) PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,
            Down?IE_Pressed:IE_Released,Down?1.0f:0.0f,-1,INPUTDEVICEID_NONE,false,World->GetGameViewport()->Viewport));
    }
    void Record(const FString& Event)
    {
        const auto R=MakeShared<FJsonObject>();R->SetStringField(TEXT("event"),Event);
        R->SetNumberField(TEXT("phase"),Phase);R->SetNumberField(TEXT("game_frame"),GFrameCounter);
        R->SetNumberField(TEXT("wall_elapsed_s"),FPlatformTime::Seconds()-Start);R->SetBoolField(TEXT("actual_client_focus"),RecoveryFocus(World.Get()));
        if (auto* E=Explorer.Get())
        {
            R->SetStringField(TEXT("capsule"),E->GetActorTransform().ToString());R->SetNumberField(TEXT("state"),int32(E->GetJourneyState()));
            R->SetStringField(TEXT("head_tracking"),E->HMD->GetRelativeTransform().ToString());
            R->SetNumberField(TEXT("fade"),Controller->PlayerCameraManager->FadeAmount);
            R->SetBoolField(TEXT("R_raw_held"),Controller->IsInputKeyDown(EKeys::R));
            auto* Recovery=World->GetSubsystem<URecoveryWorldSubsystem>();
            R->SetNumberField(TEXT("recoveries"),Recovery->GetCompletedRecoveries());R->SetNumberField(TEXT("recovery_phase"),int32(Recovery->GetPhase()));
            R->SetStringField(TEXT("recovery_message"),Recovery->GetMessage());R->SetBoolField(TEXT("needs_confirmation"),Recovery->NeedsConfirmation());
            if (auto* A=Plane.Get())
            {
                const auto& T=A->FlightModel->GetTelemetry();const auto Step=A->FlightModel->GetCompletedPhysicsStep();
                R->SetStringField(TEXT("aircraft"),A->PhysicsBody->GetComponentTransform().ToString());
                R->SetNumberField(TEXT("body_generation"),double(Step.BodyGeneration));R->SetNumberField(TEXT("callback_sequence"),double(Step.CallbackSequence));
                R->SetBoolField(TEXT("completed_valid"),T.bCompletedPhysicsValid);R->SetBoolField(TEXT("controls_ready"),T.bControlsReady);
                R->SetNumberField(TEXT("thrust_n"),T.ThrustN);R->SetNumberField(TEXT("trim"),T.PitchTrim);
                R->SetNumberField(TEXT("speed_mps"),T.VelocityWorldMps.Size());R->SetNumberField(TEXT("angular_radps"),T.AngularVelocityWorldRadps.Size());
                R->SetNumberField(TEXT("pending_retirements"),A->FlightModel->GetPendingPhysicsRetirementCount());
                R->SetBoolField(TEXT("live_berth_constraint"),A->DockFixture->ConstraintInstance.IsValidConstraintInstance()&&!A->DockFixture->IsBroken());
            }
        }
        Events.Add(MakeShared<FJsonValueObject>(R));
    }
    void Next(int32 Value,const TCHAR* Event) { Phase=Value;PhaseStart=FPlatformTime::Seconds();Record(Event); }
    bool Finish(FAutomationTestBase* Test,bool Pass)
    {
        for (const FKey K:{EKeys::F,EKeys::R,EKeys::Escape,EKeys::I,EKeys::Up,EKeys::PageUp}) Key(K,false);
        if (Obstacle.IsValid()) Obstacle->Destroy();
        if (!Failure.IsEmpty()) Test->AddError(Failure);
        Record(Pass?TEXT("PASS_mapped_recovery_obstruction_capsize_three_returns_release_and_actual_focus_hold"):TEXT("FAIL"));
        const auto R=MakeShared<FJsonObject>();R->SetStringField(TEXT("test"),TEXT("SeaplaneVR.Journey.ClientRecovery"));
        R->SetStringField(TEXT("result"),Pass?TEXT("PASS"):TEXT("FAIL"));R->SetStringField(TEXT("failure"),Failure);
        R->SetStringField(TEXT("map"),RecoveryMap);R->SetNumberField(TEXT("pid"),FPlatformProcess::GetCurrentProcessId());
        R->SetNumberField(TEXT("wall_elapsed_s"),FPlatformTime::Seconds()-Start);R->SetArrayField(TEXT("events"),Events);
        R->SetStringField(TEXT("shore_screenshot"),Directory/TEXT("recovered-shore.png"));
        for (const TCHAR* K:{TEXT("whole_game_acceptance"),TEXT("physical_keyboard_or_psvr2_proof"),
            TEXT("prompt_pixel_or_headset_legibility_proof"),TEXT("shore_navigation_or_moor_exit_loop_proof"),
            TEXT("automatic_hazard_detection_proof"),TEXT("focus_restore_proof")}) R->SetBoolField(K,false);
        FString Json;
        if (!FJsonSerializer::Serialize(R,TJsonWriterFactory<>::Create(&Json))||!FFileHelper::SaveStringToFile(Json,
            *(Directory/TEXT("result.json")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)) Test->AddError(TEXT("Recovery evidence could not be saved"));
        Test->AddInfo(FString::Printf(TEXT("JOURNEY_RECOVERY_COMPLETE result=%s evidence=%s"),Pass?TEXT("PASS"):TEXT("FAIL"),*Directory));return true;
    }
};
}
DEFINE_LATENT_AUTOMATION_COMMAND_TWO_PARAMETER(FRunJourneyRecovery,FAutomationTestBase*,Test,TSharedRef<FRecoveryProbe>,S);
bool FRunJourneyRecovery::Update()
{
    const double Now=FPlatformTime::Seconds(),Since=Now-S->PhaseStart;
    auto Fail=[&](const TCHAR* Reason) { S->Failure=Reason;return S->Finish(Test,false); };
    if (Now-S->Start>75) return Fail(TEXT("Recovery campaign watchdog expired"));
    if (!S->Phase)
    {
        UWorld* W=nullptr;
        for (const FWorldContext& C:GEngine->GetWorldContexts()) if(C.WorldType==EWorldType::Game&&C.World()&&C.World()->GetNetMode()==NM_Standalone) W=C.World();
        if(!W||!W->HasBegunPlay()||!RecoveryFocus(W)) { if(Since>20)return Fail(TEXT("Actual rendered recovery window must be foreground and focused"));return false; }
        if(W->GetOutermost()->GetName()!=RecoveryMap||!Cast<ASeaplaneJourneyGameMode>(W->GetAuthGameMode()))return Fail(TEXT("Authored recovery fixture required"));
        int32 Players=0,Aircraft=0,Markers=0;
        for(TActorIterator<AActor> It(W);It;++It)
        {
            if(auto* E=Cast<AVRExplorerCharacter>(*It)){S->Explorer=E;++Players;}
            if(auto* A=Cast<ASeaplaneJourneyAircraft>(*It)){S->Plane=A;++Aircraft;}
            if(It->ActorHasTag(TEXT("seaplane-recovery:shore"))){S->Shore=It->GetActorTransform();++Markers;}
        }
        if(Players!=1||Aircraft!=1||Markers!=1)return Fail(TEXT("One persistent player, aircraft and shore marker required"));
        auto* E=S->Explorer.Get();auto* A=S->Plane.Get();auto* PC=Cast<APlayerController>(E->GetController());
        if(!PC||PC->GetPawn()!=E||!E->IsFlatDevelopmentMode()||E->GetJourneyState()!=EExplorerState::Suspended)
            return Fail(TEXT("Flat suspended persistent rig required"));
        auto* Water=W->GetSubsystem<UWaterSurfaceSubsystem>();auto* Flat=Water?Cast<UFlatWaterProvider>(Water->GetActiveProviderObject()):nullptr;
        if(!Flat||Flat->SeaLevelCm!=0)return Fail(TEXT("Actual zero flat water required"));
        S->World=W;S->Controller=PC;S->InitialHead=E->HMD->GetRelativeTransform();S->Berth=A->PhysicsBody->GetComponentTransform();
        S->Rig={E->HMD.Get(),E->VROrigin.Get(),E->GetCapsuleComponent(),A->PhysicsBody.Get(),A->DockFixture.Get()};
        S->ExplorerComponents=E->GetComponents().Num();S->AircraftComponents=A->GetComponents().Num();
        S->Record(TEXT("active_flat_water_provider_zero_cm_verified"));
        for(const FKey K:{EKeys::F,EKeys::R,EKeys::Escape,EKeys::I,EKeys::Up,EKeys::PageUp})S->Key(K,false);
        S->Next(1,TEXT("initial_raw_releases"));return false;
    }
    auto* W=S->World.Get();auto* E=S->Explorer.Get();auto* A=S->Plane.Get();auto* PC=S->Controller.Get();
    if(!W||!E||!A||!PC||PC->GetPawn()!=E||W->IsPaused()||((S->Phase!=23&&S->Phase!=24)&&!RecoveryFocus(W)))return Fail(TEXT("World, possession or unexpected focus changed"));
    auto* R=W->GetSubsystem<URecoveryWorldSubsystem>();if(!R)return Fail(TEXT("Recovery subsystem missing"));
    if(S->Rig[0].Get()!=E->HMD||S->Rig[1].Get()!=E->VROrigin||S->Rig[2].Get()!=E->GetCapsuleComponent()
        ||S->Rig[3].Get()!=A->PhysicsBody||S->Rig[4].Get()!=A->DockFixture||E->GetComponents().Num()!=S->ExplorerComponents
        ||A->GetComponents().Num()!=S->AircraftComponents)return Fail(TEXT("Recovery duplicated or replaced rig/body/components"));
    if(!E->HMD->GetRelativeTransform().Equals(S->InitialHead,.001))return Fail(TEXT("Tracked relative pose was rewritten"));
    const auto& T=A->FlightModel->GetTelemetry();const auto Step=A->FlightModel->GetCompletedPhysicsStep();
    switch(S->Phase)
    {
    case 1:if(Since>=1){S->Key(EKeys::F,true);S->Next(2,TEXT("mapped_resume"));}break;
    case 2:if(Since>=.25){S->Key(EKeys::F,false);S->Next(3,TEXT("resume_release"));}break;
    case 3:if(Since>=.7){if(E->GetJourneyState()!=EExplorerState::Approaching)return Fail(TEXT("Fixture did not approach actual aircraft"));S->Key(EKeys::F,true);S->Next(4,TEXT("mapped_board"));}break;
    case 4:if(Since>=.3){S->Key(EKeys::F,false);S->Next(5,TEXT("board_release"));}break;
    case 5:if(Since>=1){if(E->GetJourneyState()!=EExplorerState::SeatedCalibrating)return Fail(TEXT("Boarding did not reach calibration"));S->Key(EKeys::F,true);S->Next(6,TEXT("mapped_seated_confirmation"));}break;
    case 6:if(Since>=.25){S->Key(EKeys::F,false);S->Next(7,TEXT("confirmation_release"));}break;
    case 7:if(Since>=.7){if(E->GetJourneyState()!=EExplorerState::Seated||!T.bControlsReady)return Fail(TEXT("Seated controls unavailable"));S->Key(EKeys::I,true);S->Key(EKeys::Up,true);S->Key(EKeys::PageUp,true);S->Next(8,TEXT("mapped_engine_throttle_trim"));}break;
    case 8:if(Since>=1)
        {
            if(!A->InputRouter->IsEngineRunning()||T.ThrustN<=1||T.PitchTrim<=0)return Fail(TEXT("Test did not establish real engine/throttle/trim before reset"));
            for(const FKey K:{EKeys::I,EKeys::Up,EKeys::PageUp})S->Key(K,false);
            S->Key(EKeys::Escape,true);S->Next(9,TEXT("mapped_menu_neutralization"));
        }break;
    case 9:if(Since>=.6)
        {
            S->Key(EKeys::Escape,false);if(E->GetJourneyState()!=EExplorerState::Suspended||PC->PlayerCameraManager->FadeAmount<.999)return Fail(TEXT("Menu did not hold full fade"));
            auto* O=W->SpawnActor<AActor>();auto* B=NewObject<UBoxComponent>(O);O->SetRootComponent(B);O->AddInstanceComponent(B);
            B->SetBoxExtent(FVector(40,40,85));B->SetCollisionProfileName(TEXT("BlockAll"));B->SetWorldLocation(S->Shore.GetLocation());B->RegisterComponent();
            if(!B->IsPhysicsStateCreated())return Fail(TEXT("Recovery obstacle has no real collision"));
            S->Obstacle=O;S->BeforeRefusal=E->GetActorLocation();S->GenerationBefore=Step.BodyGeneration;
            S->Key(EKeys::R,true);S->Next(10,TEXT("mapped_Reset_hold_with_real_shore_obstruction"));
        }break;
    case 10:if(Since>=1.9)
        {
            if(R->GetCompletedRecoveries()!=0||R->IsActiveFor(E)||Step.BodyGeneration!=S->GenerationBefore
                ||FVector::Dist(E->GetActorLocation(),S->BeforeRefusal)>3)return Fail(TEXT("Blocked Reset moved player or recreated physics"));
            S->Key(EKeys::R,false);S->Obstacle->Destroy();S->Obstacle.Reset();S->Next(11,TEXT("blocked_recovery_refused_obstacle_removed_and_Reset_released"));
        }break;
    case 11:if(Since>=.8)
        {
            if(PC->PlayerCameraManager->FadeAmount<.999)return Fail(TEXT("Fault injection requires actual full fade"));
            // Explicit test fault injection only. The user action still owns recovery;
            // this is neither an autopilot nor proof of automatic crash detection.
            A->DockFixture->BreakConstraint();if(!A->DockFixture->IsBroken())return Fail(TEXT("Test fixture could not release real constraint"));
            A->PhysicsBody->SetWorldTransform(FTransform(FRotator(0,30,180),S->Berth.GetLocation()+FVector(10000,0,10000)),false,nullptr,ETeleportType::TeleportPhysics);
            A->PhysicsBody->SetPhysicsLinearVelocity(FVector(500,-200,-100));A->PhysicsBody->SetPhysicsAngularVelocityInRadians(FVector(.3,.4,.5));
            A->PhysicsBody->AddForce(FVector(1e6,2e6,3e6));A->PhysicsBody->AddTorqueInRadians(FVector(1e6,2e6,3e6));
            S->Next(12,TEXT("actual_inverted_distant_moving_body_injected_under_fade"));
        }break;
    case 12:if(Since>=.5)
        {
            if(A->PhysicsBody->GetUpVector().Z>-.5||FVector::Dist(A->PhysicsBody->GetComponentLocation(),S->Berth.GetLocation())<5000)
                return Fail(TEXT("Actual displaced inversion was not established"));
            auto* O=W->SpawnActor<AActor>();auto* B=NewObject<UBoxComponent>(O);O->SetRootComponent(B);O->AddInstanceComponent(B);
            B->SetBoxExtent(FVector(50,50,50));B->SetCollisionProfileName(TEXT("BlockAll"));B->SetWorldLocation(S->Berth.GetLocation());B->RegisterComponent();
            if(!B->IsPhysicsStateCreated())return Fail(TEXT("Berth obstruction has no native collision"));
            S->Obstacle=O;S->GenerationBefore=Step.BodyGeneration;S->Key(EKeys::R,true);
            S->Next(25,TEXT("mapped_Reset_hold_with_actual_berth_obstruction"));
        }break;
    case 13:
        if(R->IsActiveFor(E)&&PC->PlayerCameraManager->FadeAmount>=.999)S->SawRecoveryFade=true;
        if(R->GetPhase()==ESeaplaneRecoveryPhase::Held)return Fail(*R->GetMessage());
        if(Since>6)return Fail(TEXT("Mapped recovery did not complete"));
        if(R->GetCompletedRecoveries()==S->ExpectedCount&&Since>=2.7)
        {
            FString Reason;
            if(!S->SawRecoveryFade||E->GetJourneyState()!=EExplorerState::OnFoot||PC->PlayerCameraManager->FadeAmount>.01
                ||!E->GetCharacterMovement()->CurrentFloor.IsWalkableFloor()||FVector::Dist(E->GetActorLocation(),S->Shore.GetLocation())>3
                ||FVector::Dist(A->PhysicsBody->GetComponentLocation(),S->Berth.GetLocation())>.1
                ||Step.BodyGeneration!=S->GenerationBefore+1||!T.bControlsReady||T.ThrustN!=0||FMath::Abs(T.PitchTrim)>.0001
                ||T.VelocityWorldMps.Size()>=.01||A->FlightModel->GetPendingPhysicsRetirementCount()!=0
                ||!A->DockFixture->ConstraintInstance.IsValidConstraintInstance()||A->DockFixture->IsBroken()
                ||!A->Gangway->IsBoardPoseReady(Reason))return Fail(TEXT("Recovery failed shore, rig, neutral physics, generation, mooring or BOARD checks"));
            S->Record(TEXT("actual_recovery_complete_rig_shore_neutral_generation_and_mooring_verified"));
            S->Key(EKeys::Escape,true);S->Next(14,TEXT("menu_opened_while_Reset_still_physically_held"));
        }break;
    case 14:if(Since>=.3){S->Key(EKeys::Escape,false);S->Next(15,TEXT("menu_release_with_Reset_held"));}break;
    case 15:if(Since>=1.9)
        {
            if(R->GetCompletedRecoveries()!=S->ExpectedCount||R->IsActiveFor(E)||!PC->IsInputKeyDown(EKeys::R))return Fail(TEXT("Held Reset bypassed context/release barrier"));
            S->Key(EKeys::R,false);S->Next(16,TEXT("held_Reset_barrier_verified_raw_release"));
        }break;
    case 16:if(Since>=.8)
        {
            if(S->ExpectedCount<3){++S->ExpectedCount;S->GenerationBefore=Step.BodyGeneration;S->SawRecoveryFade=false;S->Key(EKeys::R,true);S->Next(13,TEXT("fresh_repeat_recovery_hold"));}
            else {S->Key(EKeys::F,true);S->Next(17,TEXT("three_returns_complete_resume_for_capture"));}
        }break;
    case 17:if(Since>=.25){S->Key(EKeys::F,false);S->Next(18,TEXT("capture_resume_release"));}break;
    case 18:if(Since>=.7){if(PC->PlayerCameraManager->FadeAmount>.01)return Fail(TEXT("Recovered shore not visible"));FScreenshotRequest::RequestScreenshot(S->Directory/TEXT("recovered-shore.png"),false,false);S->Next(19,TEXT("native_recovered_shore_screenshot_requested"));}break;
    case 19:if(Since>=.4){S->Key(EKeys::Escape,true);S->Next(20,TEXT("menu_before_focus_interruption_control"));}break;
    case 20:if(Since>=.3){S->Key(EKeys::Escape,false);S->Next(21,TEXT("menu_release_before_focus_control"));}break;
    case 21:if(Since>=.8){S->GenerationBefore=Step.BodyGeneration;S->Key(EKeys::R,true);S->Next(22,TEXT("mapped_Reset_before_actual_focus_loss"));}break;
    case 22:
        if(Since>3)return Fail(TEXT("Focus control never entered recovery fade"));
        if(R->GetPhase()==ESeaplaneRecoveryPhase::FadeOut)
        {
            auto Window=W->GetGameViewport()->GetWindow();if(!Window.IsValid())return Fail(TEXT("Own rendered window unavailable"));
            S->BeforeRefusal=E->GetActorLocation();S->Next(23,TEXT("actual_own_window_minimize_during_recovery_fade"));Window->Minimize();
        }break;
    case 23:
        if(Since>5)return Fail(TEXT("Focus loss did not hold recovery for confirmation"));
        if(!RecoveryFocus(W)&&R->NeedsConfirmation()){S->StopFrame=GFrameCounter;S->Next(24,TEXT("actual_focus_loss_holds_recovery_for_explicit_confirmation"));}break;
    case 24:
        if(RecoveryFocus(W)||!R->NeedsConfirmation()||!R->IsActiveFor(E)||R->GetCompletedRecoveries()!=3
            ||Step.BodyGeneration!=S->GenerationBefore||FVector::Dist(E->GetActorLocation(),S->BeforeRefusal)>3
            ||PC->PlayerCameraManager->FadeAmount<.999||A->InputRouter->IsEngineRunning())return Fail(TEXT("Focus-lost recovery advanced or exposed motion"));
        if(S->StopFrame!=GFrameCounter){S->StopFrame=GFrameCounter;++S->StableStopFrames;}
        if(Since>=1.5&&S->StableStopFrames>=3)
        {
            if(IFileManager::Get().FileSize(*(S->Directory/TEXT("recovered-shore.png")))<1000)return Fail(TEXT("Native shore screenshot missing"));
            return S->Finish(Test,true);
        }break;
    case 25:if(Since>=1.9)
        {
            if(R->GetCompletedRecoveries()!=0||R->IsActiveFor(E)||Step.BodyGeneration!=S->GenerationBefore
                ||FVector::Dist(A->PhysicsBody->GetComponentLocation(),S->Berth.GetLocation())<5000)
                return Fail(TEXT("Real berth obstruction failed to refuse aircraft recovery"));
            S->Key(EKeys::R,false);S->Obstacle->Destroy();S->Obstacle.Reset();
            S->Next(26,TEXT("actual_berth_obstruction_refused_and_removed"));
        }break;
    case 26:if(Since>=.8){S->GenerationBefore=Step.BodyGeneration;S->Key(EKeys::R,true);S->Next(13,TEXT("fresh_mapped_Reset_hold"));}break;
    default:return Fail(TEXT("Unknown recovery phase"));
    }
    return false;
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FJourneyClientRecoveryTest,"SeaplaneVR.Journey.ClientRecovery",
    EAutomationTestFlags::ClientContext|EAutomationTestFlags::ProductFilter)
bool FJourneyClientRecoveryTest::RunTest(const FString&)
{
    auto S=MakeShared<FRecoveryProbe>();FString Run,Map;
    if(!FParse::Param(FCommandLine::Get(),TEXT("flat"))||FParse::Param(FCommandLine::Get(),TEXT("NullRHI"))
        ||!FParse::Value(FCommandLine::Get(),TEXT("SeaplaneJourneyFixtureMap="),Map)||Map!=RecoveryMap
        ||!FParse::Value(FCommandLine::Get(),TEXT("SeaplaneJourneyRunId="),Run)||Run.IsEmpty()||Run.Len()>80)
    {AddError(TEXT("Rendered recovery fixture and fresh run ID required"));return false;}
    for(TCHAR C:Run)if(!FChar::IsAlnum(C)&&C!='-'&&C!='_'){AddError(TEXT("Unsafe run ID"));return false;}
    S->Directory=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Automation/JourneyClientRecovery")/Run);
    if(IFileManager::Get().DirectoryExists(*S->Directory)||!IFileManager::Get().MakeDirectory(*S->Directory,true))
    {AddError(TEXT("Preserve prior native recovery evidence"));return false;}
    ADD_LATENT_AUTOMATION_COMMAND(FRunJourneyRecovery(this,S));return true;
}
#endif
