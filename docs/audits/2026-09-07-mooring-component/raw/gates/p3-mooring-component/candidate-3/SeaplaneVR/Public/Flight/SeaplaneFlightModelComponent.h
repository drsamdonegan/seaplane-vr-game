#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "PhysicsEngine/BodyInstance.h"
#include "Flight/SeaplaneChaosAdapter.h"
#include "Water/SeaplaneWaterClock.h"
#include "SeaplaneFlightModelComponent.generated.h"

class UPrimitiveComponent;
class USeaplaneAircraftDataAsset;
class UFlightInputRouterComponent;
class USeaplaneHydrodynamicsComponent;
class UWaterSurfaceSubsystem;
class USeaplaneFlightModelComponent;

// Game-thread callbacks only. The weak registered requester owns scene/fade/clearance
// policy; no callback or UObject is copied into the physics command queue.
enum class ESeaplaneMooringResult : uint8 { Completed, Cancelled, SceneStateUnverified };
DECLARE_DELEGATE_RetVal_TwoParams(bool, FSeaplaneMooringOperation,
    const SeaplanePhysicsBridge::FGameThreadTransitionToken&, FString&);
DECLARE_DELEGATE_ThreeParams(FSeaplaneMooringFinished,
    const SeaplanePhysicsBridge::FGameThreadTransitionToken&, ESeaplaneMooringResult, const FString&);

USTRUCT()
struct FSeaplaneFlightPostPhysicsTick : public FTickFunction
{
    GENERATED_BODY()
    USeaplaneFlightModelComponent* Target = nullptr;
    virtual void ExecuteTick(float DeltaTime, ELevelTick TickType, ENamedThreads::Type CurrentThread,
        const FGraphEventRef& MyCompletionGraphEvent) override;
    virtual FString DiagnosticMessage() override;
};
template<> struct TStructOpsTypeTraits<FSeaplaneFlightPostPhysicsTick> : TStructOpsTypeTraitsBase2<FSeaplaneFlightPostPhysicsTick>
{ enum { WithCopy = false }; };

// Telemetry the game thread can read after each frame (tests, HUD, the scripted pilot).
USTRUCT(BlueprintType)
struct FSeaplaneFlightTelemetry
{
    GENERATED_BODY()
    UPROPERTY(BlueprintReadOnly, Category = "Flight") float AirspeedMps = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") float AltitudeM = 0.0f;       // Z of the CG, metres
    UPROPERTY(BlueprintReadOnly, Category = "Flight") float AlphaDeg = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") float BetaDeg = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") float PitchDeg = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") float RollDeg = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") float HeadingDeg = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Controls") float PitchTrim = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Controls") float EffectivePitch = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") float ThrustN = 0.0f;
    // Mode ordinals follow SeaplanePowerplant::EMode; this is completed solver data.
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Engine") int32 EngineMode = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Engine") double EngineRpm = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Engine") double PropellerPhaseRad = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Engine") double EngineTorqueNm = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Engine") double PropellerLoadNm = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Engine") double BrakePowerW = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Engine") double RotorEnergyJ = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Engine") bool bEngineOverspeed = false;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Engine") bool bEngineFuelLimited = false;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Engine") bool bEngineNonReverseStop = false;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") float LiftN = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Water") float BuoyancyN = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Water") float PlaningLiftN = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Water") float WaterFormAndSkinDragN = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Water") float DisplacedVolumeM3 = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Water") float WettedAreaM2 = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Water") int32 ClampedWaterPanels = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") int32 WetProbes = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") int32 Substeps = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") bool bSawNonFinite = false;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") bool bCompletedPhysicsValid = false;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") bool bControlsReady = false;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") bool bSleeping = false;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") double CompletedSimulationTimeSeconds = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") double LastPhysicsDeltaSeconds = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") FVector VelocityWorldMps = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") FVector AngularVelocityWorldRadps = FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") FTransform CompletedBodyWorld;
};

