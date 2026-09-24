#include "Misc/AutomationTest.h"
#include "Environment/SeaplaneJettyPose.h"
#include <limits>

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneFloatingJettyPoseTest,"SeaplaneVR.Water.FloatingJettyPose",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)

bool FSeaplaneFloatingJettyPoseTest::RunTest(const FString& Parameters)
{
    using namespace SeaplaneJettyPose;
    const FTransform Anchor(FRotator(0,-36.86989764584402,0),FVector(246780,329040,0));
    const FVector HingeLocal(0,2400,102),ContactLocal(0,1300,45);
    const FVector Hinge=Anchor.TransformPosition(HingeLocal);
    FMotion Motion;
    for (int32 I=0;I<=120;++I)
    {
        FTransform Deck,Link;
        const double Time=I*.1;
        TestTrue(TEXT("Flat water pose valid"),Floating(Anchor,17,FVector::UpVector,Time,Motion,Deck));
        TestTrue(TEXT("Anchored XY never drifts"),FVector2D(Deck.GetLocation()).Equals(FVector2D(Anchor.GetLocation()),.00001));
        TestTrue(TEXT("Water height plus bounded bob"),FMath::Abs(Deck.GetLocation().Z-17)<=2.500001);
        const FVector Contact=Deck.TransformPosition(ContactLocal);
        TestTrue(TEXT("Shore link connects"),ShoreLink(Hinge,Contact,1100,Link));
        TestTrue(TEXT("Fixed hinge exact"),Link.GetLocation().Equals(Hinge,.00001));
        TestTrue(TEXT("Moving endpoint remains on deck"),Link.TransformPosition(FVector(0,-1100,0)).Equals(Contact,.00001));
        TestTrue(TEXT("Bridge cross-axis remains level"),FMath::Abs(Link.GetUnitAxis(EAxis::X).Z)<.00001);
    }
    FTransform Pose;
    Motion.BobAmplitudeCm=0;Motion.RollAmplitudeDegrees=0;
    TestTrue(TEXT("Large water normal clamped"),Floating(Anchor,0,FVector(.5,0,.8660254),0,Motion,Pose));
    const double Tilt=FMath::RadiansToDegrees(FMath::Acos(Pose.GetUnitAxis(EAxis::Z).Z));
    TestTrue(TEXT("Surface tilt is bounded to three degrees"),FMath::Abs(Tilt-3)<.0001);
    TestFalse(TEXT("Invalid water rejected"),Floating(Anchor,std::numeric_limits<double>::quiet_NaN(),FVector::UpVector,0,Motion,Pose));
    TestFalse(TEXT("Inverted normal rejected"),Floating(Anchor,0,-FVector::UpVector,0,Motion,Pose));
    TestFalse(TEXT("Detached shore link rejected"),ShoreLink(Hinge,Hinge+FVector(0,1500,0),1100,Pose));
    return true;
}
