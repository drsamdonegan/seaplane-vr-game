#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "SeaplaneGunsComponent.generated.h"

class UInstancedStaticMeshComponent;
class UProceduralMeshComponent;
class USoundBase;
class USoundAttenuation;
class UStaticMesh;
class UMaterialInterface;

// One bounded projectile pool per aircraft. All traces and damage run on the game
// thread after movement; neither the meshes nor the guns add flight-body mass.
UCLASS(ClassGroup=(Seaplane), meta=(BlueprintSpawnableComponent))
class SEAPLANEVR_API USeaplaneGunsComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    USeaplaneGunsComponent();
    virtual void BeginPlay() override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

    UPROPERTY(EditAnywhere, Category="Guns") FVector MuzzleLeftCm = FVector(245,-180,24);
    UPROPERTY(EditAnywhere, Category="Guns") FVector MuzzleRightCm = FVector(245,180,24);
    UPROPERTY(EditAnywhere, Category="Guns", meta=(ClampMin="1",ClampMax="20")) float RoundsPerSecond = 10;
    UPROPERTY(EditAnywhere, Category="Guns", meta=(ClampMin="1000")) float BulletSpeedCmPerSecond = 70000;
    UPROPERTY(EditAnywhere, Category="Guns", meta=(ClampMin="1000")) float RangeCm = 140000;
    UPROPERTY(EditAnywhere, Category="Guns", meta=(ClampMin="0")) float DamagePerBullet = 5;
    UPROPERTY(EditAnywhere, Category="Combat", meta=(ClampMin="1")) float MaxHealth = 100;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Combat") float Health = 100;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Combat") int32 RoundsFired = 0;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Combat") int32 Hits = 0;
    UPROPERTY(EditAnywhere, Category="Combat") bool bEnabled = true;

    void SetFiring(bool bHeld);
    bool IsFiring() const { return bTriggerHeld && bEnabled && Health > 0; }
    float ReceiveDamage(float Amount);
    void Repair();
    int32 LiveProjectileCount() const { return Bullets.Num(); }
    FVector MuzzleWorld(int32 Side) const;
    void IgnoreActor(AActor* Actor);

private:
    struct FBullet { FVector Position, Direction; float RemainingCm; };
    struct FFlash { FVector Position; float Seconds; float SizeCm; };
    TArray<FBullet> Bullets;
    TArray<FFlash> Flashes;
    TArray<TWeakObjectPtr<AActor>> IgnoredActors;
    UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Tracers;
    UPROPERTY(Transient) TObjectPtr<UProceduralMeshComponent> GunMesh;
    UPROPERTY(Transient) TObjectPtr<USoundBase> Gunshot;
    UPROPERTY(Transient) TObjectPtr<USoundAttenuation> GunAttenuation;
    bool bTriggerHeld = false;
    float Cooldown = 0;
    float MuzzleFlashSeconds = 0;
    void FirePair();
    void InitializeVisuals();
    void DrawProjectiles();
};
