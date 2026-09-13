#include "Journey/SeaplaneJourneyBootObserver.h"
#include "Journey/SeaplaneIslandLayout.h"

#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "UObject/UObjectIterator.h"
#include "EnhancedPlayerInput.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Flight/SeaplaneAircraft.h"
#include "Flight/SeaplaneFlightModelComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerStart.h"
#include "GameFramework/WorldSettings.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformProcess.h"
#include "HAL/PlatformProperties.h"
#include "HAL/PlatformTime.h"
#include "ImageUtils.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "InputTriggers.h"
#include "Journey/JourneyInputConfig.h"
#include "Journey/JourneyPromptPresentation.h"
#include "Journey/SeaplaneJourneyAircraft.h"
#include "Journey/SeaplaneJourneyGameMode.h"
#include "Journey/VRExplorerCharacter.h"
#include "Misc/App.h"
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

DEFINE_LOG_CATEGORY_STATIC(LogJourneyBootObserver, Log, All);

namespace
{
constexpr const TCHAR* ExpectedMap = TEXT("/Game/SeaplaneVR/Maps/L_IslandJourney_V1");
constexpr const TCHAR* ExpectedMode = TEXT("/Script/SeaplaneVR.SeaplaneJourneyGameMode");
constexpr const TCHAR* InputRoot = TEXT("/Game/SeaplaneVR/Input/Journey/");

// Frozen serialized mapping contract from scripts/game/journey_input_profile.py.
// Includes ordered modifiers; a count of 57 alone is insufficient evidence.
#include "Journey/SeaplaneJourneyBootMappings.h"

bool SafeId(const FString& Value)
{
    if (Value.IsEmpty() || Value.Len() > 80) return false;
    for (TCHAR C : Value)
        if (!((C >= 'a' && C <= 'z') || (C >= 'A' && C <= 'Z')
            || (C >= '0' && C <= '9') || C == '-' || C == '_')) return false;
    return true;
}
bool HashId(const FString& Value)
{
    if (Value.Len() != 64) return false;
    for (TCHAR C : Value) if (!FChar::IsHexDigit(C)) return false;
    return true;
}
FString AssetPath(const TCHAR* Name) { return FString(InputRoot) + Name + TEXT(".") + Name; }
TArray<TSharedPtr<FJsonValue>> JsonVector(const FVector& V)
{
    return {MakeShared<FJsonValueNumber>(V.X), MakeShared<FJsonValueNumber>(V.Y), MakeShared<FJsonValueNumber>(V.Z)};
}
TArray<TSharedPtr<FJsonValue>> JsonQuat(const FQuat& Q)
{
    return {MakeShared<FJsonValueNumber>(Q.X), MakeShared<FJsonValueNumber>(Q.Y),
        MakeShared<FJsonValueNumber>(Q.Z), MakeShared<FJsonValueNumber>(Q.W)};
}

FString ModifierName(const UInputModifier* Modifier)
{
    if (const auto* M = Cast<UInputModifierNegate>(Modifier))
    {
        if (M->bX && M->bY && M->bZ) return TEXT("negate");
        if (!M->bX && M->bY && !M->bZ) return TEXT("negate_y");
    }
    if (const auto* M = Cast<UInputModifierSwizzleAxis>(Modifier))
        if (M->Order == EInputAxisSwizzle::YXZ) return TEXT("swizzle_y");
    if (const auto* M = Cast<UInputModifierDeadZone>(Modifier))
        if (M->Type == EDeadZoneType::Radial && FMath::IsNearlyEqual(M->LowerThreshold, .18f, 1e-6f)
            && FMath::IsNearlyEqual(M->UpperThreshold, 1.f, 1e-6f)) return TEXT("deadzone");
    return TEXT("INVALID");
}

bool InspectInput(const AVRExplorerCharacter* Explorer, FJsonObject& Out)
{
    const UJourneyInputConfig* Config = Explorer ? Explorer->InputConfig.Get() : nullptr;
    FString Reason;
    bool bGood = Config && Config->GetPathName() == AssetPath(TEXT("DA_JourneyInput")) && Config->Validate(Reason);
    Out.SetStringField(TEXT("input_config"), GetPathNameSafe(Config));
    Out.SetStringField(TEXT("input_validation_reason"), Reason);
    TArray<FString> Actual, Expected;
    TArray<TSharedPtr<FJsonValue>> ActionRows, ContextRows, MappingRows;
    if (Config)
    {
        for (uint8 I = 0; I < static_cast<uint8>(EJourneyAction::Count); ++I)
        {
            const auto Id = static_cast<EJourneyAction>(I);
            const UInputAction* Action = Config->Action(Id);
            const bool bCumulative = Id == EJourneyAction::Move || Id == EJourneyAction::FlightPitchRoll
                || Id == EJourneyAction::FlightYaw || Id == EJourneyAction::Throttle;
            const auto Row = MakeShared<FJsonObject>();
            Row->SetStringField(TEXT("path"), GetPathNameSafe(Action));
            Row->SetNumberField(TEXT("value_type"), Action ? static_cast<int32>(Action->ValueType) : -1);
            ActionRows.Add(MakeShared<FJsonValueObject>(Row));
            if (!Action) { bGood = false; continue; }
            bGood &= Action->GetPathName() == AssetPath(UJourneyInputConfig::ActionName(Id))
                && Action->Modifiers.IsEmpty() && Action->AccumulationBehavior == (bCumulative
                    ? EInputActionAccumulationBehavior::Cumulative : EInputActionAccumulationBehavior::TakeHighestAbsoluteValue);
            if (Id == EJourneyAction::Reset)
            {
                const auto* Hold = Action->Triggers.Num() == 1 ? Cast<UInputTriggerHold>(Action->Triggers[0]) : nullptr;
                bGood &= Hold && FMath::IsNearlyEqual(Hold->HoldTimeThreshold, 1.5f, 1e-6f) && Hold->bIsOneShot;
            }
            else bGood &= Action->Triggers.IsEmpty();
        }
        for (uint8 I = 0; I < static_cast<uint8>(EJourneyContext::Count); ++I)
        {
            const auto Id = static_cast<EJourneyContext>(I);
            const UInputMappingContext* Context = Config->Context(Id);
            ContextRows.Add(MakeShared<FJsonValueString>(GetPathNameSafe(Context)));
            if (!Context) { bGood = false; continue; }
            bGood &= Context->GetPathName() == AssetPath(UJourneyInputConfig::ContextName(Id));
            for (const FEnhancedActionKeyMapping& Mapping : Context->GetMappings())
            {
                TArray<FString> Modifiers;
                for (const UInputModifier* Modifier : Mapping.Modifiers) Modifiers.Add(ModifierName(Modifier));
                bGood &= Mapping.Action && Mapping.Key.IsValid() && Mapping.Triggers.IsEmpty()
                    && Mapping.Action->GetPathName() == AssetPath(*GetNameSafe(Mapping.Action));
                const FString Signature = FString::Printf(TEXT("%d|%s|%s|%s"), I,
                    *GetNameSafe(Mapping.Action), *Mapping.Key.ToString(), *FString::Join(Modifiers, TEXT(",")));
                Actual.Add(Signature);
                MappingRows.Add(MakeShared<FJsonValueString>(Signature));
            }
        }
    }
    for (const TCHAR* Row : ExpectedMappings) Expected.Add(Row);
    Actual.Sort(); Expected.Sort();
    bGood &= Actual == Expected;
    Out.SetNumberField(TEXT("action_count"), Config ? Config->Actions.Num() : 0);
    Out.SetNumberField(TEXT("context_count"), Config ? Config->Contexts.Num() : 0);
    Out.SetNumberField(TEXT("mapping_count"), Actual.Num());
    Out.SetArrayField(TEXT("actions"), ActionRows); Out.SetArrayField(TEXT("contexts"), ContextRows);
    Out.SetArrayField(TEXT("mappings"), MappingRows);
    return bGood;
}
}

