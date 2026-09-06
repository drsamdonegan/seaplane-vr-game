#pragma once
#include "Flight/SeaplaneFlightKernel.h"
#include "Flight/SeaplaneFlightSnapshots.h"
#include "Flight/SeaplaneAircraftDataAsset.h"
#include "Misc/AutomationTest.h"
#include <limits>

inline bool TestSeaplaneKeelPressure(FAutomationTestBase& Test)
{
    namespace K=SeaplaneFlightKernel;
    K::FTuningSnapshot D; FString Error;
    auto* Data=NewObject<USeaplaneAircraftDataAsset>();
    if (!Test.TestTrue(TEXT("Default water strips copy with the historical flat normal"),
        SeaplaneFlightSnapshots::CopyTuningOnGameThread(*Data,D,Error)
        && D.Panels[4].PlaningNormalBody.X==0 && D.Panels[4].PlaningNormalBody.Z==1)) return false;
    const double A=FMath::DegreesToRadians(10.0);
    const K::FVec3 Normal{-FMath::Sin(A),0,FMath::Cos(A)}, Tangent{FMath::Cos(A),0,FMath::Sin(A)};
    Data->WaterPanels[4].PlaningNormalBody=FVector(Normal.X,Normal.Y,Normal.Z);
    Test.TestTrue(TEXT("Reflected local normal reaches the immutable solver snapshot"),
        SeaplaneFlightSnapshots::CopyTuningOnGameThread(*Data,D,Error)
        && FMath::Abs(D.Panels[4].PlaningNormalBody.X-Normal.X)<1e-12);
    // Isolate one square metre of pressure surface, without hydrostatic, damping,
    // form/skin drag or propeller contributions. Aerodynamics are separate outputs.
    D.PanelCount=1; D.Panels[0]={{2,0,-.5},0,1,1,true,Normal};
    D.PlaningSkinFrictionCd=0; D.WaterLinearDragNsPerM=0; D.WaterQuadDragCdA=0;
    K::FRigidState S; S.CenterOfMassWorldM={.3,-.2,.4}; S.LinearVelocityWorldMps={10,0,0};
    K::FWaterSnapshot Water; K::FOutput Curved,Flat,Rotated,MovingWater;
    const auto Vec=[](K::FVec3 V) { return FVector(V.X,V.Y,V.Z); };
    const auto Pod=[](FVector V) { return K::FVec3{V.X,V.Y,V.Z}; };
    const double ExpectedPressure=.5*1000*FMath::Square(10*FMath::Cos(A))*.11;
    if (!Test.TestTrue(TEXT("Curved pressure evaluates in the local tangent/normal basis"),K::Evaluate(S,{}, {},D,Water,0,.01,Curved))) return false;
    const FVector ExpectedForce=Vec(Normal)*ExpectedPressure;
    const FVector ExpectedArm=FVector(2,0,-.5)-Vec(S.CenterOfMassWorldM);
    Test.TestTrue(TEXT("Independent ten-degree incidence gives normal lift and backward pressure drag once"),
        (Vec(Curved.HydroForceWorldN)-ExpectedForce).Size()<.005
        && (Vec(Curved.HydroTorqueWorldNm)-FVector::CrossProduct(ExpectedArm,ExpectedForce)).Size()<.01
        && Curved.HydroForceWorldN.Y==0 && Curved.ClampedPanels==0);
    Test.TestTrue(TEXT("Pressure work removes energy from the water-relative flow"),
        Curved.Panels[0].PressureRelativePowerW<0
        && FMath::Abs(Curved.Panels[0].PressureRelativePowerW-FVector::DotProduct(ExpectedForce,FVector(10,0,0)))<.05);
    auto FlatD=D; FlatD.Panels[0].PlaningNormalBody={0,0,1};
    Test.TestTrue(TEXT("Retired flat normal has zero pressure at the same horizontal flow"),
        K::Evaluate(S,{}, {},FlatD,Water,0,.01,Flat)&&Flat.PlaningLiftN==0);
    const auto Yaw=FRotator(0,37,0).Quaternion(); auto Yawed=S;
    Yawed.RotationBodyToWorld={Yaw.X,Yaw.Y,Yaw.Z,Yaw.W};
    Yawed.CenterOfMassWorldM=Pod(Yaw.RotateVector(Vec(S.CenterOfMassWorldM)));
    Yawed.LinearVelocityWorldMps=Pod(Yaw.RotateVector(Vec(S.LinearVelocityWorldMps)));
    Test.TestTrue(TEXT("Rigid yaw rotates the local pressure wrench about the live COM"),
        K::Evaluate(Yawed,{}, {},D,Water,0,.01,Rotated)
        && (Vec(Rotated.HydroForceWorldN)-Yaw.RotateVector(Vec(Curved.HydroForceWorldN))).Size()<.001
        && (Vec(Rotated.HydroTorqueWorldNm)-Yaw.RotateVector(Vec(Curved.HydroTorqueWorldNm))).Size()<.003);
    auto Flow=S; Flow.LinearVelocityWorldMps.X+=3; auto Current=Water;Current.VelocityWorldMps.X=3;
    Test.TestTrue(TEXT("A common aircraft/water velocity shift preserves planing pressure"),
        K::Evaluate(Flow,{}, {},D,Current,0,.01,MovingWater)
        &&(Vec(MovingWater.HydroForceWorldN)-Vec(Curved.HydroForceWorldN)).IsNearlyZero(1e-9));
    const auto NoseDown=FRotator(-5,0,0).Quaternion(); auto LowNose=S;
    LowNose.RotationBodyToWorld={NoseDown.X,NoseDown.Y,NoseDown.Z,NoseDown.W};
    Test.TestTrue(TEXT("Rising keel still meets the water with a five-degree nose-down body"),
        K::Evaluate(LowNose,{}, {},D,Water,0,.01,Curved)
        &&K::Evaluate(LowNose,{}, {},FlatD,Water,0,.01,Flat)
        &&Curved.PlaningLiftN>2000 &&Flat.PlaningLiftN==0);
    K::FOutput Out;
    Flow=S; Flow.LinearVelocityWorldMps=Pod(Vec(Tangent)*10);
    Test.TestTrue(TEXT("Tangential flow has no incoming pressure"),K::Evaluate(Flow,{}, {},D,Water,0,.01,Out)&&FMath::Abs(Out.PlaningLiftN)<.001);
    Flow.LinearVelocityWorldMps=Pod(Vec(Normal)*10);
    Test.TestTrue(TEXT("Separating flow cannot generate suction pressure"),K::Evaluate(Flow,{}, {},D,Water,0,.01,Out)&&Out.PlaningLiftN==0);
    Flow.LinearVelocityWorldMps=Pod(Vec(Tangent)*-10);
    Test.TestTrue(TEXT("Reverse flow cannot invoke forward planing pressure"),K::Evaluate(Flow,{}, {},D,Water,0,.01,Out)&&Out.PlaningLiftN==0);
    bool Passive=true; int Positive=0, Samples=0;
    for(double Pitch : {-10.,0.,10.}) for(double Roll : {-30.,0.,30.})
        for(double Heave : {-2.,0.,2.}) for(double Lateral : {-5.,0.,5.})
        {
            auto R=S; const auto Q=FRotator(Pitch,25,Roll).Quaternion(); R.RotationBodyToWorld={Q.X,Q.Y,Q.Z,Q.W};
            R.PositionWorldM={0,0,-5}; R.CenterOfMassWorldM={.3,-.2,-4.6};
            R.LinearVelocityWorldMps={15,Lateral,Heave}; R.AngularVelocityWorldRadps={.1,-.2,.15};
            Passive &= K::Evaluate(R,{}, {},D,Water,0,.01,Out)&&Out.ClampedPanels==0&&Out.Panels[0].PressureRelativePowerW<=1e-8;
            Positive+=Out.PlaningLiftN>0; ++Samples;
        }
    Test.TestTrue(TEXT("Local pressure remains passive over bank/pitch/heave/lateral/angular flow"),Passive&&Positive>0&&Positive<Samples);
    auto Bad=D; Bad.Panels[0].PlaningNormalBody={0,0,0};
    Test.TestFalse(TEXT("Zero normal fails closed"),K::ValidateTuning(Bad));
    Bad=D; Bad.Panels[0].PlaningNormalBody={0,0,2};
    Test.TestFalse(TEXT("Scaled normal cannot amplify pressure"),K::ValidateTuning(Bad));
    Bad=D; Bad.Panels[0].PlaningNormalBody={0,.6,.8};
    Test.TestFalse(TEXT("One-sided lateral normal is invalid for a symmetric strip"),K::ValidateTuning(Bad));
    Bad=D; Bad.Panels[0].PlaningNormalBody={0,0,-1};
    Test.TestFalse(TEXT("Outward normal is rejected"),K::ValidateTuning(Bad));
    Bad=D; Bad.Panels[0].PlaningNormalBody.X=std::numeric_limits<double>::quiet_NaN();
    Test.TestFalse(TEXT("Nonfinite normal cannot submit a force"),K::Evaluate(S,{}, {},Bad,Water,0,.01,Out));
    Test.TestTrue(TEXT("Rejected pressure has explicit invalid tuning and zero wrench"),Out.Status==K::EStatus::InvalidTuning&&Vec(Out.ForceWorldN).IsZero());
    Test.AddInfo(FString::Printf(TEXT("KEEL_PRESSURE_ANALYTIC expected_pressure_n=%.9f passivity_samples=%d positive=%d"),ExpectedPressure,Samples,Positive));
    return !Test.HasAnyErrors();
}
