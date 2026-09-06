#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Engine/World.h"
#include "Water/FlatWaterProvider.h"
#include "Water/WaterSurfaceSubsystem.h"

// GAME-RUNBOOK P0.E1: the flat provider returns sea level and an up normal everywhere, at any
// time, and the world subsystem hands out a provider by default.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(
    FSeaplaneFlatWaterProviderTest,
    "SeaplaneVR.Water.FlatProvider",
    EAutomationTestFlags_ApplicationContextMask
        | EAutomationTestFlags::ProductFilter)

bool FSeaplaneFlatWaterProviderTest::RunTest(const FString& Parameters)
{
    UFlatWaterProvider* Provider = NewObject<UFlatWaterProvider>();
    TestNotNull(TEXT("flat provider constructs"), Provider);
    if (Provider == nullptr)
    {
        return false;
    }

    const IWaterSurfaceProvider* Interface = Cast<IWaterSurfaceProvider>(Provider);
    TestNotNull(TEXT("flat provider implements IWaterSurfaceProvider"), Interface);

    const FVector2D Points[] = {
        FVector2D(0.0, 0.0), FVector2D(100.0, 0.0), FVector2D(0.0, 100.0),
        FVector2D(-2500.0, 1300.0), FVector2D(60000.0, -60000.0), FVector2D(1.5, 1.5),
        FVector2D(-1.0e6, 1.0e6), FVector2D(42.0, -42.0), FVector2D(12345.0, 6789.0),
        FVector2D(-9.0, 0.5)};
    const double Times[] = {0.0, 12.5, 3600.0};

    for (const double Time : Times)
    {
        for (const FVector2D& XY : Points)
        {
            const FWaterSurfaceSample S = Provider->SampleSurface(XY, Time);
            TestEqual(TEXT("flat Z is sea level"), S.Z, Provider->SeaLevelCm, 1.0e-3f);
            TestTrue(TEXT("flat normal is up"), S.Normal.Equals(FVector::UpVector, 1.0e-4));
            TestTrue(TEXT("flat velocity is zero"), S.Velocity.IsNearlyZero());
        }
    }

    Provider->SeaLevelCm = 250.0f;
    TestEqual(TEXT("sea level is honoured"), Provider->SampleSurface(FVector2D::ZeroVector, 0.0).Z, 250.0f, 1.0e-3f);

    // The subsystem exists on whatever world the test context has (editor or game).
    if (GWorld != nullptr)
    {
        UWaterSurfaceSubsystem* Subsystem = GWorld->GetSubsystem<UWaterSurfaceSubsystem>();
        TestNotNull(TEXT("water subsystem exists on the current world"), Subsystem);
        if (Subsystem != nullptr)
        {
            TestNotNull(TEXT("subsystem has a default provider"), Subsystem->GetProvider());
            const FWaterSurfaceSample S = Subsystem->Sample(FVector2D(10.0, 10.0));
            TestTrue(TEXT("default provider is flat"), S.Normal.Equals(FVector::UpVector, 1.0e-4));
        }
    }
    return true;
}
#endif
