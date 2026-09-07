#include "Flight/SeaplaneAircraft.h"

#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Diagnostics/SeaplaneNullModeSubsystem.h"
#include "UObject/ConstructorHelpers.h"
#include "Engine/Engine.h"
#include "Engine/LocalPlayer.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Flight/SeaplaneAircraftDataAsset.h"
#include "Flight/SeaplaneFlightModelComponent.h"
#include "Flight/SeaplaneAircraftBodyComponent.h"
#include "Flight/SeaplaneScriptedPilot.h"
#include "GameFramework/PlayerController.h"
#include "HeadMountedDisplayFunctionLibrary.h"
#include "HeadMountedDisplayTypes.h"
#include "InputAction.h"
#include "InputActionValue.h"
#include "InputMappingContext.h"
#include "Misc/CommandLine.h"
#include "Misc/Paths.h"
#include "MotionControllerComponent.h"
#include "Water/SeaplaneHydrodynamicsComponent.h"

DEFINE_LOG_CATEGORY_STATIC(LogSeaplaneAircraft, Log, All);

namespace
{
constexpr float CmPerM = 100.0f;

// part name -> pivot in aircraft space, METRES, Unreal handedness (Blender +Y became -Y on
// import). Mirrors exports/aircraft/S21_L0.json origins_m; Pass 1 reads it from the data
// asset written by make_data_asset.py instead of this table.
struct FPartPivot { const TCHAR* Name; FVector PivotM; };
const FPartPivot PartPivots[] = {
    {TEXT("Hull"), FVector(0.0f, 0.0f, 0.15f)},
    {TEXT("Wing"), FVector(0.1f, 0.0f, 1.35f)},
    {TEXT("Nacelle"), FVector(0.0f, 0.0f, 2.1f)},
    {TEXT("Pylon"), FVector(0.0f, 0.0f, 1.565f)},
    {TEXT("PropHub"), FVector(-0.95f, 0.0f, 2.1f)},
    {TEXT("FloatL"), FVector(0.1f, -4.4f, -0.35f)},
    {TEXT("FloatR"), FVector(0.1f, 4.4f, -0.35f)},
    {TEXT("Fin"), FVector(-3.38f, 0.0f, 1.5f)},
    {TEXT("Rudder"), FVector(-3.71f, 0.0f, 1.5f)},
    {TEXT("Stabiliser"), FVector(-3.37f, 0.0f, 0.9f)},
    {TEXT("Elevator"), FVector(-3.64f, 0.0f, 0.9f)},
    {TEXT("AileronL"), FVector(-0.325f, -4.3313f, 1.35f)},
    {TEXT("AileronR"), FVector(-0.325f, 4.3313f, 1.35f)},
    {TEXT("Seat"), FVector(0.9f, 0.0f, 0.25f)},
    {TEXT("Panel"), FVector(1.6f, 0.0f, 0.85f)},
    {TEXT("Stick"), FVector(1.3f, 0.0f, 0.525f)},
    {TEXT("Throttle"), FVector(1.2f, 0.45f, 0.55f)},
    {TEXT("Windscreen"), FVector(1.85f, 0.0f, 1.0f)},
    {TEXT("CockpitWell"), FVector(1.2f, 0.0f, 0.875f)},
};
const FVector SeatEyeM(0.9f, 0.0f, 1.05f);
}

