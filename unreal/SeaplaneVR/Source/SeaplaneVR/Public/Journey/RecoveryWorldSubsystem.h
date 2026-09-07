#pragma once
#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "RecoveryWorldSubsystem.generated.h"

class AVRExplorerCharacter;
class ASeaplaneJourneyAircraft;
class ACharacter;
class UPrimitiveComponent;

enum class ESeaplaneRecoveryPhase : uint8 { Idle, FadeOut, Stabilizing, Held };

// One game-world transaction, advanced only by the possessed explorer's PrePhysics
// tick. No replacement pawn, tracking origin, aircraft, constraint or input producer.
UCLASS()
class SEAPLANEVR_API URecoveryWorldSubsystem : public UWorldSubsystem
{
    GENERATED_BODY()
public:
    virtual bool DoesSupportWorldType(EWorldType::Type WorldType) const override;
    bool Request(AVRExplorerCharacter* Explorer,FString& Reason);
    bool Advance(AVRExplorerCharacter* Explorer,float DeltaSeconds);
    bool ConfirmAfterInterruption(AVRExplorerCharacter* Explorer);
    void HoldForInterruption(AVRExplorerCharacter* Explorer,const FString& Reason);
    bool IsActiveFor(const AVRExplorerCharacter* Explorer) const;
    ESeaplaneRecoveryPhase GetPhase() const { return Phase; }
    uint32 GetCompletedRecoveries() const { return CompletedRecoveries; }
    bool NeedsConfirmation() const { return bNeedsConfirmation; }
    const FString& GetMessage() const { return Message; }
    // Independent native query, also used by collision regression tests. Marker
    // represents a standing capsule centre; every actual floor/head query is repeated.
    static bool ResolveShore(ACharacter* Character,const FTransform& Marker,
        const FTransform& HeadInTracking,const FQuat& FootBasis,double TrackingFloorZ,
        FTransform& CapsuleWorld,FTransform& OriginRelative,FString& Reason);
    // A dock marker is a floor point, not a capsule centre. The caller must first
    // establish that the bound gangway is stationary in its reviewed BOARD pose.
    static bool ResolveDock(const ACharacter* Character,UPrimitiveComponent* Support,const FTransform& FloorMarker,
        const FTransform& HeadInTracking,const FQuat& FootBasis,double TrackingFloorZ,
        FTransform& CapsuleWorld,FTransform& OriginRelative,FString& Reason);
private:
    bool Validate(AVRExplorerCharacter* Explorer,FTransform& Capsule,FTransform& Origin,FString& Reason) const;
    bool Commit(AVRExplorerCharacter* Explorer,const FTransform& Capsule,const FTransform& Origin,FString& Reason);
    void FailHeld(AVRExplorerCharacter* Explorer,const FString& Reason);
    TWeakObjectPtr<AVRExplorerCharacter> Owner;
    TWeakObjectPtr<ASeaplaneJourneyAircraft> Plane;
    ESeaplaneRecoveryPhase Phase=ESeaplaneRecoveryPhase::Idle;
    FTransform ShoreMarker,ReturnedCapsule;
    uint64 PreviousGeneration=0,NewGeneration=0,LastCompletedSequence=0;
    uint32 CompletedRecoveries=0,StableSamples=0;
    float PhaseSeconds=0;
    double FirstStableSimulationTime=0;
    bool bNeedsConfirmation=false;
    FString Message;
};
