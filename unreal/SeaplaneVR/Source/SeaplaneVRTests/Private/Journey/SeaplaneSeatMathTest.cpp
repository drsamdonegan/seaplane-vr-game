#if WITH_DEV_AUTOMATION_TESTS

#include "Journey/SeaplaneSeatMath.h"
#include "Journey/JourneyInputConfig.h"
#include "GameFramework/PlayerInput.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputKeyEventArgs.h"
#include "KeyState.h"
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
    const FTransform TiltedNewHead(FRotator(35,-50,-20),FVector(-20,37,175));
    const FTransform FloorReset=SeaplaneSeatMath::PreserveFloorAcrossReferenceReset(Frame.TrackingWorld,OldHeadWorld,TiltedNewHead,12,0);
    const FVector FloorUp=Frame.TrackingWorld.GetUnitAxis(EAxis::Z);
    TestTrue(TEXT("Head movement cannot rotate a floor reference, including a banked aircraft basis"),FloorReset.GetUnitAxis(EAxis::Z).Equals(FloorUp,.0001));
    for(const FVector P:{FVector::ZeroVector,FVector(80,-40,0),FVector(-30,90,0)})
        TestTrue(TEXT("Runtime floor points stay on the previously accepted floor plane"),
            FMath::Abs(FVector::DotProduct(FloorReset.TransformPosition(P)-Frame.TrackingWorld.TransformPosition(FVector(0,0,12)),FloorUp))<.001);
    const FVector HeadInOldBasis=Frame.TrackingWorld.InverseTransformPosition(FloorReset.TransformPosition(TiltedNewHead.GetLocation()));
    const FVector OldHeadInOldBasis=Frame.TrackingWorld.InverseTransformPosition(OldHeadWorld.GetLocation());
    TestTrue(TEXT("Recenter preserves horizontal head placement"),FVector2D(HeadInOldBasis).Equals(FVector2D(OldHeadInOldBasis),.001));
    TestTrue(TEXT("Real head height above the runtime floor remains visible"),FMath::IsNearlyEqual(HeadInOldBasis.Z-12,TiltedNewHead.GetLocation().Z,.001));
    const FTransform OldReset=SeaplaneSeatMath::PreserveHeadAcrossReferenceReset(OldHeadWorld,TiltedNewHead);
    TestFalse(TEXT("Fixture reproduces the old full-head solve's false floor tilt"),OldReset.GetUnitAxis(EAxis::Z).Equals(FloorUp,.001));
    TestFalse(TEXT("Nonrigid socket rejected"), SeaplaneSeatMath::IsRigid(Scaled));
    // Repeated solves have no accumulated attachment/relative-transform state.
    for (int32 Cycle = 0; Cycle < 100; ++Cycle)
    {
        const auto Again = SeaplaneSeatMath::Solve(Physics, Base, Eye, Neutral);
        TestTrue(TEXT("Repeated calibration solve has no drift"), Again.TrackingWorld.Equals(Frame.TrackingWorld, 0.0001));
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneJourneyAnalogReleaseTest, "SeaplaneVR.Journey.AnalogReleaseContract",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)

bool FSeaplaneJourneyAnalogReleaseTest::RunTest(const FString& Parameters)
{
    UJourneyInputConfig* Config = NewObject<UJourneyInputConfig>();
    UInputAction* Use = NewObject<UInputAction>();
    Use->ValueType = EInputActionValueType::Axis1D;
    UInputMappingContext* Global = NewObject<UInputMappingContext>();
    Global->MapKey(Use, EKeys::Gamepad_RightTriggerAxis);
    Config->Actions.Add(EJourneyAction::UseRight, Use);
    Config->Contexts.Add(EJourneyContext::VRGlobal, Global);
    UPlayerInput* PlayerInput = NewObject<UPlayerInput>();
    TestFalse(TEXT("Absent source is not proof of physical release"),
        Config->AreBoundKeysReleased(PlayerInput, EJourneyAction::UseRight, 0.25f));
    // Create the native key through the public simulated-input API; the key-state map
    // itself is protected in UE 5.8. GetKeyState provides mutable fixture readback.
    PlayerInput->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Gamepad_RightTriggerAxis, IE_Axis, 1.0f));
    FKeyState* KeyState = PlayerInput->GetKeyState(EKeys::Gamepad_RightTriggerAxis);
    if (!TestNotNull(TEXT("Simulated input creates native key state"), KeyState)) return false;
    FKeyState& Key = *KeyState;
    Key.RawValue = FVector(1, 0, 0);
    Key.Value = FVector::ZeroVector; // A canceled/consumed action can report zero while raw key is held.
    TestFalse(TEXT("Processed zero cannot re-arm held Axis1D use"),
        Config->AreBoundKeysReleased(PlayerInput, EJourneyAction::UseRight, 0.25f));
    Key.RawValue = FVector::ZeroVector;
    Key.bWasJustFlushed = true;
    TestFalse(TEXT("Flushed zero cannot re-arm a grip/use"),
        Config->AreBoundKeysReleased(PlayerInput, EJourneyAction::UseRight, 0.25f));
    Key.bWasJustFlushed = false;
    TestTrue(TEXT("Known raw release permits a deliberate later press"),
        Config->AreBoundKeysReleased(PlayerInput, EJourneyAction::UseRight, 0.25f));
    Key.RawValue = FVector(0.8, 0, 0);
    TestFalse(TEXT("A later physical press is no longer released"),
        Config->AreBoundKeysReleased(PlayerInput, EJourneyAction::UseRight, 0.25f));
    TestFalse(TEXT("Wrong/unmapped semantic action remains blocked"),
        Config->AreBoundKeysReleased(PlayerInput, EJourneyAction::GrabRight, 0.25f));
    return true;
}

#endif
