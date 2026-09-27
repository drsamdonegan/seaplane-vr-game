#include "Journey/VRExplorerCharacter.h"
#include "Journey/SeaplaneVRStartup.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Maintenance/SeaplaneMaintenanceBay.h"
#include "EngineUtils.h"

#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "Flight/SeaplaneFlightModelComponent.h"
#include "Flight/SeaplanePowerplant.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/WorldSettings.h"
#include "HeadMountedDisplayFunctionLibrary.h"
#include "IXRTrackingSystem.h"
#include "Journey/SeaplaneJourneyAircraft.h"
#include "Journey/SeaplaneCockpitControlMath.h"
#include "Journey/SeaplaneSeatMath.h"
#include "Journey/SeaplaneTeleportComponent.h"
#include "Journey/SeaplanePointerComponent.h"
#include "Journey/SeaplaneSenseControllerComponent.h"
#include "GameFramework/PlayerInput.h"
#include "Journey/SeaplaneFlightTutorial.h"
#include "PhysicsEngine/PhysicsConstraintComponent.h"
#include "Water/WaterSurfaceSubsystem.h"
#include "Journey/RecoveryWorldSubsystem.h"
#include "Journey/SeaplaneGangway.h"
#include "Journey/JourneyPromptPresentation.h"
#include "Misc/CoreDelegates.h"
#include "Misc/CommandLine.h"
#include "Misc/App.h"
#include "Misc/Parse.h"
#include "MotionControllerComponent.h"
#include "UObject/ConstructorHelpers.h"
#include "UnrealClient.h"

DEFINE_LOG_CATEGORY_STATIC(LogVRExplorer, Log, All);

namespace
{
bool RuntimeHasFloor()
{
    const auto Origin=UHeadMountedDisplayFunctionLibrary::GetTrackingOrigin();
    return Origin==EHMDTrackingOrigin::LocalFloor||Origin==EHMDTrackingOrigin::Stage;
}
}

USeaplaneSeatFollowComponent::USeaplaneSeatFollowComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.TickGroup = TG_PostPhysics;
}
void USeaplaneSeatFollowComponent::TickComponent(float DeltaTime, ELevelTick TickType,
    FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    if (AVRExplorerCharacter* Explorer = Cast<AVRExplorerCharacter>(GetOwner()))
        Explorer->UpdateSeatAfterPhysics(DeltaTime);
}

AVRExplorerCharacter::AVRExplorerCharacter()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickGroup = TG_PrePhysics;
    bUseControllerRotationYaw = false;
    GetCapsuleComponent()->InitCapsuleSize(30.0f, 88.0f);
    GetCharacterMovement()->bOrientRotationToMovement = false;
    GetCharacterMovement()->bEnablePhysicsInteraction = false;
    GetCharacterMovement()->MaxWalkSpeed = 150.0f;
    VROrigin = CreateDefaultSubobject<USceneComponent>(TEXT("VROrigin"));
    VROrigin->SetupAttachment(GetCapsuleComponent());
    VROrigin->SetRelativeLocation(FVector(0, 0, -88));
    HMD = CreateDefaultSubobject<UCameraComponent>(TEXT("HMD"));
    HMD->SetupAttachment(VROrigin);
    HMD->bLockToHmd = true;
    HMD->bUsePawnControlRotation = false;
    PromptLayer = CreateDefaultSubobject<UJourneyPromptLayer>(TEXT("JourneyPrompt"));
    PromptLayer->SetupAttachment(HMD);
    bFlatDevelopment = FParse::Param(FCommandLine::Get(), TEXT("flat"));
    if (bFlatDevelopment)
    {
        HMD->bLockToHmd = false;
        bEnableDesktopFlightFallback = true;
    }
    static ConstructorHelpers::FObjectFinderOptional<UJourneyInputConfig> DefaultInput(
        TEXT("/Game/SeaplaneVR/Input/Journey/DA_JourneyInput.DA_JourneyInput"));
    InputConfig = DefaultInput.Get();
    const auto MakeController = [this](const TCHAR* Name, const TCHAR* Source)
    {
        UMotionControllerComponent* Result = CreateDefaultSubobject<UMotionControllerComponent>(Name);
        Result->SetupAttachment(VROrigin);
        Result->SetTrackingMotionSource(Source);
        return Result;
    };
    LeftGrip = MakeController(TEXT("LeftGrip"), TEXT("LeftGrip"));
    RightGrip = MakeController(TEXT("RightGrip"), TEXT("RightGrip"));
    LeftAim = MakeController(TEXT("LeftAim"), TEXT("LeftAim"));
    RightAim = MakeController(TEXT("RightAim"), TEXT("RightAim"));
    // Poll tracked controller poses before producing this frame's game-thread input.
    AddTickPrerequisiteComponent(LeftGrip);
    AddTickPrerequisiteComponent(RightGrip);
    AddTickPrerequisiteComponent(LeftAim);
    AddTickPrerequisiteComponent(RightAim);
    SeatFollow = CreateDefaultSubobject<USeaplaneSeatFollowComponent>(TEXT("PostPhysicsSeatFollow"));
    Teleport = CreateDefaultSubobject<USeaplaneTeleportComponent>(TEXT("TeleportLocomotion"));
    Pointer = CreateDefaultSubobject<USeaplanePointerComponent>(TEXT("PointSelection"));
    LeftPointer = CreateDefaultSubobject<USeaplanePointerComponent>(TEXT("LeftHandPointer"));
    LeftPointer->SetIdleColor(FLinearColor(.02f,.65f,.9f));
    LeftSense = CreateDefaultSubobject<USeaplaneSenseControllerComponent>(TEXT("LeftSenseController"));
    LeftSense->SetupAttachment(LeftGrip);
    RightSense = CreateDefaultSubobject<USeaplaneSenseControllerComponent>(TEXT("RightSenseController"));
    RightSense->SetupAttachment(RightGrip);
}

void AVRExplorerCharacter::BeginPlay()
{
    Super::BeginPlay();
    for(TActorIterator<ASeaplaneMaintenanceBay> It(GetWorld());It;++It){MaintenanceBay=*It;break;}
    if(!bFlatDevelopment&&FApp::CanEverRender()) { LeftSense->Initialize(true);RightSense->Initialize(false); }
    DeactivatedHandle = FCoreDelegates::ApplicationWillDeactivateDelegate.AddUObject(this, &AVRExplorerCharacter::OnApplicationDeactivated);
    ReactivatedHandle = FCoreDelegates::ApplicationHasReactivatedDelegate.AddUObject(this, &AVRExplorerCharacter::OnApplicationReactivated);
    ReferenceResetHandle = FCoreDelegates::VRHeadsetRecenter.AddUObject(this, &AVRExplorerCharacter::OnReferenceSpaceReset);
    if (bFlatDevelopment)
    {
        bFloorReady = true;
        TrackingFloorZ = 0.0f;
        HMD->SetRelativeTransform(FTransform(FVector(0, 0, FMath::Clamp(DesktopEyeHeightCm, 120.0f, 200.0f))));
        for (UMotionControllerComponent* Hand : {LeftGrip.Get(), RightGrip.Get(), LeftAim.Get(), RightAim.Get()})
        {
            Hand->SetComponentTickEnabled(false);
            Hand->SetVisibility(false, true);
        }
        UE_LOG(LogVRExplorer, Log, TEXT("JOURNEY_VIEW mode=flat_development xr_tracking=false vr_acceptance=false"));
    }
    else if (GEngine && GEngine->XRSystem.IsValid())
    {
        UHeadMountedDisplayFunctionLibrary::SetTrackingOrigin(EHMDTrackingOrigin::LocalFloor);
        const auto Actual = UHeadMountedDisplayFunctionLibrary::GetTrackingOrigin();
        bFloorReady = Actual == EHMDTrackingOrigin::LocalFloor || Actual == EHMDTrackingOrigin::Stage;
        bLocalFloorFallback = Actual == EHMDTrackingOrigin::Local;
        UE_LOG(LogVRExplorer, Log, TEXT("JOURNEY_TRACKING_ORIGIN actual=%d floor_ready=%d"), static_cast<int32>(Actual.GetValue()), bFloorReady);
    }
    // Flat mode has a conventional camera and authored standing height, never a physical floor claim.
    // The VR branch still requires an actual tracked floor, HMD and controller poses.
    UCharacterMovementComponent* Move = GetCharacterMovement();
    if (!GetController() && Move && Move->MovementMode == MOVE_None)
    {
        // A begun world's normal spawn runs BeginPlay before possession/Restart.
        // Initialize once before Suspend captures the on-foot mode. The native
        // restart operation finds the floor/base and selects Falling if unsupported;
        // later saved modes and focus/boarding restoration must remain verbatim.
        Move->SetDefaultMovementMode();
        UE_LOG(LogVRExplorer, Log, TEXT("JOURNEY_INITIAL_MOVEMENT unpossessed=true mode=%d"),
            static_cast<int32>(Move->MovementMode));
    }
    FadeTo(1);
    SetState(EExplorerState::OnFoot, IsValid(MaintenanceBay) ? TEXT("Engine workshop: replace the fouled spark plug.") : bFlatDevelopment ? TEXT("Desktop development: walk to the aircraft")
        : TEXT("Confirm the physical floor, then walk to the aircraft"));
    bInitialVRStartPending=!bFlatDevelopment;
    Suspend(bFlatDevelopment ? TEXT("Desktop: release F, hold the mouse still, then press F to begin")
        : IsValid(MaintenanceBay) ? TEXT("Put on your headset and turn on both controllers. The workshop will open automatically.")
        : TEXT("Put on your headset and turn on both controllers. The island will open automatically. No button sequence needed."));
}

void AVRExplorerCharacter::Restart()
{
    Super::Restart();
    if (!HasActorBegunPlay()) return;
    // ACharacter::Restart restores native default movement after BeginPlay.
    // Retain the saved on-foot mode, but keep the live capsule stopped until
    // the player explicitly resumes; a restart also invalidates held inputs.
    const bool bWasSuspended = State == EExplorerState::Suspended;
    Suspend(bFlatDevelopment?TEXT("Release F, hold still briefly, then press F to resume."):TEXT("Release R2, hold still briefly, then press R2 to resume."));
    if (bWasSuspended) { ClearControls(); FadeTo(1); }
}

void AVRExplorerCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);
    // BeginPlay may run before possession, when FadeTo has no camera manager. Reapply
    // the fade after possession; a live input rebind also requires explicit resume.
    if (HasActorBegunPlay()) Suspend(bFlatDevelopment?TEXT("Release F, hold still briefly, then press F to begin."):TEXT("Release R2, hold still briefly, then press R2 to begin."));
    FadeTo(1);
    ClearControls();
    RemoveBindings();
    RemoveOwnedContexts();
    BoundInput = Cast<UEnhancedInputComponent>(PlayerInputComponent);
    FString Reason;
    bInputReady = BoundInput && InputConfig && InputConfig->Validate(Reason);
    if (!bInputReady)
    {
        UE_LOG(LogVRExplorer, Error, TEXT("JOURNEY_INPUT_NOT_READY %s"), *Reason);
        return;
    }
    for (uint8 I = 0; I < static_cast<uint8>(EJourneyAction::Count); ++I)
    {
        const auto Id = static_cast<EJourneyAction>(I);
        BindingHandles.Add(BoundInput->BindAction(InputConfig->Action(Id), ETriggerEvent::Triggered,
            this, &AVRExplorerCharacter::HandleAction, Id).GetHandle());
        BindingHandles.Add(BoundInput->BindAction(InputConfig->Action(Id), ETriggerEvent::Completed,
            this, &AVRExplorerCharacter::HandleReleasedAction, Id).GetHandle());
        BindingHandles.Add(BoundInput->BindAction(InputConfig->Action(Id), ETriggerEvent::Canceled,
            this, &AVRExplorerCharacter::HandleCanceledAction, Id).GetHandle());
    }
    ApplyContexts();
    if (APlayerController* PC = Cast<APlayerController>(GetController()); PC && PC->IsLocalController())
    {
        // The native HUD uses semantic actions; mouse/keyboard input belongs to
        // the game viewport. This does not activate a background OS window.
        PC->SetInputMode(FInputModeGameOnly());
    }
}

