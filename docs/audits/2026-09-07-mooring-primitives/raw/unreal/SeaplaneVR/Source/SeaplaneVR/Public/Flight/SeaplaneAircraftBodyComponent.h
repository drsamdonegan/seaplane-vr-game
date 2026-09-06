#pragma once
#include "CoreMinimal.h"
#include "Components/BoxComponent.h"
#include "Flight/SeaplaneMassProperties.h"
#include "SeaplaneAircraftBodyComponent.generated.h"

DECLARE_MULTICAST_DELEGATE(FSeaplaneBeforeBodyDestroy);

// The callback must detach BEFORE TermBody. PrimitiveComponent's public
// OnComponentPhysicsStateChanged(Destroyed) notification happens after TermBody.
UCLASS()
class SEAPLANEVR_API USeaplaneAircraftBodyComponent : public UBoxComponent
{
    GENERATED_BODY()
public:
    FSeaplaneBeforeBodyDestroy BeforePhysicsStateDestroy;
    FSeaplaneBeforeBodyDestroy MassPropertiesChanged;
    // Configure only at a completed game-thread boundary, with the flight callback retired.
    bool ConfigureMassProperties(const FSeaplaneMassProperties& Candidate, double AircraftMassKg, FString& Error);
    bool VerifyMassProperties(double AircraftMassKg, FString& Error) const;
    UFUNCTION(BlueprintPure, Category="Aircraft|Physics") FSeaplaneNativeMassProperties GetNativeMassProperties() const;
    virtual bool AllowsAsyncPhysicsStateCreation() const override { return false; }
    virtual bool AllowsAsyncPhysicsStateDestruction() const override { return false; }
protected:
    virtual void OnCreatePhysicsState() override;
    virtual void OnDestroyPhysicsState() override;
private:
    UPROPERTY(Transient) FSeaplaneMassProperties ConfiguredMass;
    FDelegateHandle MassRecalculatedHandle;
    bool ApplyMassProperties();
    void OnMassRecalculated(FBodyInstance* Instance);
};
