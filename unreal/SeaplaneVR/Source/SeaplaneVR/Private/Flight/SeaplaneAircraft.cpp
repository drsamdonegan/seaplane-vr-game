#include "Flight/SeaplaneAircraft.h"

#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/LocalPlayer.h"
#include "Engine/StaticMesh.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Flight/SeaplaneAircraftDataAsset.h"
#include "Flight/SeaplaneFlightModelComponent.h"
#include "Flight/SeaplaneScriptedPilot.h"
#include "GameFramework/PlayerController.h"
#include "InputAction.h"
#include "InputActionValue.h"
#include "InputMappingContext.h"
#include "Misc/CommandLine.h"
#include "Misc/Paths.h"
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

    PhysicsBody = CreateDefaultSubobject<UBoxComponent>(TEXT("PhysicsBody"));
    SetRootComponent(PhysicsBody);
    PhysicsBody->InitBoxExtent(FVector(410.0f, 60.0f, 70.0f));
    PhysicsBody->SetCollisionProfileName(TEXT("PhysicsActor"));
    PhysicsBody->SetGenerateOverlapEvents(false);
    PhysicsBody->SetMobility(EComponentMobility::Movable);
    PhysicsBody->SetSimulatePhysics(true);
    PhysicsBody->SetEnableGravity(true);
    PhysicsBody->SetLinearDamping(0.0f);
    PhysicsBody->SetAngularDamping(0.05f);

    SeatCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("SeatCamera"));
    SeatCamera->SetupAttachment(PhysicsBody);
    SeatCamera->SetRelativeLocation(SeatEyeM * CmPerM);
    SeatCamera->bUsePawnControlRotation = false;
    SeatCamera->bLockToHmd = true;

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
        UE_LOG(LogSeaplaneAircraft, Warning, TEXT("%s: no DA assigned, using class defaults"), *GetName());
    }
    SpawnTransform = GetActorTransform();

    ConfigureMass();
    AttachVisualParts();
    FlightModel->Configure(PhysicsBody, Data, InputRouter, Hydro);
    ScriptedPilot->SetTarget(InputRouter);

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

void ASeaplaneAircraft::ConfigureMass()
{
    const FVector HalfCm = Data->HullHalfExtentM * CmPerM;
    PhysicsBody->SetBoxExtent(HalfCm, true);
    PhysicsBody->SetMassOverrideInKg(NAME_None, Data->MassKg, true);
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
    GamepadContext = LoadObject<UInputMappingContext>(nullptr, TEXT("/Game/SeaplaneVR/Input/IMC_Gamepad.IMC_Gamepad"));

    UEnhancedInputComponent* EIC = Cast<UEnhancedInputComponent>(PlayerInputComponent);
    if (EIC == nullptr || GamepadContext == nullptr)
    {
        UE_LOG(LogSeaplaneAircraft, Warning, TEXT("Enhanced Input assets missing (run scripts/game/make_input.py); only the scripted pilot can fly"));
        return;
    }
    if (ActionPitch) EIC->BindAction(ActionPitch, ETriggerEvent::Triggered, this, &ASeaplaneAircraft::OnPitch);
    if (ActionPitch) EIC->BindAction(ActionPitch, ETriggerEvent::Completed, this, &ASeaplaneAircraft::OnPitch);
    if (ActionRoll) EIC->BindAction(ActionRoll, ETriggerEvent::Triggered, this, &ASeaplaneAircraft::OnRoll);
    if (ActionRoll) EIC->BindAction(ActionRoll, ETriggerEvent::Completed, this, &ASeaplaneAircraft::OnRoll);
    if (ActionYaw) EIC->BindAction(ActionYaw, ETriggerEvent::Triggered, this, &ASeaplaneAircraft::OnYaw);
    if (ActionYaw) EIC->BindAction(ActionYaw, ETriggerEvent::Completed, this, &ASeaplaneAircraft::OnYaw);
    if (ActionThrottle) EIC->BindAction(ActionThrottle, ETriggerEvent::Triggered, this, &ASeaplaneAircraft::OnThrottle);
    if (ActionReset) EIC->BindAction(ActionReset, ETriggerEvent::Started, this, &ASeaplaneAircraft::OnReset);
    if (ActionEngineToggle) EIC->BindAction(ActionEngineToggle, ETriggerEvent::Started, this, &ASeaplaneAircraft::OnEngineToggle);

    if (const APlayerController* PC = Cast<APlayerController>(GetController()))
    {
        if (const ULocalPlayer* LP = PC->GetLocalPlayer())
        {
            if (UEnhancedInputLocalPlayerSubsystem* Sub = LP->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>())
            {
                Sub->AddMappingContext(GamepadContext, 0);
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
void ASeaplaneAircraft::OnReset(const FInputActionValue& Value) { ResetToTransform(SpawnTransform); }
void ASeaplaneAircraft::OnEngineToggle(const FInputActionValue& Value) { InputRouter->SetEngineRunning(!InputRouter->IsEngineRunning()); }

void ASeaplaneAircraft::ResetToTransform(const FTransform& Transform)
{
    PhysicsBody->SetPhysicsLinearVelocity(FVector::ZeroVector);
    PhysicsBody->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
    SetActorTransform(Transform, false, nullptr, ETeleportType::TeleportPhysics);
    InputRouter->SetPitch(0.0f);
    InputRouter->SetRoll(0.0f);
    InputRouter->SetYaw(0.0f);
    InputRouter->SetThrottle(0.0f);
}