void AVRExplorerCharacter::RemoveBindings()
{
    if (BoundInput) for (const uint32 Handle : BindingHandles) BoundInput->RemoveBindingByHandle(Handle);
    BindingHandles.Reset(); BoundInput = nullptr;
}
void AVRExplorerCharacter::RemoveOwnedContexts()
{
    const APlayerController* PC = Cast<APlayerController>(GetController());
    const ULocalPlayer* LP = PC ? PC->GetLocalPlayer() : nullptr;
    UEnhancedInputLocalPlayerSubsystem* Sub = LP ? LP->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>() : nullptr;
    if (Sub && InputConfig)
        for (const EJourneyContext Id : OwnedContexts) Sub->RemoveMappingContext(InputConfig->Context(Id));
    OwnedContexts.Reset();
}
void AVRExplorerCharacter::ApplyContexts()
{
    TArray<EJourneyContext> Desired = {EJourneyContext::VRGlobal};
    if (State == EExplorerState::OnFoot || State == EExplorerState::Approaching) Desired.Add(EJourneyContext::VROnFoot);
    else if (State == EExplorerState::Seated)
    {
        if (bFlatDevelopment && bEnableDesktopFlightFallback) Desired.Add(EJourneyContext::DesktopFlight);
    }
    else Desired.Add(EJourneyContext::UI);
    // The approach prompt alone does not rebuild contexts or cancel held locomotion.
    if (Desired == OwnedContexts) return;
    RemoveOwnedContexts();
    if (!bInputReady || !InputConfig) return;
    const APlayerController* PC = Cast<APlayerController>(GetController());
    const ULocalPlayer* LP = PC ? PC->GetLocalPlayer() : nullptr;
    UEnhancedInputLocalPlayerSubsystem* Sub = LP ? LP->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>() : nullptr;
    if (!Sub) return;
    FModifyContextOptions Options;
    Options.bIgnoreAllPressedKeysUntilRelease = true;
    const auto Add = [this, Sub, &Options](EJourneyContext Id, int32 Priority)
    {
        Sub->AddMappingContext(InputConfig->Context(Id), Priority, Options);
        OwnedContexts.Add(Id);
    };
    Add(EJourneyContext::VRGlobal, 100);
    if (State == EExplorerState::OnFoot || State == EExplorerState::Approaching) Add(EJourneyContext::VROnFoot, 10);
    else if (State == EExplorerState::Seated)
    {
        if (bFlatDevelopment && bEnableDesktopFlightFallback) Add(EJourneyContext::DesktopFlight, 5);
    }
    else Add(EJourneyContext::UI, 200);
    // IMC_Debug is part of the six-context asset inventory; this slice never enables it.
}

bool AVRExplorerCharacter::ReadViewPose(FTransform& Pose) const
{
    if (bFlatDevelopment)
    {
        Pose = HMD->GetRelativeTransform();
        return SeaplaneSeatMath::IsRigid(Pose);
    }
    if (!GEngine || !GEngine->XRSystem.IsValid()
        || !UHeadMountedDisplayFunctionLibrary::IsHeadMountedDisplayEnabled()
        || !GEngine->XRSystem->IsTracking(IXRTrackingSystem::HMDDeviceId)
        || !UHeadMountedDisplayFunctionLibrary::HasValidTrackingPosition()) return false;
    FQuat Rotation; FVector Position;
    if (!GEngine->XRSystem->GetCurrentPose(IXRTrackingSystem::HMDDeviceId, Rotation, Position)) return false;
    Pose = FTransform(Rotation, Position);
    return SeaplaneSeatMath::IsRigid(Pose);
}
bool AVRExplorerCharacter::HasFocusAndControllers() const
{
    if (bFlatDevelopment)
    {
        const APlayerController* PC = Cast<APlayerController>(GetController());
        const UGameViewportClient* Client = GetWorld() ? GetWorld()->GetGameViewport() : nullptr;
        const FViewport* Viewport = Client ? Client->Viewport : nullptr;
        // Desktop minimize can flush keys without delivering the mobile application
        // lifecycle delegate. Require the real game window on every guarded update.
        return bApplicationActive && PC && PC->IsLocalController() && Viewport
            && Viewport->HasFocus() && Viewport->IsForegroundWindow();
    }
    return HasRuntimeFocus()
        && LeftGrip->IsTracked() && RightGrip->IsTracked() && LeftAim->IsTracked() && RightAim->IsTracked();
}
bool AVRExplorerCharacter::HasRuntimeFocus() const
{
    bool Use=false,Has=false;
    UHeadMountedDisplayFunctionLibrary::GetVRFocusState(Use,Has);
    return SeaplaneVRStartup::HasFocus(bApplicationActive,Use,Has);
}
void AVRExplorerCharacter::ShowReadiness(const FString& Message)
{
    if(LastReadinessMessage==Message)return;
    LastReadinessMessage=Message;OnJourneyPrompt(State,Message);
    bool Use=false,Has=false;UHeadMountedDisplayFunctionLibrary::GetVRFocusState(Use,Has);
    FTransform Head;
    UE_LOG(LogVRExplorer,Display,TEXT("JOURNEY_READINESS head=%d app=%d uses_xr_focus=%d xr_focus=%d left_grip=%d left_aim=%d right_grip=%d right_aim=%d input=%d floor=%d detail=%s"),
        ReadViewPose(Head),bApplicationActive,Use,Has,LeftGrip->IsTracked(),LeftAim->IsTracked(),RightGrip->IsTracked(),RightAim->IsTracked(),bInputReady,bFloorReady,*Message);
}
bool AVRExplorerCharacter::TryInitialVRStart(const FTransform& Head,bool Ready,float DeltaSeconds)
{
    if(!bInitialVRStartPending||bFlatDevelopment||State!=EExplorerState::Suspended||bFollowingSeat)return false;
    InitialReadySeconds=Ready?InitialReadySeconds+FMath::Clamp(DeltaSeconds,0.f,.1f):0.f;
    if(InitialReadySeconds<SeaplaneVRStartup::ReadySeconds)return false;
    if(!IsHeadClear(SeaplaneSeatMath::Compose(VROrigin->GetComponentTransform(),Head).GetLocation()))
    {ShowReadiness(TEXT("Move your head clear of nearby objects to enter the island."));return false;}
    // Initial shore entry only. Preserve the tracked floor and clear every held
    // command; later pauses and seated calibration still require confirmation.
    ClearControls();RestoreFootMovement();bInitialVRStartPending=false;LastReadinessMessage.Reset();
    SetState(EExplorerState::OnFoot,IsValid(MaintenanceBay)
        ? TEXT("Workshop: grip to hold parts; release near a socket to fit. R2 operates latches and test controls. L2 teleports.")
        : TEXT("Welcome. Hold L2 to aim the teleport arc; release to move. Point at the plane and click R2 to board."));
    FadeTo(0);UE_LOG(LogVRExplorer,Display,TEXT("JOURNEY_AUTO_START initial_shore=true button_sequence=false"));return true;
}
bool AVRExplorerCharacter::IsHeadClear(const FVector& WorldHead) const
{
    FCollisionQueryParams Query(SCENE_QUERY_STAT(JourneyHeadClearance), false, this);
    return !GetWorld()->OverlapBlockingTestByChannel(WorldHead, FQuat::Identity, ECC_Camera,
        FCollisionShape::MakeSphere(10.0f), Query);
}
bool AVRExplorerCharacter::IsHandReachClear(const FVector& GripWorld, const FVector& AnchorWorld) const
{
    FCollisionQueryParams Query(SCENE_QUERY_STAT(JourneyHandClearance), false, this);
    FHitResult Hit;
    return !GetWorld()->OverlapBlockingTestByChannel(GripWorld, FQuat::Identity, ECC_Camera,
        FCollisionShape::MakeSphere(4.0f), Query)
        && !GetWorld()->LineTraceSingleByChannel(Hit, GripWorld, AnchorWorld, ECC_Camera, Query);
}

