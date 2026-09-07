#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "SeaplaneTeleportComponent.generated.h"

class ACharacter;
class AVRExplorerCharacter;
class UPrimitiveComponent;
class UInstancedStaticMeshComponent;
class UStaticMeshComponent;
class UMaterialInstanceDynamic;

USTRUCT(BlueprintType)
struct SEAPLANEVR_API FSeaplaneTeleportSettings
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere,Category="Teleport") float LaunchSpeedCmS=700;
    UPROPERTY(EditAnywhere,Category="Teleport") float MaxRangeCm=700;
    UPROPERTY(EditAnywhere,Category="Teleport") float MaxRiseCm=120;
    UPROPERTY(EditAnywhere,Category="Teleport") float MaxDropCm=200;
    UPROPERTY(EditAnywhere,Category="Teleport") float MaxWadeDepthCm=10;
    UPROPERTY(EditAnywhere,Category="Teleport") float ArcDurationS=1.6f;
    UPROPERTY(EditAnywhere,Category="Teleport") int32 ArcSegments=32;
    UPROPERTY(EditAnywhere,Category="Teleport") float ClearanceCm=2;
    UPROPERTY(EditAnywhere,Category="Teleport") float HeadRadiusCm=10;
    UPROPERTY(EditAnywhere,Category="Teleport") float PreviewRadiusCm=0.5f;
    UPROPERTY(EditAnywhere,Category="Teleport") float MarkerRadiusCm=15;
    bool IsValid() const;
};

// One on-foot transfer under the explorer's existing fade. This never changes
// the XR camera pose, aircraft, tracking floor, world scale or possession.
UCLASS(ClassGroup=(Journey))
class SEAPLANEVR_API USeaplaneTeleportComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    USeaplaneTeleportComponent();
    virtual void BeginPlay() override;
    UPROPERTY(EditDefaultsOnly,Category="Teleport") FSeaplaneTeleportSettings Settings;
    void SetAim(const FVector2D& Value);
    // L2 is held to preview, then released to commit. Context cancellation uses Cancel.
    void SetTriggerHold(float Value);
    bool IsReleasePending() const { return bTriggerRelease; }
    void RequestCommit();
    void Cancel();
    bool Update(float DeltaSeconds,const FTransform& HeadInTracking);
    bool IsEngaged() const { return Phase!=0||Aim.Y>0.5f; }
    bool IsTransitioning() const { return Phase!=0; }
    int32 GetPhase() const { return Phase; }
    bool HasValidDestination() const { return bValidDestination; }
    const FString& GetMessage() const { return Message; }
    FVector GetDestination() const { return Destination; }
    uint32 GetCompletedTransfers() const { return CompletedTransfers; }
    int32 GetPreviewSegments() const;

    static FTransform TrackingOriginAtLanding(const FQuat& Basis,const FVector& HeadInTracking,
        double FloorInTrackingCm,double CapsuleHalfHeightCm);
    // Uses actual scene collision and the active water provider; public for
    // native world tests, not a command that moves a pawn.
    static bool ResolveLanding(UWorld* World,ACharacter* Character,const FHitResult& Hit,
        const FVector& HeadOffsetWorld,const FSeaplaneTeleportSettings& Limits,
        FVector& CapsuleCenter,FString& Reason);
private:
    void HidePreview();
    void Preview(const TArray<FVector>& Points,const FHitResult& Hit,bool bValid);
    UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Arc;
    UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Marker;
    UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> Material;
    TWeakObjectPtr<AVRExplorerCharacter> Explorer;
    FVector2D Aim=FVector2D::ZeroVector;
    FHitResult PendingHit;
    FTransform PendingSurfaceWorld;
    FVector Destination=FVector::ZeroVector;
    bool bCommitRequested=false,bValidDestination=false;
    bool bTriggerAim=false,bTriggerRelease=false;
    int32 Phase=0;
    float PhaseSeconds=0;
    uint32 CompletedTransfers=0;
    FString Message;
};
