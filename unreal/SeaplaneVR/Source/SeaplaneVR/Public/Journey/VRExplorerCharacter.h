#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "GameFramework/Character.h"
#include "Journey/JourneyInputConfig.h"
#include "Journey/SeaplaneCockpitInteractionComponent.h"
#include "VRExplorerCharacter.generated.h"

class ASeaplaneJourneyAircraft;
class UCameraComponent;
class UEnhancedInputComponent;
class UMotionControllerComponent;
class UJourneyPromptLayer;
class USeaplaneTeleportComponent;
class USeaplanePointerComponent;
class USeaplaneSenseControllerComponent;
class ASeaplaneMaintenanceBay;

UENUM(BlueprintType)
enum class EExplorerState : uint8
{
    OnFoot, Approaching, Boarding, SeatedCalibrating, Seated, Exiting, Suspended, Recovering
};

UCLASS()
class SEAPLANEVR_API USeaplaneSeatFollowComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    USeaplaneSeatFollowComponent();
    virtual void TickComponent(float DeltaTime, ELevelTick TickType,
        FActorComponentTickFunction* ThisTickFunction) override;
};

// The sole possessed pawn and tracked rig in the opt-in journey world. There is no
// attachment to the aircraft: PostPhysics updates Capsule -> VROrigin explicitly.
UCLASS()
class SEAPLANEVR_API AVRExplorerCharacter : public ACharacter
{
    GENERATED_BODY()
public:
    AVRExplorerCharacter();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;
    virtual void Restart() override;
    virtual void UnPossessed() override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="XR") TObjectPtr<USceneComponent> VROrigin;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="XR") TObjectPtr<UCameraComponent> HMD;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="XR") TObjectPtr<UMotionControllerComponent> LeftGrip;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="XR") TObjectPtr<UMotionControllerComponent> RightGrip;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="XR") TObjectPtr<UMotionControllerComponent> LeftAim;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="XR") TObjectPtr<UMotionControllerComponent> RightAim;
    UPROPERTY(VisibleAnywhere, Category="XR") TObjectPtr<USeaplaneSeatFollowComponent> SeatFollow;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Journey") TObjectPtr<UJourneyPromptLayer> PromptLayer;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Journey") TObjectPtr<USeaplaneTeleportComponent> Teleport;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Journey") TObjectPtr<USeaplanePointerComponent> Pointer;
    UPROPERTY(VisibleAnywhere, Category="Journey") TObjectPtr<USeaplanePointerComponent> LeftPointer;
    UPROPERTY(VisibleAnywhere, Category="XR") TObjectPtr<USeaplaneSenseControllerComponent> LeftSense;
    UPROPERTY(VisibleAnywhere, Category="XR") TObjectPtr<USeaplaneSenseControllerComponent> RightSense;
    UPROPERTY(EditDefaultsOnly, Category="Input") TObjectPtr<UJourneyInputConfig> InputConfig;
    UPROPERTY(EditDefaultsOnly, Category="Input") bool bEnableDesktopFlightFallback = false;
    // Explicit -flat development camera. This is never a tracked HMD or a VR acceptance path.
    UPROPERTY(EditDefaultsOnly, Category="Desktop", meta=(ClampMin="120", ClampMax="200")) float DesktopEyeHeightCm = 170.0f;
    UPROPERTY(EditDefaultsOnly, Category="Desktop", meta=(ClampMin="0.01", ClampMax="2")) float DesktopMouseSensitivity = 0.12f;
    UPROPERTY(EditDefaultsOnly, Category="Comfort", meta=(ClampMin="0.15", ClampMax="0.30")) float FadeSeconds = 0.2f;
    UPROPERTY(EditDefaultsOnly, Category="Controls") float GripAcquireThreshold = 0.75f;
    UPROPERTY(EditDefaultsOnly, Category="Controls") float GripReleaseThreshold = 0.25f;
    UPROPERTY(EditDefaultsOnly, Category="Controls") float GrabReachCm = 12.0f;
    UPROPERTY(EditDefaultsOnly, Category="Controls") float StickTravelCm = 12.0f;
    UPROPERTY(EditDefaultsOnly, Category="Controls") float StickTiltDegrees = 25.0f;
    FVector2D SmoothedHandStick = FVector2D::ZeroVector;
    double SmoothedHandRudder = 0;
    UPROPERTY(EditDefaultsOnly, Category="Controls") float ThrottleTravelCm = 18.0f;
    UPROPERTY(EditDefaultsOnly, Category="Controls") float FallbackThrottlePerSecond = 0.5f;
    UPROPERTY(EditDefaultsOnly, Category="Boarding") float ApproachReachCm = 140.0f;
    UPROPERTY(EditDefaultsOnly, Category="Boarding", meta=(ClampMin="140",ClampMax="1000")) float PointerBoardingReachCm = 800.0f;
    // Numeric limits are not a clearance promise. The actual simple cockpit/world
    // collision must accept the adjusted 10 cm head volume before calibration/follow.
    UPROPERTY(EditDefaultsOnly, Category="Boarding") FVector SeatAdjustmentCm = FVector::ZeroVector;

    UFUNCTION(BlueprintPure, Category="Journey") EExplorerState GetJourneyState() const { return State; }
    // Gameplay diagnostics stay available when the player disables every prompt surface.
    const FString& GetLastJourneyMessage() const { return LastJourneyMessage; }
    uint64 GetJourneyMessageSequence() const { return JourneyMessageSequence; }
    UFUNCTION(BlueprintPure, Category="Journey") bool IsFlatDevelopmentMode() const { return bFlatDevelopment; }
    UFUNCTION(BlueprintCallable, Category="Journey") void SetApproachAircraft(ASeaplaneJourneyAircraft* Candidate);
    UFUNCTION(BlueprintCallable, Category="Journey") bool RequestBoard();
    UFUNCTION(BlueprintCallable, Category="Journey") bool ConfirmSittingOrResume();
    UFUNCTION(BlueprintCallable, Category="Journey") bool RequestExit();
    bool IsGangwayOperatorReady() const;
    // Local fallback requires an explicit measured tracking-space floor plane. Neither
    // guessed standing eye height nor ResetOrientationAndPosition is a floor calibration.
    UFUNCTION(BlueprintCallable, Category="XR") bool ConfirmMeasuredLocalFloor(float FloorZInTrackingCm);
    UFUNCTION(BlueprintNativeEvent, Category="Journey") void OnJourneyPrompt(EExplorerState NewState, const FString& Message);
    virtual void OnJourneyPrompt_Implementation(EExplorerState NewState, const FString& Message);
    void UpdateSeatAfterPhysics(float DeltaSeconds);

