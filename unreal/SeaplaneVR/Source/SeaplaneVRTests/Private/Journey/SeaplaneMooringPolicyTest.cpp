#if WITH_DEV_AUTOMATION_TESTS
#include "Journey/SeaplaneMooringPolicy.h"
#include "Misc/AutomationTest.h"
#include "SeaplaneMooringPhysicsTest.h"
#include "SeaplaneContactCaptureTest.h"
#include "SeaplaneAircraftCollisionTest.h"
#include <limits>

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneMooringPolicyTest,"SeaplaneVR.Journey.MooringPolicy",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)
bool FSeaplaneMooringPolicyTest::RunTest(const FString&)
{
    if (!TestSeaplaneMooringPhysics(*this)) return false;
    if (!TestSeaplaneContactCapture(*this)) return false;
    if (!TestSeaplaneAircraftCollision(*this)) return false;
    using namespace SeaplaneMooring;
    FConditions Ready;
    Ready.bSeatedOwner=Ready.bCompletedControls=Ready.bBerthKnown=true;
    Ready.bReviewedStowedGangway=Ready.bGangwayEmpty=Ready.bEngineStopped=true;
    TestTrue(TEXT("Reviewed stationary clear fixture can release and capture"),Check(Ready,false)==ERefusal::None && Check(Ready,true)==ERefusal::None);
    auto C=Ready; C.bSeatedOwner=false;
    TestTrue(TEXT("Nonowner/unseated request refused"),Check(C,false)==ERefusal::Ownership);
    C=Ready; C.bCompletedControls=false;
    TestTrue(TEXT("No completed control proof refused"),Check(C,false)==ERefusal::Physics);
    C=Ready; C.bBerthKnown=false;
    TestTrue(TEXT("No invented original berth"),Check(C,true)==ERefusal::Berth);
    C=Ready; C.bReviewedStowedGangway=false;
    TestTrue(TEXT("Missing stow proof cannot be replaced by empty space"),Check(C,false)==ERefusal::Gangway);
    C=Ready; C.bGangwayEmpty=false;
    TestTrue(TEXT("Stowed flag cannot override current occupancy"),Check(C,false)==ERefusal::Gangway);
    C=Ready; C.LinearSpeedCmS=20.001;
    TestTrue(TEXT("Moving departure refused"),Check(C,false)==ERefusal::Moving);
    C=Ready; C.AngularSpeedDegS=3.001;
    TestTrue(TEXT("Rotating capture refused"),Check(C,true)==ERefusal::Moving);
    C=Ready; C.TiltDegrees=8.001;
    TestTrue(TEXT("Rolled/pitched departure refused"),Check(C,false)==ERefusal::Moving);
    C=Ready; C.Throttle=0.01;
    TestTrue(TEXT("Throttle must return to zero"),Check(C,false)==ERefusal::Throttle);
    C=Ready; C.MooringSocketDistanceCm=50.001;
    TestTrue(TEXT("Cannot create a new berth out on the lagoon"),Check(C,true)==ERefusal::ReturnLocation);
    C=Ready; C.BerthHeadingErrorDeg=8.001;
    TestTrue(TEXT("Misaligned return refused"),Check(C,true)==ERefusal::ReturnLocation);
    C=Ready; C.bEngineStopped=false;
    TestTrue(TEXT("Idle engine may release but may not capture"),Check(C,false)==ERefusal::None && Check(C,true)==ERefusal::Engine);
    C=Ready; C.LinearSpeedCmS=std::numeric_limits<double>::quiet_NaN();
    TestTrue(TEXT("Nonfinite motion is never stopped"),Check(C,false)==ERefusal::Moving);
    C=Ready; C.MooringSocketDistanceCm=std::numeric_limits<double>::infinity();
    TestTrue(TEXT("Nonfinite return distance refused"),Check(C,true)==ERefusal::ReturnLocation);
    C=Ready; C.MooringSocketDistanceCm=50;
    TestTrue(TEXT("The explicit 50cm bow-socket boundary is allowed"),Check(C,true)==ERefusal::None);
    // Rotation can move a bow outside the berth while the actor origin is unchanged.
    const FVector Bow(400,0,0);
    C=Ready; C.MooringSocketDistanceCm=FVector::Dist(Bow,FRotator(0,8,0).RotateVector(Bow));
    C.BerthHeadingErrorDeg=8;
    TestTrue(TEXT("Actor centre at berth cannot substitute for actual bow socket distance"),Check(C,true)==ERefusal::ReturnLocation);
    return !HasAnyErrors();
}
#endif
