#if WITH_DEV_AUTOMATION_TESTS

#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "EnhancedPlayerInput.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Flight/SeaplaneAircraft.h"
#include "GameFramework/PlayerController.h"
#include "InputAction.h"
#include "InputActionValue.h"
#include "InputKeyEventArgs.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "InputTriggers.h"
#include "Misc/AutomationTest.h"
#include "Tests/AutomationCommon.h"

// P0.I1's durable input proof: the generated assets reload with their exact UE 5.8 contract,
// and the delegates installed by ASeaplaneAircraft carry representative normalized values into
// UFlightInputRouterComponent. This intentionally tests the production bindings, not a parallel
// test-only input path.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(
    FSeaplanePass0InputContractTest,
    "SeaplaneVR.Input.Pass0Contract",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FSeaplanePass0InputContractTest::RunTest(const FString& Parameters)
{
    struct FExpectedAction
    {
        const TCHAR* Name;
        EInputActionValueType Type;
        TObjectPtr<UInputAction> Asset = nullptr;
    };
    FExpectedAction Actions[] = {
        {TEXT("IA_Pitch"), EInputActionValueType::Axis1D},
        {TEXT("IA_Roll"), EInputActionValueType::Axis1D},
        {TEXT("IA_Yaw"), EInputActionValueType::Axis1D},
        {TEXT("IA_Throttle"), EInputActionValueType::Axis1D},
        {TEXT("IA_Reset"), EInputActionValueType::Boolean},
        {TEXT("IA_EngineToggle"), EInputActionValueType::Boolean},
        {TEXT("IA_Recenter"), EInputActionValueType::Boolean},
    };

    for (FExpectedAction& Expected : Actions)
    {
        const FString ObjectPath = FString::Printf(
            TEXT("/Game/SeaplaneVR/Input/%s.%s"), Expected.Name, Expected.Name);
        Expected.Asset = LoadObject<UInputAction>(nullptr, *ObjectPath);
        TestNotNull(FString::Printf(TEXT("action reloads: %s"), Expected.Name), Expected.Asset.Get());
        if (Expected.Asset != nullptr)
        {
            TestEqual(FString::Printf(TEXT("action type: %s"), Expected.Name),
                Expected.Asset->ValueType, Expected.Type);
            TestTrue(FString::Printf(TEXT("action has no modifiers: %s"), Expected.Name),
                Expected.Asset->Modifiers.IsEmpty());
            if (FCString::Strcmp(Expected.Name, TEXT("IA_Reset")) == 0)
            {
                TestEqual(TEXT("IA_Reset has exactly one trigger"),
                    Expected.Asset->Triggers.Num(), 1);
                const UInputTriggerHold* Hold = Expected.Asset->Triggers.Num() == 1
                    ? Cast<UInputTriggerHold>(Expected.Asset->Triggers[0]) : nullptr;
                TestNotNull(TEXT("IA_Reset trigger is Hold"), Hold);
                if (Hold != nullptr)
                {
                    TestTrue(TEXT("IA_Reset hold is 1.0 seconds"),
                        FMath::IsNearlyEqual(Hold->HoldTimeThreshold, 1.0f));
                    TestTrue(TEXT("IA_Reset hold fires once"), Hold->bIsOneShot);
                }
            }
            else
            {
                TestTrue(FString::Printf(TEXT("action has no trigger: %s"), Expected.Name),
                    Expected.Asset->Triggers.IsEmpty());
            }
        }
    }

    UInputMappingContext* Context = LoadObject<UInputMappingContext>(nullptr,
        TEXT("/Game/SeaplaneVR/Input/IMC_Gamepad.IMC_Gamepad"));
    TestNotNull(TEXT("IMC_Gamepad reloads"), Context);
    if (Context == nullptr)
    {
        return false;
    }

    struct FExpectedMapping
    {
        const TCHAR* Action;
        const TCHAR* Key;
        bool bNegate;
    };
    const FExpectedMapping ExpectedMappings[] = {
        {TEXT("IA_Pitch"), TEXT("Gamepad_LeftY"), true},
        {TEXT("IA_Roll"), TEXT("Gamepad_LeftX"), false},
        {TEXT("IA_Yaw"), TEXT("Gamepad_RightShoulder"), false},
        {TEXT("IA_Yaw"), TEXT("Gamepad_LeftShoulder"), true},
        {TEXT("IA_Throttle"), TEXT("Gamepad_RightTriggerAxis"), false},
        {TEXT("IA_Throttle"), TEXT("Gamepad_LeftTriggerAxis"), true},
        {TEXT("IA_Reset"), TEXT("Gamepad_FaceButton_Top"), false},
        {TEXT("IA_EngineToggle"), TEXT("Gamepad_FaceButton_Right"), false},
        {TEXT("IA_Recenter"), TEXT("Gamepad_Special_Right"), false},
        {TEXT("IA_Pitch"), TEXT("S"), false},
        {TEXT("IA_Pitch"), TEXT("W"), true},
        {TEXT("IA_Roll"), TEXT("D"), false},
        {TEXT("IA_Roll"), TEXT("A"), true},
        {TEXT("IA_Yaw"), TEXT("E"), false},
        {TEXT("IA_Yaw"), TEXT("Q"), true},
        {TEXT("IA_Throttle"), TEXT("Up"), false},
        {TEXT("IA_Throttle"), TEXT("Down"), true},
        {TEXT("IA_Reset"), TEXT("R"), false},
        {TEXT("IA_EngineToggle"), TEXT("I"), false},
        {TEXT("IA_Recenter"), TEXT("Home"), false},
    };

    const TArray<FEnhancedActionKeyMapping>& Mappings = Context->GetMappings();
    TestEqual(TEXT("IMC_Gamepad has exactly 20 mappings"), Mappings.Num(), 20);
    for (int32 Index = 0; Index < UE_ARRAY_COUNT(ExpectedMappings); ++Index)
    {
        const FExpectedMapping& Expected = ExpectedMappings[Index];
        int32 Matches = 0;
        for (const FEnhancedActionKeyMapping& Mapping : Mappings)
        {
            if (Mapping.Action == nullptr
                || Mapping.Action->GetFName() != FName(Expected.Action)
                || Mapping.Key.GetFName() != FName(Expected.Key))
            {
                continue;
            }
            const bool bHasExactNegate = Mapping.Modifiers.Num() == 1
                && Mapping.Modifiers[0] != nullptr
                && Mapping.Modifiers[0]->IsA<UInputModifierNegate>();
            const bool bHasNoModifiers = Mapping.Modifiers.IsEmpty();
            if (Expected.bNegate ? bHasExactNegate : bHasNoModifiers)
            {
                ++Matches;
            }
        }
        TestEqual(FString::Printf(TEXT("mapping exactly once: %s/%s negate=%s"),
            Expected.Action, Expected.Key, Expected.bNegate ? TEXT("true") : TEXT("false")),
            Matches, 1);
        if (Mappings.IsValidIndex(Index))
        {
            const FEnhancedActionKeyMapping& Ordered = Mappings[Index];
            TestTrue(FString::Printf(TEXT("mapping order %d is exact"), Index),
                Ordered.Action != nullptr
                    && Ordered.Action->GetFName() == FName(Expected.Action)
                    && Ordered.Action->GetPathName() == FString::Printf(
                        TEXT("/Game/SeaplaneVR/Input/%s.%s"), Expected.Action, Expected.Action)
                    && Ordered.Key.GetFName() == FName(Expected.Key)
                    && Ordered.Triggers.IsEmpty());
        }
    }

    return true;
}

