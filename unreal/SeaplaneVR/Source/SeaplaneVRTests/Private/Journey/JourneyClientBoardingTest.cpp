#if WITH_DEV_AUTOMATION_TESTS

#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "EnhancedInputSubsystems.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Flight/SeaplaneAircraft.h"
#include "Flight/SeaplaneFlightModelComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerStart.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformProcess.h"
#include "HAL/PlatformTime.h"
#include "InputKeyEventArgs.h"
#include "InputMappingContext.h"
#include "Journey/JourneyInputConfig.h"
#include "Journey/JourneyPromptPresentation.h"
#include "Journey/SeaplaneJourneyAircraft.h"
#include "Journey/SeaplaneJourneyGameMode.h"
#include "Journey/VRExplorerCharacter.h"
#include "Misc/App.h"
#include "Misc/AutomationTest.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "MotionControllerComponent.h"
#include "PhysicsEngine/PhysicsConstraintComponent.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "UnrealClient.h"
#include "Water/FlatWaterProvider.h"
#include "Water/WaterSurfaceSubsystem.h"

namespace
{
enum class EBoardingProbe : uint8
{
    Prerequisites, ResumeHeld, ResumeReleased, BoardHeld, BoardReleased,
    ConfirmHeld, ConfirmReleased, PitchHeld, PitchReleased
};

UWorld* JourneyClientWorld()
{
    if (GEngine)
        for (const FWorldContext& Context : GEngine->GetWorldContexts())
            if (Context.WorldType == EWorldType::Game && Context.World()
                && Context.World()->GetNetMode() == NM_Standalone) return Context.World();
    return nullptr;
}

FViewport* JourneyViewport(UWorld* World)
{
    UGameViewportClient* Client = World ? World->GetGameViewport() : nullptr;
    return Client ? Client->Viewport : nullptr;
}

bool HasRealClientFocus(UWorld* World)
{
    const FViewport* Viewport = JourneyViewport(World);
    return FApp::CanEverRender() && Viewport && Viewport->HasFocus() && Viewport->IsForegroundWindow();
}

bool SafeRunId(const FString& Id)
{
    if (Id.IsEmpty() || Id.Len() > 80) return false;
    for (TCHAR C : Id)
        if (!FChar::IsAlnum(C) && C != '-' && C != '_') return false;
    return true;
}

struct FBoardingProbe
{
    TWeakObjectPtr<UWorld> World;
    TWeakObjectPtr<AVRExplorerCharacter> Explorer;
    TWeakObjectPtr<ASeaplaneJourneyAircraft> Aircraft;
    TWeakObjectPtr<APlayerController> Controller;
    TArray<TWeakObjectPtr<USceneComponent>> Rig;
    EBoardingProbe Phase = EBoardingProbe::Prerequisites;
    FString ExpectedMap, Directory, Failure;
    double StartWall = FPlatformTime::Seconds(), PhaseWall = StartWall, FocusReadySince = -1;
    double LastFreshWall = StartWall, LastCompleted = -1;
    uint64 InitialGeneration = 0, SeatedEpoch = 0, LastSequence = 0;
    bool bFHeld = false, bSHeld = false;
    TArray<TSharedPtr<FJsonValue>> Events;

    void Record(const FString& Event)
    {
        const auto Row = MakeShared<FJsonObject>();
        Row->SetStringField(TEXT("event"), Event);
        Row->SetNumberField(TEXT("wall_elapsed_s"), FPlatformTime::Seconds() - StartWall);
        Row->SetNumberField(TEXT("phase"), static_cast<int32>(Phase));
        if (Explorer.IsValid())
        {
            Row->SetNumberField(TEXT("state"), static_cast<int32>(Explorer->GetJourneyState()));
            Row->SetStringField(TEXT("prompt"), Explorer->PromptLayer ? Explorer->PromptLayer->GetPromptText() : TEXT(""));
            Row->SetStringField(TEXT("head_world"), Explorer->HMD->GetComponentTransform().ToHumanReadableString());
        }
        if (Aircraft.IsValid())
        {
            const auto Step = Aircraft->FlightModel->GetCompletedPhysicsStep();
            Row->SetNumberField(TEXT("body_generation"), static_cast<double>(Step.BodyGeneration));
            Row->SetNumberField(TEXT("epoch"), static_cast<double>(Step.Epoch));
            Row->SetNumberField(TEXT("completed_sequence"), static_cast<double>(Step.CallbackSequence));
            Row->SetNumberField(TEXT("completed_s"), Step.SimulationTimeSeconds + Step.DeltaSeconds);
        }
        Events.Add(MakeShared<FJsonValueObject>(Row));
    }