bool USeaplaneJourneyBootObserver::ShouldCreateSubsystem(UObject* Outer) const
{
#if UE_BUILD_DEVELOPMENT
    return Super::ShouldCreateSubsystem(Outer) && FParse::Param(FCommandLine::Get(), TEXT("SeaplaneJourneyBootObserver"));
#else
    return false;
#endif
}

void USeaplaneJourneyBootObserver::Initialize(FSubsystemCollectionBase& Collection)
{
    Super::Initialize(Collection);
    StartedAt = FPlatformTime::Seconds();
    Checks = MakeShared<FJsonObject>(); Observations = MakeShared<FJsonObject>();
    const TCHAR* Cmd = FCommandLine::Get();
    FParse::Value(Cmd, TEXT("SeaplaneJourneyBootRunId="), RunId);
    FParse::Value(Cmd, TEXT("SeaplaneJourneyBootOutput="), Directory);
    FParse::Value(Cmd, TEXT("SeaplaneJourneyBootInputHash="), InputHash);
    if (!SafeId(RunId) || !HashId(InputHash) || Directory.IsEmpty() || FPaths::IsRelative(Directory))
    { Finish(false, TEXT("invalid run ID, host hash or absolute output directory")); return; }
    Directory = FPaths::ConvertRelativePathToFull(Directory);
    FPaths::NormalizeDirectoryName(Directory);
    if (!FPaths::CollapseRelativeDirectories(Directory) || IFileManager::Get().DirectoryExists(*Directory)
        || IFileManager::Get().FileExists(*Directory) || !IFileManager::Get().MakeDirectory(*Directory, true))
    { Finish(false, TEXT("output must be a new writable directory; existing evidence is never overwritten")); return; }
    bDirectoryOwned = true;
    ScreenshotPath = Directory / TEXT("shore-startup.png");
    TArray<FString> Tokens, Switches;
    FCommandLine::Parse(Cmd, Tokens, Switches);
    // UE5.8 Parse adds switches to BOTH arrays; a positional map adds a token only.
    bool bNoOverrides = Tokens.Num() == Switches.Num();
    for (const TCHAR* Prefix : {TEXT("game="), TEXT("map="), TEXT("ExecCmds="), TEXT("Automation"),
        TEXT("SeaplaneNullConfig="), TEXT("SeaplaneJourneyRunId="), TEXT("SeaplaneChaosJourneyRunId=")})
        for (const FString& Switch : Switches) bNoOverrides &= !Switch.StartsWith(Prefix, ESearchCase::IgnoreCase);
    for (const TCHAR* Flag : {TEXT("NullRHI"), TEXT("AutoFly"), TEXT("SeaplaneLegacyImmediatePhysics"),
        TEXT("SeaplaneDiagnosticPilot"), TEXT("SeaplaneWaveV1")}) bNoOverrides &= !FParse::Param(Cmd, Flag);
    Checks->SetBoolField(TEXT("no_map_or_diagnostic_override"), bNoOverrides);
    Checks->SetBoolField(TEXT("development_cooked_standalone_process"),
        !GIsEditor && !IsRunningCommandlet() && FPlatformProperties::RequiresCookedData() && !FApp::IsUnattended());
    Checks->SetBoolField(TEXT("explicit_rendered_flat_mode"), FParse::Param(Cmd, TEXT("flat"))
        && FParse::Param(Cmd, TEXT("NoHMD")) && FApp::CanEverRender());
    if (!bNoOverrides || !Checks->GetBoolField(TEXT("development_cooked_standalone_process"))
        || !Checks->GetBoolField(TEXT("explicit_rendered_flat_mode")))
    { Finish(false, TEXT("requires rendered Development cooked default boot with flat/NoHMD and no automation/map override")); return; }
    TickerHandle = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &ThisClass::TickObserver));
}