namespace
{
UWorld* FindInputReplayWorld()
{
    if (GEngine == nullptr)
    {
        return nullptr;
    }
    for (const FWorldContext& Context : GEngine->GetWorldContexts())
    {
        if (Context.World() != nullptr
            && (Context.WorldType == EWorldType::Game || Context.WorldType == EWorldType::PIE))
        {
            return Context.World();
        }
    }
    return nullptr;
}
}

DEFINE_LATENT_AUTOMATION_COMMAND_ONE_PARAMETER(
    FRunPass0InputReplay,
    FAutomationTestBase*, Test);

bool FRunPass0InputReplay::Update()
{
    UWorld* World = FindInputReplayWorld();
    if (World == nullptr)
    {
        return false;
    }
    APlayerController* PlayerController = World->GetFirstPlayerController();
    if (PlayerController == nullptr || !PlayerController->IsLocalController())
    {
        return false;
    }

    FActorSpawnParameters SpawnParameters;
    SpawnParameters.ObjectFlags |= RF_Transient;
    SpawnParameters.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    ASeaplaneAircraft* Aircraft = World->SpawnActor<ASeaplaneAircraft>(
        FVector(0.0, 0.0, 1000.0), FRotator::ZeroRotator, SpawnParameters);
    Test->TestNotNull(TEXT("aircraft spawned for live input replay"), Aircraft);
    if (Aircraft == nullptr)
    {
        return true;
    }

    PlayerController->Possess(Aircraft);
    Aircraft->PawnClientRestart();
    UEnhancedInputComponent* InputComponent = Aircraft->FindComponentByClass<UEnhancedInputComponent>();
    UEnhancedPlayerInput* PlayerInput = Cast<UEnhancedPlayerInput>(PlayerController->PlayerInput);
    ULocalPlayer* LocalPlayer = PlayerController->GetLocalPlayer();
    UEnhancedInputLocalPlayerSubsystem* Subsystem = LocalPlayer
        ? LocalPlayer->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>() : nullptr;
    UInputMappingContext* MappingContext = LoadObject<UInputMappingContext>(nullptr,
        TEXT("/Game/SeaplaneVR/Input/IMC_Gamepad.IMC_Gamepad"));

    Test->TestNotNull(TEXT("possessed pawn owns a registered Enhanced Input component"), InputComponent);
    Test->TestNotNull(TEXT("local controller owns UEnhancedPlayerInput"), PlayerInput);
    Test->TestNotNull(TEXT("local player owns Enhanced Input subsystem"), Subsystem);
    Test->TestNotNull(TEXT("IMC_Gamepad reloads in game context"), MappingContext);
    if (InputComponent == nullptr || PlayerInput == nullptr || Subsystem == nullptr || MappingContext == nullptr)
    {
        Aircraft->Destroy();
        return true;
    }

    Test->TestTrue(TEXT("IMC_Gamepad is installed on the local-player subsystem"),
        Subsystem->HasMappingContext(MappingContext));
    FModifyContextOptions RebuildOptions;
    RebuildOptions.bIgnoreAllPressedKeysUntilRelease = false;
    RebuildOptions.bForceImmediately = true;
    Subsystem->RequestRebuildControlMappings(
        RebuildOptions, EInputMappingRebuildType::RebuildWithFlush);
    Test->TestTrue(TEXT("live player has all 20 Pass-0 key mappings"),
        PlayerInput->GetEnhancedActionMappingsView().Num() >= 20);

    UFlightInputRouterComponent* Router = Aircraft->GetInputRouter();
    Test->TestNotNull(TEXT("possessed aircraft owns input router"), Router);
    if (Router == nullptr)
    {
        Aircraft->Destroy();
        return true;
    }

    const auto TickInput = [PlayerController]()
    {
        PlayerController->PlayerTick(1.0f / 60.0f);
    };
    const auto Axis = [PlayerController, &TickInput](const FKey& Key, float Value)
    {
        PlayerController->InputKey(FInputKeyEventArgs::CreateSimulated(Key, IE_Axis, Value));
        TickInput();
    };
    const auto Press = [PlayerController, &TickInput](const FKey& Key)
    {
        PlayerController->InputKey(FInputKeyEventArgs::CreateSimulated(Key, IE_Pressed, 1.0f));
        TickInput();
    };
    const auto Release = [PlayerController, &TickInput](const FKey& Key)
    {
        PlayerController->InputKey(FInputKeyEventArgs::CreateSimulated(Key, IE_Released, 0.0f));
        TickInput();
    };

    Axis(EKeys::Gamepad_LeftY, 0.25f);
    Test->TestTrue(TEXT("LeftY runs through negate mapping into pitch"),
        FMath::IsNearlyEqual(Router->GetPitch(), -0.25f));
    Axis(EKeys::Gamepad_LeftY, 0.0f);

    Axis(EKeys::Gamepad_LeftX, 0.5f);
    Test->TestTrue(TEXT("LeftX reaches roll"),
        FMath::IsNearlyEqual(Router->GetRoll(), 0.5f));
    Axis(EKeys::Gamepad_LeftX, 0.0f);

    Press(EKeys::Gamepad_RightShoulder);
    Test->TestTrue(TEXT("right bumper reaches positive yaw"),
        FMath::IsNearlyEqual(Router->GetYaw(), 1.0f));
    Release(EKeys::Gamepad_RightShoulder);

    Axis(EKeys::Gamepad_RightTriggerAxis, 1.0f);
    Test->TestTrue(TEXT("right trigger advances throttle"),
        FMath::IsNearlyEqual(Router->GetThrottle(), 0.02f));
    Axis(EKeys::Gamepad_RightTriggerAxis, 0.0f);

    Press(EKeys::I);
    Test->TestTrue(TEXT("keyboard engine fallback toggles the engine"),
        Router->IsEngineRunning());
    Release(EKeys::I);

    const FTransform ResetTransform(FRotator(0.0, 27.0, 0.0), FVector(900.0, -400.0, 250.0));
    Aircraft->SetSpawnTransform(ResetTransform);
    Aircraft->SetActorLocation(FVector(-300.0, 500.0, 800.0), false, nullptr,
        ETeleportType::TeleportPhysics);
    const int32 ResetCountBefore = Aircraft->GetResetRequestCount();
    Press(EKeys::R);
    for (int32 Frame = 0; Frame < 45; ++Frame)
    {
        TickInput();
    }
    Test->TestEqual(TEXT("reset does not fire before its one-second hold"),
        Aircraft->GetResetRequestCount(), ResetCountBefore);
    for (int32 Frame = 0; Frame < 30; ++Frame)
    {
        TickInput();
    }
    Test->TestEqual(TEXT("held reset fires exactly once after one second"),
        Aircraft->GetResetRequestCount(), ResetCountBefore + 1);
    Test->TestTrue(TEXT("held reset restores the mooring transform"),
        Aircraft->GetActorTransform().Equals(ResetTransform, 0.01f));
    Test->TestFalse(TEXT("held reset restores engine-off mooring state"),
        Router->IsEngineRunning());
    for (int32 Frame = 0; Frame < 30; ++Frame)
    {
        TickInput();
    }
    Test->TestEqual(TEXT("one-shot reset does not repeat while still held"),
        Aircraft->GetResetRequestCount(), ResetCountBefore + 1);
    Release(EKeys::R);

    const int32 RecenterCountBefore = Aircraft->GetRecenterRequestCount();
    Press(EKeys::Home);
    for (int32 Frame = 0; Frame < 10; ++Frame)
    {
        TickInput();
    }
    Test->TestEqual(TEXT("recenter Started event fires exactly once"),
        Aircraft->GetRecenterRequestCount(), RecenterCountBefore + 1);
    Release(EKeys::Home);

    Test->AddInfo(TEXT("live replay traversed IMC_Gamepad, UEnhancedPlayerInput, aircraft bindings, and UFlightInputRouterComponent"));
    Aircraft->Destroy();
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(
    FSeaplanePass0InputReplayTest,
    "SeaplaneVR.Input.Pass0Replay",
    EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)

bool FSeaplanePass0InputReplayTest::RunTest(const FString& Parameters)
{
    AutomationOpenMap(TEXT("/Game/SeaplaneVR/Maps/L_FlightTest"));
    ADD_LATENT_AUTOMATION_COMMAND(FRunPass0InputReplay(this));
    return true;
}

#endif
