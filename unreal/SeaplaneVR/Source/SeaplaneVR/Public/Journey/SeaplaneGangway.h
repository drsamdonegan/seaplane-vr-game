#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SeaplaneGangway.generated.h"

class ASeaplaneJourneyAircraft;
class AVRExplorerCharacter;
class UStaticMeshComponent;
class UPrimitiveComponent;

USTRUCT(BlueprintType)
struct FSeaplaneDockAccess
{
    GENERATED_BODY()
    UPROPERTY(BlueprintReadOnly,Category="Boarding") bool bValid=false;
    UPROPERTY(BlueprintReadOnly,Category="Boarding") FString Reason;
    UPROPERTY(BlueprintReadOnly,Category="Boarding") FTransform ApproachFloorWorld;
    UPROPERTY(BlueprintReadOnly,Category="Boarding") FTransform ExitLeftFloorWorld;
    UPROPERTY(BlueprintReadOnly,Category="Boarding") FTransform ExitRightFloorWorld;
    UPROPERTY(BlueprintReadOnly,Category="Boarding") TObjectPtr<UPrimitiveComponent> Support;
};

UENUM(BlueprintType)
enum class ESeaplaneGangwayState : uint8 { Board, MovingToStow, Stowed, MovingToBoard, Blocked, Fault };

// One world-anchored kinematic mechanism. It never writes aircraft controls/forces,
// moves a player, releases a constraint, or treats a reviewed flag as a pose.
UCLASS()
class SEAPLANEVR_API ASeaplaneGangway : public AActor
{
    GENERATED_BODY()
public:
    ASeaplaneGangway();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Category="Gangway") TObjectPtr<USceneComponent> HingeRoot;
    UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Category="Gangway") TObjectPtr<USceneComponent> MovingRoot;
    UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Category="Gangway") TObjectPtr<UStaticMeshComponent> CrossarmRender;
    UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Category="Gangway") TObjectPtr<UStaticMeshComponent> CrossarmQuery;
    UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Category="Gangway") TObjectPtr<UStaticMeshComponent> CrossarmVehicle;
    UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Category="Gangway") TObjectPtr<UStaticMeshComponent> BoardingStepRender;
    UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Category="Gangway") TObjectPtr<UStaticMeshComponent> BoardingStepQuery;
    UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Category="Gangway") TObjectPtr<UStaticMeshComponent> BoardingStepVehicle;
    UPROPERTY(EditInstanceOnly,BlueprintReadOnly,Category="Gangway") TObjectPtr<ASeaplaneJourneyAircraft> Aircraft;
    // Dock floor positions belong to the fixed hinge, never the moving aircraft
    // or raised crossarm. Author from the reviewed deck in centimetres.
    UPROPERTY(EditInstanceOnly,BlueprintReadOnly,Category="Boarding") FTransform ApproachFloorInHinge;
    UPROPERTY(EditInstanceOnly,BlueprintReadOnly,Category="Boarding") FTransform ExitLeftFloorInHinge;
    UPROPERTY(EditInstanceOnly,BlueprintReadOnly,Category="Boarding") FTransform ExitRightFloorInHinge;
    UPROPERTY(EditInstanceOnly,BlueprintReadOnly,Category="Boarding") bool bReviewedDockAccess=false;
    UFUNCTION(BlueprintPure,Category="Boarding") FSeaplaneDockAccess GetDockAccess() const;
    UFUNCTION(BlueprintPure,Category="Gangway") ESeaplaneGangwayState GetGangwayState() const { return State; }
    UFUNCTION(BlueprintPure,Category="Gangway") FString GetGangwayMessage() const { return Message; }
    bool RequestToggle(AVRExplorerCharacter* Producer,FString& Reason);
    bool IsBoardPoseReady(FString& Reason) const;
    bool IsStowedAndClear(FString& Reason) const;

private:
    friend class URecoveryWorldSubsystem;
    bool ReadDefinition(FString& Reason) const;
    bool ReadPose(double Degrees,FString& Reason) const;
    bool ArcIsClear(double From,double To,FString& Reason) const;
    bool HasMotionAuthority(FString& Reason) const;
    void Stop(ESeaplaneGangwayState Next,const FString& Reason);
    static FQuat RotationAt(double Degrees);
    ESeaplaneGangwayState State=ESeaplaneGangwayState::Fault;
    FString Message=TEXT("Gangway has not initialized");
    TWeakObjectPtr<AVRExplorerCharacter> Requester;
    FTransform InitialHingeWorld;
    double ProgressDegrees=0,TargetDegrees=0;
};