bool USeaplaneJourneyBootObserver::Observe()
{
    check(IsInGameThread());
    UWorld* World = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
    auto Check = [this](const TCHAR* Name, bool bValue) { Checks->SetBoolField(Name, bValue); return bValue; };
    if (!Check(TEXT("standalone_game_world"), World && World->WorldType == EWorldType::Game
        && World->HasBegunPlay() && World->GetNetMode() == NM_Standalone)) { ResetPhysicsObservations(); return false; }
    Observations->SetStringField(TEXT("map"), World->GetPackage()->GetName());
    Observations->SetStringField(TEXT("game_mode"), World->GetAuthGameMode() ? World->GetAuthGameMode()->GetClass()->GetPathName() : TEXT(""));
    Check(TEXT("actual_production_map_and_mode"), World->GetPackage()->GetName() == ExpectedMap
        && World->GetAuthGameMode() && World->GetAuthGameMode()->GetClass() == ASeaplaneJourneyGameMode::StaticClass());
    Check(TEXT("world_to_meters_100"), FMath::IsNearlyEqual(World->GetWorldSettings()->WorldToMeters, 100.f));
    AVRExplorerCharacter* Explorer = nullptr; ASeaplaneJourneyAircraft* Aircraft = nullptr;
    APlayerStart* Start = nullptr;
    int32 Explorers = 0, AircraftCount = 0, Legacy = 0, Pawns = 0, FlightModels = 0, Cameras = 0, Hands = 0, Starts = 0;
    for (TActorIterator<AActor> It(World); It; ++It)
    {
        if (auto* E = Cast<AVRExplorerCharacter>(*It)) { Explorer = E; ++Explorers; }
        if (auto* A = Cast<ASeaplaneJourneyAircraft>(*It)) { Aircraft = A; ++AircraftCount; }
        if (auto* S = Cast<APlayerStart>(*It)) Start = S;
        Legacy += It->IsA<ASeaplaneAircraft>(); Pawns += It->IsA<APawn>(); Starts += It->IsA<APlayerStart>();
        TInlineComponentArray<USeaplaneFlightModelComponent*> Models(*It); FlightModels += Models.Num();
        // Saved cinematic cameras are not player rigs. Count pawn cameras while
        // separately requiring that this controller views the one explorer.
        TInlineComponentArray<UCameraComponent*> ViewComponents(*It);
        if (It->IsA<APawn>()) Cameras += ViewComponents.Num();
        TInlineComponentArray<UMotionControllerComponent*> HandComponents(*It); Hands += HandComponents.Num();
    }
    APlayerController* PC = World->GetFirstPlayerController();
    bool bRig = Explorer && Explorer->VROrigin && Explorer->VROrigin->IsRegistered() && Explorer->HMD
        && Explorer->HMD->GetAttachParent() == Explorer->VROrigin && Explorer->HMD->GetOwner() == Explorer;
    if (Explorer)
        for (const auto* Hand : {Explorer->LeftGrip.Get(), Explorer->RightGrip.Get(), Explorer->LeftAim.Get(), Explorer->RightAim.Get()})
            bRig &= Hand && Hand->IsRegistered() && Hand->GetOwner() == Explorer
                && Hand->GetAttachParent() == Explorer->VROrigin && !Hand->IsComponentTickEnabled();
    const bool bScene = Check(TEXT("one_possessed_explorer_independent_aircraft_rig"), Explorers == 1 && AircraftCount == 1
        && Legacy == 0 && Pawns == 1 && FlightModels == 1 && Cameras == 1 && Hands == 4 && Starts == 1
        && World->GetNumPlayerControllers() == 1 && PC && PC->IsLocalController() && PC->GetPawn() == Explorer
        && PC->GetViewTarget() == Explorer && bRig && Explorer->HMD->IsActive());
    Observations->SetNumberField(TEXT("explorers"), Explorers); Observations->SetNumberField(TEXT("aircraft"), AircraftCount);
    Observations->SetNumberField(TEXT("pawns"), Pawns); Observations->SetNumberField(TEXT("flight_models"), FlightModels);
    Observations->SetNumberField(TEXT("cameras"), Cameras); Observations->SetNumberField(TEXT("motion_controllers"), Hands);
    Observations->SetNumberField(TEXT("player_starts"), Starts);
    if (!bScene) { ResetPhysicsObservations(); return false; }
    // Pinned production source-plan.json shore_spawn, after the explicit-yaw repair.
    // The independent axes also reject the previously observed pitch/yaw constructor mixup.
    const FVector Shore(7965.000152587891 + SeaplaneIslandLayout::BerthTranslationXcm, -19000.0, SeaplaneIslandLayout::ShoreSpawnZcm);
    const FTransform StartPose = Start->GetActorTransform();
    const FQuat ShoreRotation(FVector::UpVector, HALF_PI);
    Check(TEXT("authored_production_shore_start"), StartPose.GetLocation().Equals(Shore, .02)
        && StartPose.GetRotation().Equals(ShoreRotation, 1e-6)
        && StartPose.GetScale3D().Equals(FVector::OneVector, 1e-6)
        && StartPose.GetUnitAxis(EAxis::X).Equals(FVector(0, 1, 0), 1e-6)
        && StartPose.GetUnitAxis(EAxis::Y).Equals(FVector(-1, 0, 0), 1e-6)
        && StartPose.GetUnitAxis(EAxis::Z).Equals(FVector::UpVector, 1e-6)
        // Native Character floor adjustment can move the capsule a few cm; the
        // separate FindFloor/penetration query, not this distance, proves support.
        && FVector::Dist(Explorer->GetActorLocation(), Shore) < 5);
    Observations->SetArrayField(TEXT("shore_start_location_cm"), JsonVector(StartPose.GetLocation()));
    Observations->SetArrayField(TEXT("shore_start_rotation_xyzw"), JsonQuat(StartPose.GetRotation()));
    Observations->SetArrayField(TEXT("shore_start_forward"), JsonVector(StartPose.GetUnitAxis(EAxis::X)));
    Observations->SetArrayField(TEXT("shore_start_right"), JsonVector(StartPose.GetUnitAxis(EAxis::Y)));
    Observations->SetArrayField(TEXT("shore_start_up"), JsonVector(StartPose.GetUnitAxis(EAxis::Z)));
    Observations->SetStringField(TEXT("explorer"), Explorer->GetPathName());
    Observations->SetStringField(TEXT("aircraft_actor"), Aircraft->GetPathName());
    FString SetupReason;
    Check(TEXT("aircraft_setup_and_mooring"), Aircraft->IsSetupReady(SetupReason) && Aircraft->DockFixture
        && Aircraft->DockFixture->ConstraintInstance.IsValidConstraintInstance() && !Aircraft->DockFixture->IsBroken());
    Observations->SetStringField(TEXT("aircraft_setup_reason"), SetupReason);
    FViewport* Viewport = World->GetGameViewport() ? World->GetGameViewport()->Viewport : nullptr;
    Observations->SetBoolField(TEXT("viewport_has_focus"), Viewport && Viewport->HasFocus());
    Observations->SetBoolField(TEXT("viewport_foreground"), Viewport && Viewport->IsForegroundWindow());
    Observations->SetNumberField(TEXT("viewport_width"), Viewport ? Viewport->GetSizeXY().X : 0);
    Observations->SetNumberField(TEXT("viewport_height"), Viewport ? Viewport->GetSizeXY().Y : 0);
    Check(TEXT("real_focused_1280x720_viewport"), Viewport && Viewport->HasFocus() && Viewport->IsForegroundWindow()
        && Viewport->GetSizeXY() == FIntPoint(1280, 720));
    const auto* Move = Explorer->GetCharacterMovement();
    const auto* Capsule = Explorer->GetCapsuleComponent();
    FFindFloorResult Floor;
    if (Move) Move->FindFloor(Explorer->GetActorLocation(), Floor, false);
    FCollisionQueryParams Query(SCENE_QUERY_STAT(JourneyPackagedBoot), false, Explorer);
    const bool bOverlap = !Capsule || World->OverlapBlockingTestByChannel(Explorer->GetActorLocation(), Explorer->GetActorQuat(),
        ECC_Pawn, FCollisionShape::MakeCapsule(Capsule->GetScaledCapsuleRadius(), Capsule->GetScaledCapsuleHalfHeight()), Query);
    Check(TEXT("native_supported_nonpenetrating_capsule"), !bOverlap && Floor.IsWalkableFloor()
        && Floor.bBlockingHit && !Floor.HitResult.bStartPenetrating
        && FMath::IsNearlyEqual(Capsule->GetScaledCapsuleRadius(), 30.f)
        && FMath::IsNearlyEqual(Capsule->GetScaledCapsuleHalfHeight(), 88.f));
    Observations->SetStringField(TEXT("capsule_location_cm"), Explorer->GetActorLocation().ToString());
    Observations->SetStringField(TEXT("floor_component"), GetPathNameSafe(Floor.HitResult.GetComponent()));
    Observations->SetArrayField(TEXT("floor_impact_normal"), JsonVector(Floor.HitResult.ImpactNormal));
    Observations->SetNumberField(TEXT("walkable_floor_z"), Move ? Move->GetWalkableFloorZ() : -1);
    Observations->SetNumberField(TEXT("floor_distance_cm"), Floor.FloorDist);
    Observations->SetBoolField(TEXT("capsule_overlap"), bOverlap);
    Observations->SetNumberField(TEXT("movement_mode"), Move ? static_cast<int32>(Move->MovementMode) : -1);
    Observations->SetBoolField(TEXT("movement_tick_enabled"), Move && Move->IsComponentTickEnabled());
    Observations->SetNumberField(TEXT("journey_state"), static_cast<int32>(Explorer->GetJourneyState()));
    Check(TEXT("suspended_startup_full_fade"), Explorer->IsFlatDevelopmentMode()
        && Explorer->GetJourneyState() == EExplorerState::Suspended && Move && Move->MovementMode == MOVE_None
        && !Move->IsComponentTickEnabled() && PC->PlayerCameraManager && PC->PlayerCameraManager->bEnableFading
        && PC->PlayerCameraManager->FadeAmount >= .99f);
    const auto* Prompt = Explorer->PromptLayer.Get();
    Check(TEXT("native_desktop_prompt"), Prompt && Prompt->IsDesktopPrompt() && Prompt->IsPromptVisible()
        && !Prompt->GetPromptText().IsEmpty() && PC->GetHUD() && PC->GetHUD()->IsA<AJourneyPromptHUD>() && PC->GetHUD()->bShowHUD);
    Observations->SetStringField(TEXT("prompt_text"), Prompt ? Prompt->GetPromptText() : TEXT(""));
    Observations->SetNumberField(TEXT("fade_amount"), PC->PlayerCameraManager ? PC->PlayerCameraManager->FadeAmount : -1);
    Check(TEXT("exact_20_actions_6_contexts_63_mappings"), InspectInput(Explorer, *Observations));
    const auto* Input = Cast<UEnhancedPlayerInput>(PC->PlayerInput);
    const auto* InputSubsystem = PC->GetLocalPlayer()
        ? ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer()) : nullptr;
    bool bContexts = Input && InputSubsystem && InputSubsystem->GetPlayerInput() == Input
        && Explorer->InputConfig && Cast<UEnhancedInputComponent>(Explorer->InputComponent);
    TArray<TSharedPtr<FJsonValue>> ActiveRows;
    if (bContexts)
    {
        // Applied contexts are live UObjects. Query each through the public subsystem
        // API; the raw UEnhancedPlayerInput context map is protected in UE5.8.
        for (TObjectIterator<UInputMappingContext> It; It; ++It)
        {
            int32 Priority = -1;
            if (!InputSubsystem->HasMappingContext(*It, Priority)) continue;
            const auto Row = MakeShared<FJsonObject>(); Row->SetStringField(TEXT("path"), It->GetPathName());
            Row->SetNumberField(TEXT("priority"), Priority); ActiveRows.Add(MakeShared<FJsonValueObject>(Row));
            bContexts &= (*It == Explorer->InputConfig->Context(EJourneyContext::VRGlobal) && Priority == 100)
                || (*It == Explorer->InputConfig->Context(EJourneyContext::UI) && Priority == 200);
        }
        bContexts &= ActiveRows.Num() == 2;
    }
    Observations->SetArrayField(TEXT("active_contexts"), ActiveRows);
    Check(TEXT("only_global100_ui200_active"), bContexts);
    const auto* Water = World->GetSubsystem<UWaterSurfaceSubsystem>();
    const auto* Flat = Water ? Cast<UFlatWaterProvider>(Water->GetActiveProviderObject()) : nullptr;
    Check(TEXT("active_flat_water_zero"), Flat && FMath::IsNearlyZero(Flat->SeaLevelCm, 1e-6f));
    Observations->SetStringField(TEXT("water_provider"), Flat ? Flat->GetPathName() : TEXT(""));
    Observations->SetStringField(TEXT("water_provider_class"), Flat ? Flat->GetClass()->GetPathName() : TEXT(""));
    Observations->SetNumberField(TEXT("sea_level_cm"), Flat ? Flat->SeaLevelCm : -1);
    const auto* Router = Aircraft->InputRouter.Get();
    Check(TEXT("engine_off_neutral_router"), Router && !Router->IsEngineRunning() && Router->GetThrottle() == 0
        && Router->GetPitch() == 0 && Router->GetRoll() == 0 && Router->GetYaw() == 0);
    if (Router)
    {
        Observations->SetBoolField(TEXT("engine_running"), Router->IsEngineRunning());
        Observations->SetNumberField(TEXT("throttle"), Router->GetThrottle());
        Observations->SetNumberField(TEXT("pitch_input"), Router->GetPitch());
        Observations->SetNumberField(TEXT("roll_input"), Router->GetRoll());
        Observations->SetNumberField(TEXT("yaw_input"), Router->GetYaw());
    }
    const auto* Model = Aircraft->FlightModel.Get();
    bool bPhysics = false;
    if (Model)
    {
        const auto Step = Model->GetCompletedPhysicsStep();
        const auto& Telemetry = Model->GetTelemetry();
        bPhysics = !Model->IsLegacyImmediateDiagnostic() && Step.BodyGeneration && Step.Epoch && Step.CallbackSequence
            && Step.bPostIntegrateObserved && Step.bSceneCompletionObserved && Step.Faults == 0
            && Step.ObservedLatestCompletedSequence == Step.CallbackSequence && FMath::IsFinite(Step.SimulationTimeSeconds)
            && FMath::IsFinite(Step.DeltaSeconds) && Step.DeltaSeconds > 0 && Telemetry.bCompletedPhysicsValid
            && !Telemetry.bSawNonFinite && Telemetry.ThrustN == 0 && !Telemetry.CompletedBodyWorld.ContainsNaN()
            && !Telemetry.VelocityWorldMps.ContainsNaN() && !Telemetry.AngularVelocityWorldRadps.ContainsNaN()
            && FMath::IsNearlyEqual(Telemetry.CompletedSimulationTimeSeconds, Step.SimulationTimeSeconds + Step.DeltaSeconds, 1e-6);
        Observations->SetStringField(TEXT("physics_body_generation"), LexToString(Step.BodyGeneration));
        Observations->SetStringField(TEXT("physics_epoch"), LexToString(Step.Epoch));
        Observations->SetStringField(TEXT("physics_sequence"), LexToString(Step.CallbackSequence));
        Observations->SetNumberField(TEXT("physics_completed_seconds"), Step.SimulationTimeSeconds + Step.DeltaSeconds);
        Observations->SetNumberField(TEXT("physics_faults"), Step.Faults);
        Observations->SetBoolField(TEXT("physics_sleeping"), Telemetry.bSleeping);
        const double Completed = Step.SimulationTimeSeconds + Step.DeltaSeconds;
        if (bPhysics)
        {
            if (PhysicsGeneration != Step.BodyGeneration || PhysicsEpoch != Step.Epoch)
            {
                PhysicsGeneration = Step.BodyGeneration; PhysicsEpoch = Step.Epoch;
                FirstPhysicsSequence = LastPhysicsSequence = Step.CallbackSequence;
                FirstPhysicsSeconds = LastPhysicsSeconds = Completed; DistinctPhysicsSamples = 1;
            }
            else if (Step.CallbackSequence > LastPhysicsSequence && Completed > LastPhysicsSeconds)
            { LastPhysicsSequence = Step.CallbackSequence; LastPhysicsSeconds = Completed; ++DistinctPhysicsSamples; }
            else if (Step.CallbackSequence != LastPhysicsSequence || Completed != LastPhysicsSeconds) bPhysics = false;
        }
    }
    Check(TEXT("completed_faultfree_neutral_physics"), bPhysics);
    bool bOtherChecks = true;
    for (const auto& Entry : Checks->Values)
        if (Entry.Key != TEXT("observed_completed_physics_advance")) bOtherChecks &= Entry.Value->AsBool();
    if (!bOtherChecks) ResetPhysicsObservations();
    // A naturally sleeping body may hold its last publication. Require actual
    // advancement observed in this run; never wake or force it to satisfy a probe.
    Check(TEXT("observed_completed_physics_advance"), bOtherChecks && bPhysics && DistinctPhysicsSamples >= 3
        && LastPhysicsSequence > FirstPhysicsSequence && LastPhysicsSeconds > FirstPhysicsSeconds);
    Observations->SetStringField(TEXT("physics_observed_generation"), LexToString(PhysicsGeneration));
    Observations->SetStringField(TEXT("physics_observed_epoch"), LexToString(PhysicsEpoch));
    Observations->SetStringField(TEXT("physics_first_sequence"), LexToString(FirstPhysicsSequence));
    Observations->SetNumberField(TEXT("physics_first_completed_seconds"), FirstPhysicsSeconds);
    Observations->SetStringField(TEXT("physics_last_sequence"), LexToString(LastPhysicsSequence));
    Observations->SetNumberField(TEXT("physics_last_completed_seconds"), LastPhysicsSeconds);
    Observations->SetNumberField(TEXT("physics_distinct_samples"), DistinctPhysicsSamples);
    Observations->SetStringField(TEXT("physics_sequence_delta"), LexToString(LastPhysicsSequence - FirstPhysicsSequence));
    Observations->SetNumberField(TEXT("physics_completed_delta_seconds"), LastPhysicsSeconds - FirstPhysicsSeconds);
    for (const auto& Entry : Checks->Values) if (!Entry.Value->AsBool()) return false;
    return true;
}

