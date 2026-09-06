#pragma once
#include "Flight/SeaplaneFlightKernel.h"
#include "Flight/SeaplaneFlightSnapshots.h"
#include "Flight/SeaplaneAircraftDataAsset.h"
#include "Misc/AutomationTest.h"
#include <limits>

inline bool TestSeaplaneBuoyancyGeometry(FAutomationTestBase& Test)
{
    namespace K=SeaplaneFlightKernel;
    K::FBuoyancyGeometry Box; Box.Version=1; Box.VertexCount=8; Box.TriangleCount=12;
    const K::FBuoyancyVertex Vertices[]={{0,0,0},{1,0,0},{1,1,0},{0,1,0},{0,0,1},{1,0,1},{1,1,1},{0,1,1}};
    const K::FBuoyancyTriangle Faces[]={{0,2,1},{0,3,2},{4,5,6},{4,6,7},{0,1,5},{0,5,4},{1,2,6},{1,6,5},{2,3,7},{2,7,6},{3,0,4},{3,4,7}};
    for (int I=0;I<8;++I) Box.Vertices[I]=Vertices[I];
    for (int I=0;I<12;++I) Box.Triangles[I]=Faces[I];
    if (!Test.TestTrue(TEXT("Closed outward box prepares unit displacement"),K::PrepareBuoyancyGeometry(Box)&&FMath::Abs(Box.TotalVolumeM3-1)<1e-12)) return false;
    K::FRigidState S; K::FBuoyancyVolume O;
    bool Analytic=true;
    for (double Depth : {0.,.1,.5,.9,1.,2.})
    {
        S.PositionWorldM={1e9,-1e9,-Depth};
        Analytic &= K::SubmergedBuoyancyVolume(S,Box,0,O)&&FMath::Abs(O.VolumeM3-FMath::Min(Depth,1.))<1e-12;
        if (Depth>0) Analytic &= FMath::Abs(O.CenterRelativeWorldM.X-.5)<1e-12
            && FMath::Abs(O.CenterRelativeWorldM.Y-.5)<1e-12
            && FMath::Abs(O.CenterRelativeWorldM.Z-FMath::Min(Depth,1.)*.5)<1e-12;
    }
    Test.TestTrue(TEXT("Analytic partial/full/dry box including large world XY"),Analytic);
    S={}; S.RotationBodyToWorld={1,0,0,0};
    Test.TestTrue(TEXT("Inverted body remains fully buoyant with correctly rotated centre"),
        K::SubmergedBuoyancyVolume(S,Box,0,O)&&FMath::Abs(O.VolumeM3-1)<1e-12
        &&FMath::Abs(O.CenterRelativeWorldM.Y+.5)<1e-12&&FMath::Abs(O.CenterRelativeWorldM.Z+.5)<1e-12);
    S={}; S.RotationBodyToWorld={0,0,FMath::Sqrt(.5),FMath::Sqrt(.5)}; S.PositionWorldM.Z=10000;
    Test.TestTrue(TEXT("Translated water and yaw preserve half displacement and rotate its arm"),
        K::SubmergedBuoyancyVolume(S,Box,10000.5,O)&&FMath::Abs(O.VolumeM3-.5)<1e-12
        &&FMath::Abs(O.CenterRelativeWorldM.X+.5)<1e-12&&FMath::Abs(O.CenterRelativeWorldM.Y-.5)<1e-12);
    auto Bad=Box; Bad.TriangleCount=11;
    Test.TestFalse(TEXT("Open boundary rejected at snapshot creation"),K::PrepareBuoyancyGeometry(Bad));
    Bad=Box; std::swap(Bad.Triangles[0].B,Bad.Triangles[0].C);
    Test.TestFalse(TEXT("Inconsistent winding rejected"),K::PrepareBuoyancyGeometry(Bad));
    Bad=Box; for (int I=0;I<12;++I) std::swap(Bad.Triangles[I].B,Bad.Triangles[I].C);
    Test.TestFalse(TEXT("Closed inward volume rejected"),K::PrepareBuoyancyGeometry(Bad));
    Bad=Box; Bad.Triangles[0].A=65535;
    Test.TestFalse(TEXT("Out-of-range index fails safely in callback"),K::SubmergedBuoyancyVolume(S,Bad,10001,O));
    Test.TestTrue(TEXT("Invalid callback clears displacement output"),O.VolumeM3==0&&O.CenterRelativeWorldM.X==0);
    Bad=Box; Bad.Vertices[0].X=std::numeric_limits<float>::quiet_NaN();
    Test.TestFalse(TEXT("Nonfinite vertex rejected"),K::PrepareBuoyancyGeometry(Bad));
    auto* Data=NewObject<USeaplaneAircraftDataAsset>();
    Data->BuoyancyGeometryVersion=1;
    for (auto V : Vertices) Data->BuoyancyVerticesM.Add(FVector(V.X,V.Y,V.Z));
    for (auto F : Faces) Data->BuoyancyTriangles.Add(FIntVector(F.A,F.B,F.C));
    K::FTuningSnapshot T; FString Error;
    if (!Test.TestTrue(TEXT("Reflected closed geometry prepares into fixed POD"),SeaplaneFlightSnapshots::CopyTuningOnGameThread(*Data,T,Error))) return false;
    S={}; S.PositionWorldM={0,0,-.5}; S.CenterOfMassWorldM={.1,-.2,.3};
    K::FWaterSnapshot W; K::FOutput Force;
    Test.TestTrue(TEXT("Hydrostatic force is owned once at volume centre about live COM"),
        K::Evaluate(S,{}, {},T,W,0,.01,Force)&&FMath::Abs(Force.BuoyancyN-4905)<.001
        &&FMath::Abs(Force.HydroForceWorldN.Z-4905)<.001
        &&FMath::Abs(Force.HydroTorqueWorldNm.X-3433.5)<.001
        &&FMath::Abs(Force.HydroTorqueWorldNm.Y+1962)<.001);
    bool NoPanelLift=true;for (std::uint32_t I=0;I<Force.PanelCount;++I) NoPanelLift &= Force.Panels[I].BuoyancyN==0;
    Test.TestTrue(TEXT("Legacy probe lift does not double count closed geometry"),NoPanelLift);
    // Geometry can touch the surface between the sparse dynamic pressure probes.
    for (std::uint32_t I=0;I<T.PanelCount;++I) T.Panels[I].OffsetM.Z=10;
    Test.TestTrue(TEXT("Immersed boundary cannot report dry flight between probes"),
        K::Evaluate(S,{}, {},T,W,0,.01,Force)&&Force.WetProbes>0&&Force.DisplacedVolumeM3>.49f);
    W.VelocityWorldMps.Z=.25; W.ReferenceTimeSeconds=2;
    T.ProbeDampingNsPerM=0;
    Test.TestTrue(TEXT("Buoyancy samples translating flat water at solver time"),
        K::Evaluate(S,{}, {},T,W,3,.01,Force)&&FMath::Abs(Force.DisplacedVolumeM3-.75)<1e-6);
    Data->BuoyancyTriangles[0].X=-1; const auto Previous=T;
    Test.TestFalse(TEXT("Negative reflected triangle index refused before narrowing"),SeaplaneFlightSnapshots::CopyTuningOnGameThread(*Data,T,Error));
    Test.TestTrue(TEXT("Rejected snapshot does not alter published tuning"),T.ProbeDampingNsPerM==Previous.ProbeDampingNsPerM);
    auto* Production=LoadObject<USeaplaneAircraftDataAsset>(nullptr,TEXT("/Game/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.DA_JourneyFixtureAircraft"));
    if (!Test.TestNotNull(TEXT("Production buoyancy data is available"),Production)) return false;
    Test.TestTrue(TEXT("Actual saved production geometry validates for the callback"),SeaplaneFlightSnapshots::CopyTuningOnGameThread(*Production,T,Error));
    Test.AddInfo(FString::Printf(TEXT("BUOYANCY_PRODUCTION version=%u vertices=%u triangles=%u enclosed_m3=%.12f"),
        T.BuoyancyGeometry.Version,T.BuoyancyGeometry.VertexCount,T.BuoyancyGeometry.TriangleCount,T.BuoyancyGeometry.TotalVolumeM3));
    Test.TestTrue(TEXT("Production pressure station reaches the measured body keel"),
        T.BuoyancyGeometry.Version==1 && T.PanelCount==10 && FMath::Abs(T.Panels[4].OffsetM.Z+.7)<1e-5);
    // At this shallow draft the measured forebody/float keels are wet, but the
    // retired source-origin probes sit above water and lose all planing pressure.
    S={}; S.PositionWorldM={0,0,.6};
    const auto Pitch=FRotator(4,0,0).Quaternion();
    const auto Com=Pitch.RotateVector(Production->MassProperties.CenterOfMassBodyM)+FVector(0,0,.6);
    S.CenterOfMassWorldM={Com.X,Com.Y,Com.Z};
    S.RotationBodyToWorld={Pitch.X,Pitch.Y,Pitch.Z,Pitch.W}; S.LinearVelocityWorldMps={20,0,0};
    W={}; K::FOutput CorrectContact,OldContact;
    auto Retired=T;for(std::uint32_t I=0;I<Retired.PanelCount;++I) Retired.Panels[I].OffsetM.Z+=.15000000953674317;
    Test.TestTrue(TEXT("Corrected native stations retain planing pressure during measured keel contact"),
        K::Evaluate(S,{}, {},T,W,0,.01,CorrectContact) && K::Evaluate(S,{}, {},Retired,W,0,.01,OldContact)
        &&CorrectContact.Panels[4].bWet && CorrectContact.PlaningLiftN>10000 && OldContact.PlaningLiftN==0
        &&FMath::Abs(CorrectContact.BuoyancyN-OldContact.BuoyancyN)<1e-5
        &&CorrectContact.ClampedPanels==0 && OldContact.ClampedPanels==0);
    Test.AddInfo(FString::Printf(TEXT("PLANING_DATUM_REGRESSION corrected_n=%.6f retired_n=%.6f geometry_buoyancy_n=%.6f"),
        CorrectContact.PlaningLiftN,OldContact.PlaningLiftN,CorrectContact.BuoyancyN));
    return !Test.HasAnyErrors();
}
