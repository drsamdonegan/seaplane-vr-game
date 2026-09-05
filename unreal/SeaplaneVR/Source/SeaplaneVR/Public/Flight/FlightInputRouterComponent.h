#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "FlightInputRouterComponent.generated.h"

// The one place control inputs live. Enhanced Input writes here; the scripted pilot writes
// here; the flight model reads here. Normalised: pitch/roll/yaw in [-1, 1] (nose-up, roll-right,
// yaw-right positive), throttle in [0, 1]. Whoever wrote last wins; the scripted pilot, when
// active, is expected to be the only writer.
UCLASS(ClassGroup = (Seaplane), meta = (BlueprintSpawnableComponent))
class SEAPLANEVR_API UFlightInputRouterComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UFUNCTION(BlueprintCallable, Category = "Flight|Input") void SetPitch(float Value) { Pitch = FMath::Clamp(Value, -1.0f, 1.0f); }
    UFUNCTION(BlueprintCallable, Category = "Flight|Input") void SetRoll(float Value) { Roll = FMath::Clamp(Value, -1.0f, 1.0f); }
    UFUNCTION(BlueprintCallable, Category = "Flight|Input") void SetYaw(float Value) { Yaw = FMath::Clamp(Value, -1.0f, 1.0f); }
    UFUNCTION(BlueprintCallable, Category = "Flight|Input") void SetThrottle(float Value) { Throttle = FMath::Clamp(Value, 0.0f, 1.0f); }
    UFUNCTION(BlueprintCallable, Category = "Flight|Input") void SetPitchTrimRate(float Value) { PitchTrimRate = FMath::Clamp(Value, -1.0f, 1.0f); }
    UFUNCTION(BlueprintCallable, Category = "Flight|Input") void AddThrottle(float Delta) { SetThrottle(Throttle + Delta); }
    UFUNCTION(BlueprintCallable, Category = "Flight|Input") void SetEngineRunning(bool bRunning) { bEngineRunning = bRunning; }

    UFUNCTION(BlueprintPure, Category = "Flight|Input") float GetPitch() const { return Pitch; }
    UFUNCTION(BlueprintPure, Category = "Flight|Input") float GetRoll() const { return Roll; }
    UFUNCTION(BlueprintPure, Category = "Flight|Input") float GetYaw() const { return Yaw; }
    UFUNCTION(BlueprintPure, Category = "Flight|Input") float GetThrottle() const { return Throttle; }
    UFUNCTION(BlueprintPure, Category = "Flight|Input") float GetPitchTrimRate() const { return PitchTrimRate; }
    UFUNCTION(BlueprintPure, Category = "Flight|Input") bool IsEngineRunning() const { return bEngineRunning; }

private:
    UPROPERTY(VisibleAnywhere, Category = "Flight|Input") float Pitch = 0.0f;
    UPROPERTY(VisibleAnywhere, Category = "Flight|Input") float Roll = 0.0f;
    UPROPERTY(VisibleAnywhere, Category = "Flight|Input") float Yaw = 0.0f;
    UPROPERTY(VisibleAnywhere, Category = "Flight|Input") float Throttle = 0.0f;
    UPROPERTY(VisibleAnywhere, Category = "Flight|Input") float PitchTrimRate = 0.0f;
    UPROPERTY(VisibleAnywhere, Category = "Flight|Input") bool bEngineRunning = false;
};