void AVRExplorerCharacter::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    UpdateDesktopView();
    UpdateSenseVisuals();
    // A real released raw key can be observed while tracking/focus is recovering.
    // Do not deadlock release detection behind the readiness gate it helps unlock.
    PollAnalogReleaseGuards();
    StateSeconds += DeltaSeconds;
    FTransform Head;
    const bool bTrackingReady = ReadViewPose(Head) && HasFocusAndControllers();
    auto* Recovery=GetWorld()->GetSubsystem<URecoveryWorldSubsystem>();
    if (Recovery&&Recovery->IsActiveFor(this))
    {
        if (!bTrackingReady) { StableSeconds=0;bStableAnchorSet=false; }
        else if (!bStableAnchorSet||FVector::Dist(Head.GetLocation(),StableHeadAnchor.GetLocation())>2
            ||FMath::RadiansToDegrees(Head.GetRotation().AngularDistance(StableHeadAnchor.GetRotation()))>2)
        { StableHeadAnchor=Head;bStableAnchorSet=true;StableSeconds=0; }
        else StableSeconds+=DeltaSeconds;
        Recovery->Advance(this,DeltaSeconds);
        return;
    }
    if (!bTrackingReady || !bInputReady || !bFloorReady
        || !FMath::IsNearlyEqual(GetWorld()->GetWorldSettings()->WorldToMeters, 100.0f))
    {
        StableSeconds = 0; bStableAnchorSet = false;
        TryInitialVRStart(Head,false,DeltaSeconds);
        Suspend(bFlatDevelopment ? TEXT("Desktop input or focus unavailable; restore and press F to resume")
            : TEXT("Tracking or game focus was lost. Close the SteamVR dashboard, release R2, hold still briefly, then press R2 to resume."));
        if(!bFlatDevelopment)
        {
            FString Why;
            if(!bInputReady)Why=TEXT("Waiting for controller input to finish loading.");
            else if(!bFloorReady)Why=TEXT("Waiting for SteamVR floor tracking to become available.");
            else if(!ReadViewPose(Head))Why=TEXT("Put on your headset. Waiting for headset tracking.");
            else if(!HasRuntimeFocus())Why=TEXT("Put on the headset and return to the game in SteamVR. Close its dashboard if open.");
            else if(!LeftGrip->IsTracked()||!LeftAim->IsTracked())Why=TEXT("Waiting for the left controller. Turn it on and hold it in view of the headset.");
            else if(!RightGrip->IsTracked()||!RightAim->IsTracked())Why=TEXT("Waiting for the right controller. Turn it on and hold it in view of the headset.");
            else Why=TEXT("World setup unavailable. Please restart the game.");
            ShowReadiness(Why);
        }
        return;
    }
    if (!bStableAnchorSet || FVector::Dist(Head.GetLocation(), StableHeadAnchor.GetLocation()) > 2.0f
        || FMath::RadiansToDegrees(Head.GetRotation().AngularDistance(StableHeadAnchor.GetRotation())) > 2.0f)
    {
        StableHeadAnchor = Head; bStableAnchorSet = true; StableSeconds = 0;
    }
    else StableSeconds += DeltaSeconds;
    if(bInitialVRStartPending)
    {
        if(!TryInitialVRStart(Head,!bReferenceResetPending,DeltaSeconds)&&InitialReadySeconds<SeaplaneVRStartup::ReadySeconds)
            ShowReadiness(TEXT("Headset and controllers ready. Opening the island automatically..."));
    }
    else if(State==EExplorerState::Suspended&&!bFlatDevelopment&&!bReferenceResetPending)
        ShowReadiness(TEXT("Tracking is ready. Release R2, then press it once to resume."));

    if (State == EExplorerState::Boarding && StateSeconds >= FMath::Clamp(FadeSeconds, 0.15f, 0.30f))
    {
        FString Reason;
        if (!IsValid(Aircraft) || !Aircraft->CanUseBoardingAccess(Reason)
            || FVector::Dist(GetActorLocation(), Aircraft->ApproachWorld(GetCapsuleComponent()->GetScaledCapsuleHalfHeight())) > (bPointerBoarding?PointerBoardingReachCm:ApproachReachCm))
        {
            SetActorTransform(SavedFootWorld, false, nullptr, ETeleportType::TeleportPhysics);
            VROrigin->SetRelativeTransform(SavedFootOrigin);
            RestoreFootMovement();
            SetState(EExplorerState::OnFoot, TEXT("Boarding conditions changed")); FadeTo(0); return;
        }
        BeginSeatFollow();
        SetState(EExplorerState::SeatedCalibrating, bFlatDevelopment
            ? TEXT("Desktop: release F, hold the mouse still, then press F to enter flight controls")
            : TEXT("Sit comfortably. Release R2, hold still briefly, then press R2 to confirm your seated position."));
        return;
    }
    if (State == EExplorerState::Exiting && StateSeconds >= FMath::Clamp(FadeSeconds, 0.15f, 0.30f))
    {
        FString Reason;
        FTransform CheckedExit;
        if (!IsValid(Aircraft) || !Aircraft->CanUseBoardingAccess(Reason) || !FindSafeExit(CheckedExit))
        {
            InputEpoch = IsValid(Aircraft) ? Aircraft->ClaimControls(this) : 0;
            if (!InputEpoch) { Suspend(TEXT("Aircraft ownership unavailable; remain under fade")); return; }
            SetState(EExplorerState::Seated, TEXT("Both exits are blocked or aircraft is unsafe; remain seated"));
            FadeTo(0); return;
        }
        EndSeatFollow();
        RestoreFootState(CheckedExit, Head);
        bSeatCalibrated = false; SeatCalibration = FTransform::Identity;
        SetState(EExplorerState::OnFoot, TEXT("On foot")); FadeTo(0); return;
    }
    if (State == EExplorerState::OnFoot || State == EExplorerState::Approaching)
    {
        FString Reason;
        const bool bCanApproach = IsValid(Aircraft) && Aircraft->CanUseBoardingAccess(Reason)
            && FVector::Dist(GetActorLocation(), Aircraft->ApproachWorld(GetCapsuleComponent()->GetScaledCapsuleHalfHeight())) <= ApproachReachCm;
        const EExplorerState Next = bCanApproach ? EExplorerState::Approaching : EExplorerState::OnFoot;
        if (State != Next) SetState(Next, bCanApproach
            ? (bFlatDevelopment ? TEXT("Press F to board") : TEXT("Point your right controller at the plane and press R2 to board.")) : TEXT("Follow the beach toward the plane."));
        UpdateOnFoot(DeltaSeconds, Head);
    }
    if (State == EExplorerState::Seated) UpdateControls(DeltaSeconds);
    if(!UpdateMaintenance(DeltaSeconds))UpdateInteractionGuide(DeltaSeconds);
}

void AVRExplorerCharacter::UpdateDesktopView()
{
    if (!bFlatDevelopment || !bApplicationActive) return;
    APlayerController* PC = Cast<APlayerController>(GetController());
    if (!PC || !PC->IsLocalController()) return;
    float MouseX = 0, MouseY = 0;
    PC->GetInputMouseDelta(MouseX, MouseY);
    if (!FMath::IsFinite(MouseX) || !FMath::IsFinite(MouseY)) return;
    FRotator View = HMD->GetRelativeRotation();
    const float Sensitivity = FMath::Clamp(DesktopMouseSensitivity, 0.01f, 2.0f);
    View.Yaw = FRotator::NormalizeAxis(View.Yaw + MouseX * Sensitivity);
    View.Pitch = FMath::Clamp(View.Pitch + MouseY * Sensitivity, -85.0f, 85.0f);
    View.Roll = 0;
    HMD->SetRelativeRotation(View);
}

FTransform AVRExplorerCharacter::MaintenanceHandPose(int32 Hand) const
{
    if(!bFlatDevelopment)return (Hand==0?LeftGrip:RightGrip)->GetComponentTransform();
    FTransform Pose=HMD->GetComponentTransform();
    Pose.AddToTranslation(Pose.GetRotation().GetForwardVector()*MaintenanceHoldDistance[Hand]);
    return Pose;
}
bool AVRExplorerCharacter::UseMaintenance(int32 Hand)
{
    if(!IsValid(MaintenanceBay)||Hand<0||Hand>1||!bInputReady||!HasFocusAndControllers())return false;
    const FTransform Aim=bFlatDevelopment?HMD->GetComponentTransform():(Hand==0?LeftAim:RightAim)->GetComponentTransform();
    FHitResult Hit;const int Target=MaintenanceBay->Pick(Aim,MaintenanceHandPose(Hand).GetLocation(),false,Hit);
    FString Message;if(Target<0||!MaintenanceBay->Use(Target,Message))return false;
    OnJourneyPrompt(State,Message);return true;
}
bool AVRExplorerCharacter::UpdateMaintenance(float DeltaSeconds)
{
    if(!IsValid(MaintenanceBay)||(State!=EExplorerState::OnFoot&&State!=EExplorerState::Approaching))return false;
    if(!bInputReady||!HasFocusAndControllers()){MaintenanceBay->CancelInteraction();return true;}
    for(int Hand=0;Hand<2;++Hand)
    {
        const FTransform Aim=bFlatDevelopment?HMD->GetComponentTransform():(Hand==0?LeftAim:RightAim)->GetComponentTransform();
        const uint8 GrabAction=uint8(Hand==0?EJourneyAction::GrabLeft:EJourneyAction::GrabRight);
        FString Message;
        if(GripValues[Hand]<=GripReleaseThreshold)
        {
            if(MaintenanceBay->Release(Hand,Message))OnJourneyPrompt(State,Message);
            if(!bAnalogReleaseRequired[GrabAction])bGripArmed[Hand]=true;
        }
        if(GripValues[Hand]>=GripAcquireThreshold&&bGripArmed[Hand]&&!bAnalogReleaseRequired[GrabAction])
        {
            bGripArmed[Hand]=false;FHitResult PickHit;
            const int Part=MaintenanceBay->Pick(Aim,MaintenanceHandPose(Hand).GetLocation(),true,PickHit);
            if(Part>=0)
            {
                if(bFlatDevelopment)MaintenanceHoldDistance[Hand]=FMath::Clamp(PickHit.Distance,35.f,150.f);
                MaintenanceBay->TryGrab(Part,Hand,MaintenanceHandPose(Hand),Message);
                if(!Message.IsEmpty())OnJourneyPrompt(State,Message);
            }
        }
        if(MaintenanceBay->HeldBy(Hand)>=0)MaintenanceBay->MoveHeld(Hand,MaintenanceHandPose(Hand),bFlatDevelopment?&Aim:nullptr);
        if(!bFlatDevelopment||Hand==1)
        {
            FHitResult GrabHit,UseHit;const int Grab=MaintenanceBay->Pick(Aim,MaintenanceHandPose(Hand).GetLocation(),true,GrabHit);
            const int Use=MaintenanceBay->Pick(Aim,MaintenanceHandPose(Hand).GetLocation(),false,UseHit);
            const bool bUse=Use>=0&&(Grab<0||UseHit.Distance<GrabHit.Distance);
            (Hand==0?LeftPointer:Pointer)->UpdateHitRay(Aim,bUse?UseHit:GrabHit,Grab>=0||Use>=0,MaintenanceBay->PointerReachCm);
        }
    }
    return true;
}

void AVRExplorerCharacter::UpdateOnFoot(float DeltaSeconds, const FTransform& Head)
{
    if (Teleport->IsTransitioning()) { Teleport->Update(DeltaSeconds,Head);return; }
    FVector WorldHead = SeaplaneSeatMath::Compose(VROrigin->GetComponentTransform(), Head).GetLocation();
    if (!IsHeadClear(WorldHead)) { Suspend(TEXT("Head intersects world collision; move clear and confirm")); return; }
    // Move only the capsule toward roomscale XY, sweeping against actual Pawn blockers.
    // Compensate the actual move in VROrigin so the user's physical head never gets dragged.
    const FVector OldOrigin = VROrigin->GetComponentLocation();
    FVector Delta = WorldHead - GetActorLocation(); Delta.Z = 0;
    FHitResult Hit;
    AddActorWorldOffset(Delta, true, &Hit);
    VROrigin->SetWorldLocation(OldOrigin);
    if (Hit.bBlockingHit && Delta.Size() > GetCapsuleComponent()->GetScaledCapsuleRadius())
    { Suspend(TEXT("Roomscale motion reached a wall; move clear and confirm")); return; }
    if (Teleport->Update(DeltaSeconds,Head)) return;
    const float Yaw = SeaplaneSeatMath::Compose(VROrigin->GetComponentTransform(), Head).Rotator().Yaw;
    AddMovementInput(FRotationMatrix(FRotator(0, Yaw, 0)).GetUnitAxis(EAxis::X), MoveAxis.Y);
    AddMovementInput(FRotationMatrix(FRotator(0, Yaw, 0)).GetUnitAxis(EAxis::Y), MoveAxis.X);
    if (FMath::Abs(TurnAxis) < 0.2f) bTurnArmed = true;
    if (bTurnArmed && FMath::Abs(TurnAxis) > 0.75f)
    {
        bTurnArmed = false;
        const FQuat Turn(FVector::UpVector, FMath::DegreesToRadians(FMath::Sign(TurnAxis) * 45.0f));
        const FVector NewLocation = WorldHead + Turn.RotateVector(GetActorLocation() - WorldHead);
        SetActorLocationAndRotation(NewLocation, Turn * GetActorQuat(), true, &Hit);
    }
}