void USeaplaneJourneyBootObserver::ResetPhysicsObservations()
{
    PhysicsGeneration = PhysicsEpoch = FirstPhysicsSequence = LastPhysicsSequence = 0;
    FirstPhysicsSeconds = LastPhysicsSeconds = 0; DistinctPhysicsSamples = 0;
    if (Checks) Checks->SetBoolField(TEXT("observed_completed_physics_advance"), false);
}

bool USeaplaneJourneyBootObserver::TickObserver(float DeltaSeconds)
{
    if (bFinished) return false;
    const bool bReady = Observe();
    const double Now = FPlatformTime::Seconds();
    if (!bReady) ReadySince = -1;
    else if (ReadySince < 0) { ReadySince = Now; FirstReadyFrame = GFrameCounter; }
    if (bRequestedCapture && CaptureCallbacks)
    { Finish(bReady && bCaptureSaved && CaptureCallbacks == 1, TEXT("capture callback and final native observation")); return false; }
    if (Now - StartedAt > 30)
    { Finish(false, TEXT("native deadline: required shore startup or capture observation missing")); return false; }
    if (bReady && !bRequestedCapture && Now - ReadySince >= 1 && GFrameCounter > FirstReadyFrame + 2)
    {
        const IConsoleVariable* Enabled = IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenshotDelegate"));
        if (!Enabled || Enabled->GetInt() == 0 || FScreenshotRequest::IsScreenshotRequested()
            || UGameViewportClient::OnScreenshotCaptured().IsBound())
        { Finish(false, TEXT("screenshot callback unavailable or another capture owns the viewport")); return false; }
        ScreenshotHandle = UGameViewportClient::OnScreenshotCaptured().AddUObject(this, &ThisClass::OnScreenshot);
        bRequestedCapture = true;
        CaptureRequestedFrame = GFrameCounter;
        // Read actual viewport including its native HUD; no camera/fade/selection changes.
        FScreenshotRequest::RequestScreenshot(ScreenshotPath, true, false, false, FIntRect(), true);
    }
    return true;
}

