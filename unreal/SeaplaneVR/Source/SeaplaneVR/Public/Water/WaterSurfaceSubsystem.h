#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "Water/WaterSurfaceProvider.h"
#include "WaterSurfaceSubsystem.generated.h"

// The one place the world's water surface is looked up. Defaults to the flat provider; a
// Gerstner provider (or anything implementing IWaterSurfaceProvider) is installed with
// SetProvider. Callers never hold the provider -- they ask the subsystem each time, so a swap
// mid-session (a null test with flat water, say) reaches every hull and every material at once.
UCLASS()
class SEAPLANEVR_API UWaterSurfaceSubsystem : public UWorldSubsystem
{
    GENERATED_BODY()

public:
    virtual void Initialize(FSubsystemCollectionBase& Collection) override;

    const IWaterSurfaceProvider* GetProvider() const;

    // ProviderObject must implement IWaterSurfaceProvider; anything else is refused and logged.
    void SetProvider(UObject* InProviderObject);

    // Convenience: sample at the world's current time.
    FWaterSurfaceSample Sample(const FVector2D& XYcm) const;

private:
    UPROPERTY()
    TObjectPtr<UObject> ProviderObject;
};