ASeaplaneAircraft::ASeaplaneAircraft()
{
    PrimaryActorTick.bCanEverTick = false;

    PhysicsBody = CreateDefaultSubobject<USeaplaneAircraftBodyComponent>(TEXT("PhysicsBody"));
    SetRootComponent(PhysicsBody);
    PhysicsBody->InitBoxExtent(FVector(410.0f, 60.0f, 70.0f));
    PhysicsBody->SetCollisionProfileName(TEXT("PhysicsActor"));
    PhysicsBody->SetGenerateOverlapEvents(false);
    PhysicsBody->SetMobility(EComponentMobility::Movable);
    PhysicsBody->SetSimulatePhysics(true);
    PhysicsBody->SetEnableGravity(true);
    PhysicsBody->SetLinearDamping(0.0f);
    PhysicsBody->SetAngularDamping(0.05f);

    // Pass 0 uses one named, seat-relative XR basis. The validated aircraft socket replaces
    // this manifest-backed offset after the currently parked P0.G1 scale defect is resolved.
    SeatTrackingOrigin = CreateDefaultSubobject<USceneComponent>(TEXT("SeatTrackingOrigin"));
    SeatTrackingOrigin->SetupAttachment(PhysicsBody);
    SeatTrackingOrigin->SetRelativeLocation(SeatEyeM * CmPerM);

    VRCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("VRCamera"));
    VRCamera->SetupAttachment(SeatTrackingOrigin);
    VRCamera->bUsePawnControlRotation = false;
    VRCamera->bLockToHmd = true;

    LeftMotionController = CreateDefaultSubobject<UMotionControllerComponent>(TEXT("LeftMotionController"));
    LeftMotionController->SetupAttachment(SeatTrackingOrigin);
    LeftMotionController->SetTrackingMotionSource(TEXT("LeftGrip"));

    RightMotionController = CreateDefaultSubobject<UMotionControllerComponent>(TEXT("RightMotionController"));
    RightMotionController->SetupAttachment(SeatTrackingOrigin);
    RightMotionController->SetTrackingMotionSource(TEXT("RightGrip"));

    static ConstructorHelpers::FObjectFinder<UStaticMesh> HandSphereMesh(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    LeftHand = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("LeftHand"));
    LeftHand->SetupAttachment(LeftMotionController);
    LeftHand->SetStaticMesh(HandSphereMesh.Object);
    LeftHand->SetRelativeScale3D(FVector(0.06f)); // 100 cm stock sphere -> 6 cm diameter / 3 cm radius.
    LeftHand->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    LeftHand->SetGenerateOverlapEvents(false);
    LeftHand->SetCastShadow(false);

    RightHand = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("RightHand"));
    RightHand->SetupAttachment(RightMotionController);
    RightHand->SetStaticMesh(HandSphereMesh.Object);
    RightHand->SetRelativeScale3D(FVector(0.06f));
    RightHand->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    RightHand->SetGenerateOverlapEvents(false);
    RightHand->SetCastShadow(false);

    // P0's explicitly permitted box-plane needs stable near-field references even while the
    // scripted S.21 import is parked at 1/100 scale. These seven non-colliding cubes form only
    // the coaming, panel, nose deck and windscreen frame; P1.G replaces them with the real cockpit.
    static ConstructorHelpers::FObjectFinder<UStaticMesh> ProxyCubeMesh(TEXT("/Engine/BasicShapes/Cube.Cube"));
    const auto AddCockpitProxy = [this](
        const TCHAR* Name, const FVector& LocationCm, const FVector& Scale)
    {
        UStaticMeshComponent* Part = CreateDefaultSubobject<UStaticMeshComponent>(Name);
        Part->SetupAttachment(PhysicsBody);
        Part->SetStaticMesh(ProxyCubeMesh.Object);
        Part->SetRelativeLocation(LocationCm);
        Part->SetRelativeScale3D(Scale);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetGenerateOverlapEvents(false);
        CockpitProxyParts.Add(Part);
    };
    AddCockpitProxy(TEXT("P0PanelProxy"), FVector(165.0f, 0.0f, 75.0f), FVector(0.08f, 1.10f, 0.28f));
    AddCockpitProxy(TEXT("P0NoseDeckProxy"), FVector(250.0f, 0.0f, 58.0f), FVector(1.40f, 0.48f, 0.12f));
    AddCockpitProxy(TEXT("P0LeftCoamingProxy"), FVector(180.0f, -58.0f, 83.0f), FVector(1.30f, 0.06f, 0.10f));
    AddCockpitProxy(TEXT("P0RightCoamingProxy"), FVector(180.0f, 58.0f, 83.0f), FVector(1.30f, 0.06f, 0.10f));
    AddCockpitProxy(TEXT("P0LeftWindscreenProxy"), FVector(190.0f, -52.0f, 120.0f), FVector(0.04f, 0.04f, 0.35f));
    AddCockpitProxy(TEXT("P0RightWindscreenProxy"), FVector(190.0f, 52.0f, 120.0f), FVector(0.04f, 0.04f, 0.35f));
    AddCockpitProxy(TEXT("P0WindscreenTopProxy"), FVector(190.0f, 0.0f, 153.0f), FVector(0.04f, 0.56f, 0.04f));

    InputRouter = CreateDefaultSubobject<UFlightInputRouterComponent>(TEXT("InputRouter"));
    FlightModel = CreateDefaultSubobject<USeaplaneFlightModelComponent>(TEXT("FlightModel"));
    Hydro = CreateDefaultSubobject<USeaplaneHydrodynamicsComponent>(TEXT("Hydrodynamics"));
    ScriptedPilot = CreateDefaultSubobject<USeaplaneScriptedPilot>(TEXT("ScriptedPilot"));

    AutoPossessPlayer = EAutoReceiveInput::Disabled;
}

