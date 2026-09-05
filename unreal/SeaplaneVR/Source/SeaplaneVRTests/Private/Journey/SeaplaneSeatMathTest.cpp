#if WITH_DEV_AUTOMATION_TESTS

#include "Journey/SeaplaneSeatMath.h"
#include "Misc/AutomationTest.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneJourneySeatMathTest, "SeaplaneVR.Journey.SeatTransformContract",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)

bool FSeaplaneJourneySeatMathTest::RunTest(const FString& Parameters)
{
    const FTransform Physics(FRotator(17, 127, -31), FVector(1180, -640, 240));
    const FTransform Base(FRotator(0, 3, 0), FVector(85, 0, 20));
    const FTransform Eye(FRotator(-2, 7, 0), FVector(94, -2, 109));
    const FTransform Neutral(FRotator(-5, 37, 2), FVector(35, -18, 124));
    const FTransform MovedHead(FRotator(-9, 49, 4), FVector(42, -23, 120));
    const FTransform LeftController(FRotator(4, 25, 11), FVector(64, -38, 94));
    const FTransform RightController(FRotator(7, 59, -9), FVector(71, 8, 88));
    const auto Frame = SeaplaneSeatMath::Solve(Physics, Base, Eye, Neutral);
    const FVector Probes[] = {FVector::ZeroVector, FVector(10, 0, 0), FVector(0, 10, 0), FVector(0, 0, 10)};
    for (const FVector Point : Probes)
    {
        TestTrue(TEXT("Confirmed head maps to adjusted seat eye"),
            Frame.TrackingWorld.TransformPosition(Neutral.TransformPosition(Point)).Equals(
                Physics.TransformPosition(Eye.TransformPosition(Point)), 0.001));
        TestTrue(TEXT("Character/origin hierarchy yields tracking basis once"),
            Frame.CharacterWorld.TransformPosition(Frame.OriginRelative.TransformPosition(Point)).Equals(
                Frame.TrackingWorld.TransformPosition(Point), 0.001));
        for (const FTransform* TrackingPose : {&MovedHead, &LeftController, &RightController})
        {
            // Independent nested point application, without the Compose helper.
            const FVector Expected = Physics.TransformPosition(Eye.TransformPosition(
                Neutral.InverseTransformPosition(TrackingPose->TransformPosition(Point))));
            const FVector Actual = Frame.CharacterWorld.TransformPosition(Frame.OriginRelative.TransformPosition(
                TrackingPose->TransformPosition(Point)));
            TestTrue(TEXT("Nonzero HMD/controllers applied exactly once on banked aircraft"), Actual.Equals(Expected, 0.001));
        }
    }
    const FTransform WrongOrder = Physics * Eye * Neutral.Inverse();
    TestTrue(TEXT("Fixture detects literal transcription of column equations into Unreal order"),
        FVector::Dist(WrongOrder.GetLocation(), Frame.TrackingWorld.GetLocation()) > 10.0);

    const FTransform OldHeadWorld = SeaplaneSeatMath::Compose(Frame.TrackingWorld, MovedHead);
    const FTransform NewHead(FRotator(-9, -13, 4), FVector(-20, 37, 155));
    const FTransform NewTracking = SeaplaneSeatMath::PreserveHeadAcrossReferenceReset(OldHeadWorld, NewHead);
    const FTransform NewCalibration = SeaplaneSeatMath::CalibrationForTrackingWorld(Physics, Eye, NewTracking);
    const auto AfterReset = SeaplaneSeatMath::Solve(Physics, Base, Eye, NewCalibration);
    for (const FVector Point : Probes)
    {
        TestTrue(TEXT("External recenter preserves world head, not an intentional new eye mapping"),
            AfterReset.TrackingWorld.TransformPosition(NewHead.TransformPosition(Point)).Equals(
                OldHeadWorld.TransformPosition(Point), 0.001));
    }
    const FTransform Scaled(FQuat::Identity, FVector::ZeroVector, FVector(1, 1, 2));
    TestFalse(TEXT("Nonrigid socket rejected"), SeaplaneSeatMath::IsRigid(Scaled));
    // Repeated solves have no accumulated attachment/relative-transform state.
    for (int32 Cycle = 0; Cycle < 100; ++Cycle)
    {
        const auto Again = SeaplaneSeatMath::Solve(Physics, Base, Eye, Neutral);
        TestTrue(TEXT("Repeated calibration solve has no drift"), Again.TrackingWorld.Equals(Frame.TrackingWorld, 0.0001));
    }
    return true;
}

#endif
