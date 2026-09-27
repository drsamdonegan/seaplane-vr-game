#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GameFramework/GameModeBase.h"
#include "Maintenance/SeaplaneRepairState.h"
#include "SeaplaneMaintenanceBay.generated.h"

class UStaticMeshComponent;
class UTextRenderComponent;
class USeaplaneEngineSynthComponent;
class AVRExplorerCharacter;

UCLASS()
class SEAPLANEVR_API ASeaplaneMaintenanceBay : public AActor
{
    GENERATED_BODY()
public:
    ASeaplaneMaintenanceBay();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    UPROPERTY(VisibleAnywhere) TObjectPtr<USceneComponent> BayRoot;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Cowling;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> IgnitionLead;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> OldPlug;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> NewPlug;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> LatchA;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> LatchB;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> TestButton;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> ResetButton;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Propeller;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> SocketGuide;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UTextRenderComponent> Instructions;
    UPROPERTY(VisibleAnywhere) TObjectPtr<USeaplaneEngineSynthComponent> EngineSound;
    UPROPERTY(EditAnywhere,Category="Repair") TArray<FTransform> TrayPoses;
    UPROPERTY(EditAnywhere,Category="Repair") float GrabReachCm=20;
    UPROPERTY(EditAnywhere,Category="Repair") float PointerReachCm=250;
    UPROPERTY(EditAnywhere,Category="Repair") float SnapReachCm=15;
    UPROPERTY(EditAnywhere,Category="Repair") float SnapAngleDegrees=65;

    // Shared by player input and the native interaction tests; no alternate repair path.
    int Pick(const FTransform& Aim,const FVector& Hand,bool GrabsOnly,FHitResult& Hit) const;
    bool TryGrab(int Part,int Hand,const FTransform& HandPose,FString& Message);
    bool Release(int Hand,FString& Message);
    void MoveHeld(int Hand,const FTransform& HandPose,const FTransform* PointerAim=nullptr);
    bool Use(int Target,FString& Message);
    void CancelInteraction();
    void ResetJob();
    FTransform TargetPose(int Part) const;
    FTransform PartPose(int Part) const;
    int HeldBy(int Hand) const { return State.HeldBy(Hand); }
    const SeaplaneRepair::FState& GetRepairState() const { return State; }
    FString StepText() const;
    bool CanSnap(int Part,const FTransform& Pose) const;
    static FString BlockText(SeaplaneRepair::EBlock Block);
    static const TCHAR* PartName(int Part);
    UFUNCTION(BlueprintPure,Category="Repair") FString RepairSnapshot() const;
private:
    UStaticMeshComponent* Part(int Index) const;
    void RefreshPresentation();
    SeaplaneRepair::FState State;
    FTransform Sockets[4],HoldOffsets[2],LatchClosed[2];
    FString LastStep;
    double PropellerAngle=0;
};

// Separate opt-in playtest map, with the existing tracked rig and input assets.
UCLASS()
class SEAPLANEVR_API ASeaplaneWorkshopGameMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ASeaplaneWorkshopGameMode();
};