void AVRExplorerCharacter::SetApproachAircraft(ASeaplaneJourneyAircraft* Candidate)
{
    if (bFollowingSeat || State == EExplorerState::Boarding) return;
    if (Aircraft == Candidate) return;
    if (IsValid(Aircraft))
    {
        SeatFollow->RemoveTickPrerequisiteActor(Aircraft);
        Aircraft->RemoveInputPrerequisite(this);
    }
    Aircraft = Candidate;
    if (IsValid(Aircraft))
    {
        // Establish the whole frame dependency chain before boarding. Adding an
        // edge from inside PrePhysics Tick cannot reorder tasks already queued
        // for that frame, including the first PostPhysics seat-follow update.
        SeatFollow->AddTickPrerequisiteActor(Aircraft);
        Aircraft->AddInputPrerequisite(this);
    }
}
void AVRExplorerCharacter::SaveFootState()
{
    SavedFootWorld = GetActorTransform(); SavedFootOrigin = VROrigin->GetRelativeTransform();
    const UCharacterMovementComponent* Move = GetCharacterMovement();
    SavedMovementMode = Move->MovementMode; SavedCustomMovementMode = Move->CustomMovementMode;
    bSavedMovementTick = Move->IsComponentTickEnabled(); bSavedPhysicsInteraction = Move->bEnablePhysicsInteraction;
    SavedCollision = GetCapsuleComponent()->GetCollisionEnabled();
}
bool AVRExplorerCharacter::RequestBoard()
{
    return BeginBoarding(false);
}
bool AVRExplorerCharacter::BeginBoarding(bool bPointed)
{
    FTransform Head, Eye; FString Reason;
    if ((State != EExplorerState::Approaching && State != EExplorerState::OnFoot)
        || !bInputReady || !bFloorReady || !ReadViewPose(Head) || !HasFocusAndControllers()
        || Teleport->IsEngaged() || !IsValid(Aircraft) || !Aircraft->CanUseBoardingAccess(Reason) || !GetCharacterMovement()->IsMovingOnGround()
        || FVector::Dist(GetActorLocation(), Aircraft->ApproachWorld(GetCapsuleComponent()->GetScaledCapsuleHalfHeight())) > (bPointed?PointerBoardingReachCm:ApproachReachCm)) return false;
    if (!TryAdjustedSeatEye(Eye))
    {
        OnJourneyPrompt(State, TEXT("Seat adjustment is obstructed; boarding remains unavailable"));
        return false;
    }
    bPointerBoarding=bPointed;
    SaveFootState(); ClearControls();
    GetCharacterMovement()->StopMovementImmediately();
    GetCharacterMovement()->DisableMovement();
    GetCharacterMovement()->SetComponentTickEnabled(false);
    SetState(EExplorerState::Boarding, TEXT("Boarding")); FadeTo(1); return true;
}
void AVRExplorerCharacter::BeginSeatFollow()
{
    bFollowingSeat = true; bSeatCalibrated = false;
    StableSeconds = 0; bStableAnchorSet = false;
    GetCharacterMovement()->bEnablePhysicsInteraction = false;
    GetCapsuleComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    // Deliberately no AttachToActor/AttachToComponent and no VehicleAnchor.
}
void AVRExplorerCharacter::EndSeatFollow()
{
    ClearControls();
    bFollowingSeat = false;
}
bool AVRExplorerCharacter::TryAdjustedSeatEye(FTransform& EyeInPhysics) const
{
    if (!IsValid(Aircraft) || !GetWorld() || SeatAdjustmentCm.ContainsNaN()) return false;
    FString Reason;
    if (!Aircraft->IsSetupReady(Reason) || !Aircraft->TraversalCollision->IsRegistered()
        || !Aircraft->TraversalCollision->IsPhysicsStateCreated()) return false;
    const FTransform Physics = Aircraft->GetCompletedPhysicsWorld();
    FTransform Eye = Aircraft->SeatEyeInPhysics;
    if (!SeaplaneSeatMath::IsRigid(Physics) || !SeaplaneSeatMath::IsRigid(Eye)) return false;
    const FVector NominalWorld = SeaplaneSeatMath::Compose(Physics, Eye).GetLocation();
    const FVector Adjustment(FMath::Clamp(SeatAdjustmentCm.X, -15.0, 15.0),
        FMath::Clamp(SeatAdjustmentCm.Y, -10.0, 10.0), FMath::Clamp(SeatAdjustmentCm.Z, -15.0, 15.0));
    Eye.AddToTranslation(Adjustment);
    const FVector AdjustedWorld = SeaplaneSeatMath::Compose(Physics, Eye).GetLocation();
    // The recovered cockpit has upper adjustment poses inside the wing. Test the
    // actual imported simple Camera collision, including aircraft and world; do not
    // infer a continuous safe range from sampled source clearance or a reviewed flag.
    if (!IsHeadClear(NominalWorld) || !IsHeadClear(AdjustedWorld)) return false;
    if (!NominalWorld.Equals(AdjustedWorld, UE_SMALL_NUMBER))
    {
        FHitResult Hit;
        FCollisionQueryParams Query(SCENE_QUERY_STAT(JourneySeatAdjustment), false, this);
        if (GetWorld()->SweepSingleByChannel(Hit, NominalWorld, AdjustedWorld, FQuat::Identity,
            ECC_Camera, FCollisionShape::MakeSphere(10.0f), Query)) return false;
    }
    EyeInPhysics = Eye;
    return true;
}
bool AVRExplorerCharacter::ConfirmSittingOrResume()
{
    if (auto* Recovery=GetWorld()->GetSubsystem<URecoveryWorldSubsystem>();Recovery&&Recovery->IsActiveFor(this))
        return Recovery->ConfirmAfterInterruption(this);
    FTransform Head;
    if (!ReadViewPose(Head) || !HasFocusAndControllers() || !bFloorReady || !bInputReady || StableSeconds < 0.5f
        || bReferenceResetPending) return false;
    if (State == EExplorerState::Suspended)
    {
        if (!IsHeadClear(SeaplaneSeatMath::Compose(VROrigin->GetComponentTransform(), Head).GetLocation())) return false;
        if (bFollowingSeat)
        {
            FTransform Eye;
            if (!TryAdjustedSeatEye(Eye)) return false;
            const auto Candidate = SeaplaneSeatMath::Solve(Aircraft->GetCompletedPhysicsWorld(),
                Aircraft->SeatBaseInPhysics, Eye, bSeatCalibrated ? SeatCalibration : Head);
            if (!IsHeadClear(SeaplaneSeatMath::Compose(Candidate.TrackingWorld, Head).GetLocation())) return false;
        }
        ClearControls();
        bInitialVRStartPending=false;LastReadinessMessage.Reset();
        if (bFollowingSeat && ResumeState == EExplorerState::Seated)
        {
            InputEpoch = IsValid(Aircraft) ? Aircraft->ClaimControls(this) : 0;
            if (!InputEpoch) return false;
        }
        // Focus recovery preserves the existing world tracking basis. Only a deliberate
        // EXIT reconstructs it at a new floor socket; centering here would move the head.
        if (!bFollowingSeat) RestoreFootMovement();
        SetState(ResumeState, TEXT("Resumed; release grips before re-grabbing"));
        if (State != EExplorerState::SeatedCalibrating) FadeTo(0);
        return true;
    }
    if (State != EExplorerState::SeatedCalibrating || StateSeconds < FMath::Clamp(FadeSeconds, 0.15f, 0.30f)
        || !IsValid(Aircraft)) return false;
    FString Reason;
    if (!Aircraft->CanTransition(Reason)) return false;
    FTransform Eye;
    if (!TryAdjustedSeatEye(Eye))
    {
        ClearControls();
        OnJourneyPrompt(State, TEXT("Seat adjustment is obstructed; calibration remains under fade"));
        FadeTo(1);
        return false;
    }
    // The explicit new press confirms the user is sitting. Never promote the standing
    // boarding pose to the seat neutral. This calibration is transient, never persisted.
    ClearControls();
    InputEpoch = Aircraft->ClaimControls(this);
    if (!InputEpoch) { Suspend(TEXT("Aircraft ownership unavailable; calibration remains under fade")); return false; }
    SeatCalibration = Head; bSeatCalibrated = true;
    SetState(EExplorerState::Seated, bFlatDevelopment
        ? TEXT("Desktop: left click raises/lowers gangway, M mooring, I engine, W/S pitch, A/D roll, Q/E rudder, Up/Down throttle, PageUp/PageDown trim, X exit")
        : TEXT("Seated."));
    bTutorialUsedStick=false;bTutorialUsedThrottle=false;TutorialFlightSeconds=0;
    FadeTo(0); return InputEpoch != 0;
}

void AVRExplorerCharacter::UpdateSeatAfterPhysics(float DeltaSeconds)
{
    FTransform Head;
    const bool bHeadValid = ReadViewPose(Head);
    if (bFollowingSeat && (!IsValid(Aircraft) || Aircraft->GetCompletedPhysicsFrame() != GFrameCounter))
    {
        if (State != EExplorerState::Suspended)
        {
            const auto* Flight = IsValid(Aircraft) ? Aircraft->FlightModel.Get() : nullptr;
            UE_LOG(LogVRExplorer, Warning, TEXT("JOURNEY_SEAT_PHYSICS_UNAVAILABLE frame=%llu aircraft_frame=%llu valid=%d callback=%llu epoch=%llu"),
                GFrameCounter, IsValid(Aircraft) ? Aircraft->GetCompletedPhysicsFrame() : 0,
                Flight ? Flight->GetTelemetry().bCompletedPhysicsValid : false,
                Flight ? Flight->GetCompletedPhysicsStep().CallbackSequence : 0,
                Flight ? Flight->GetCompletedPhysicsStep().Epoch : 0);
        }
        Suspend(TEXT("Completed aircraft physics pose unavailable")); return;
    }
    FTransform Eye;
    if (bFollowingSeat && !TryAdjustedSeatEye(Eye))
    { Suspend(TEXT("Seat adjustment is obstructed; previous tracking pose retained")); return; }
    if (bReferenceResetPending && bHeadValid && HasFocusAndControllers() && StableSeconds >= 0.5f)
    {
        if(!ResolveReferenceSpaceReset(Head,RuntimeHasFloor()))return;
    }
    if (bFollowingSeat)
    {
        // While the user is still confirming sitting, the view remains fully faded and
        // controls remain neutral. The temporary pose is not an accepted calibration.
        if (!bSeatCalibrated && !bHeadValid) return;
        const auto Frame = SeaplaneSeatMath::Solve(Aircraft->GetCompletedPhysicsWorld(),
            Aircraft->SeatBaseInPhysics, Eye, bSeatCalibrated ? SeatCalibration : Head);
        if (!SeaplaneSeatMath::IsRigid(Frame.CharacterWorld) || !SeaplaneSeatMath::IsRigid(Frame.OriginRelative))
        { Suspend(TEXT("Seat transform is nonfinite or nonrigid")); return; }
        if (bHeadValid && !IsHeadClear(SeaplaneSeatMath::Compose(Frame.TrackingWorld, Head).GetLocation()))
        { Suspend(TEXT("Head intersects cockpit collision; previous tracking pose retained")); return; }
        SetActorTransform(Frame.CharacterWorld, false, nullptr, ETeleportType::TeleportPhysics);
        VROrigin->SetRelativeTransform(Frame.OriginRelative);
    }
    if (bHeadValid)
    {
        LastWorldHead = SeaplaneSeatMath::Compose(VROrigin->GetComponentTransform(), Head);
        LastTrackingWorld = VROrigin->GetComponentTransform();
        bHasLastWorldHead = true;
        if (State == EExplorerState::Seated && !IsHeadClear(LastWorldHead.GetLocation()))
            Suspend(TEXT("Head intersects cockpit collision; move clear and confirm"));
    }
}

