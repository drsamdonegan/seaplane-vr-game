#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "SeaplaneScriptedPilot.generated.h"

class UFlightInputRouterComponent;

USTRUCT(BlueprintType)
struct FScriptedPilotKey
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float Time = 0.0f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float Pitch = 0.0f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float Roll = 0.0f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float Yaw = 0.0f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float Throttle = 0.0f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bEngine = true;
};

// Feeds the input router from a keyframe list (step-held: each key applies until the next), so
// flight tests and perf probes fly the same deterministic path with no human on the stick.
// Keys come from code (tests) or from JSON (-AutoFly[=path], default scripts/game/autofly.json).
UCLASS(ClassGroup = (Seaplane), meta = (BlueprintSpawnableComponent))
class SEAPLANEVR_API USeaplaneScriptedPilot : public UActorComponent
{
    GENERATED_BODY()

public:
    USeaplaneScriptedPilot();

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pilot") TArray<FScriptedPilotKey> Keys;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pilot") bool bLoop = false;

    void SetTarget(UFlightInputRouterComponent* InRouter) { Router = InRouter; }
    bool LoadFromJsonFile(const FString& Path);
    void Start();
    void Stop() { bRunning = false; }
    bool IsRunning() const { return bRunning; }
    float GetElapsed() const { return Elapsed; }

    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
    UPROPERTY() TObjectPtr<UFlightInputRouterComponent> Router;
    float Elapsed = 0.0f;
    bool bRunning = false;
};
