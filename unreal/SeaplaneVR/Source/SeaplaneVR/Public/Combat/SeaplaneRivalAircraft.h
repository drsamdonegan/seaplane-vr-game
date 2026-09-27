#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SeaplaneRivalAircraft.generated.h"

class ASeaplaneJourneyAircraft;
class UBoxComponent;
class USeaplaneGunsComponent;
class UStaticMeshComponent;

UENUM(BlueprintType)
enum class ESeaplaneRivalState : uint8 { Patrol, Attack, Search, BreakAway, ShotDown };

// A single autonomous, banked aircraft. It never possesses an Explorer or enters
// the player aircraft's Chaos/input/boarding ownership contracts.
UCLASS()
class SEAPLANEVR_API ASeaplaneRivalAircraft : public AActor
{
    GENERATED_BODY()
public:
    ASeaplaneRivalAircraft();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual FVector GetVelocity() const override { return Velocity; }
    virtual float TakeDamage(float Damage,const FDamageEvent& Event,AController* Instigator,AActor* Causer) override;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Combat") TObjectPtr<UBoxComponent> Body;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Combat") TObjectPtr<USeaplaneGunsComponent> Guns;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="AI") ESeaplaneRivalState State = ESeaplaneRivalState::Patrol;
    UPROPERTY(EditAnywhere, Category="Patrol") FVector PatrolCenterCm = FVector(117000,156000,24000);
    UPROPERTY(EditAnywhere, Category="Patrol") FVector2D PatrolRadiiCm = FVector2D(310000,115000);
    UPROPERTY(EditAnywhere, Category="Patrol") float PatrolHeadingDegrees = 53.130102f;
    UPROPERTY(EditAnywhere, Category="Flight") float CruiseSpeedCmPerSecond = 6000;
    UPROPERTY(EditAnywhere, Category="Flight") float TurnRateDegrees = 22;
    UPROPERTY(EditAnywhere, Category="Flight") float MinimumAltitudeCm = 9000;
    UPROPERTY(EditAnywhere, Category="AI") float SpottingRangeCm = 150000;
    UPROPERTY(EditAnywhere, Category="AI") float ViewHalfAngleDegrees = 75;
    UPROPERTY(EditAnywhere, Category="AI") float ForgetAfterSeconds = 10;
    UPROPERTY(EditAnywhere, Category="AI") float FiringRangeCm = 90000;
    UPROPERTY(EditAnywhere, Category="AI") float FiringHalfAngleDegrees = 3;
    UPROPERTY(EditAnywhere, Category="AI") float BreakAwayDistanceCm = 24000;
    UPROPERTY(EditAnywhere, Category="AI") float BurstSeconds = 1.0f;
    UPROPERTY(EditAnywhere, Category="AI") float BurstRestSeconds = 1.6f;

    void InitializeFrom(ASeaplaneJourneyAircraft* PlayerAircraft);
    FVector PatrolPoint(double Phase) const;
    bool CanSeeTarget() const;
    static FVector InterceptPoint(const FVector& From,const FVector& Target,const FVector& TargetVelocity,float ProjectileSpeed);
    ASeaplaneJourneyAircraft* GetTarget() const { return Target.Get(); }

private:
    UPROPERTY(Transient) TObjectPtr<ASeaplaneJourneyAircraft> Target;
    UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> VisualParts;
    TWeakObjectPtr<UStaticMeshComponent> Propeller;
    FVector Velocity=FVector::ZeroVector;
    FVector LastSeenPosition=FVector::ZeroVector;
    FVector LastSeenVelocity=FVector::ZeroVector;
    FVector EscapePoint=FVector::ZeroVector;
    float UnseenSeconds=0, StateSeconds=0, BurstClock=0;
    double PatrolPhase=PI;
    bool bVisualsInitialized=false;
    void SetState(ESeaplaneRivalState Next);
    void StepFlight(float Dt,const FVector& Destination);
    void CopyAppearance();
};
