#pragma once
#include "CoreMinimal.h"
#include "Components/BoxComponent.h"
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
    virtual bool AllowsAsyncPhysicsStateCreation() const override { return false; }
    virtual bool AllowsAsyncPhysicsStateDestruction() const override { return false; }
protected:
    virtual void OnDestroyPhysicsState() override;
};
