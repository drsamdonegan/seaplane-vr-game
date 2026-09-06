#include "Flight/SeaplaneFlightSnapshots.h"
#include "Flight/SeaplaneAircraftDataAsset.h"

bool SeaplaneFlightSnapshots::CopyTuningOnGameThread(const USeaplaneAircraftDataAsset& Data,
    SeaplaneFlightKernel::FTuningSnapshot& Out, FString& Error)
{
    using namespace SeaplaneFlightKernel;
    if (!IsInGameThread())
    {
        Error=TEXT("Tuning snapshot must be copied on the game thread.");
        return false;
    }
    if (Data.WaterPanels.Num()<1 || Data.WaterPanels.Num()>static_cast<int32>(MaxPanels)
        || Data.PlaningLiftCurve.Num()<2 || Data.PlaningLiftCurve.Num()>static_cast<int32>(MaxCurveKeys))
    {
        Error=TEXT("Tuning snapshot panel/curve count is invalid or exceeds fixed capacity.");
        return false;
    }
    if (Data.PowerplantDesign.Version!=1)
    { Error=TEXT("Unsupported powerplant design version"); return false; }
    if (!Data.MassProperties.Validate(Data.MassKg, Error)) return false;
    FTuningSnapshot Candidate{};
    if (Data.BuoyancyGeometryVersion<0 || Data.BuoyancyGeometryVersion>1
        || Data.BuoyancyVerticesM.Num()>static_cast<int32>(MaxBuoyancyVertices)
        || Data.BuoyancyTriangles.Num()>static_cast<int32>(MaxBuoyancyTriangles))
    { Error=TEXT("Buoyancy geometry version or capacity is invalid."); return false; }
    auto& Geometry=Candidate.BuoyancyGeometry;
    Geometry.Version=static_cast<std::uint32_t>(Data.BuoyancyGeometryVersion);
    Geometry.VertexCount=static_cast<std::uint32_t>(Data.BuoyancyVerticesM.Num());
    Geometry.TriangleCount=static_cast<std::uint32_t>(Data.BuoyancyTriangles.Num());
    for (std::uint32_t I=0;I<Geometry.VertexCount;++I)
    {
        const auto P=Data.BuoyancyVerticesM[I];
        Geometry.Vertices[I]={static_cast<float>(P.X),static_cast<float>(P.Y),static_cast<float>(P.Z)};
    }
    for (std::uint32_t I=0;I<Geometry.TriangleCount;++I)
    {
        const auto T=Data.BuoyancyTriangles[I];
        if (T.X<0 || T.Y<0 || T.Z<0 || T.X>=Data.BuoyancyVerticesM.Num()
            || T.Y>=Data.BuoyancyVerticesM.Num() || T.Z>=Data.BuoyancyVerticesM.Num())
        { Error=TEXT("Buoyancy geometry triangle index is invalid."); return false; }
        Geometry.Triangles[I]={static_cast<std::uint16_t>(T.X),static_cast<std::uint16_t>(T.Y),static_cast<std::uint16_t>(T.Z)};
    }
    if (!PrepareBuoyancyGeometry(Geometry))
    { Error=TEXT("Buoyancy geometry must contain closed consistently outward boundaries."); return false; }
    Candidate.Powerplant=Data.PowerplantDesign.ToPOD();
    Candidate.Powerplant.DiameterM=Data.PropDiameterM;
    Candidate.Powerplant.RatedRpm=Data.PropRpmMax;
    Candidate.PropellerStationM={Data.PropellerStationM.X,Data.PropellerStationM.Y,Data.PropellerStationM.Z};
    Candidate.AeroMomentReferenceM={Data.AeroMomentReferenceM.X,Data.AeroMomentReferenceM.Y,Data.AeroMomentReferenceM.Z};
    Candidate.MassKg=Data.MassKg;
    Candidate.WingAreaM2=Data.WingAreaM2;
    Candidate.WingSpanM=Data.WingSpanM;
    Candidate.WingChordM=Data.WingChordM;
    Candidate.AirDensity=Data.AirDensity;
    Candidate.CLAlphaPerRad=Data.CLAlphaPerRad;
    Candidate.CLMax=Data.CLMax;
    Candidate.CL0=Data.CL0;
    Candidate.CD0=Data.CD0;
    Candidate.InducedK=Data.InducedK;
    Candidate.CYBeta=Data.CYBeta;
    Candidate.Cm0=Data.Cm0;
    Candidate.CmAlpha=Data.CmAlpha;
    Candidate.CmQ=Data.CmQ;
    Candidate.CmDeltaE=Data.CmDeltaE;
    Candidate.ClBeta=Data.ClBeta;
    Candidate.ClP=Data.ClP;
    Candidate.ClDeltaA=Data.ClDeltaA;
    Candidate.CnBeta=Data.CnBeta;
    Candidate.CnR=Data.CnR;
    Candidate.CnDeltaR=Data.CnDeltaR;
    Candidate.PitchTorqueSign=Data.PitchTorqueSign;
    Candidate.RollTorqueSign=Data.RollTorqueSign;
    Candidate.YawTorqueSign=Data.YawTorqueSign;
    Candidate.ThrustMaxN=Data.ThrustMaxN;
    Candidate.ThrustFalloff=Data.ThrustFalloff;
    Candidate.ThrustVRefMps=Data.ThrustVRefMps;
    Candidate.PropRpmMax=Data.PropRpmMax;
    Candidate.PropDiameterM=Data.PropDiameterM;
    Candidate.RudderPropwashFraction=Data.RudderPropwashFraction;
    Candidate.WaterDensity=Data.WaterDensity;
    Candidate.PlaningWettingDepthM=Data.PlaningWettingDepthM;
    Candidate.PlaningSkinFrictionCd=Data.PlaningSkinFrictionCd;
    Candidate.WaterLateralDragMultiplier=Data.WaterLateralDragMultiplier;
    Candidate.WaterReferenceVolumeM3=Data.WaterReferenceVolumeM3;
    Candidate.ProbeDampingNsPerM=Data.ProbeDampingNsPerM;
    Candidate.WaterLinearDragNsPerM=Data.WaterLinearDragNsPerM;
    Candidate.WaterQuadDragCdA=Data.WaterQuadDragCdA;
    Candidate.MaxProbeForceN=Data.MaxProbeForceN;
    Candidate.MaxControlDeflectionDeg=Data.MaxControlDeflectionDeg;
    Candidate.MaxPitchTrim=Data.MaxPitchTrim;
    Candidate.PitchTrimPerSecond=Data.PitchTrimPerSecond;
    Candidate.HullHalfExtentM={Data.HullHalfExtentM.X,Data.HullHalfExtentM.Y,Data.HullHalfExtentM.Z};
    Candidate.PanelCount=static_cast<std::uint32_t>(Data.WaterPanels.Num());
    Candidate.CurveCount=static_cast<std::uint32_t>(Data.PlaningLiftCurve.Num());
    for (std::uint32_t I=0; I<Candidate.PanelCount; ++I)
    {
        const auto& P=Data.WaterPanels[I];
        Candidate.Panels[I]={{P.OffsetM.X,P.OffsetM.Y,P.OffsetM.Z},P.VolumeM3,P.HeightM,P.AreaM2,P.bPlaning,
            {P.PlaningNormalBody.X,P.PlaningNormalBody.Y,P.PlaningNormalBody.Z}};
    }
    for (std::uint32_t I=0; I<Candidate.CurveCount; ++I)
    {
        const auto& K=Data.PlaningLiftCurve[I];
        Candidate.Curve[I]={static_cast<float>(K.X),static_cast<float>(K.Y)};
    }
    if (!ValidateTuning(Candidate))
    {
        Error=TEXT("Tuning snapshot contains nonfinite or invalid physical values.");
        return false;
    }
    Out=Candidate;
    Error.Reset();
    return true;
}