bool AVRExplorerCharacter::FindSafeExit(FTransform& ExitCapsuleWorld) const
{
    if (!IsValid(Aircraft)) return false;
    if (IsValid(Aircraft->Gangway))
    {
        const auto Access=Aircraft->Gangway->GetDockAccess();FTransform Head,Origin;FString Reason;
        if (!Access.bValid||!ReadViewPose(Head)) return false;
        for (const FTransform* Floor:{&Access.ExitLeftFloorWorld,&Access.ExitRightFloorWorld})
            if (URecoveryWorldSubsystem::ResolveDock(this,Access.Support,*Floor,Head,
                SavedFootOrigin.GetRotation(),TrackingFloorZ,ExitCapsuleWorld,Origin,Reason)) return true;
        return false;
    }
    const float HalfHeight = GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    const float Radius = GetCapsuleComponent()->GetScaledCapsuleRadius();
    FCollisionQueryParams Query(SCENE_QUERY_STAT(JourneyExit), false, this);
    // Do not ignore the aircraft or world: the authored cockpit opening must actually fit.
    const FCollisionShape Capsule = FCollisionShape::MakeCapsule(Radius, HalfHeight);
    for (const FTransform* Exit : {&Aircraft->ExitLeftInPhysics, &Aircraft->ExitRightInPhysics})
    {
        const FTransform Floor = SeaplaneSeatMath::Compose(Aircraft->PhysicsBody->GetComponentTransform(), *Exit);
        FVector Target = Floor.GetLocation() + FVector(0, 0, HalfHeight + 2.0f);
        FHitResult FloorHit;
        if (!GetWorld()->SweepSingleByChannel(FloorHit, Target, Target - FVector(0, 0, 20),
            FQuat::Identity, ECC_Pawn, Capsule, Query) || FloorHit.bStartPenetrating
            || FloorHit.ImpactNormal.Z < GetCharacterMovement()->GetWalkableFloorZ()) continue;
        Target.Z = FloorHit.Location.Z + 2.0f;
        // This is an intentional transfer under fade: sweep the standing capsule onto
        // the destination floor. The seated root is SeatBase, not a standing capsule
        // centre; sweeping an 88 cm half-height capsule from it would start inside the
        // seat/hull and reject every legitimate exit. No world blocker is filtered out.
        if (GetWorld()->OverlapBlockingTestByChannel(Target, FQuat::Identity, ECC_Pawn, Capsule, Query)) continue;
        ExitCapsuleWorld = FTransform(FRotator(0, Floor.Rotator().Yaw, 0), Target);
        return true;
    }
    return false;
}
bool AVRExplorerCharacter::RequestExit()
{
    FString Reason;
    if (State != EExplorerState::Seated || !IsValid(Aircraft) || !Aircraft->CanUseBoardingAccess(Reason)
        || !FindSafeExit(PendingExitWorld)) return false;
    ClearControls(); SetState(EExplorerState::Exiting, TEXT("Exiting")); FadeTo(1); return true;
}
void AVRExplorerCharacter::RestoreFootState(const FTransform& CapsuleWorld, const FTransform& Head)
{
    SetActorTransform(CapsuleWorld, false, nullptr, ETeleportType::TeleportPhysics);
    // Rebuild from the saved on-foot rotation and physical tracking floor. Do not retain
    // the seated inverse-HMD compensation as a second offset on the on-foot rig.
    const FQuat Basis = SavedFootOrigin.GetRotation();
    const FVector Offset = Basis.RotateVector(Head.GetLocation());
    const FVector Floor = Basis.RotateVector(FVector(0, 0, TrackingFloorZ));
    VROrigin->SetRelativeTransform(FTransform(Basis, FVector(-Offset.X, -Offset.Y,
        -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight() - Floor.Z)));
    RestoreFootMovement();
}
void AVRExplorerCharacter::RestoreFootMovement()
{
    GetCapsuleComponent()->SetCollisionEnabled(SavedCollision);
    UCharacterMovementComponent* Move = GetCharacterMovement();
    Move->bEnablePhysicsInteraction = bSavedPhysicsInteraction;
    Move->SetMovementMode(SavedMovementMode, SavedCustomMovementMode);
    Move->SetComponentTickEnabled(bSavedMovementTick);
    Move->bForceNextFloorCheck=true;
}

void AVRExplorerCharacter::ClearControls()
{
    if(IsValid(MaintenanceBay))MaintenanceBay->CancelInteraction();
    if (Teleport) Teleport->Cancel();
    if (Pointer) Pointer->Hide();
    if (LeftPointer) LeftPointer->Hide();
    bPointerTargeted=false;
    if (IsValid(Aircraft)) Aircraft->ReleaseControls(this);
    InputEpoch = 0; InputSequence = 0;
    MoveAxis = FlightAxis = FVector2D::ZeroVector;
    TurnAxis = YawAxis = ThrottleRate = 0;
    bTurnArmed = false; // Shared teleport/turn stick must centre before another snap.
    CommandThrottle = 0; bCommandEngine = false;
    bStickFireArmed[0]=bStickFireArmed[1]=bDesktopFireArmed=false;
    SmoothedHandStick=FVector2D::ZeroVector;SmoothedHandRudder=0;
    EngineCommandSeconds = 0;
    LastDisplayedTrimPercent = 0;
    for (int32 I = 0; I < 2; ++I)
    { GripValues[I] = 0; bGripArmed[I] = false; bGrabbed[I] = false; HandControl[I]=HeldSwitch[I]=HoverControl[I]=ECockpitControl::None; }
    if(IsValid(Aircraft)&&Aircraft->CockpitControls)Aircraft->CockpitControls->UpdateVisuals(false,0,0,0,ECockpitControl::None,ECockpitControl::None);
    for (bool& Down : bActionDown) Down = false;
    AnalogReleaseBarrierFrame = GFrameCounter;
    for (const EJourneyAction Id : {EJourneyAction::GrabLeft, EJourneyAction::GrabRight, EJourneyAction::UseLeft, EJourneyAction::UseRight, EJourneyAction::TrimUp, EJourneyAction::TrimDown, EJourneyAction::TeleportAim, EJourneyAction::TeleportCommit, EJourneyAction::Reset})
        bAnalogReleaseRequired[static_cast<uint8>(Id)] = true;
}
void AVRExplorerCharacter::PollAnalogReleaseGuards()
{
    // Releasing a button is independent of tracking, focus and head motion.
    // Commands still require readiness; only known, unflushed raw zeros can arm.
    if (GFrameCounter <= AnalogReleaseBarrierFrame || !bInputReady || !InputConfig) return;
    const APlayerController* PC = Cast<APlayerController>(GetController());
    if (!PC || !PC->PlayerInput) return;
    for (const EJourneyAction Id : {EJourneyAction::GrabLeft, EJourneyAction::GrabRight, EJourneyAction::UseLeft, EJourneyAction::UseRight, EJourneyAction::TrimUp, EJourneyAction::TrimDown, EJourneyAction::TeleportAim, EJourneyAction::TeleportCommit, EJourneyAction::Reset})
    {
        const uint8 Index = static_cast<uint8>(Id);
        if (bAnalogReleaseRequired[Index] && InputConfig->AreBoundKeysReleased(PC->PlayerInput, Id, GripReleaseThreshold, !bFlatDevelopment))
        {
            bAnalogReleaseRequired[Index] = false;
            bActionDown[Index] = false;
            UE_LOG(LogVRExplorer,Log,TEXT("SENSE_INPUT_ARMED action=%s"),UJourneyInputConfig::ActionName(Id));
        }
    }
}
void AVRExplorerCharacter::UpdateControls(float DeltaSeconds)
{
    if (!IsValid(Aircraft) || InputEpoch == 0) { Suspend(TEXT("Aircraft control ownership unavailable")); return; }
    UMotionControllerComponent* Grips[] = {LeftGrip, RightGrip};
    auto* Hardware=Aircraft->CockpitControls.Get();
    FVector Local[2] = {FVector::ZeroVector, FVector::ZeroVector};
    const FTransform Physics = Aircraft->PhysicsBody->GetComponentTransform();
    for (int32 I = 0; I < 2; ++I)
    {
        if (bFlatDevelopment) { bGrabbed[I] = false; continue; }
        Local[I] = Physics.InverseTransformPosition(Grips[I]->GetComponentLocation());
        if(bGrabbed[I]&&Hardware)
        {
            const FVector Anchor=Hardware->GripInPhysics(HandControl[I],CommandThrottle,YawAxis).GetLocation();
            if(!IsHandReachClear(Grips[I]->GetComponentLocation(),Physics.TransformPosition(Anchor))
                ||FVector::Dist(Local[I],GrabLocal[I])>60)bGrabbed[I]=false;
        }
        const auto GripId = I == 0 ? EJourneyAction::GrabLeft : EJourneyAction::GrabRight;
        if (!bAnalogReleaseRequired[static_cast<uint8>(GripId)] && GripValues[I] <= GripReleaseThreshold)
        { bGripArmed[I] = true; bGrabbed[I] = false; }
        if(!bGrabbed[I]) { HandControl[I]=ECockpitControl::None; bStickFireArmed[I]=false; }
        if (bGripArmed[I] && GripValues[I] >= GripAcquireThreshold && Hardware)
        {
            FHitResult Hit;const auto Target=PickCockpitControl(I,Hit,true);
            if(Target!=ECockpitControl::None&&HandControl[1-I]!=Target
                &&FVector::Dist(Local[I],Hardware->GripInPhysics(Target,CommandThrottle,YawAxis).GetLocation())<=60)
            {
                bGripArmed[I] = false; bGrabbed[I] = true; GrabLocal[I] = Local[I];HandControl[I]=Target;
                HeldSwitch[I]=ECockpitControl::None;
                if(Target==ECockpitControl::Throttle)ThrottleAtGrab=CommandThrottle;
                if(Target==ECockpitControl::Stick)StickRotationAtGrab=Physics.GetRotation().Inverse()*Grips[I]->GetComponentQuat();
                UE_LOG(LogVRExplorer,Log,TEXT("COCKPIT_GRAB hand=%d control=%s"),I,USeaplaneCockpitInteractionComponent::Name(Target));
            }
        }
    }
    FJourneyControlFrame Frame;
    const auto& Completed=Aircraft->FlightModel->GetTelemetry();
    const double ControlAirspeed=Completed.bCompletedPhysicsValid?Completed.AirspeedMps:0;
    bool bHandStick=false,bHandRudder=false;
    Frame.Epoch = InputEpoch; Frame.Sequence = ++InputSequence;
    if(bFlatDevelopment)
    {
        const auto* PC=Cast<APlayerController>(GetController());
        const bool bSpace=PC && PC->IsInputKeyDown(EKeys::SpaceBar);
        if(!bSpace) bDesktopFireArmed=true;
        Frame.bFireHeld=bDesktopFireArmed && bSpace;
        Frame.Pitch=FlightAxis.Y;Frame.Roll=FlightAxis.X;Frame.Yaw=YawAxis;
        Frame.PitchTrimRate=float(bActionDown[uint8(EJourneyAction::TrimUp)])-float(bActionDown[uint8(EJourneyAction::TrimDown)]);
        CommandThrottle+=ThrottleRate*FallbackThrottlePerSecond*DeltaSeconds;
    }
    else for(int32 I=0;I<2;++I)
    {
        if(HandControl[I]==ECockpitControl::Stick)
        {
            const uint8 Trigger=uint8(I==0?EJourneyAction::UseLeft:EJourneyAction::UseRight);
            if(!bAnalogReleaseRequired[Trigger] && !bActionDown[Trigger]) bStickFireArmed[I]=true;
            Frame.bFireHeld|=bGrabbed[I] && bStickFireArmed[I] && !bAnalogReleaseRequired[Trigger] && bActionDown[Trigger];
            const auto Stick=SeaplaneCockpitControls::StickFromHand(GrabLocal[I],Local[I],StickRotationAtGrab,
                Physics.GetRotation().Inverse()*Grips[I]->GetComponentQuat(),StickTravelCm,StickTiltDegrees);
            bHandStick=true;
            SmoothedHandStick.X=SeaplaneCockpitControls::SmoothAxis(SmoothedHandStick.X,
                SeaplaneCockpitControls::ProgressiveAxis(Stick.X,ControlAirspeed),DeltaSeconds);
            SmoothedHandStick.Y=SeaplaneCockpitControls::SmoothAxis(SmoothedHandStick.Y,
                SeaplaneCockpitControls::ProgressiveAxis(Stick.Y,ControlAirspeed),DeltaSeconds);
            Frame.Pitch=static_cast<float>(SmoothedHandStick.Y);Frame.Roll=static_cast<float>(SmoothedHandStick.X);
        }
        if(HandControl[I]==ECockpitControl::Throttle)CommandThrottle=SeaplaneCockpitControls::ThrottleFromHand(
            Aircraft->ThrottleGripInPhysics,GrabLocal[I],Local[I],ThrottleAtGrab,ThrottleTravelCm);
        if(HandControl[I]==ECockpitControl::Rudder)
        {
            bHandRudder=true;
            const double Lever=(Local[I].Y-GrabLocal[I].Y)/Hardware->RudderTravelCm;
            SmoothedHandRudder=SeaplaneCockpitControls::SmoothAxis(SmoothedHandRudder,
                SeaplaneCockpitControls::ProgressiveAxis(Lever,ControlAirspeed),DeltaSeconds);
            Frame.Yaw=static_cast<float>(SmoothedHandRudder);
        }
        if(HeldSwitch[I]!=ECockpitControl::None)
        {
            FHitResult Hit;
            if(!bGrabbed[I]&&bActionDown[uint8(I==0?EJourneyAction::UseLeft:EJourneyAction::UseRight)]&&PickCockpitControl(I,Hit)==HeldSwitch[I])
                Frame.PitchTrimRate+=HeldSwitch[I]==ECockpitControl::TrimUp?1.f:-1.f;
            else HeldSwitch[I]=ECockpitControl::None;
        }
    }
    // Releasing a handle or losing ownership must never leave a filtered command.
    if(!bHandStick)SmoothedHandStick=FVector2D::ZeroVector;
    if(!bHandRudder)SmoothedHandRudder=0;
    YawAxis=Frame.Yaw;
    Frame.PitchTrimRate=FMath::Clamp(Frame.PitchTrimRate,-1.f,1.f);
    CommandThrottle = FMath::Clamp(CommandThrottle, 0.0f, 1.0f);
    Frame.Throttle = CommandThrottle; Frame.bEngine = bCommandEngine;
    if (!Aircraft->SubmitControls(this, Frame)) { Suspend(TEXT("Aircraft rejected control epoch/frame")); return; }
    bTutorialUsedStick |= FMath::Abs(Frame.Pitch) > .15f || FMath::Abs(Frame.Roll) > .15f;
    bTutorialUsedThrottle |= CommandThrottle > .1f;
    const auto& Applied = Aircraft->FlightModel->GetTelemetry();
    EngineCommandSeconds = bCommandEngine ? EngineCommandSeconds + DeltaSeconds : 0;
    const int32 TrimPercent = FMath::RoundToInt(Applied.PitchTrim*100.0f);
    if (Applied.bControlsReady && TrimPercent != LastDisplayedTrimPercent)
    {
        LastDisplayedTrimPercent = TrimPercent;
        OnJourneyPrompt(State, FString::Printf(TEXT("Pitch trim: %+d%% (%s)"), TrimPercent,
            TrimPercent>0 ? TEXT("nose up") : TrimPercent<0 ? TEXT("nose down") : TEXT("neutral")));
    }
}

