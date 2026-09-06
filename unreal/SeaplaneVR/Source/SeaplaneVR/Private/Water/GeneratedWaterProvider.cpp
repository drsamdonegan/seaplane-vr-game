#include "Water/GeneratedWaterProvider.h"
#include <limits>

bool UGeneratedWaterProvider::ConfigureOnGameThread(const SeaplaneWaterWaves::FWaterWaveSnapshot& InSnapshot)
{
    if (!IsInGameThread() || bConfigured || !SeaplaneWaterWaves::SeaplaneWaveValidate(InSnapshot)) return false;
    Snapshot=InSnapshot; bConfigured=true; return true;
}

bool UGeneratedWaterProvider::BuildPhysicsSnapshot(SeaplaneWaterWaves::FWaterWaveSnapshot& Out) const
{
    if (!IsInGameThread() || !bConfigured) return false;
    Out=Snapshot; return true;
}

bool UGeneratedWaterProvider::TrySampleSurfaceOnGameThread(const FVector2D& XYcm, double SimulationTimeSeconds,
    FWaterSurfaceSample& Out) const
{
    if (!IsInGameThread() || !bConfigured) return false;
    SeaplaneWaterWaves::FWaterWaveSample Sample;
    if (!Snapshot.Evaluate(XYcm.X/100.0,XYcm.Y/100.0,SimulationTimeSeconds,Sample)) return false;
    FWaterSurfaceSample Candidate;
    Candidate.Z=static_cast<float>(Sample.HeightM*100.0);
    Candidate.Normal=FVector(Sample.NormalX,Sample.NormalY,Sample.NormalZ);
    Candidate.Velocity=FVector(Sample.VelocityX,Sample.VelocityY,Sample.VelocityZ)*100.0;
    if (!FMath::IsFinite(Candidate.Z) || Candidate.Normal.ContainsNaN() || Candidate.Velocity.ContainsNaN()) return false;
    Out=Candidate; return true;
}

FWaterSurfaceSample UGeneratedWaterProvider::SampleSurface(const FVector2D& XYcm, double SimulationTimeSeconds) const
{
    FWaterSurfaceSample Out;
    if (!TrySampleSurfaceOnGameThread(XYcm,SimulationTimeSeconds,Out))
    {
        // Existing interface has no success bit. Preserve an explicit invalid
        // sentinel so legacy callers cannot mistake failure for flat sea level.
        Out.Z=std::numeric_limits<float>::quiet_NaN();
    }
    return Out;
}