void ASeaplaneAircraft::BeginPlay()
{
    Super::BeginPlay();

    if (Data == nullptr)
    {
        // the data asset is config; when none is assigned the class defaults (which mirror
        // s21_params.json) apply, and that is logged so a test never silently runs on them
        Data = NewObject<USeaplaneAircraftDataAsset>(this, TEXT("DefaultS21Data"));
        UE_LOG(LogSeaplaneAircraft, Log, TEXT("%s: no DA assigned, using class defaults"), *GetName());
    }
    SpawnTransform = GetActorTransform();

    if (!ConfigureMass()) { PhysicsBody->SetSimulatePhysics(false); return; }
    AttachVisualParts();
    ConfigureSeatedTracking();
    FlightModel->Configure(PhysicsBody, Data, InputRouter, Hydro,
        FParse::Param(FCommandLine::Get(), TEXT("SeaplaneLegacyImmediatePhysics")));
    ScriptedPilot->SetTarget(InputRouter);
    if (USeaplaneNullModeSubsystem* NullModes = GetWorld()->GetSubsystem<USeaplaneNullModeSubsystem>())
    {
        NullModes->ApplyToAircraft(*this);
    }

    FString AutoFlyPath;
    if (FParse::Value(FCommandLine::Get(), TEXT("AutoFly="), AutoFlyPath) || FParse::Param(FCommandLine::Get(), TEXT("AutoFly")))
    {
        if (AutoFlyPath.IsEmpty())
        {
            AutoFlyPath = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../../scripts/game/autofly.json"));
        }
        if (ScriptedPilot->LoadFromJsonFile(AutoFlyPath))
        {
            ScriptedPilot->Start();
        }
    }
}

void ASeaplaneAircraft::ConfigureSeatedTracking()
{
    // A seated cockpit: the tracking origin is the HMD's start pose ("Local" in 5.8; the old
    // "Eye" name is gone), so the seat socket is where the head begins. Recenter re-anchors it.
    const bool bConnected = UHeadMountedDisplayFunctionLibrary::IsHeadMountedDisplayConnected();
    const bool bEnabled = UHeadMountedDisplayFunctionLibrary::IsHeadMountedDisplayEnabled();
    const bool bEmulatedStereo = FParse::Param(FCommandLine::Get(), TEXT("emulatestereo"));
    const FName DeviceName = UHeadMountedDisplayFunctionLibrary::GetHMDDeviceName();
    if (bEmulatedStereo)
    {
        bFlatCockpitFallback = false;
        VRCamera->bLockToHmd = false;
        VRCamera->SetRelativeTransform(FTransform::Identity);
        UE_LOG(LogSeaplaneAircraft, Log,
            TEXT("P0_J1_XR_MODE mode=emulated_stereo connected=%s enabled=%s device=%s camera_lock=false"),
            bConnected ? TEXT("true") : TEXT("false"),
            bEnabled ? TEXT("true") : TEXT("false"), *DeviceName.ToString());
    }
    else if (bConnected && bEnabled)
    {
        bFlatCockpitFallback = false;
        VRCamera->bLockToHmd = true;
        UHeadMountedDisplayFunctionLibrary::SetTrackingOrigin(EHMDTrackingOrigin::Local);
        UHeadMountedDisplayFunctionLibrary::ResetOrientationAndPosition(0.0f, EOrientPositionSelector::OrientationAndPosition);
        UE_LOG(LogSeaplaneAircraft, Log,
            TEXT("P0_J1_XR_MODE mode=seated_xr connected=true enabled=true device=%s "
                 "tracking_origin=Local camera_lock=true"), *DeviceName.ToString());
    }
    else
    {
        const bool bDisableSucceeded = UHeadMountedDisplayFunctionLibrary::EnableHMD(false);
        bFlatCockpitFallback = true;
        VRCamera->bLockToHmd = false;
        VRCamera->SetRelativeTransform(FTransform::Identity);
        const bool bStereoEnabledAfter = GEngine != nullptr && GEngine->IsStereoscopic3D();
        UE_LOG(LogSeaplaneAircraft, Log,
            TEXT("P0_J1_XR_MODE mode=flat_cockpit_fallback connected=%s enabled=%s device=%s "
                 "disable_succeeded=%s stereo_after=%s camera_lock=false nohmd_arg=%s"),
            bConnected ? TEXT("true") : TEXT("false"),
            bEnabled ? TEXT("true") : TEXT("false"), *DeviceName.ToString(),
            bDisableSucceeded ? TEXT("true") : TEXT("false"),
            bStereoEnabledAfter ? TEXT("true") : TEXT("false"),
            FParse::Param(FCommandLine::Get(), TEXT("nohmd")) ? TEXT("true") : TEXT("false"));
    }
}