void AVRExplorerCharacter::HandleReleasedAction(const FInputActionValue& Value, EJourneyAction Id)
{
    // Canceled triggers may still carry a nonzero source value; never trust that value as
    // a release. Preserve its action type while clearing all analog and edge state.
    FInputActionValue Neutral = Value;
    Neutral.Reset();
    HandleAction(Neutral, Id);
}
void AVRExplorerCharacter::HandleCanceledAction(const FInputActionValue& Value,EJourneyAction Id)
{
    // Losing a mapping/focus while holding L2 must never behave like releasing it.
    if (Id==EJourneyAction::UseLeft||(bFlatDevelopment&&Id==EJourneyAction::TeleportAim)) Teleport->Cancel();
    HandleReleasedAction(Value,Id);
}
bool AVRExplorerCharacter::IsGangwayOperatorReady() const
{
    FTransform View;
    return State==EExplorerState::Seated&&bInputReady&&HasFocusAndControllers()&&ReadViewPose(View)
        &&!bReferenceResetPending&&!bGrabbed[0]&&!bGrabbed[1]
        &&GripValues[0]<=GripReleaseThreshold&&GripValues[1]<=GripReleaseThreshold
        &&FlightAxis.IsNearlyZero(0.001f)&&FMath::Abs(YawAxis)<=0.001f&&FMath::Abs(ThrottleRate)<=0.001f
        &&!bActionDown[static_cast<uint8>(EJourneyAction::TrimUp)]&&!bActionDown[static_cast<uint8>(EJourneyAction::TrimDown)]
        &&HeldSwitch[0]==ECockpitControl::None&&HeldSwitch[1]==ECockpitControl::None
        &&CommandThrottle<=0.001f&&!bCommandEngine
        &&IsValid(Aircraft)&&Aircraft->FlightModel&&!Aircraft->FlightModel->HasPropellerHazard();
}
void AVRExplorerCharacter::HandleAction(const FInputActionValue& Value, EJourneyAction Id)
{
    const uint8 Index = static_cast<uint8>(Id);
    // Old serialized bindings and direct callbacks cannot bypass physical cockpit
    // operation. Desktop diagnostics remain explicitly isolated behind -flat.
    if(!bFlatDevelopment&&(Id==EJourneyAction::FlightPitchRoll||Id==EJourneyAction::FlightYaw||Id==EJourneyAction::Throttle
        ||Id==EJourneyAction::QuickStart||Id==EJourneyAction::MoorToggle||Id==EJourneyAction::TrimUp||Id==EJourneyAction::TrimDown
        ||Id==EJourneyAction::ExitVehicle||Id==EJourneyAction::Recenter))
    {bActionDown[Index]=false;return;}
    // Completed/Canceled zero values are command neutralization, not raw key release proof.
    if (bAnalogReleaseRequired[Index])
    {
        if (Value.GetMagnitude() >= .75f && !bActionDown[Index])
        {
            bActionDown[Index]=true;
            UE_LOG(LogVRExplorer,Log,TEXT("SENSE_INPUT_WAIT_RELEASE action=%s"),UJourneyInputConfig::ActionName(Id));
            if (!bFlatDevelopment && Id==EJourneyAction::UseLeft && (State==EExplorerState::OnFoot || State==EExplorerState::Approaching))
                OnJourneyPrompt(State,TEXT("L2 detected. Fully release L2 once, then hold it again to aim the teleport arc."));
            if (!bFlatDevelopment && State==EExplorerState::Seated)
            {
                if(Id==EJourneyAction::GrabLeft)OnJourneyPrompt(State,TEXT("L1 detected. Fully release L1 once, then point at or reach for a cockpit handle and hold L1 to grab."));
                if(Id==EJourneyAction::GrabRight)OnJourneyPrompt(State,TEXT("R1 detected. Fully release R1 once, then point at or reach for a cockpit handle and hold R1 to grab."));
            }
        }
        return;
    }
    const bool bDown = Value.GetMagnitude() >= 0.75f;
    const bool bPressed = bDown && !bActionDown[Index];
    if (bPressed && Id!=EJourneyAction::Move && Id!=EJourneyAction::Turn && Id!=EJourneyAction::TeleportAim
        && Id!=EJourneyAction::FlightPitchRoll && Id!=EJourneyAction::FlightYaw && Id!=EJourneyAction::Throttle)
        UE_LOG(LogVRExplorer,Log,TEXT("SENSE_INPUT_PRESS action=%s state=%d value=%.3f"),UJourneyInputConfig::ActionName(Id),int32(State),Value.GetMagnitude());
    if (Value.GetMagnitude() <= 0.25f) bActionDown[Index] = false;
    else if (bDown) bActionDown[Index] = true;
    const bool bFoot = State == EExplorerState::OnFoot || State == EExplorerState::Approaching;
    switch (Id)
    {
    case EJourneyAction::Move: MoveAxis = bFoot ? Value.Get<FVector2D>() : FVector2D::ZeroVector; break;
    case EJourneyAction::Turn: TurnAxis = bFoot ? Value.Get<FVector2D>().X : 0; break;
    case EJourneyAction::TeleportAim:
        if (bFlatDevelopment) Teleport->SetAim(bFoot?Value.Get<FVector2D>():FVector2D::ZeroVector);
        else TurnAxis=bFoot?Value.Get<FVector2D>().X:0; // The right stick remains available for snap turning.
        break;
    case EJourneyAction::TeleportCommit: if (bFlatDevelopment&&bFoot&&bPressed) Teleport->RequestCommit();break;
    case EJourneyAction::GrabLeft: GripValues[0] = Value.Get<float>(); break;
    case EJourneyAction::GrabRight: GripValues[1] = Value.Get<float>(); break;
    case EJourneyAction::FlightPitchRoll: FlightAxis = State == EExplorerState::Seated ? Value.Get<FVector2D>() : FVector2D::ZeroVector; break;
    case EJourneyAction::FlightYaw: YawAxis = State == EExplorerState::Seated ? Value.Get<float>() : 0; break;
    case EJourneyAction::Throttle: ThrottleRate = State == EExplorerState::Seated ? Value.Get<float>() : 0; break;
    case EJourneyAction::TrimUp:
    case EJourneyAction::TrimDown:
        // The two held buttons cancel each other. The physics callback integrates
        // the resulting rate; a context/focus clear requires actual key release.
        if (State != EExplorerState::Seated) bActionDown[Index] = false;
        break;
    case EJourneyAction::UseRight:
        if(!bDown)HeldSwitch[1]=ECockpitControl::None;
        if(State==EExplorerState::Seated && bGrabbed[1] && HandControl[1]==ECockpitControl::Stick) break;
        if (bPressed)
        {
            if (bFoot) { if(UseMaintenance(1))break; if (bFlatDevelopment) RequestBoard(); else SelectPointedObject(); }
            else if (State==EExplorerState::Seated&&!bFlatDevelopment) SelectPointedObject();
            else ConfirmSittingOrResume();
        }
        break;
    case EJourneyAction::UseLeft:
        if(!bDown)HeldSwitch[0]=ECockpitControl::None;
        if(State==EExplorerState::Seated && bGrabbed[0] && HandControl[0]==ECockpitControl::Stick) break;
        if(!bFlatDevelopment&&bPressed&&State==EExplorerState::Seated)SelectCockpitObject(0);
        if(bFoot&&bFlatDevelopment&&bPressed&&UseMaintenance(1))break;
        if (bFoot&&!bFlatDevelopment) Teleport->SetTriggerHold(Value.Get<float>());
        if (bFlatDevelopment && bPressed && State==EExplorerState::Seated && IsValid(Aircraft))
        {
            FString Reason;
            Aircraft->ToggleGangway(this,Reason);
            OnJourneyPrompt(State,Reason);
        }
        break;
    case EJourneyAction::ExitVehicle: if (bPressed) RequestExit(); break;
    case EJourneyAction::QuickStart:
        if (bPressed && State == EExplorerState::Seated)
        {
            bCommandEngine = !bCommandEngine;
            EngineCommandSeconds = 0;
            OnJourneyPrompt(State,bCommandEngine?TEXT("Engine starting. Wait for RUNNING and rising RPM."):TEXT("Engine stopped."));
        }
        break;
    case EJourneyAction::MoorToggle:
        if (bPressed && State == EExplorerState::Seated && IsValid(Aircraft))
        {
            FString Reason;
            Aircraft->ToggleMooring(this,Reason);
            OnJourneyPrompt(State,Reason);
        }
        break;
    case EJourneyAction::Jump: if (bFoot) { if (bPressed) Jump(); else if (!bDown) StopJumping(); } break;
    case EJourneyAction::Menu: if (bPressed) Suspend(bFlatDevelopment
        ? TEXT("Menu: F resumes; hold R for 1.5 seconds to return to shore")
        : TEXT("Paused: press R2 to resume; hold Circle for 1.5 seconds to return to shore.")); break;
    case EJourneyAction::Reset:
        if (bPressed)
        {
            FString Reason;
            if (auto* Recovery=GetWorld()->GetSubsystem<URecoveryWorldSubsystem>())
            {
                if (!Recovery->Request(this,Reason)) OnJourneyPrompt(State,Reason);
            }
        }
        break;
    case EJourneyAction::Recenter:
        if (bPressed && State == EExplorerState::Seated)
        {
            RequestSeatRecenter();
        }
        // On foot, no origin reset: physical-floor calibration remains intact.
        break;
    default:
        if (bPressed) UE_LOG(LogVRExplorer, Warning, TEXT("JOURNEY_SLICE_UNIMPLEMENTED action=%s"), UJourneyInputConfig::ActionName(Id));
        break;
    }
}

