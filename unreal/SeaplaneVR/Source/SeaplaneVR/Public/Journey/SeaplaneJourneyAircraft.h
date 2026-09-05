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

// Game-thread ingress for this single-writer slice. This is NOT the spec's final physics
// SPSC command queue; the existing flight component still snapshots its existing router.
struct FJourneyControlFrame
{
    uint64 Epoch = 0;
    uint64 Sequence = 0;
    float Pitch = 0, Roll = 0, Yaw = 0, Throttle = 0;
    bool bEngine = false;
};

// Independent production-path actor. There is no pawn, possession, HMD, input binding,
// scripted pilot or second flight implementation here. The unchanged existing components
// own all forces, buoyancy and the legacy router snapshot.
// Existing diagnostic ASeaplaneAircraft remains in its own game mode during this spike.
UCLASS()
class SEAPLANEVR_API ASeaplaneJourneyAircraft : public AActor
{
    GENERATED_BODY()
public:
    ASeaplaneJourneyAircraft();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;

    UPROPERTY(EditAnywhere, Category="Flight") TObjectPtr<USeaplaneAircraftDataAsset> Data;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Flight") TObjectPtr<UBoxComponent> PhysicsBody;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Boarding") TObjectPtr<UStaticMeshComponent> TraversalCollision;
    UPROPERTY(VisibleAnywhere, Category="Flight") TObjectPtr<UFlightInputRouterComponent> InputRouter;
    UPROPERTY(VisibleAnywhere, Category="Flight") TObjectPtr<USeaplaneFlightModelComponent> FlightModel;
    UPROPERTY(VisibleAnywhere, Category="Flight") TObjectPtr<USeaplaneHydrodynamicsComponent> Hydrodynamics;
    UPROPERTY(VisibleAnywhere, Category="Boarding") TObjectPtr<UPhysicsConstraintComponent> DockFixture;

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
    // Explicit, fixed-world transition fixture only. It is not the production mooring
    // simulation, and this spike does not implement release/return/re-moor acceptance.
    UPROPERTY(EditAnywhere, Category="Boarding|Fixture") bool bStartWithDockFixture = false;

    bool IsSetupReady(FString& Reason) const;
    bool CanTransition(FString& Reason) const;
    FTransform GetCompletedPhysicsWorld() const { return CompletedPhysicsWorld; }
    uint64 GetCompletedPhysicsFrame() const { return CompletedPhysicsFrame; }
    FVector ApproachWorld() const;
    uint64 ClaimControls(AVRExplorerCharacter* ControlProducer);
    void ReleaseControls(AVRExplorerCharacter* ControlProducer);
    bool SubmitControls(AVRExplorerCharacter* ControlProducer, const FJourneyControlFrame& Frame);
    void AddInputPrerequisite(AActor* ControlProducer);
    void RemoveInputPrerequisite(AActor* ControlProducer);

private:
    void Neutralize();
    TWeakObjectPtr<AVRExplorerCharacter> ControlOwner;
    FTransform CompletedPhysicsWorld;
    uint64 CompletedPhysicsFrame = 0;
    uint64 ControlEpoch = 0;
    uint64 LastSequence = 0;
    bool bFixtureInstalled = false;
    bool bConfigured = false;
};