bool ASeaplaneAircraft::ConfigureMass()
{
    const FVector HalfCm = Data->HullHalfExtentM * CmPerM;
    FString Error;
    auto* ManagedBody=Cast<USeaplaneAircraftBodyComponent>(PhysicsBody);
    if (!ManagedBody || !ManagedBody->ConfigureCollisionGeometry(Data->PhysicsCollisionMesh, HalfCm, Error))
    { UE_LOG(LogSeaplaneAircraft, Error, TEXT("Aircraft collision rejected: %s"), *Error); return false; }
    PhysicsBody->SetMassOverrideInKg(NAME_None, Data->MassKg, true);
    return true;
}

void ASeaplaneAircraft::AttachVisualParts()
{
    static const FString Base = TEXT("/Game/SeaplaneVR/Aircraft/S21/");
    int32 Found = 0;
    for (const FPartPivot& Part : PartPivots)
    {
        const FString Path = FString::Printf(TEXT("%s%s.%s"), *Base, Part.Name, Part.Name);
        UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, *Path);
        if (Mesh == nullptr)
        {
            continue;
        }
        UStaticMeshComponent* Comp = NewObject<UStaticMeshComponent>(this, Part.Name);
        Comp->SetStaticMesh(Mesh);
        Comp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Comp->SetupAttachment(PhysicsBody);
        Comp->SetRelativeLocation(Part.PivotM * CmPerM);
        Comp->RegisterComponent();
        VisualParts.Add(Comp);
        ++Found;
    }
    UE_LOG(LogSeaplaneAircraft, Log, TEXT("%s: %d visual parts attached (0 = box-plane; import_s21.py not run yet)"), *GetName(), Found);
    UE_LOG(LogSeaplaneAircraft, Log,
        TEXT("P0_J1_COCKPIT_PROXY parts=%d reason=parked_s21_100x_scale replacement=P1.G"),
        CockpitProxyParts.Num());
}

