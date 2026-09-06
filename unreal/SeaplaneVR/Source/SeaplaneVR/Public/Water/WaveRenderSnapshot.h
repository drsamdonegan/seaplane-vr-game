#pragma once
#include "Water/WaveEval.generated.h"

namespace SeaplaneWaterWaves
{
// Numerical render rebase, not a second water clock. The caller supplies the same
// authoritative solver timestamp used by physics and records these anchors with
// the uploaded coefficients. Recentring mesh vertices alone cannot alter phase.
struct FWaveRenderSnapshot
{
    FWaterWaveSnapshot LocalCoefficients;
    double AnchorWorldXM, AnchorWorldYM, AnchorSimulationTimeSeconds;
    double SourceSimulationTimeOriginSeconds;
};

inline bool BuildRenderSnapshot(const FWaterWaveSnapshot& Source, double AnchorXM,
    double AnchorYM, double AnchorSimulationTimeSeconds, FWaveRenderSnapshot& Out) noexcept
{
    if (!SeaplaneWaveValidate(Source) || !WaveFinite(AnchorXM) || !WaveFinite(AnchorYM)
        || !WaveFinite(AnchorSimulationTimeSeconds)) return false;
    FWaveRenderSnapshot Candidate{};
    Candidate.LocalCoefficients=Source;
    Candidate.AnchorWorldXM=AnchorXM;
    Candidate.AnchorWorldYM=AnchorYM;
    Candidate.AnchorSimulationTimeSeconds=AnchorSimulationTimeSeconds;
    Candidate.SourceSimulationTimeOriginSeconds=Source.TimeOriginSeconds;
    auto& Local=Candidate.LocalCoefficients;
    for (WUInt I=0; I<Source.WaveCount; ++I)
    {
        const auto& W=Source.Waves[I];
        Local.Waves[I].PhaseOffsetRad=SeaplaneWaveWrap(W.WaveNumberPerM*
            (W.DirectionX*(AnchorXM-Source.PhaseOriginX)+W.DirectionY*(AnchorYM-Source.PhaseOriginY))
            -W.AngularFrequencyRadps*(AnchorSimulationTimeSeconds-Source.TimeOriginSeconds)+W.PhaseOffsetRad);
    }
    Local.PhaseOriginX=Local.PhaseOriginY=Local.TimeOriginSeconds=0;
    Local.LagoonCenterX-=AnchorXM; Local.LagoonCenterY-=AnchorYM;
    Local.ChannelStartX-=AnchorXM; Local.ChannelStartY-=AnchorYM;
    if (!SeaplaneWaveValidate(Local)) return false;
    Out=Candidate;
    return true;
}

static_assert(std::is_trivially_copyable_v<FWaveRenderSnapshot>);
}