    void Key(const FKey& Key, bool bPressed)
    {
        if (!Controller.IsValid()) return;
        // Simulated keyboard event enters the ordinary PlayerController/Enhanced Input
        // path. This never calls RequestBoard/Confirm/HandleAction or edits input values.
        const bool bHandled = Controller->InputKey(FInputKeyEventArgs::CreateSimulated(
            Key, bPressed ? IE_Pressed : IE_Released, bPressed ? 1.0f : 0.0f,
            -1, INPUTDEVICEID_NONE, false, JourneyViewport(World.Get())));
        if (Key == EKeys::F) bFHeld = bPressed;
        if (Key == EKeys::S) bSHeld = bPressed;
        Record(FString::Printf(TEXT("key=%s event=%s handled=%d"), *Key.ToString(),
            bPressed ? TEXT("pressed") : TEXT("released"), bHandled));
    }

    void Advance(EBoardingProbe Next, const FString& Event)
    {
        Phase = Next; PhaseWall = FPlatformTime::Seconds(); Record(Event);
    }

    bool Finish(FAutomationTestBase* Test, bool bPass)
    {
        if (bFHeld) Key(EKeys::F, false);
        if (bSHeld) Key(EKeys::S, false);
        if (!Failure.IsEmpty()) Test->AddError(Failure);
        const auto Result = MakeShared<FJsonObject>();
        Result->SetStringField(TEXT("test"), TEXT("SeaplaneVR.Journey.ClientBoarding"));
        Result->SetStringField(TEXT("result"), bPass && Failure.IsEmpty() ? TEXT("PASS") : TEXT("FAIL"));
        Result->SetStringField(TEXT("failure"), Failure);
        Result->SetStringField(TEXT("map"), ExpectedMap);
        Result->SetNumberField(TEXT("pid"), FPlatformProcess::GetCurrentProcessId());
        Result->SetNumberField(TEXT("wall_elapsed_s"), FPlatformTime::Seconds() - StartWall);
        Result->SetBoolField(TEXT("whole_game_acceptance"), false);
        Result->SetBoolField(TEXT("physical_keyboard_or_psvr2_proof"), false);
        Result->SetBoolField(TEXT("prompt_pixel_or_headset_legibility_proof"), false);
        Result->SetBoolField(TEXT("shore_navigation_or_moor_exit_loop_proof"), false);
        Result->SetArrayField(TEXT("events"), Events);
        FString Json;
        const TSharedRef<TJsonWriter<>> Writer = TJsonWriterFactory<>::Create(&Json);
        if (!FJsonSerializer::Serialize(Result, Writer)
            || !FFileHelper::SaveStringToFile(Json, *(Directory / TEXT("result.json")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
            Test->AddError(TEXT("could not save client boarding evidence"));
        Test->AddInfo(FString::Printf(TEXT("JOURNEY_CLIENT_COMPLETE result=%s evidence=%s"),
            bPass && Failure.IsEmpty() ? TEXT("PASS") : TEXT("FAIL"), *Directory));
        return true;
    }
};

bool ContextsMatch(const AVRExplorerCharacter* Explorer, bool bFoot, bool bSeated)
{
    const auto* PC = Cast<APlayerController>(Explorer->GetController());
    const auto* LP = PC ? PC->GetLocalPlayer() : nullptr;
    const auto* Sub = LP ? LP->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>() : nullptr;
    if (!Sub || !Explorer->InputConfig) return false;
    for (uint8 I = 0; I < static_cast<uint8>(EJourneyContext::Count); ++I)
    {
        const auto Id = static_cast<EJourneyContext>(I);
        const bool bExpected = Id == EJourneyContext::VRGlobal || (bFoot && Id == EJourneyContext::VROnFoot)
            || (bSeated && (Id == EJourneyContext::VRCockpit || Id == EJourneyContext::DesktopFlight))
            || (!bFoot && !bSeated && Id == EJourneyContext::UI);
        int32 Priority = 0;
        const bool bPresent = Sub->HasMappingContext(Explorer->InputConfig->Context(Id), Priority);
        const int32 ExpectedPriority = Id == EJourneyContext::VRGlobal ? 100 : Id == EJourneyContext::UI ? 200
            : Id == EJourneyContext::DesktopFlight ? 5 : 10;
        if (bPresent != bExpected || (bPresent && Priority != ExpectedPriority)) return false;
    }
    return true;
}

bool InitializeProbe(FBoardingProbe& State)
{
    auto* World = State.World.Get();
    if (!World || World->GetOutermost()->GetName() != State.ExpectedMap
        || !Cast<ASeaplaneJourneyGameMode>(World->GetAuthGameMode()))
    { State.Failure = TEXT("explicit authored fixture map and production JourneyGameMode required"); return false; }
    const auto* Water = World->GetSubsystem<UWaterSurfaceSubsystem>();
    const auto* Flat = Water ? Cast<UFlatWaterProvider>(Water->GetActiveProviderObject()) : nullptr;
    if (!Flat || Flat->SeaLevelCm != 0.0f)
    { State.Failure = TEXT("fixture requires its own actual active flat water provider at zero centimetres"); return false; }
    State.Record(TEXT("active_flat_water_provider_zero_cm_verified"));
    int32 ExplorerCount = 0, AircraftCount = 0, StartCount = 0, ModelCount = 0;
    APlayerStart* Start = nullptr;
    for (TActorIterator<AActor> It(World); It; ++It)
    {
        if (Cast<ASeaplaneAircraft>(*It)) { State.Failure = TEXT("legacy aircraft pawn forbidden in journey fixture"); return false; }
        if (auto* Explorer = Cast<AVRExplorerCharacter>(*It)) { ++ExplorerCount; State.Explorer = Explorer; }
        if (auto* Aircraft = Cast<ASeaplaneJourneyAircraft>(*It)) { ++AircraftCount; State.Aircraft = Aircraft; }
        if (auto* Candidate = Cast<APlayerStart>(*It)) { ++StartCount; Start = Candidate; }
        TArray<USeaplaneFlightModelComponent*> Models; It->GetComponents(Models); ModelCount += Models.Num();
    }
    if (ExplorerCount != 1 || AircraftCount != 1 || ModelCount != 1 || StartCount != 1
        || !Start || !Start->ActorHasTag(TEXT("JourneyClientStart")))
    { State.Failure = TEXT("fixture needs one explorer, independent aircraft, flight model and tagged JourneyClientStart; nothing is spawned by this test"); return false; }
    auto* Explorer = State.Explorer.Get(); auto* Aircraft = State.Aircraft.Get();
    State.Controller = Cast<APlayerController>(Explorer->GetController());
    auto* PC = State.Controller.Get(); FString Reason;
    if (!PC || !PC->IsLocalController() || PC->GetPawn() != Explorer || !PC->PlayerInput || !PC->PlayerCameraManager
        || !Explorer->IsFlatDevelopmentMode() || !Explorer->bEnableDesktopFlightFallback
        || !Explorer->InputConfig || !Explorer->InputConfig->Validate(Reason))
    { State.Failure = TEXT("one possessed flat explorer with canonical 20-action/6-context assets required: ") + Reason; return false; }
    if (!Aircraft->IsSetupReady(Reason) || !Aircraft->CanTransition(Reason))
    { State.Failure = TEXT("authored data/traversal/anchors/fixed berth not ready: ") + Reason; return false; }
    if (FVector::Dist(Explorer->GetActorLocation(), Aircraft->ApproachWorld()) > Explorer->ApproachReachCm
        || FVector::Dist(Start->GetActorLocation(), Aircraft->ApproachWorld()) > Explorer->ApproachReachCm)
    { State.Failure = TEXT("dedicated fixture start must be near the authored approach; no teleport or production shore shortcut is permitted"); return false; }
    TArray<UMotionControllerComponent*> Hands; Explorer->GetComponents(Hands);
    TArray<UCameraComponent*> Cameras; Explorer->GetComponents(Cameras);
    if (Hands.Num() != 4 || Cameras.Num() != 1 || Cameras[0] != Explorer->HMD || !Explorer->VROrigin || !Explorer->SeatFollow
        || !Explorer->PromptLayer || Explorer->PromptLayer->GetAttachParent() != Explorer->HMD
        || !Cast<AJourneyPromptHUD>(PC->GetHUD()))
    { State.Failure = TEXT("native prompt HUD/layer and one persistent HMD/Grip/Aim rig required"); return false; }
    State.Rig = {Explorer->VROrigin.Get(), Explorer->HMD.Get(), Explorer->LeftGrip.Get(), Explorer->RightGrip.Get(), Explorer->LeftAim.Get(), Explorer->RightAim.Get()};
    if (Explorer->GetJourneyState() != EExplorerState::Suspended || !ContextsMatch(Explorer, false, false)
        || !Explorer->PromptLayer->IsDesktopPrompt() || !Explorer->PromptLayer->IsPromptVisible()
        || Explorer->PromptLayer->GetPromptText().IsEmpty() || PC->PlayerCameraManager->FadeAmount < 0.99f)
    { State.Failure = TEXT("fresh client must start suspended with full fade, native prompt message and UI contexts"); return false; }
    int32 FMappings = 0;
    for (const FEnhancedActionKeyMapping& Mapping : Explorer->InputConfig->Context(EJourneyContext::VRGlobal)->GetMappings())
        if (Mapping.Key == EKeys::F && Mapping.Action == Explorer->InputConfig->Action(EJourneyAction::UseRight)) ++FMappings;
    if (FMappings != 1 || PC->IsInputKeyDown(EKeys::F) || PC->IsInputKeyDown(EKeys::S))
    { State.Failure = TEXT("canonical single F->UseRight mapping and initially released F/S keys required"); return false; }
    const auto Step = Aircraft->FlightModel->GetCompletedPhysicsStep();
    State.InitialGeneration = Step.BodyGeneration;
    if (!State.InitialGeneration || !Aircraft->FlightModel->GetTelemetry().bCompletedPhysicsValid)
    { State.Failure = TEXT("fixture has no valid completed aircraft physics publication"); return false; }
    State.Record(TEXT("authored_fixture_and_prompt_logic_ready; pixels_unverified"));
    return true;
}
}

DEFINE_LATENT_AUTOMATION_COMMAND_TWO_PARAMETER(FRunJourneyClientBoarding, FAutomationTestBase*, Test, TSharedRef<FBoardingProbe>, State);
bool FRunJourneyClientBoarding::Update()
{
    const double Now = FPlatformTime::Seconds();
    auto Fail = [&](const FString& Reason) { State->Failure = Reason; return State->Finish(Test, false); };
    if (Now - State->StartWall > 45.0) return Fail(TEXT("bounded client boarding watchdog expired"));
    if (State->Phase == EBoardingProbe::Prerequisites)
    {
        UWorld* World = JourneyClientWorld();
        if (!World || !World->HasBegunPlay() || !HasRealClientFocus(World))
        {
            State->FocusReadySince = -1;
            if (Now - State->StartWall > 20.0) return Fail(TEXT("PREREQUISITE: rendered standalone fixture window must actually be foreground and focused; this test never synthesizes focus"));
            return false;
        }
        if (State->FocusReadySince < 0) State->FocusReadySince = Now;
        if (Now - State->FocusReadySince < 0.75) return false; // Permit the real stable-view/release guards to settle.
        State->World = World;
        if (!InitializeProbe(*State)) return State->Finish(Test, false);
        State->Key(EKeys::F, true);
        State->Advance(EBoardingProbe::ResumeHeld, TEXT("resume_press_hold"));
        return false;
    }
    auto* World = State->World.Get(); auto* Explorer = State->Explorer.Get();
    auto* Aircraft = State->Aircraft.Get(); auto* PC = State->Controller.Get();
    if (!World || World->IsPaused() || !Explorer || !Aircraft || !PC || PC->GetPawn() != Explorer || !HasRealClientFocus(World))
        return Fail(TEXT("world/pawn ownership or actual client focus lost; no retry or focus override"));
    const auto* Water = World->GetSubsystem<UWaterSurfaceSubsystem>();
    const auto* Flat = Water ? Cast<UFlatWaterProvider>(Water->GetActiveProviderObject()) : nullptr;
    if (!Flat || Flat->SeaLevelCm != 0.0f)
        return Fail(TEXT("fixture active flat water provider or sea level changed"));
    const TArray<USceneComponent*> CurrentRig = {Explorer->VROrigin, Explorer->HMD, Explorer->LeftGrip, Explorer->RightGrip, Explorer->LeftAim, Explorer->RightAim};
    for (int32 I = 0; I < CurrentRig.Num(); ++I)
        if (!State->Rig[I].IsValid() || State->Rig[I].Get() != CurrentRig[I]) return Fail(TEXT("persistent rig identity changed"));
    const auto Step = Aircraft->FlightModel->GetCompletedPhysicsStep();
    const auto& Telemetry = Aircraft->FlightModel->GetTelemetry();
    if (!Telemetry.bCompletedPhysicsValid || Step.BodyGeneration != State->InitialGeneration || Step.Faults
        || !Step.bPostIntegrateObserved || !Step.bSceneCompletionObserved
        || Step.ObservedLatestCompletedSequence != Step.CallbackSequence || !Step.CallbackSequence)
        return Fail(TEXT("fixture physics publication lost/recreated/faulted"));
    const double Completed = Step.SimulationTimeSeconds + Step.DeltaSeconds;
    if (!FMath::IsFinite(Completed) || Step.CallbackSequence < State->LastSequence)
        return Fail(TEXT("fixture completed physics clock/sequence regressed"));
    if (Step.CallbackSequence != State->LastSequence)
    {
        if (Completed <= State->LastCompleted) return Fail(TEXT("new fixture callback did not advance completed solver time"));
        State->LastSequence = Step.CallbackSequence; State->LastCompleted = Completed; State->LastFreshWall = Now;
    }
    else if (Now - State->LastFreshWall > 0.5) return Fail(TEXT("fixture stopped publishing fresh completed physics"));
    if (Aircraft->InputRouter->IsEngineRunning() || FMath::Abs(Aircraft->InputRouter->GetThrottle()) > 0.001f
        || !Aircraft->DockFixture->ConstraintInstance.IsValidConstraintInstance() || Aircraft->DockFixture->IsBroken())
        return Fail(TEXT("boarding-only probe must remain engine-off, zero throttle and physically moored"));
    const auto Journey = Explorer->GetJourneyState();
    const double Since = Now - State->PhaseWall;
    switch (State->Phase)
    {
    case EBoardingProbe::ResumeHeld:
        if (Journey != EExplorerState::Suspended && Journey != EExplorerState::OnFoot && Journey != EExplorerState::Approaching)
            return Fail(TEXT("held resume F chained into boarding without a new press"));
        if (Since >= 1.0)
        {
            if (Journey != EExplorerState::Approaching || !ContextsMatch(Explorer, true, false)
                || !Explorer->GetCharacterMovement()->IsMovingOnGround() || !PC->IsInputKeyDown(EKeys::F))
                return Fail(TEXT("mapped F did not resume into supported near-approach state"));
            State->Key(EKeys::F, false); State->Advance(EBoardingProbe::ResumeReleased, TEXT("resume_release"));
        }
        break;
    case EBoardingProbe::ResumeReleased:
        if (Journey != EExplorerState::Approaching) return Fail(TEXT("approach lost while waiting for F release"));
        if (Since >= 0.7)
        {
            if (PC->IsInputKeyDown(EKeys::F)) return Fail(TEXT("F release was not processed"));
            State->Key(EKeys::F, true); State->Advance(EBoardingProbe::BoardHeld, TEXT("board_new_press_hold"));
        }
        break;
    case EBoardingProbe::BoardHeld:
        if (Journey == EExplorerState::Seated) return Fail(TEXT("held boarding F auto-confirmed the seated calibration"));
        if (Since >= 1.0)
        {
            if (Journey != EExplorerState::SeatedCalibrating || !ContextsMatch(Explorer, false, false)
                || !PC->IsInputKeyDown(EKeys::F)
                || !Explorer->PromptLayer->IsPromptVisible() || Explorer->PromptLayer->GetPromptText().IsEmpty()
                || PC->PlayerCameraManager->FadeAmount < 0.99f
                || Explorer->GetCapsuleComponent()->GetCollisionEnabled() != ECollisionEnabled::NoCollision
                || Explorer->GetCharacterMovement()->IsComponentTickEnabled())
                return Fail(TEXT("mapped boarding did not reach faded calibration with disabled foot capsule/movement and native prompt"));
            State->Key(EKeys::F, false); State->Advance(EBoardingProbe::BoardReleased, TEXT("calibration_requires_release"));
        }
        break;
    case EBoardingProbe::BoardReleased:
        if (Journey != EExplorerState::SeatedCalibrating) return Fail(TEXT("seat calibration advanced without a new confirm press"));
        if (Since >= 0.7)
        {
            if (PC->IsInputKeyDown(EKeys::F)) return Fail(TEXT("calibration F release was not processed"));
            State->Key(EKeys::F, true); State->Advance(EBoardingProbe::ConfirmHeld, TEXT("seat_confirm_new_press"));
        }
        break;
    case EBoardingProbe::ConfirmHeld:
        if (Since >= 0.5)
        {
            if (Journey != EExplorerState::Seated) return Fail(TEXT("fresh mapped F did not confirm seated calibration"));
            State->Key(EKeys::F, false); State->Advance(EBoardingProbe::ConfirmReleased, TEXT("seat_confirm_release"));
        }
        break;
    case EBoardingProbe::ConfirmReleased:
        if (Journey != EExplorerState::Seated) return Fail(TEXT("seat ownership/state lost after calibration"));
        if (Since >= 0.8)
        {
            if (!ContextsMatch(Explorer, false, true) || !Telemetry.bControlsReady || PC->PlayerCameraManager->FadeAmount > 0.01f)
                return Fail(TEXT("seated contexts, completed neutral reset or fade release not ready"));
            const FVector Adjust(FMath::Clamp(Explorer->SeatAdjustmentCm.X, -15.0, 15.0),
                FMath::Clamp(Explorer->SeatAdjustmentCm.Y, -10.0, 10.0), FMath::Clamp(Explorer->SeatAdjustmentCm.Z, -15.0, 15.0));
            const FTransform Body = Aircraft->GetCompletedPhysicsWorld();
            const FVector ExpectedEye = Body.TransformPosition(Aircraft->SeatEyeInPhysics.GetLocation() + Adjust);
            const FQuat ExpectedRotation = Body.GetRotation() * Aircraft->SeatEyeInPhysics.GetRotation();
            if (FVector::Dist(ExpectedEye, Explorer->HMD->GetComponentLocation()) > 1.0f
                || FMath::RadiansToDegrees(ExpectedRotation.AngularDistance(Explorer->HMD->GetComponentQuat())) > 0.5f
                || Explorer->GetAttachParentActor())
                return Fail(TEXT("actual unparented persistent camera differs from reviewed completed seat eye by more than1cm/0.5deg"));
            State->SeatedEpoch = Step.Epoch;
            State->Key(EKeys::S, true); State->Advance(EBoardingProbe::PitchHeld, TEXT("mapped_seated_S_pitch_probe_engine_off"));
        }
        break;
    case EBoardingProbe::PitchHeld:
        if (Journey != EExplorerState::Seated || Step.Epoch != State->SeatedEpoch) return Fail(TEXT("seated control epoch changed"));
        if (Since >= 0.25)
        {
            if (Aircraft->InputRouter->GetPitch() < 0.5f) return Fail(TEXT("mapped seated S did not reach sole aircraft control router"));
            State->Key(EKeys::S, false); State->Advance(EBoardingProbe::PitchReleased, TEXT("mapped_pitch_release"));
        }
        break;
    case EBoardingProbe::PitchReleased:
        if (Since >= 0.25)
        {
            if (Journey != EExplorerState::Seated || Step.Epoch != State->SeatedEpoch
                || FMath::Abs(Aircraft->InputRouter->GetPitch()) > 0.001f || PC->IsInputKeyDown(EKeys::S))
                return Fail(TEXT("mapped seated pitch did not return to neutral on key release"));
            State->Record(TEXT("PASS_authored_fixture_mapped_boarding_calibration_and_neutral_control_release"));
            return State->Finish(Test, true);
        }
        break;
    default: return Fail(TEXT("invalid boarding probe phase"));
    }
    return false;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FJourneyClientBoardingTest, "SeaplaneVR.Journey.ClientBoarding",
    EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)
bool FJourneyClientBoardingTest::RunTest(const FString&)
{
    const auto State = MakeShared<FBoardingProbe>();
    FString RunId;
    if (!FParse::Param(FCommandLine::Get(), TEXT("flat")) || FParse::Param(FCommandLine::Get(), TEXT("NullRHI"))
        || !FParse::Value(FCommandLine::Get(), TEXT("SeaplaneJourneyFixtureMap="), State->ExpectedMap)
        || !State->ExpectedMap.StartsWith(TEXT("/Game/"))
        || !FParse::Value(FCommandLine::Get(), TEXT("SeaplaneJourneyRunId="), RunId) || !SafeRunId(RunId))
    { AddError(TEXT("requires explicit -flat rendered client, fixture package path and new safe journey run ID")); return false; }
    State->Directory = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("Automation/JourneyClientBoarding") / RunId);
    if (IFileManager::Get().DirectoryExists(*State->Directory) || !IFileManager::Get().MakeDirectory(*State->Directory, true))
    { AddError(TEXT("journey client needs a new writable evidence directory")); return false; }
    ADD_LATENT_AUTOMATION_COMMAND(FRunJourneyClientBoarding(this, State));
    return true;
}

#endif