// GT input publication -> fixed POD queue -> synchronous Chaos PreIntegrate kernel.
// GT PostPhysics publishes completed body pose and the exact consumed solver clock.
// The old immediate callback is available only as an explicitly named diagnostic path.
UCLASS(ClassGroup = (Seaplane), meta = (BlueprintSpawnableComponent))
class SEAPLANEVR_API USeaplaneFlightModelComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    USeaplaneFlightModelComponent();

    void Configure(UPrimitiveComponent* InBody, USeaplaneAircraftDataAsset* InData,
        UFlightInputRouterComponent* InInput, USeaplaneHydrodynamicsComponent* InHydro,
        bool bLegacyImmediateDiagnostic = false);

    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
    virtual void RegisterComponentTickFunctions(bool bRegister) override;
    virtual void OnUnregister() override;

    void PublishAfterPhysics();
    void RequestNeutralReset();
    // Accepts one pending operation. Validate runs at completed PostPhysics and again
    // at the next PrePhysics boundary. Apply runs once at that boundary; its caller
    // must hold the comfort fade and use the native scene-write/constraint API.
    // Completed means a subsequent neutral solve was observed, not just requested.
    // Cancelled guarantees Apply was never invoked. SceneStateUnverified means Apply
    // was entered but failed or lost its completion fence: keep fade/controls held.
    bool RequestMooringTransition(UActorComponent* Requester,
        SeaplanePhysicsBridge::EGameThreadTransition Kind,
        FSeaplaneMooringOperation Validate, FSeaplaneMooringOperation Apply,
        FSeaplaneMooringFinished Finished,
        SeaplanePhysicsBridge::FGameThreadTransitionToken& OutToken, FString& Reason);
    bool CancelMooringTransition(UActorComponent* Requester);
    bool HasPendingMooringTransition() const { check(IsInGameThread()); return Mooring.Token.IsValid(); }
    // Spatial recovery primitive, called on the game thread before StartPhysics,
    // under the journey fade, after validating the destination and releasing constraints.
    // Retires the old solver/body, clears force/velocity/commands and creates a fresh
    // generation. Success is only initialization; wait for completed neutral physics.
    bool ResetRigidStateForRecovery(const FTransform& TargetWorld, FString& Reason);
    int32 GetPendingPhysicsRetirementCount() const;
    bool RetirePhysics();
    void AddPresentationPrerequisite(AActor* Consumer);
    bool IsLegacyImmediateDiagnostic() const { return bLegacyDiagnostic; }
    // Fail closed on missing/stalled physics. An off switch alone is not a stopped propeller.
    bool HasPropellerHazard() const;
    SeaplaneWaterSync::FCompletedPhysicsStep GetCompletedPhysicsStep() const { check(IsInGameThread()); return CompletedStep; }

    UFUNCTION(BlueprintPure, Category = "Flight")
    const FSeaplaneFlightTelemetry& GetTelemetry() const { return Telemetry; }

private:
    void TickSolverPath();
    bool RegisterSolverPath();
    void OnWorldTearDown(UWorld* World);
    void OnApplicationDeactivated();
    void OnApplicationReactivated();
    void CalculateCustomPhysics(float DeltaTime, FBodyInstance* BodyInstance);
    void NeutralizeRouter();
    bool IsMooringContextReady() const;
    void AdvanceMooringBeforePhysics();
    void ObserveMooringAfterPhysics();
    void FinishMooringTransition(ESeaplaneMooringResult Result, const FString& Reason);
    void CancelPendingMooring(const FString& Reason);

    enum class EMooringPhase : uint8 { None, AwaitAck, Validated, Applying, AwaitObservation };
    struct FPendingMooring
    {
        TWeakObjectPtr<UActorComponent> Requester;
        SeaplanePhysicsBridge::FGameThreadTransitionToken Token;
        FSeaplaneMooringOperation Validate, Apply;
        FSeaplaneMooringFinished Finished;
        EMooringPhase Phase = EMooringPhase::None;
        uint64 ValidatedFrame = 0, AppliedAfterCallback = 0;
        bool bSceneOperationInvoked = false;
    } Mooring;
    uint64 MooringSequence = 0;
    bool bDispatchingMooringCallback = false;

    UPROPERTY() TObjectPtr<UPrimitiveComponent> Body;
    UPROPERTY() TObjectPtr<USeaplaneAircraftDataAsset> Data;
    UPROPERTY() TObjectPtr<UFlightInputRouterComponent> Input;
    UPROPERTY() TObjectPtr<USeaplaneHydrodynamicsComponent> Hydro;
    UPROPERTY() TObjectPtr<UWaterSurfaceSubsystem> Water;

    FCalculateCustomPhysics CustomPhysics;
    FSeaplaneFlightTelemetry Telemetry;
    FSeaplaneFlightPostPhysicsTick PostPhysicsTick;
    TUniquePtr<FSeaplaneChaosAdapter> Adapter;
    TArray<FSeaplaneRetirementTicket> Retirements;
    SeaplaneWaterSync::FCompletedPhysicsStep CompletedStep{};
    SeaplanePhysicsBridge::FStepOutput LatestStep{};
    FDelegateHandle BodyDestroyHandle, MassChangedHandle, WorldTearDownHandle, DeactivatedHandle, ReactivatedHandle;
    uint64 BodyGeneration = 0, InputEpoch = 0, InputSequence = 0, ResetAckFrame = 0, ExternalFrame = 0;
    double FrozenSeaLevelM = 0, RunOriginSeconds = 0;
    bool bLegacyDiagnostic = false, bResetRequested = true, bResetPublished = false;
    bool bResumePublished = false, bSuspended = false, bEnding = false, bActivationFailed = false;

    // written on the physics thread, read on the game thread after the step
    struct FSubstepInputs
    {
        float Pitch = 0.0f, Roll = 0.0f, Yaw = 0.0f, Throttle = 0.0f;
        bool bEngine = false;
        double WorldTime = 0.0;
    } SubstepInputs;
    TAtomic<bool> bActive{true};
    TAtomic<int32> SubstepCount{0};
    TAtomic<bool> bNonFinite{false};
    float LastThrustN = 0.0f;
    float LastLiftN = 0.0f;
    float LastAlphaRad = 0.0f;
    float LastBetaRad = 0.0f;
    float LastAirspeed = 0.0f;
    float LastBuoyancyN = 0.0f;
    float LastPlaningLiftN = 0.0f;
    float LastWaterDragN = 0.0f;
    float LastDisplacedVolumeM3 = 0.0f;
    float LastWettedAreaM2 = 0.0f;
    int32 LastClampedWaterPanels = 0;
    int32 LastWetProbes = 0;
};