void USeaplaneJourneyBootObserver::OnScreenshot(int32 Width, int32 Height, const TArray<FColor>& Colors)
{
    check(IsInGameThread());
    ++CaptureCallbacks; CaptureWidth = Width; CaptureHeight = Height; CaptureCallbackFrame = GFrameCounter;
    if (!bRequestedCapture || bFinished || CaptureCallbacks != 1 || Width != 1280 || Height != 720
        || Colors.Num() != Width * Height || CaptureCallbackFrame < CaptureRequestedFrame
        || FScreenshotRequest::GetFilename() != ScreenshotPath || IFileManager::Get().FileExists(*ScreenshotPath)) return;
    TArray64<uint8> PNG;
    FImageUtils::PNGCompressImageArray(Width, Height, TArrayView64<const FColor>(Colors.GetData(), Colors.Num()), PNG);
    bCaptureSaved = !PNG.IsEmpty() && FFileHelper::SaveArrayToFile(PNG, *ScreenshotPath, &IFileManager::Get(), FILEWRITE_NoReplaceExisting);
}

void USeaplaneJourneyBootObserver::Finish(bool bPass, const FString& Reason)
{
    if (bFinished) return;
    bFinished = true;
    if (ScreenshotHandle.IsValid()) UGameViewportClient::OnScreenshotCaptured().Remove(ScreenshotHandle);
    const auto Result = MakeShared<FJsonObject>();
    Result->SetStringField(TEXT("schema"), TEXT("journey-packaged-shore-boot-v1"));
    Result->SetStringField(TEXT("run_id"), RunId); Result->SetStringField(TEXT("input_sha256"), InputHash);
    Result->SetStringField(TEXT("output_directory"), Directory);
    Result->SetNumberField(TEXT("pid"), FPlatformProcess::GetCurrentProcessId());
    Result->SetStringField(TEXT("result"), bPass ? TEXT("PASS") : TEXT("FAIL"));
    Result->SetStringField(TEXT("reason"), Reason);
    Result->SetStringField(TEXT("expected_map"), ExpectedMap); Result->SetStringField(TEXT("expected_game_mode"), ExpectedMode);
    Result->SetBoolField(TEXT("cooked_data"), FPlatformProperties::RequiresCookedData());
    Result->SetStringField(TEXT("build_configuration"), LexToString(FApp::GetBuildConfiguration()));
    Result->SetStringField(TEXT("command_line"), FCommandLine::Get());
    Result->SetNumberField(TEXT("wall_elapsed_seconds"), FPlatformTime::Seconds() - StartedAt);
    Result->SetObjectField(TEXT("checks"), Checks); Result->SetObjectField(TEXT("observations"), Observations);
    const auto Capture = MakeShared<FJsonObject>();
    Capture->SetStringField(TEXT("path"), ScreenshotPath); Capture->SetNumberField(TEXT("callbacks"), CaptureCallbacks);
    Capture->SetNumberField(TEXT("width"), CaptureWidth); Capture->SetNumberField(TEXT("height"), CaptureHeight);
    Capture->SetStringField(TEXT("requested_frame"), LexToString(CaptureRequestedFrame));
    Capture->SetStringField(TEXT("callback_frame"), LexToString(CaptureCallbackFrame));
    Capture->SetBoolField(TEXT("saved"), bCaptureSaved); Result->SetObjectField(TEXT("capture"), Capture);
    for (const TCHAR* Limitation : {TEXT("acceptance_eligible"), TEXT("boarding_proven"), TEXT("xr_controls_proven"),
        TEXT("walking_proven"), TEXT("prompt_pixel_legibility_proven"), TEXT("visual_quality_proven")}) Result->SetBoolField(Limitation, false);
    Result->SetStringField(TEXT("unimplemented_controls"), TEXT(""));
    Result->SetBoolField(TEXT("recovery_proven"), false); // Boot readiness never proves a player recovery.
    FString Json;
    const bool bWritten = bDirectoryOwned && FJsonSerializer::Serialize(Result, TJsonWriterFactory<>::Create(&Json))
        && FFileHelper::SaveStringToFile(Json, *(Directory / TEXT("result.json")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,
            &IFileManager::Get(), FILEWRITE_NoReplaceExisting);
    const bool bFinalPass = bPass && bWritten;
    UE_LOG(LogJourneyBootObserver, Display, TEXT("JOURNEY_BOOT_OBSERVER_COMPLETE run_id=%s result=%s input_sha256=%s evidence=%s receipt_written=%d"),
        *RunId, bFinalPass ? TEXT("PASS") : TEXT("FAIL"), *InputHash, *Directory, bWritten);
    FPlatformMisc::RequestExitWithStatus(false, bFinalPass ? 0 : 1);
}

void USeaplaneJourneyBootObserver::Deinitialize()
{
    if (TickerHandle.IsValid()) FTSTicker::RemoveTicker(TickerHandle);
    if (ScreenshotHandle.IsValid()) UGameViewportClient::OnScreenshotCaptured().Remove(ScreenshotHandle);
    Checks.Reset(); Observations.Reset();
    Super::Deinitialize();
}
