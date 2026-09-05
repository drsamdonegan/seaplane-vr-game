#include "Flight/SeaplaneFlightKernel.h"
#include <cmath>
#include <cstring>
#include <iomanip>
#include <iostream>
#include <limits>
#include <stdexcept>
#include "tuning_fields.generated.h"

using namespace SeaplaneFlightKernel;
static void Require(bool Value) { if (!Value) throw std::runtime_error("kernel host control failed"); }
static void Read(FVec3& V) { std::cin >> V.X >> V.Y >> V.Z; }
static void Write(FVec3 V) { std::cout << ' ' << V.X << ' ' << V.Y << ' ' << V.Z; }
static void Controls(const FTuningSnapshot& D)
{
    FRigidState S; FCommand C; FWaterSnapshot W; FOutput O;
    Require(ValidateTuning(D) && Evaluate(S,C,D,W,0,1.0/90,O));
    const auto Frozen=D;
    auto BadD=D; BadD.PanelCount=MaxPanels+1;
    Require(!Evaluate(S,C,BadD,W,0,1.0/90,O) && O.Status==EStatus::InvalidTuning);
    BadD=D; BadD.CurveCount=MaxCurveKeys+1; Require(!ValidateTuning(BadD));
    BadD=D; BadD.PanelCount=0; Require(!ValidateTuning(BadD));
    BadD=D; BadD.Panels[0].HeightM=0; Require(!ValidateTuning(BadD));
    BadD=D; BadD.Curve[1].AngleDeg=0; Require(!ValidateTuning(BadD));
    BadD=D; BadD.PitchTorqueSign=0; Require(!ValidateTuning(BadD));
    BadD=D; BadD.CmQ=1; Require(!ValidateTuning(BadD));
    BadD=D; BadD.WingAreaM2=std::numeric_limits<float>::quiet_NaN(); Require(!ValidateTuning(BadD));
    auto BadS=S; BadS.RotationBodyToWorld.W=2;
    Require(!Evaluate(BadS,C,D,W,0,.01,O) && O.Status==EStatus::InvalidRigidState);
    BadS=S; BadS.LinearVelocityWorldMps.X=std::numeric_limits<double>::infinity();
    Require(!ValidateRigidState(BadS));
    auto BadC=C; BadC.Pitch=1.01f;
    Require(!Evaluate(S,BadC,D,W,0,.01,O) && O.Status==EStatus::InvalidCommand);
    BadC=C; BadC.Throttle=-.1f; Require(!ValidateCommand(BadC));
    BadC=C; BadC.Yaw=std::numeric_limits<float>::quiet_NaN(); Require(!ValidateCommand(BadC));
    auto BadW=W; BadW.Kind=static_cast<EWaterKind>(7);
    Require(!Evaluate(S,C,D,BadW,0,.01,O) && O.Status==EStatus::InvalidWater);
    BadW=W; BadW.NormalWorld.Z=.5; Require(!ValidateWater(BadW));
    BadW=W; BadW.VelocityWorldMps.X=std::numeric_limits<double>::infinity(); Require(!ValidateWater(BadW));
    Require(!Evaluate(S,C,D,W,0,0,O) && O.Status==EStatus::InvalidTime);
    Require(!Evaluate(S,C,D,W,std::numeric_limits<double>::quiet_NaN(),.01,O));
    Require(!Evaluate(S,C,D,W,0,-.01,O));
    Require(O.ForceWorldN.X==0 && O.ForceWorldN.Y==0 && O.ForceWorldN.Z==0 && O.PanelCount==0);
    BadS=S; BadS.LinearVelocityWorldMps.X=1e150;
    Require(!Evaluate(BadS,C,D,W,0,.01,O) && O.Status==EStatus::NonFiniteOutput);
    FWaterSample Sample; W.HeightM=2; W.ReferenceTimeSeconds=3; W.VelocityWorldMps={1,2,.5};
    Require(SampleWater(W,{5,6,7},7,Sample) && Sample.HeightM==4 && Sample.VelocityWorldMps.Y==2);
    Require(!SampleWater(W,{std::numeric_limits<double>::infinity(),0,0},7,Sample));
    W.Kind=EWaterKind::Disabled;
    Require(Evaluate(S,C,D,W,0,.01,O) && O.WetProbes==0 && O.PanelCount==0 && O.HydroForceWorldN.Z==0);
    Require(!SampleWater(W,{0,0,0},0,Sample));
    W={}; S.PositionWorldM.Z=S.CenterOfMassWorldM.Z=10; S.LinearVelocityWorldMps.X=40;
    C.Pitch=1; Require(Evaluate(S,C,D,W,0,.01,O) && O.TorqueWorldNm.Y<0);
    C={}; C.Roll=1; Require(Evaluate(S,C,D,W,0,.01,O) && O.TorqueWorldNm.X<0);
    C={}; C.Yaw=1; Require(Evaluate(S,C,D,W,0,.01,O) && O.TorqueWorldNm.Z>0);
    C={}; S.AngularVelocityWorldRadps={1,1,1};
    Require(Evaluate(S,C,D,W,0,.01,O) && O.TorqueWorldNm.X<0 && O.TorqueWorldNm.Y<0 && O.TorqueWorldNm.Z<0);
    Require(std::memcmp(&D,&Frozen,sizeof(D))==0);
    FOutput O2; Require(Evaluate(S,C,D,W,0,.02,O2));
    Require(O.ForceWorldN.X==O2.ForceWorldN.X && O.TorqueWorldNm.Y==O2.TorqueWorldNm.Y);
}
int main()
{
    try
    {
        FTuningSnapshot D;
        ReadTuningScalars(D); Read(D.HullHalfExtentM);
        std::cin >> D.PanelCount >> D.CurveCount;
        Require(D.PanelCount<=MaxPanels && D.CurveCount<=MaxCurveKeys);
        for (std::uint32_t I=0; I<D.PanelCount; ++I)
        {
            auto& P=D.Panels[I]; Read(P.OffsetM);
            std::cin >> P.VolumeM3 >> P.HeightM >> P.AreaM2 >> P.bPlaning;
        }
        for (std::uint32_t I=0; I<D.CurveCount; ++I) std::cin >> D.Curve[I].AngleDeg >> D.Curve[I].Coefficient;
        Require(static_cast<bool>(std::cin)); Controls(D);
        std::cout << std::setprecision(17) << "controls PASS\n";
        double Time,Dt;
        while (std::cin >> Time >> Dt)
        {
            FRigidState S; FCommand C; FWaterSnapshot W; FOutput O;
            Read(S.PositionWorldM); Read(S.CenterOfMassWorldM);
            Read(S.LinearVelocityWorldMps); Read(S.AngularVelocityWorldRadps);
            auto& Q=S.RotationBodyToWorld; std::cin >> Q.X >> Q.Y >> Q.Z >> Q.W;
            int Kind=0;
            std::cin >> C.Pitch >> C.Roll >> C.Yaw >> C.Throttle >> C.bEngine;
            std::cin >> Kind >> W.HeightM >> W.ReferenceTimeSeconds;
            W.Kind=static_cast<EWaterKind>(Kind); Read(W.NormalWorld); Read(W.VelocityWorldMps);
            Require(static_cast<bool>(std::cin) && Evaluate(S,C,D,W,Time,Dt,O));
            std::cout << O.AirspeedMps << ' ' << O.AlphaRad << ' ' << O.BetaRad << ' ' << O.ThrustN << ' ' << O.LiftN;
            Write(O.ForceWorldN); Write(O.TorqueWorldNm); Write(O.HydroForceWorldN); Write(O.HydroTorqueWorldNm);
            std::cout << ' ' << O.BuoyancyN << ' ' << O.PlaningLiftN << ' ' << O.WaterFormAndSkinDragN
                << ' ' << O.DisplacedVolumeM3 << ' ' << O.WettedAreaM2 << ' ' << O.MaxImmersion
                << ' ' << O.WetProbes << ' ' << O.ClampedPanels << ' ' << O.PanelCount;
            for (std::uint32_t I=0; I<O.PanelCount; ++I)
            {
                const auto& P=O.Panels[I];
                Write(P.PositionWorldM); Write(P.ArmWorldM); Write(P.RelativeVelocityWorldMps);
                Write(P.ForceWorldN); Write(P.TorqueWorldNm);
                std::cout << ' ' << P.DepthM << ' ' << P.Immersion << ' ' << P.WettedAreaM2
                    << ' ' << P.BuoyancyN << ' ' << P.NormalDampingN << ' ' << P.PlaningLiftN
                    << ' ' << P.FormDragN << ' ' << P.SkinDragN << ' ' << P.PressureRelativePowerW
                    << ' ' << P.bWet << ' ' << P.bClamped;
            }
            std::cout << '\n';
        }
        return 0;
    }
    catch (const std::exception& E) { std::cerr << E.what() << '\n'; return 1; }
}
