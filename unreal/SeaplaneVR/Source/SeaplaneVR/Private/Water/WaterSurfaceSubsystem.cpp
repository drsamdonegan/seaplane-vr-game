#include "Water/WaterSurfaceSubsystem.h"

#include "Engine/World.h"
#include "Water/FlatWaterProvider.h"

DEFINE_LOG_CATEGORY_STATIC(LogSeaplaneWater, Log, All);

FWaterSurfaceSample UFlatWaterProvider::SampleSurface(const FVector2D& XYcm, double TimeSeconds) const
{
    FWaterSurfaceSample Sample;
    Sample.Z = SeaLevelCm;
    Sample.Normal = FVector::UpVector;
    Sample.Velocity = FVector::ZeroVector;
    return Sample;
}

void UWaterSurfaceSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
    Super::Initialize(Collection);
    ProviderObject = NewObject<UFlatWaterProvider>(this, TEXT("DefaultFlatWater"));
}

const IWaterSurfaceProvider* UWaterSurfaceSubsystem::GetProvider() const
{
    return Cast<IWaterSurfaceProvider>(ProviderObject.Get());
}

void UWaterSurfaceSubsystem::SetProvider(UObject* InProviderObject)
{
    if (InProviderObject == nullptr || Cast<IWaterSurfaceProvider>(InProviderObject) == nullptr)
    {
        UE_LOG(LogSeaplaneWater, Error,
            TEXT("SetProvider refused: %s does not implement IWaterSurfaceProvider"),
            InProviderObject ? *InProviderObject->GetName() : TEXT("null"));
        return;
    }
    ProviderObject = InProviderObject;
    UE_LOG(LogSeaplaneWater, Log, TEXT("Water surface provider is now %s"), *InProviderObject->GetName());
}

FWaterSurfaceSample UWaterSurfaceSubsystem::Sample(const FVector2D& XYcm) const
{
    const IWaterSurfaceProvider* Provider = GetProvider();
    const UWorld* World = GetWorld();
    const double Time = World ? World->GetTimeSeconds() : 0.0;
    return Provider ? Provider->SampleSurface(XYcm, Time) : FWaterSurfaceSample();
}
