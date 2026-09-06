#include "Misc/AutomationTest.h"
#include "Journey/SeaplanePresentationMath.h"
#include "Journey/SeaplaneInstrumentMath.h"
#include "Journey/SeaplaneCockpitControlMath.h"
#include <limits>

#if WITH_DEV_AUTOMATION_TESTS
#include "SeaplaneInstrumentMotionTest.h"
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

    using namespace SeaplaneCockpitControls;
    const FTransform Idle(FRotator(11,27,-8),FVector(120,-45,55));
    const FTransform Full=ThrottlePose(Idle,1,18);
    TestTrue(TEXT("old idle-only12cm grab radius misses actual full-throttle18cm lever"),
        FVector::Dist(Full.GetLocation(),Idle.GetLocation())>12);
    bool bRegrabEverySetting=true;
    for (double Setting : {0.0,0.25,0.5,0.75,1.0})
    {
        const FTransform Target=ThrottlePose(Idle,Setting,18);
        const FVector ActualHandle=Idle.TransformPosition(FVector(Setting*18,0,0));
        bRegrabEverySetting &= Target.GetLocation().Equals(ActualHandle,1e-9)
            &&FMath::Abs(ThrottleFromHand(Idle,ActualHandle,ActualHandle,Setting,18)-Setting)<1e-12;
    }
    TestTrue(TEXT("grip target follows every retained lever position and regrab does not jump"),bRegrabEverySetting);
    const FVector Along=Idle.GetUnitAxis(EAxis::X),Across=Idle.GetUnitAxis(EAxis::Y);
    TestTrue(TEXT("pulling regrabbed full throttle back9cm yields half power"),
        FMath::Abs(ThrottleFromHand(Idle,Full.GetLocation(),Full.GetLocation()-Along*9,1,18)-.5)<1e-12);
    TestTrue(TEXT("transverse hand motion cannot change retained throttle"),
        FMath::Abs(ThrottleFromHand(Idle,Full.GetLocation(),Full.GetLocation()+Across*12,1,18)-1)<1e-12);
    TestEqual(TEXT("forward overshoot is mechanically limited to full"),
        ThrottleFromHand(Idle,Full.GetLocation(),Full.GetLocation()+Along*40,1,18),1.0);
    TestEqual(TEXT("backward overshoot is mechanically limited to idle"),
        ThrottleFromHand(Idle,Full.GetLocation(),Full.GetLocation()-Along*40,1,18),0.0);
    const FTransform MovingBody(FRotator(9,123,-17),FVector(14000,-28000,830));
    const FVector WorldAtGrab=MovingBody.TransformPosition(Full.GetLocation());
    const FVector WorldPulled=MovingBody.TransformPosition(Full.GetLocation()-Along*9);
    TestTrue(TEXT("moving and banked aircraft basis preserves physical throttle delta"),
        FMath::Abs(ThrottleFromHand(Idle,MovingBody.InverseTransformPosition(WorldAtGrab),
            MovingBody.InverseTransformPosition(WorldPulled),1,18)-.5)<1e-10);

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

    // The actual dial basis and completed-publication state used by the live
    // component. Values are independently chosen physical unit examples.
    using namespace SeaplaneInstruments;
    FSeaplaneFlightTelemetry T;
    T.AirspeedMps = 51.444444f; T.AltitudeM = 304.8f;
    T.VelocityWorldMps = FVector(51, 0, 5.08); T.HeadingDeg = -90; T.BetaDeg = 0;
    T.bCompletedPhysicsValid = true; T.bControlsReady = false;
    T.CompletedSimulationTimeSeconds = .01;
    FReadings Gauges;
    TestTrue(TEXT("finite completed flight values can drive gauges"), Read(T, Gauges));
    TestTrue(TEXT("airspeed displays100knots"), FMath::Abs(Gauges.Values[Airspeed] - 100) < .0001);
    TestTrue(TEXT("sea-datum altitude displays1000feet"), FMath::Abs(Gauges.Values[Altitude] - 1000) < .001);
    TestTrue(TEXT("climb uses solved velocity, displaying1000ft/min"), FMath::Abs(Gauges.Values[VerticalSpeed] - 1000) < 1e-9);
    TestEqual(TEXT("negative world yaw wraps to west270"), Gauges.Values[Heading], 270.0);
    TestTrue(TEXT("positive90 moves needle from face-right to face-up"),
        NeedleRotation(90).RotateVector(FVector::RightVector).Equals(FVector(.5, 0, FMath::Sqrt(.75)), 1e-9));
    TestTrue(TEXT("double precision axis produces a unit needle quaternion"), FMath::Abs(NeedleRotation(225).SizeSquared() - 1) < 1e-14);
    const FBox Circle = NeedleSweepBounds(FBox(FVector(0,3,0), FVector(0,3,0)), FTransform::Identity);
    TestTrue(TEXT("full needle sweep has the expected tilted circle extents"),
        Circle.GetCenter().IsNearlyZero(1e-9) && Circle.GetExtent().Equals(FVector(1.5,3,1.5*FMath::Sqrt(3.0)),1e-9));
    const FBox AsymmetricNeedle(FVector(-.061,-.6,-.070), FVector(.061,3.64,.070));
    const FBox Envelope = NeedleSweepBounds(AsymmetricNeedle, Rest);
    bool bEnclosesAll = true;
    for (int32 Angle = 0; Angle < 360; ++Angle)
        for (int32 Corner = 0; Corner < 8; ++Corner)
        {
            const FVector V((Corner&1) ? AsymmetricNeedle.Max.X : AsymmetricNeedle.Min.X,
                (Corner&2) ? AsymmetricNeedle.Max.Y : AsymmetricNeedle.Min.Y,
                (Corner&4) ? AsymmetricNeedle.Max.Z : AsymmetricNeedle.Min.Z);
            bEnclosesAll &= Envelope.ExpandBy(1e-9).IsInsideOrOn(Rest.TransformPosition(NeedleRotation(Angle).RotateVector(V)));
        }
    TestTrue(TEXT("sweep envelope contains every actual rotated corner under a nontrivial rest pose"), bEnclosesAll);
    TestTrue(TEXT("west heading points to left side of compass face"),
        NeedleRotation(Gauges.AnglesDeg[Heading]).RotateVector(FVector::RightVector).Equals(-FVector::RightVector, 1e-9));
    TestTrue(TEXT("zero beta points to top of slip scale"),
        NeedleRotation(Gauges.AnglesDeg[Sideslip]).RotateVector(FVector::RightVector).Z > .86);
    T.AirspeedMps = 200; T.AltitudeM = -10; T.BetaDeg = 90;
    TestTrue(TEXT("finite out-of-scale readings remain valid"), Read(T, Gauges));
    TestEqual(TEXT("speed overscale stops at maximum tick"), Gauges.AnglesDeg[Airspeed], -45.0);
    TestEqual(TEXT("altitude below datum stops at minimum tick"), Gauges.AnglesDeg[Altitude], 225.0);
    TestEqual(TEXT("positive slip overscale stops at right tick"), Gauges.AnglesDeg[Sideslip], 20.0);
    T.HeadingDeg = 359; Read(T, Gauges); const FQuat BeforeNorth = NeedleRotation(Gauges.AnglesDeg[Heading]);
    T.HeadingDeg = 361; Read(T, Gauges);
    TestTrue(TEXT("359to001 heading crosses north by2degrees"),
        FMath::Abs(FMath::RadiansToDegrees(BeforeNorth.AngularDistance(NeedleRotation(Gauges.AnglesDeg[Heading]))) - 2) < 1e-7);

    // Face calibration and corrupt shaft samples, independent of throttle/thrust.
    for (const double Rpm : {0.,600.,1000.,1900.,2100.,3000.,3500.})
    {
        T.EngineRpm=Rpm;
        TestTrue(TEXT("Finite shaft RPM is readable"),Read(T,Gauges));
        TestEqual(TEXT("Tachometer preserves completed RPM units"),Gauges.Values[RPM],Rpm);
        TestTrue(TEXT("RPM follows authored 0..3000 face"),FMath::Abs(Gauges.AnglesDeg[RPM]-(225-.09*FMath::Clamp(Rpm,0.,3000.)))<1e-10);
    }
    T.EngineRpm=-1;TestFalse(TEXT("Negative shaft RPM is rejected"),Read(T,Gauges));
    T.EngineRpm=std::numeric_limits<float>::quiet_NaN();TestFalse(TEXT("Nonfinite shaft RPM is rejected"),Read(T,Gauges));
    T.EngineRpm=1900;

    SeaplaneWaterSync::FCompletedPhysicsStep Step{1,1,1,1,0,.01,0,true,true};
    FState Instruments;
    TestTrue(TEXT("disarmed controls do not disable valid flight instruments"), Instruments.Update(T, Step, .01) == EPublication::Fresh);
    TestTrue(TEXT("duplicate completion holds needles"), Instruments.Update(T, Step, .3) == EPublication::Hold);
    TestTrue(TEXT("awake stalled publication becomes visibly invalid"), Instruments.Update(T, Step, .21) == EPublication::Invalid);
    Step.CallbackSequence = Step.ObservedLatestCompletedSequence = 2;
    Step.SimulationTimeSeconds = .01; T.CompletedSimulationTimeSeconds = .02;
    TestTrue(TEXT("new completion restores instrument data"), Instruments.Update(T, Step, .01) == EPublication::Fresh);
    T.bSleeping = true;
    TestTrue(TEXT("sleeping body legitimately holds completed readings"), Instruments.Update(T, Step, 2) == EPublication::Hold);
    Step.bSceneCompletionObserved = false;
    TestTrue(TEXT("same sequence without scene fence never holds a valid display"), Instruments.Update(T, Step, 0) == EPublication::Invalid);
    Step.bSceneCompletionObserved = true; Step.Epoch = 2; Step.CallbackSequence = Step.ObservedLatestCompletedSequence = 1;
    TestTrue(TEXT("new epoch starts with current readings and no catch-up"), Instruments.Update(T, Step, .01) == EPublication::Fresh);
    Step.Faults = 1;
    TestTrue(TEXT("physics fault invalidates instruments"), Instruments.Update(T, Step, 0) == EPublication::Invalid);
    Step.Faults = 0; T.VelocityWorldMps.Z = std::numeric_limits<double>::quiet_NaN();
    TestTrue(TEXT("nonfinite climb is rejected"), Instruments.Update(T, Step, 0) == EPublication::Invalid);
    return TestInstrumentComponentMotion(*this);
}
#endif
