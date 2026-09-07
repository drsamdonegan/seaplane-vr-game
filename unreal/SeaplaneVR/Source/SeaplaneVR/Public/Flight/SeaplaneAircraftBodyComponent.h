#pragma once
#include "CoreMinimal.h"
#include "Components/BoxComponent.h"
#include "Flight/SeaplaneMassProperties.h"
#include "SeaplaneAircraftBodyComponent.generated.h"

DECLARE_MULTICAST_DELEGATE(FSeaplaneBeforeBodyDestroy);

USTRUCT(BlueprintType)
struct FSeaplaneContactRecord
{
    GENERATED_BODY()
    UPROPERTY(BlueprintReadOnly, Category="Contact") int64 EngineFrame=0;
    UPROPERTY(BlueprintReadOnly, Category="Contact") FVector PointCm=FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="Contact") FVector Normal=FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="Contact") FVector NormalImpulseKgCmS=FVector::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="Contact") FString OtherComponentPath;
    UPROPERTY(BlueprintReadOnly, Category="Contact") int64 OtherComponentId=0;
};

USTRUCT(BlueprintType)
struct FSeaplaneContactCapture
{
    GENERATED_BODY()
    UPROPERTY(BlueprintReadOnly, Category="Contact") bool bActive=false;
    UPROPERTY(BlueprintReadOnly, Category="Contact") bool bOverflow=false;
    UPROPERTY(BlueprintReadOnly, Category="Contact") TArray<FSeaplaneContactRecord> Records;
};

// The callback must detach BEFORE TermBody. PrimitiveComponent's public
// OnComponentPhysicsStateChanged(Destroyed) notification happens after TermBody.
UCLASS()
class SEAPLANEVR_API USeaplaneAircraftBodyComponent : public UBoxComponent
{
    GENERATED_BODY()
public:
    FSeaplaneBeforeBodyDestroy BeforePhysicsStateDestroy;
    FSeaplaneBeforeBodyDestroy MassPropertiesChanged;
    // Before attaching a flight callback. An explicit mesh must contain cooked,
    // rigid, simple convex geometry; nullptr keeps the legacy box fixture.
    bool ConfigureCollisionGeometry(class UStaticMesh* Mesh, const FVector& LegacyHalfExtentCm, FString& Error);
    UFUNCTION(BlueprintPure, Category="Aircraft|Physics") UStaticMesh* GetCollisionMesh() const { return CollisionMesh; }
    virtual UBodySetup* GetBodySetup() override;
    virtual void UpdateBodySetup() override;
    virtual FBoxSphereBounds CalcBounds(const FTransform& LocalToWorld) const override;
    virtual FPrimitiveSceneProxy* CreateSceneProxy() override;
    // Configure only at a completed game-thread boundary, with the flight callback retired.
    bool ConfigureMassProperties(const FSeaplaneMassProperties& Candidate, double AircraftMassKg, FString& Error);
    bool VerifyMassProperties(double AircraftMassKg, FString& Error) const;
    UFUNCTION(BlueprintPure, Category="Aircraft|Physics") FSeaplaneNativeMassProperties GetNativeMassProperties() const;
    // Opt-in GT diagnostic, disabled by default. Native collision notifications are
    // not a persistent contact manifold or a source of flight forces.
    UFUNCTION(BlueprintCallable, Category="Aircraft|Diagnostics") bool BeginContactCapture(int32 Capacity=1024);
    UFUNCTION(BlueprintCallable, Category="Aircraft|Diagnostics") void EndContactCapture();
    UFUNCTION(BlueprintPure, Category="Aircraft|Diagnostics") FSeaplaneContactCapture GetContactCapture() const;
    virtual bool AllowsAsyncPhysicsStateCreation() const override { return false; }
    virtual bool AllowsAsyncPhysicsStateDestruction() const override { return false; }
protected:
    virtual void OnCreatePhysicsState() override;
    virtual void OnDestroyPhysicsState() override;
private:
    UPROPERTY(Transient) TObjectPtr<UStaticMesh> CollisionMesh;
    UPROPERTY(Transient) FSeaplaneMassProperties ConfiguredMass;
    FDelegateHandle MassRecalculatedHandle;
    bool ApplyMassProperties();
    void OnMassRecalculated(FBodyInstance* Instance);
    UFUNCTION() void RecordContact(UPrimitiveComponent* Component,AActor* OtherActor,
        UPrimitiveComponent* OtherComponent,FVector NormalImpulse,const FHitResult& Hit);
    struct FRawContact
    {
        uint64 Frame=0;
        FVector Point,Normal,Impulse;
        TWeakObjectPtr<UPrimitiveComponent> Other;
        uint32 OtherId=0;
    };
    TArray<FRawContact> ContactSamples;
    int32 ContactCapacity=0;
    bool bCapturingContacts=false,bContactOverflow=false,bNotifyBeforeCapture=false;
};