private:
    friend class FSeaplaneSenseReleaseTest;
    friend class FSeaplaneSenseMappedInputTest;
    friend class FSeaplaneSenseFlightControlsTest;
    friend class FSeaplaneCombatInputTest;
    friend class FSeaplaneStartupTest;
    friend class FSeaplaneRepairInputTest;
    friend class USeaplaneTeleportComponent;
    friend class URecoveryWorldSubsystem;
    void HandleAction(const FInputActionValue& Value, EJourneyAction Id);
    void HandleReleasedAction(const FInputActionValue& Value, EJourneyAction Id);
    void HandleCanceledAction(const FInputActionValue& Value, EJourneyAction Id);
    bool BeginBoarding(bool bPointed);
    bool SelectPointedObject();
    bool SelectCockpitObject(int32 Hand);
    bool ActivateCockpitControl(ECockpitControl Control, int32 Hand);
    bool RequestSeatRecenter();
    bool ApplySeatRecenter(const FTransform& Head);
    ECockpitControl PickCockpitControl(int32 Hand, FHitResult& Hit, bool GrabsOnly=false) const;
    void UpdateInteractionGuide(float DeltaSeconds);
    bool UpdateMaintenance(float DeltaSeconds);
    bool UseMaintenance(int32 Hand);
    FTransform MaintenanceHandPose(int32 Hand) const;
    void UpdateSenseVisuals();
    void SetState(EExplorerState Next, const FString& Message);
    void ApplyContexts();
    void RemoveOwnedContexts();
    void RemoveBindings();
    void ClearControls();
    void PollAnalogReleaseGuards();
    void UpdateControls(float DeltaSeconds);
    void UpdateOnFoot(float DeltaSeconds, const FTransform& HeadInTracking);
    void Suspend(const FString& Reason);
    void OnApplicationDeactivated();
    void OnApplicationReactivated();
    void OnReferenceSpaceReset();
    void HandleReferenceSpaceReset(bool bRuntimeHasFloor);
    bool ResolveReferenceSpaceReset(const FTransform& Head, bool bRuntimeHasFloor);
    bool ReadViewPose(FTransform& Pose) const;
    void UpdateDesktopView();
    bool HasFocusAndControllers() const;
    bool HasRuntimeFocus() const;
    bool TryInitialVRStart(const FTransform& Head, bool Ready, float DeltaSeconds);
    void ShowReadiness(const FString& Message);
    bool IsHeadClear(const FVector& WorldHead) const;
    bool IsHandReachClear(const FVector& GripWorld, const FVector& AnchorWorld) const;
    bool FindSafeExit(FTransform& ExitCapsuleWorld) const;
    void SaveFootState();
    void RestoreFootMovement();
    void RestoreFootState(const FTransform& CapsuleWorld, const FTransform& HeadInTracking);
    void BeginSeatFollow();
    void EndSeatFollow();
    void FadeTo(float Alpha);
    bool TryAdjustedSeatEye(FTransform& EyeInPhysics) const;

    UPROPERTY() TObjectPtr<ASeaplaneJourneyAircraft> Aircraft;
    UPROPERTY() TObjectPtr<ASeaplaneMaintenanceBay> MaintenanceBay;
    float MaintenanceHoldDistance[2]={75,75};
    UPROPERTY() TObjectPtr<UEnhancedInputComponent> BoundInput;
    TArray<uint32> BindingHandles;
    TArray<EJourneyContext> OwnedContexts;
    EExplorerState State = EExplorerState::OnFoot;
    FString LastJourneyMessage;
    uint64 JourneyMessageSequence = 0;
    EExplorerState ResumeState = EExplorerState::OnFoot;
    FVector2D MoveAxis = FVector2D::ZeroVector;
    FVector2D FlightAxis = FVector2D::ZeroVector;
    float TurnAxis = 0, YawAxis = 0, ThrottleRate = 0;
    int32 LastDisplayedTrimPercent = 0;
    float GripValues[2] = {0, 0};
    bool bActionDown[20] = {};
    bool bAnalogReleaseRequired[20] = {};
    bool bGripArmed[2] = {false, false};
    bool bGrabbed[2] = {false, false};
    bool bStickFireArmed[2] = {false, false};
    bool bDesktopFireArmed = false;
    ECockpitControl HandControl[2] = {ECockpitControl::None,ECockpitControl::None};
    ECockpitControl HeldSwitch[2] = {ECockpitControl::None,ECockpitControl::None};
    ECockpitControl HoverControl[2] = {ECockpitControl::None,ECockpitControl::None};
    FVector GrabLocal[2] = {FVector::ZeroVector, FVector::ZeroVector};
    FQuat StickRotationAtGrab = FQuat::Identity;
    float FlightFeedbackSeconds = 0;
    float EngineCommandSeconds = 0;
    int32 FlightLogTicks = 0;
    float ThrottleAtGrab = 0, CommandThrottle = 0;
    bool bCommandEngine = false;
    bool bTurnArmed = true;
    uint64 InputEpoch = 0, InputSequence = 0;
    uint64 AnalogReleaseBarrierFrame = 0;
    bool bInputReady = false;
    bool bFloorReady = false;
    bool bLocalFloorFallback = false;
    bool bApplicationActive = true;
    bool bFlatDevelopment = false;
    bool bInitialVRStartPending = false;
    float InitialReadySeconds = 0;
    FString LastReadinessMessage;
    bool bFollowingSeat = false;
    bool bSeatCalibrated = false;
    bool bPointerBoarding=false,bPointerTargeted=false;
    bool bTutorialUsedStick=false,bTutorialUsedThrottle=false;
    float TutorialFlightSeconds=0;
    bool bReferenceResetPending = false;
    bool bHasLastWorldHead = false;
    bool bStableAnchorSet = false;
    float TrackingFloorZ = 0, StateSeconds = 0, StableSeconds = 0;
    FTransform StableHeadAnchor;
    FTransform SeatCalibration;
    FTransform LastWorldHead;
    FTransform LastTrackingWorld;
    FTransform ReferenceHeadWorld;
    FTransform ReferenceTrackingWorld;
    float ReferenceFloorZ = 0;
    FTransform SavedFootWorld;
    FTransform SavedFootOrigin;
    FTransform PendingExitWorld;
    EMovementMode SavedMovementMode = MOVE_Walking;
    uint8 SavedCustomMovementMode = 0;
    bool bSavedMovementTick = true;
    bool bSavedPhysicsInteraction = false;
    ECollisionEnabled::Type SavedCollision = ECollisionEnabled::QueryAndPhysics;
    FDelegateHandle DeactivatedHandle, ReactivatedHandle, ReferenceResetHandle;
};
