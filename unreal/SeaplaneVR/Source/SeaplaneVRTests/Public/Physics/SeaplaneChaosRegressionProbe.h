#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"

#include "SeaplaneChaosRegressionProbe.generated.h"

class FSeaplaneChaosRegressionBridge;
struct FSeaplaneChaosRegressionBridgeDeleter
{
    void operator()(FSeaplaneChaosRegressionBridge* Ptr) const;
};
class UBoxComponent;
class UPhysicsConstraintComponent;

/**
 * Development/Test-only runtime probe for the exact synchronous Chaos path used
 * by the future aircraft. It owns no production behavior or tuning.
 */
UCLASS(NotBlueprintable, Transient)
class SEAPLANEVRTESTS_API ASeaplaneChaosRegressionProbe final : public AActor
{
    GENERATED_BODY()

public:
    ASeaplaneChaosRegressionProbe();
    virtual ~ASeaplaneChaosRegressionProbe() override;

    virtual void Tick(float DeltaSeconds) override;

    bool HasPassed() const { return bPassed; }
    bool HasFailed() const { return !Failure.IsEmpty(); }
    const FString& GetFailure() const { return Failure; }
    int32 GetPreRecreateCallbackCount() const { return PreRecreateCallbackCount; }
    int32 GetPostRecreateCallbackCount() const;

protected:
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
    bool ConfigureAndVerifyMassProperties();
    bool FenceBridge(bool bRequireValidBody);
    bool RecreateBodyAndBridge();
    void RegisterForSubsteps();
    void Fail(FString&& Message);

    UPROPERTY(VisibleAnywhere)
    TObjectPtr<UBoxComponent> PhysicsBody;

    UPROPERTY(VisibleAnywhere)
    TObjectPtr<UPhysicsConstraintComponent> Constraint;

    TUniquePtr<FSeaplaneChaosRegressionBridge, FSeaplaneChaosRegressionBridgeDeleter> Bridge;
    FString Failure;
    int32 PreRecreateCallbackCount = 0;
    bool bConstraintActivated = false;
    bool bConstraintBroken = false;
    bool bBodyRecreated = false;
    bool bPassed = false;
};