void AVRExplorerCharacter::Suspend(const FString& Reason)
{
    if (auto* Recovery=GetWorld()->GetSubsystem<URecoveryWorldSubsystem>();Recovery&&Recovery->IsActiveFor(this))
    { Recovery->HoldForInterruption(this,Reason);return; }
    if (State == EExplorerState::Suspended)
    {
        // State already suspended does not imply native Restart left movement
        // disabled. Enforce the live invariant without replacing SavedFootState.
        GetCharacterMovement()->StopMovementImmediately();
        GetCharacterMovement()->DisableMovement();
        GetCharacterMovement()->SetComponentTickEnabled(false);
        return;
    }
    if (State == EExplorerState::OnFoot || State == EExplorerState::Approaching) SaveFootState();
    ResumeState = bFollowingSeat ? ((State == EExplorerState::SeatedCalibrating || !bSeatCalibrated)
        ? EExplorerState::SeatedCalibrating : EExplorerState::Seated) : EExplorerState::OnFoot;
    ClearControls();
    GetCharacterMovement()->StopMovementImmediately(); GetCharacterMovement()->DisableMovement();
    GetCharacterMovement()->SetComponentTickEnabled(false);
    SetState(EExplorerState::Suspended, Reason); FadeTo(1);
}
void AVRExplorerCharacter::OnApplicationDeactivated()
{
    bApplicationActive=false;
    if(bFlatDevelopment||!HasRuntimeFocus())Suspend(bFlatDevelopment?TEXT("Game focus lost. Return to the game and press F to resume."):TEXT("Game focus lost. Close the SteamVR dashboard, release R2, then press R2 to resume."));
}
void AVRExplorerCharacter::OnApplicationReactivated() { bApplicationActive = true; StableSeconds = 0; bStableAnchorSet = false; }
void AVRExplorerCharacter::OnReferenceSpaceReset()
{
    HandleReferenceSpaceReset(RuntimeHasFloor());
}
void AVRExplorerCharacter::HandleReferenceSpaceReset(bool bRuntimeHasFloor)
{
    if (bFlatDevelopment) return;
    // SteamVR commonly refreshes its reference spaces when the headset wakes.
    // Before initial entry there is no accepted world pose to preserve. Do not
    // calibrate against an old off-head pose captured while the headset was idle.
    if(bInitialVRStartPending&&!bFollowingSeat&&bRuntimeHasFloor)
    {
        bFloorReady=true;bLocalFloorFallback=false;TrackingFloorZ=0;
        bReferenceResetPending=false;bHasLastWorldHead=false;
        InitialReadySeconds=0;StableSeconds=0;bStableAnchorSet=false;
        ClearControls();
        ShowReadiness(TEXT("SteamVR floor recognised. Opening the island when tracking is ready."));
        UE_LOG(LogVRExplorer,Display,TEXT("JOURNEY_FLOOR_RESET initial=true runtime_floor=true stale_head_ignored=true"));
        return;
    }
    if (!bReferenceResetPending && bHasLastWorldHead)
    {
        ReferenceHeadWorld = LastWorldHead;
        ReferenceTrackingWorld = LastTrackingWorld;
        ReferenceFloorZ = TrackingFloorZ;
        bReferenceResetPending = true;
    }
    StableSeconds = 0; bStableAnchorSet = false;
    Suspend(TEXT("Play-area origin changed. Hold still briefly, then press R2 to resume."));
}
bool AVRExplorerCharacter::ResolveReferenceSpaceReset(const FTransform& Head,bool bRuntimeHasFloor)
{
    if(!bReferenceResetPending||!SeaplaneSeatMath::IsRigid(Head))return false;
    const FTransform Tracking=bRuntimeHasFloor
        ?SeaplaneSeatMath::PreserveFloorAcrossReferenceReset(ReferenceTrackingWorld,ReferenceHeadWorld,Head,ReferenceFloorZ,0)
        :SeaplaneSeatMath::PreserveHeadAcrossReferenceReset(ReferenceHeadWorld,Head);
    const FVector OldFloorWorld=ReferenceTrackingWorld.TransformPosition(FVector(0,0,ReferenceFloorZ));
    const FVector NewFloorNormal=Tracking.InverseTransformVectorNoScale(ReferenceTrackingWorld.GetUnitAxis(EAxis::Z));
    if(!NewFloorNormal.Equals(FVector::UpVector,.001f))
    {
        bFloorReady=false;Suspend(TEXT("Tracking origin changed; a measured floor needs to be confirmed."));return false;
    }
    TrackingFloorZ=bRuntimeHasFloor?0:Tracking.InverseTransformPosition(OldFloorWorld).Z;
    if(bRuntimeHasFloor){bFloorReady=true;bLocalFloorFallback=false;}
    if(bFollowingSeat&&bSeatCalibrated)
    {
        FTransform Eye;if(!IsValid(Aircraft)||!TryAdjustedSeatEye(Eye))return false;
        SeatCalibration=SeaplaneSeatMath::CalibrationForTrackingWorld(Aircraft->GetCompletedPhysicsWorld(),Eye,Tracking);
    }
    else
    {
        VROrigin->SetWorldTransform(Tracking);SavedFootOrigin=VROrigin->GetRelativeTransform();
    }
    bReferenceResetPending=false;
    UE_LOG(LogVRExplorer,Display,TEXT("JOURNEY_FLOOR_RESET initial=false runtime_floor=%d floor_ready=%d floor_z=%.3f"),bRuntimeHasFloor,bFloorReady,TrackingFloorZ);
    return true;
}
bool AVRExplorerCharacter::ConfirmMeasuredLocalFloor(float FloorZInTrackingCm)
{
    if (!bLocalFloorFallback || bFollowingSeat || !FMath::IsFinite(FloorZInTrackingCm)
        || FMath::Abs(FloorZInTrackingCm) > 300.0f) return false;
    TrackingFloorZ = FloorZInTrackingCm; bFloorReady = true;
    FVector Origin = VROrigin->GetRelativeLocation();
    Origin.Z = -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight() - TrackingFloorZ;
    VROrigin->SetRelativeLocation(Origin);
    return true;
}
void AVRExplorerCharacter::SetState(EExplorerState Next, const FString& Message)
{
    if(Next!=EExplorerState::Suspended)bInitialVRStartPending=false;
    LastReadinessMessage.Reset();
    if (PromptLayer) PromptLayer->ShowTutorial(TEXT(""));
    if (Pointer) Pointer->Hide();
    if (LeftPointer) LeftPointer->Hide();
    State = Next; StateSeconds = 0; ApplyContexts(); OnJourneyPrompt(State, Message);
    UE_LOG(LogVRExplorer, Log, TEXT("JOURNEY_STATE state=%d detail=%s"), static_cast<int32>(State), *Message);
}

bool AVRExplorerCharacter::SelectPointedObject()
{
    if(State==EExplorerState::Seated&&!bFlatDevelopment)return SelectCockpitObject(1);
    if (!bInputReady||!HasFocusAndControllers()||!RightAim->IsTracked()||Teleport->IsEngaged()) return false;
    const bool bFoot=State==EExplorerState::OnFoot||State==EExplorerState::Approaching;
    AActor* Target=bFoot?static_cast<AActor*>(Aircraft.Get()):IsValid(Aircraft)?static_cast<AActor*>(Aircraft->Gangway.Get()):nullptr;
    FHitResult Hit;
    if (!Pointer||!USeaplanePointerComponent::TraceSelectable(GetWorld(),this,RightAim->GetComponentTransform(),Target,PointerBoardingReachCm,Hit)) return false;
    if (bFoot)
    {
        if (BeginBoarding(true)) return true;
        OnJourneyPrompt(State,TEXT("Boarding is unavailable here. Move closer on stable ground; the plane must be moored with its ramp lowered."));
        return false;
    }
    FString Reason;
    const bool Result=State==EExplorerState::Seated&&Aircraft->ToggleGangway(this,Reason);
    OnJourneyPrompt(State,Reason);return Result;
}

ECockpitControl AVRExplorerCharacter::PickCockpitControl(int32 Hand,FHitResult& Hit,bool GrabsOnly) const
{
    if(Hand<0||Hand>1||!IsValid(Aircraft)||!Aircraft->CockpitControls)return ECockpitControl::None;
    const auto* Aim=Hand==0?LeftAim.Get():RightAim.Get();const auto* Grip=Hand==0?LeftGrip.Get():RightGrip.Get();
    return Aircraft->CockpitControls->Pick(const_cast<AVRExplorerCharacter*>(this),Aim->GetComponentTransform(),
        Grip->GetComponentLocation(),CommandThrottle,YawAxis,Hit,GrabsOnly);
}
bool AVRExplorerCharacter::SelectCockpitObject(int32 Hand)
{
    if(Hand<0||Hand>1||State!=EExplorerState::Seated||!bInputReady||!HasFocusAndControllers()||bGrabbed[Hand])return false;
    FHitResult Hit;return ActivateCockpitControl(PickCockpitControl(Hand,Hit),Hand);
}
bool AVRExplorerCharacter::ActivateCockpitControl(ECockpitControl Control,int32 Hand)
{
    if(State!=EExplorerState::Seated||InputEpoch==0||!IsValid(Aircraft)||Hand<0||Hand>1)return false;
    FString Reason;bool Result=false;
    switch(Control)
    {
    case ECockpitControl::Engine:
        bCommandEngine=!bCommandEngine;EngineCommandSeconds=0;Result=true;
        Reason=bCommandEngine?TEXT("Engine starting. Wait for RUNNING and rising RPM. Selecting ENGINE again stops it.")
            :TEXT("Engine switched off. Select ENGINE to restart.");break;
    case ECockpitControl::Mooring:Result=Aircraft->ToggleMooring(this,Reason);break;
    case ECockpitControl::Ramp:Result=Aircraft->ToggleGangway(this,Reason);break;
    case ECockpitControl::TrimUp:case ECockpitControl::TrimDown:
        HeldSwitch[Hand]=Control;Reason=USeaplaneCockpitInteractionComponent::Instruction(Control);Result=true;break;
    case ECockpitControl::Exit:Result=RequestExit();Reason=Result?TEXT("Exiting."):
        TEXT("Exit needs a stopped, moored aircraft, lowered ramp, engine off and clear space.");break;
    case ECockpitControl::Recenter:
        return RequestSeatRecenter();
    case ECockpitControl::Throttle:case ECockpitControl::Stick:case ECockpitControl::Rudder:
        Reason=USeaplaneCockpitInteractionComponent::Instruction(Control);break;
    default:return false;
    }
    OnJourneyPrompt(State,Reason);
    UE_LOG(LogVRExplorer,Log,TEXT("COCKPIT_SELECT hand=%d control=%s accepted=%d"),Hand,USeaplaneCockpitInteractionComponent::Name(Control),Result);
    return Result;
}