void ASeaplaneAircraft::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);

    static const TCHAR* InputBase = TEXT("/Game/SeaplaneVR/Input/");
    auto LoadAction = [](const TCHAR* Name) -> UInputAction* {
        return LoadObject<UInputAction>(nullptr, *FString::Printf(TEXT("%s%s.%s"), InputBase, Name, Name));
    };
    ActionPitch = LoadAction(TEXT("IA_Pitch"));
    ActionRoll = LoadAction(TEXT("IA_Roll"));
    ActionYaw = LoadAction(TEXT("IA_Yaw"));
    ActionThrottle = LoadAction(TEXT("IA_Throttle"));
    ActionReset = LoadAction(TEXT("IA_Reset"));
    ActionEngineToggle = LoadAction(TEXT("IA_EngineToggle"));
    ActionRecenter = LoadAction(TEXT("IA_Recenter"));
    GamepadContext = LoadObject<UInputMappingContext>(nullptr, TEXT("/Game/SeaplaneVR/Input/IMC_Gamepad.IMC_Gamepad"));

    UEnhancedInputComponent* EIC = Cast<UEnhancedInputComponent>(PlayerInputComponent);
    const bool bAllActionsLoaded = ActionPitch && ActionRoll && ActionYaw && ActionThrottle
        && ActionReset && ActionEngineToggle && ActionRecenter;
    if (EIC == nullptr || GamepadContext == nullptr || !bAllActionsLoaded)
    {
        UE_LOG(LogSeaplaneAircraft, Error,
            TEXT("Pass-0 Enhanced Input contract is incomplete (run scripts/game/make_input.ps1); only the scripted pilot can fly"));
        return;
    }
    EIC->BindAction(ActionPitch, ETriggerEvent::Triggered, this, &ASeaplaneAircraft::OnPitch);
    EIC->BindAction(ActionPitch, ETriggerEvent::Completed, this, &ASeaplaneAircraft::OnPitch);
    EIC->BindAction(ActionRoll, ETriggerEvent::Triggered, this, &ASeaplaneAircraft::OnRoll);
    EIC->BindAction(ActionRoll, ETriggerEvent::Completed, this, &ASeaplaneAircraft::OnRoll);
    EIC->BindAction(ActionYaw, ETriggerEvent::Triggered, this, &ASeaplaneAircraft::OnYaw);
    EIC->BindAction(ActionYaw, ETriggerEvent::Completed, this, &ASeaplaneAircraft::OnYaw);
    EIC->BindAction(ActionThrottle, ETriggerEvent::Triggered, this, &ASeaplaneAircraft::OnThrottle);
    EIC->BindAction(ActionReset, ETriggerEvent::Triggered, this, &ASeaplaneAircraft::OnReset);
    EIC->BindAction(ActionEngineToggle, ETriggerEvent::Started, this, &ASeaplaneAircraft::OnEngineToggle);
    EIC->BindAction(ActionRecenter, ETriggerEvent::Started, this, &ASeaplaneAircraft::OnRecenter);

    if (const APlayerController* PC = Cast<APlayerController>(GetController()))
    {
        if (const ULocalPlayer* LP = PC->GetLocalPlayer())
        {
            if (UEnhancedInputLocalPlayerSubsystem* Sub = LP->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>())
            {
                if (!Sub->HasMappingContext(GamepadContext))
                {
                    Sub->AddMappingContext(GamepadContext, 0);
                }
                UE_LOG(LogSeaplaneAircraft, Log,
                    TEXT("Pass-0 Enhanced Input active: IMC_Gamepad, 7 actions"));
            }
        }
    }
}

void ASeaplaneAircraft::OnPitch(const FInputActionValue& Value) { InputRouter->SetPitch(Value.Get<float>()); }
void ASeaplaneAircraft::OnRoll(const FInputActionValue& Value) { InputRouter->SetRoll(Value.Get<float>()); }
void ASeaplaneAircraft::OnYaw(const FInputActionValue& Value) { InputRouter->SetYaw(Value.Get<float>()); }
void ASeaplaneAircraft::OnThrottle(const FInputActionValue& Value)
{
    // an axis in [-1, 1]: triggers map to +1 / -1, applied as a rate
    InputRouter->AddThrottle(Value.Get<float>() * 0.02f);
}
void ASeaplaneAircraft::OnReset(const FInputActionValue& Value)
{
    ++ResetRequestCount;
    ResetToTransform(SpawnTransform);
}
void ASeaplaneAircraft::OnEngineToggle(const FInputActionValue& Value) { InputRouter->SetEngineRunning(!InputRouter->IsEngineRunning()); }
void ASeaplaneAircraft::OnRecenter(const FInputActionValue& Value)
{
    ++RecenterRequestCount;
    ConfigureSeatedTracking();
}

void ASeaplaneAircraft::ResetToTransform(const FTransform& Transform)
{
    ScriptedPilot->Stop();
    PhysicsBody->SetPhysicsLinearVelocity(FVector::ZeroVector);
    PhysicsBody->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
    SetActorTransform(Transform, false, nullptr, ETeleportType::TeleportPhysics);
    InputRouter->SetPitch(0.0f);
    InputRouter->SetRoll(0.0f);
    InputRouter->SetYaw(0.0f);
    InputRouter->SetThrottle(0.0f);
    InputRouter->SetEngineRunning(false);
    UE_LOG(LogSeaplaneAircraft, Log,
        TEXT("P0_J1_RESET engine=off pilot=stopped location_cm=(X=%.3f,Y=%.3f,Z=%.3f)"),
        Transform.GetLocation().X, Transform.GetLocation().Y, Transform.GetLocation().Z);
}
