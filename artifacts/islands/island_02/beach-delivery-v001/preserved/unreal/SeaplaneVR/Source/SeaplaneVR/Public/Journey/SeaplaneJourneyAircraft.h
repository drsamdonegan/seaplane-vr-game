#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SeaplaneJourneyAircraft.generated.h"

class AVRExplorerCharacter;
class UBoxComponent;
class UFlightInputRouterComponent;
class UPhysicsConstraintComponent;
class USeaplaneAircraftDataAsset;
class USeaplaneFlightModelComponent;
class USeaplaneHydrodynamicsComponent;
class UStaticMeshComponent;
class ASeaplaneGangway;
class USeaplaneCockpitInteractionComponent;
class USeaplaneGunsComponent;

// Game-thread ingress for the one seated producer. The shared flight component
// copies accepted values into the measured POD command queue at PrePhysics.
struct FJourneyControlFrame
{
    uint64 Epoch = 0;
    uint64 Sequence = 0;
    float Pitch = 0, Roll = 0, Yaw = 0, Throttle = 0, PitchTrimRate = 0;
    bool bEngine = false;
    bool bFireHeld = false;
};

// Independent production-path actor. There is no pawn, possession, HMD, input binding,
// scripted pilot or second flight implementation here. The shared kernel/adapter
// owns forces and buoyancy; the explorer alone owns contexts and the tracked rig.
// Existing diagnostic ASeaplaneAircraft remains in its own game mode during this spike.
UCLASS()
class SEAPLANEVR_API ASeaplaneJourneyAircraft : public AActor
{
    GENERATED_BODY()
public:
    ASeaplaneJourneyAircraft();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual float TakeDamage(float Damage,const FDamageEvent& Event,AController* Instigator,AActor* Causer) override;
    bool IsCombatTarget() const;

