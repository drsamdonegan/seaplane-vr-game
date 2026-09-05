#include "Misc/AutomationTest.h"
#include "Journey/SeaplanePresentationMath.h"

#if WITH_DEV_AUTOMATION_TESTS
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplanePresentationMathTest, "SeaplaneVR.Journey.PresentationMath",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FSeaplanePresentationMathTest::RunTest(const FString& Parameters)
{
    using namespace SeaplanePresentationMath;
    const double Deflection = FMath::DegreesToRadians(20.0);
    const FVector Trailing(-1, 0, 0);
    // Assert physical consequences using Unreal's actual quaternion conventions,
    // not an independently reimplemented Euler/sign formula.
    TestTrue(TEXT("roll right lowers left trailing edge"), AileronLeft(Deflection).RotateVector(Trailing).Z < -0.3);
    TestTrue(TEXT("roll right raises right trailing edge"), AileronRight(Deflection).RotateVector(Trailing).Z > 0.3);
    TestTrue(TEXT("nose up raises elevator trailing edge"), Elevator(Deflection).RotateVector(Trailing).Z > 0.3);
    TestTrue(TEXT("yaw right moves rudder trailing edge right"), Rudder(Deflection).RotateVector(Trailing).Y > 0.3);
    TestTrue(TEXT("opposite commands reverse elevator and rudder"),
        Elevator(-Deflection).RotateVector(Trailing).Z < -0.3 && Rudder(-Deflection).RotateVector(Trailing).Y < -0.3);
    // Source +Y blade becomes Unreal -Y. Its leading edge is +Z after reflection.
    TestTrue(TEXT("propeller blade moves towards its authored leading edge"),
        Propeller(0.01).RotateVector(FVector(0, -1, 0)).Z > 0);

    const FTransform Rest(FRotator(11, 27, -8), FVector(130, 17, 52.5), FVector::OneVector);
    const FVector Base(0, 0, -22.5), Tip(0, 0, 22.5);
    const FTransform Pulled = AroundPivot(Rest, Stick(1, 1, 12, 45), Base);
    TestTrue(TEXT("stick base stays fixed with a nontrivial authored rest pose"),
        Pulled.TransformPosition(Base).Equals(Rest.TransformPosition(Base), 1e-9));
    const FVector TipInRest = Rest.InverseTransformPosition(Pulled.TransformPosition(Tip));
    TestTrue(TEXT("full stick command moves grip back12/right12 cm"),
        FMath::Abs(TipInRest.X + 12) < 1e-9 && FMath::Abs(TipInRest.Y - 12) < 1e-9);
    TestTrue(TEXT("stick retains its physical45cm length"),
        FMath::Abs(FVector::Distance(Pulled.TransformPosition(Tip), Pulled.TransformPosition(Base)) - 45) < 1e-9);
    TestTrue(TEXT("neutral returns exact authored rest"), AroundPivot(Rest, Stick(0, 0, 12, 45), Base).Equals(Rest, 1e-9));
    TestTrue(TEXT("hinged surface preserves authored origin"),
        AroundPivot(Rest, Elevator(Deflection)).GetTranslation().Equals(Rest.GetTranslation(), 1e-9));

    double OneRpm = 0, OnePhase = 0, ManyRpm = 0, ManyPhase = 0;
    AdvanceVisualRotor(1900, 1, 0.35, OneRpm, OnePhase);
    for (int I = 0; I < 120; ++I) AdvanceVisualRotor(1900, 1.0 / 120, 0.35, ManyRpm, ManyPhase);
    TestTrue(TEXT("visual spool is bounded"), OneRpm > 0 && OneRpm < 1900);
    TestTrue(TEXT("completed-time subdivision preserves RPM and rotor orientation"),
        FMath::Abs(OneRpm - ManyRpm) < 1e-8 && Propeller(OnePhase).Equals(Propeller(ManyPhase), 1e-9));
    const double HeldRpm = ManyRpm, HeldPhase = ManyPhase;
    AdvanceVisualRotor(1900, 0, 0.35, ManyRpm, ManyPhase);
    TestTrue(TEXT("zero completed time cannot animate rotor"), ManyRpm == HeldRpm && ManyPhase == HeldPhase);
    AdvanceVisualRotor(0, 5, 0.8, ManyRpm, ManyPhase);
    TestTrue(TEXT("engine-off visual spool decays without reversing"), ManyRpm >= 0 && ManyRpm < 4);
    return true;
}
#endif