bool AVRExplorerCharacter::RequestSeatRecenter()
{
    FTransform Head;
    if(!ReadViewPose(Head)||!HasFocusAndControllers()||!bFloorReady||!bInputReady||bReferenceResetPending)
    {OnJourneyPrompt(State,TEXT("Seat position needs headset and controller tracking. Your current seat is unchanged."));return false;}
    return ApplySeatRecenter(Head);
}
bool AVRExplorerCharacter::ApplySeatRecenter(const FTransform& Head)
{
    if(State!=EExplorerState::Seated||!bSeatCalibrated||!IsValid(Aircraft)||!InputEpoch)return false;
    FString Reason;
    // Check before fading, clearing commands or changing state. A flying/unmoored
    // aircraft cannot complete the dock-only calibration used during boarding.
    if(!Aircraft->CanTransition(Reason))
    {
        OnJourneyPrompt(State,TEXT("Seat position: stop at the dock, secure the mooring and switch the engine off first."));
        UE_LOG(LogVRExplorer,Display,TEXT("SEAT_RECENTER rejected visible=true reason=%s"),*Reason);return false;
    }
    FTransform Eye;
    if(!SeaplaneSeatMath::IsRigid(Head)||!TryAdjustedSeatEye(Eye))
    {OnJourneyPrompt(State,TEXT("Seat position is obstructed. Your current seat is unchanged."));return false;}
    const auto Candidate=SeaplaneSeatMath::Solve(Aircraft->GetCompletedPhysicsWorld(),Aircraft->SeatBaseInPhysics,Eye,Head);
    if(!SeaplaneSeatMath::IsRigid(Candidate.CharacterWorld)||!SeaplaneSeatMath::IsRigid(Candidate.OriginRelative)
        ||!IsHeadClear(SeaplaneSeatMath::Compose(Candidate.TrackingWorld,Head).GetLocation()))
    {OnJourneyPrompt(State,TEXT("Seat position is obstructed. Your current seat is unchanged."));return false;}
    // The explicit click accepts the current sitting pose. Commit only after all
    // checks pass; no dark confirmation state or second trigger press is needed.
    for(int32 I=0;I<2;++I)
    {bGrabbed[I]=false;bGripArmed[I]=false;HandControl[I]=HeldSwitch[I]=ECockpitControl::None;}
    SmoothedHandStick=FVector2D::ZeroVector;SmoothedHandRudder=0;
    SeatCalibration=Head;
    SetActorTransform(Candidate.CharacterWorld,false,nullptr,ETeleportType::TeleportPhysics);
    VROrigin->SetRelativeTransform(Candidate.OriginRelative);
    LastTrackingWorld=Candidate.TrackingWorld;
    LastWorldHead=SeaplaneSeatMath::Compose(Candidate.TrackingWorld,Head);bHasLastWorldHead=true;
    FadeTo(0);OnJourneyPrompt(State,TEXT("Seat position adjusted."));
    UE_LOG(LogVRExplorer,Display,TEXT("SEAT_RECENTER accepted visible=true confirmation_steps=1"));return true;
}

void AVRExplorerCharacter::UpdateInteractionGuide(float DeltaSeconds)
{
    if (bFlatDevelopment||!PromptLayer||!Pointer) return;
    const bool bFoot=State==EExplorerState::OnFoot||State==EExplorerState::Approaching;
    if (bFoot&&!Teleport->IsEngaged())
    {
        const bool Ready=!bAnalogReleaseRequired[static_cast<uint8>(EJourneyAction::UseLeft)];
        PromptLayer->ShowTutorial(Ready?TEXT("LEFT: Hold L2 (front trigger), aim the arc, release to teleport. RIGHT: Point at the plane and pull R2 to board. Look at your controllers for button names.")
            :TEXT("LEFT trigger check: press and FULLY release L2 once to ready teleport. Then hold L2 to aim and release to move. RIGHT: point at the plane and pull R2 to board."));
        if(LeftAim->IsTracked())LeftPointer->UpdateRay(LeftAim->GetComponentTransform(),nullptr,PointerBoardingReachCm);
        else LeftPointer->Hide();
        FString Reason;
        const bool bReach=IsValid(Aircraft)&&Aircraft->CanUseBoardingAccess(Reason)
            &&FVector::Dist(GetActorLocation(),Aircraft->ApproachWorld(GetCapsuleComponent()->GetScaledCapsuleHalfHeight()))<=PointerBoardingReachCm;
        const bool bTarget=RightAim->IsTracked()&&Pointer->UpdateRay(RightAim->GetComponentTransform(),bReach?Aircraft.Get():nullptr,PointerBoardingReachCm);
        if (bTarget!=bPointerTargeted)
        {
            bPointerTargeted=bTarget;
            OnJourneyPrompt(State,bTarget?TEXT("R2 - Board seaplane"):TEXT("Aim at the seaplane to select it."));
        }
        return;
    }
    if (State==EExplorerState::Seated&&IsValid(Aircraft))
    {
        PromptLayer->ShowTutorial(TEXT(""));
        for(int32 I=0;I<2;++I)
        {
            auto* Ray=I==0?LeftPointer.Get():Pointer.Get();auto* Aim=I==0?LeftAim.Get():RightAim.Get();
            FHitResult Hit;const auto Target=(!bGrabbed[I]&&Aim->IsTracked())?PickCockpitControl(I,Hit):ECockpitControl::None;
            if(bGrabbed[I]||!Aim->IsTracked())Ray->Hide();else Ray->UpdateHitRay(Aim->GetComponentTransform(),Hit,Target!=ECockpitControl::None,150);
            if(Target!=HoverControl[I]&&Target!=ECockpitControl::None)OnJourneyPrompt(State,USeaplaneCockpitInteractionComponent::Instruction(Target));
            HoverControl[I]=Target;
        }
        if(Aircraft->CockpitControls)Aircraft->CockpitControls->UpdateVisuals(bCommandEngine,CommandThrottle,YawAxis,
            Aircraft->InputRouter->GetPitchTrimRate(),bGrabbed[0]?HandControl[0]:HoverControl[0],bGrabbed[1]?HandControl[1]:HoverControl[1]);
        SeaplaneFlightTutorial::FProgress Progress;
        FString Reason;
        Progress.bGangwayStowed=!Aircraft->Gangway||Aircraft->Gangway->IsStowedAndClear(Reason);
        Progress.bMoored=Aircraft->DockFixture&&!Aircraft->DockFixture->IsBroken();
        const auto& Telemetry=Aircraft->FlightModel->GetTelemetry();
        Progress.bEngine=bCommandEngine&&Telemetry.EngineMode==static_cast<int32>(SeaplanePowerplant::EMode::Run);
        Progress.bStarting=bCommandEngine&&!Progress.bEngine;
        Progress.bStartFailed=Progress.bStarting&&EngineCommandSeconds>8
            &&Telemetry.EngineMode==static_cast<int32>(SeaplanePowerplant::EMode::Off);
        Progress.bUsedStick=bTutorialUsedStick;Progress.bUsedThrottle=bTutorialUsedThrottle;
        if (auto* Water=GetWorld()->GetSubsystem<UWaterSurfaceSubsystem>())
        {
            const FVector Position=Aircraft->GetCompletedPhysicsWorld().GetLocation();
            Progress.bAirborne=Telemetry.bControlsReady&&Telemetry.AirspeedMps>10
                &&Position.Z-Water->Sample(FVector2D(Position)).Z>300;
        }
        const auto Step=SeaplaneFlightTutorial::Next(Progress);
        TutorialFlightSeconds=Step==SeaplaneFlightTutorial::EStep::Flight?TutorialFlightSeconds+DeltaSeconds:0;
        FlightFeedbackSeconds += DeltaSeconds;
        if (FlightFeedbackSeconds >= .25f)
        {
            FlightFeedbackSeconds = 0;
            if (++FlightLogTicks >= 4)
            {
                FlightLogTicks = 0;
                UE_LOG(LogVRExplorer,Log,TEXT("COCKPIT_FLIGHT engine_command=%d mode=%d rpm=%.0f throttle=%.3f pitch=%.3f roll=%.3f yaw=%.3f speed_mps=%.3f thrust_n=%.1f ready=%d moored=%d left_grab=%d right_grab=%d"),
                    bCommandEngine,Telemetry.EngineMode,Telemetry.EngineRpm,CommandThrottle,Aircraft->InputRouter->GetPitch(),
                    Aircraft->InputRouter->GetRoll(),YawAxis,Telemetry.AirspeedMps,Telemetry.ThrustN,Telemetry.bControlsReady,Progress.bMoored,bGrabbed[0],bGrabbed[1]);
            }
        }
        return;
    }
    Pointer->Hide();LeftPointer->Hide();PromptLayer->ShowTutorial(TEXT(""));
}
void AVRExplorerCharacter::UpdateSenseVisuals()
{
    if(bFlatDevelopment)return;
    const auto* PC=Cast<APlayerController>(GetController());const UPlayerInput* Input=PC?PC->PlayerInput.Get():nullptr;
    const bool Seated=bFollowingSeat;
    LeftSense->Update(HMD->GetComponentLocation(),HMD->GetForwardVector(),Input,LeftGrip->IsTracked(),Seated,bGrabbed[0]);
    RightSense->Update(HMD->GetComponentLocation(),HMD->GetForwardVector(),Input,RightGrip->IsTracked(),Seated,bGrabbed[1]);
}
void AVRExplorerCharacter::OnJourneyPrompt_Implementation(EExplorerState NewState, const FString& Message)
{
    LastJourneyMessage = Message;
    ++JourneyMessageSequence;
    const FString Display=bFlatDevelopment?Message:Message.Replace(TEXT("Use Right"),TEXT("R2")).Replace(TEXT("Use Left"),TEXT("L2"))
        .Replace(TEXT("hold Reset"),TEXT("hold Circle for 1.5 seconds")).Replace(TEXT("release Reset"),TEXT("release Circle"));
    if (PromptLayer) PromptLayer->ShowPrompt(Display,
        NewState != EExplorerState::OnFoot && NewState != EExplorerState::Seated);
}
void AVRExplorerCharacter::FadeTo(float Alpha)
{
    APlayerController* PC = Cast<APlayerController>(GetController());
    if (PC && PC->PlayerCameraManager)
        PC->PlayerCameraManager->StartCameraFade(PC->PlayerCameraManager->FadeAmount, Alpha,
            FMath::Clamp(FadeSeconds, 0.15f, 0.30f), FLinearColor::Black, false, true);
}
void AVRExplorerCharacter::UnPossessed()
{
    Suspend(TEXT("Player possession lost")); RemoveOwnedContexts(); RemoveBindings(); bInputReady = false;
    Super::UnPossessed();
}
void AVRExplorerCharacter::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    if(IsValid(MaintenanceBay))MaintenanceBay->CancelInteraction();
    EndSeatFollow(); RemoveOwnedContexts(); RemoveBindings();
    if (IsValid(Aircraft))
    {
        SeatFollow->RemoveTickPrerequisiteActor(Aircraft);
        Aircraft->RemoveInputPrerequisite(this);
    }
    FCoreDelegates::ApplicationWillDeactivateDelegate.Remove(DeactivatedHandle);
    FCoreDelegates::ApplicationHasReactivatedDelegate.Remove(ReactivatedHandle);
    FCoreDelegates::VRHeadsetRecenter.Remove(ReferenceResetHandle);
    Super::EndPlay(EndPlayReason);
}