    UPROPERTY(EditAnywhere, Category="Flight") TObjectPtr<USeaplaneAircraftDataAsset> Data;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Flight") TObjectPtr<UBoxComponent> PhysicsBody;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Boarding") TObjectPtr<UStaticMeshComponent> TraversalCollision;
    UPROPERTY(VisibleAnywhere, Category="Flight") TObjectPtr<UFlightInputRouterComponent> InputRouter;
    UPROPERTY(VisibleAnywhere, Category="Flight") TObjectPtr<USeaplaneFlightModelComponent> FlightModel;
    UPROPERTY(VisibleAnywhere, Category="Flight") TObjectPtr<USeaplaneHydrodynamicsComponent> Hydrodynamics;
    UPROPERTY(VisibleAnywhere, Category="Controls") TObjectPtr<USeaplaneCockpitInteractionComponent> CockpitControls;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Combat") TObjectPtr<USeaplaneGunsComponent> Guns;
    UPROPERTY(VisibleAnywhere, Category="Boarding") TObjectPtr<UPhysicsConstraintComponent> DockFixture;
    UPROPERTY(VisibleAnywhere, Category="Boarding|Gangway") TObjectPtr<UBoxComponent> GangwayClearanceVolume;
    UPROPERTY(EditInstanceOnly, BlueprintReadOnly, Category="Boarding|Gangway") TObjectPtr<ASeaplaneGangway> Gangway;

    // Author from reviewed sockets relative to PhysicsBody, in CENTIMETRES. Defaults
    // deliberately cannot authorize boarding. Visual assets are composed in the BP through
    // MCP, with no collision/rig tick; no asset edits are performed by this source spike.
    UPROPERTY(EditAnywhere, Category="Boarding") FTransform SeatBaseInPhysics;
    UPROPERTY(EditAnywhere, Category="Boarding") FTransform SeatEyeInPhysics;
    UPROPERTY(EditAnywhere, Category="Boarding") FTransform ApproachInPhysics;
    UPROPERTY(EditAnywhere, Category="Boarding") FTransform ExitLeftInPhysics;
    UPROPERTY(EditAnywhere, Category="Boarding") FTransform ExitRightInPhysics;
    UPROPERTY(EditAnywhere, Category="Controls") FTransform StickGripInPhysics;
    UPROPERTY(EditAnywhere, Category="Controls") FTransform ThrottleGripInPhysics;
    UPROPERTY(EditAnywhere, Category="Boarding") bool bReviewedAnchorsAndCockpitClearance = false;
    // Explicit fixed-world transition fixture; release/near-berth capture use M.
    // Physical rope/cleat compliance is not implemented by this fixture.
    UPROPERTY(EditAnywhere, Category="Boarding|Fixture") bool bStartWithDockFixture = false;
    // Legacy serialized fields retained for old fixture assets. These fields do not
    // authorize departure; the bound physical Gangway's actual poses/queries do.
    UPROPERTY(EditAnywhere, Category="Boarding|Gangway") bool bReviewedGangwayStowed = false;
    UPROPERTY(EditAnywhere, Category="Boarding|Gangway") bool bReviewedGangwayClearanceVolume = false;
    // The pose alone is insufficient: read the actual imported bow socket from
    // this actor's nonphysical visual component and compare it with the reviewed
    // physics-relative authoring value before capturing the original berth.
    // Retain the legacy reflected field for old maps, but never serialize or use
    // its instance pointer: Blueprint construction replaces SCS components.
    UPROPERTY(Transient, meta=(DeprecatedProperty, DeprecationMessage="Use ResolveMooringSocketSource"))
    TObjectPtr<UStaticMeshComponent> MooringSocketSource;
    UFUNCTION(BlueprintPure, Category="Boarding|Mooring")
    UStaticMeshComponent* ResolveMooringSocketSource() const;
    UPROPERTY(EditAnywhere, Category="Boarding|Mooring") FName MooringSocketName = TEXT("MooringSocket");
    UPROPERTY(EditAnywhere, Category="Boarding|Mooring") FTransform MooringSocketInPhysics;
    UPROPERTY(EditAnywhere, Category="Boarding|Mooring") bool bReviewedMooringSocket = false;

    bool IsSetupReady(FString& Reason) const;
    bool CanTransition(FString& Reason) const;
    bool CanUseBoardingAccess(FString& Reason) const;
    bool CanOperateGangway(AVRExplorerCharacter* Producer, FString& Reason) const;
    bool ToggleGangway(AVRExplorerCharacter* Producer, FString& Reason);
    FTransform GetCompletedPhysicsWorld() const { return CompletedPhysicsWorld; }
    uint64 GetCompletedPhysicsFrame() const { return CompletedPhysicsFrame; }
    FVector ApproachWorld(float CapsuleHalfHeightCm) const;
    uint64 ClaimControls(AVRExplorerCharacter* ControlProducer);
    void ReleaseControls(AVRExplorerCharacter* ControlProducer);
    bool SubmitControls(AVRExplorerCharacter* ControlProducer, const FJourneyControlFrame& Frame);
    bool ToggleMooring(AVRExplorerCharacter* ControlProducer, FString& Reason);
    void AddInputPrerequisite(AActor* ControlProducer);
    void RemoveInputPrerequisite(AActor* ControlProducer);

private:
    friend class URecoveryWorldSubsystem;
    void Neutralize();
    bool ReadReviewedMooringSocket(FTransform& WorldSocket) const;
    TWeakObjectPtr<AVRExplorerCharacter> ControlOwner;
    FTransform CompletedPhysicsWorld;
    FTransform OriginalBerthWorld;
    FTransform OriginalBerthSocketWorld;
    uint64 CompletedPhysicsFrame = 0;
    uint64 ControlEpoch = 0;
    uint64 LastSequence = 0;
    bool bFixtureInstalled = false;
    bool bConfigured = false;
    bool bBerthKnown = false;
    bool bRequiresPhysicalGangway = false;
};
