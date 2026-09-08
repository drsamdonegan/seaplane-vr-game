#if WITH_DEV_AUTOMATION_TESTS
#include "Journey/SeaplaneCockpitControlMath.h"
#include "Flight/SeaplaneAircraftDataAsset.h"
#include "Flight/SeaplaneFlightSnapshots.h"
#include "Misc/AutomationTest.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneControlFeelTest,"SeaplaneVR.Journey.Sense.ControlFeel",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneControlFeelTest::RunTest(const FString&)
{
    using namespace SeaplaneCockpitControls;
    namespace K=SeaplaneFlightKernel;
    TestEqual(TEXT("Small hand jitter stays neutral"),ProgressiveAxis(.02,40),0.);
    bool Monotonic=true,Symmetric=true;double Previous=0;
    for(int I=0;I<=1000;++I)
    {
        const double X=I/1000.,Y=ProgressiveAxis(X,40);
        Monotonic&=Y>=Previous;Symmetric&=FMath::IsNearlyEqual(Y,-ProgressiveAxis(-X,40));Previous=Y;
    }
    TestTrue(TEXT("Stick travel is continuous, monotonic and symmetric"),Monotonic&&Symmetric);
    TestTrue(TEXT("Cruise precision increases without losing full endpoints"),ProgressiveAxis(.5,55)<ProgressiveAxis(.5,20)
        &&ProgressiveAxis(1,55)==1&&ProgressiveAxis(-1,55)==-1);
    double At72=0,At120=0;for(int I=0;I<72;++I)At72=SmoothAxis(At72,.6,1./72);
    for(int I=0;I<120;++I)At120=SmoothAxis(At120,.6,1./120);
    TestTrue(TEXT("Hand smoothing is independent of headset refresh rate"),FMath::IsNearlyEqual(At72,At120,1.e-9));
    auto* D=LoadObject<USeaplaneAircraftDataAsset>(nullptr,TEXT("/Game/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.DA_JourneyFixtureAircraft"));
    if(!TestNotNull(TEXT("Production aircraft data"),D))return false;
    K::FTuningSnapshot T;FString Error;
    if(!TestTrue(TEXT("Actual flight tuning is valid"),SeaplaneFlightSnapshots::CopyTuningOnGameThread(*D,T,Error)))return false;
    K::FRigidState S;S.LinearVelocityWorldMps={40,0,0};
    K::FWaterSnapshot W;W.Kind=K::EWaterKind::Disabled;
    K::FOutput Baseline;TestTrue(TEXT("Dry baseline"),K::Evaluate(S,{}, {},T,W,0,.01,Baseline));
    double WorstRatio=0;
    for(int Axis=0;Axis<3;++Axis)
    {
        K::FCommand Linear,Progressive,Full;const float Shaped=static_cast<float>(ProgressiveAxis(.5,40));
        if(Axis==0){Linear.Roll=.5;Progressive.Roll=Shaped;Full.Roll=1;}
        if(Axis==1){Linear.Pitch=.5;Progressive.Pitch=Shaped;Full.Pitch=1;}
        if(Axis==2){Linear.Yaw=.5;Progressive.Yaw=Shaped;Full.Yaw=1;}
        K::FOutput Before,After,End;
        TestTrue(TEXT("Control comparisons solve with actual aerodynamic forces"),K::Evaluate(S,Linear,{},T,W,0,.01,Before)
            &&K::Evaluate(S,Progressive,{},T,W,0,.01,After)&&K::Evaluate(S,Full,{},T,W,0,.01,End));
        const auto Component=[&](K::FVec3 V){return Axis==0?V.X:Axis==1?V.Y:V.Z;};
        const double Old=Component(Before.TorqueWorldNm)-Component(Baseline.TorqueWorldNm);
        const double New=Component(After.TorqueWorldNm)-Component(Baseline.TorqueWorldNm);
        const double Ratio=New/Old;WorstRatio=FMath::Max(WorstRatio,Ratio);
        TestTrue(TEXT("Half hand travel reduces torque while retaining its direction and full authority"),Ratio>.35&&Ratio<.6
            &&FMath::IsNearlyEqual((Component(End.TorqueWorldNm)-Component(Baseline.TorqueWorldNm))/Old,2.,1.e-5));
        // Isolate damping delta from trim/static stability: it must remove energy,
        // for both signs and all three axes, and grow with free-stream speed.
        for(double Sign:{-1.,1.})
        {
            auto Moving=S;
            if(Axis==0)Moving.AngularVelocityWorldRadps.X=Sign*.25;
            if(Axis==1)Moving.AngularVelocityWorldRadps.Y=Sign*.25;
            if(Axis==2)Moving.AngularVelocityWorldRadps.Z=Sign*.25;
            K::FOutput Damped;TestTrue(TEXT("Rotating aircraft solves"),K::Evaluate(Moving,{}, {},T,W,0,.01,Damped));
            const double Delta=Component(Damped.TorqueWorldNm)-Component(Baseline.TorqueWorldNm);
            TestTrue(TEXT("Existing aerodynamic damping opposes rotation"),Delta*Sign<0);
            auto Slow=Moving;Slow.LinearVelocityWorldMps={20,0,0};auto SlowRest=Slow;SlowRest.AngularVelocityWorldRadps={};
            K::FOutput SlowForce,SlowBase;
            K::Evaluate(Slow,{}, {},T,W,0,.01,SlowForce);K::Evaluate(SlowRest,{}, {},T,W,0,.01,SlowBase);
            const double SlowDelta=Component(SlowForce.TorqueWorldNm)-Component(SlowBase.TorqueWorldNm);
            TestTrue(TEXT("Air resistance to rotation increases with airspeed"),FMath::IsNearlyEqual(Delta/SlowDelta,2.,1.e-4));
        }
    }
    AddInfo(FString::Printf(TEXT("Half-travel aerodynamic torque ratio at 40m/s: %.3f of previous input; full endpoints retained"),WorstRatio));
    return !HasAnyErrors();
}
#endif
