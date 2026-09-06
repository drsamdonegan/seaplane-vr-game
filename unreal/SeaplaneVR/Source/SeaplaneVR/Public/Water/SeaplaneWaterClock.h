#pragma once
#include <cmath>
#include <cstdint>
#include <type_traits>

namespace SeaplaneWaterSync
{
// Copy from the bridge only after the owning scene's completion boundary. Kernel
// telemetry is pre-integration state; bPostIntegrateObserved alone is not a fence.
struct FCompletedPhysicsStep
{
    std::uint64_t BodyGeneration=0, Epoch=0, CallbackSequence=0, ObservedLatestCompletedSequence=0;
    double SimulationTimeSeconds=0, DeltaSeconds=0;
    std::uint32_t Faults=0;
    bool bPostIntegrateObserved=false, bSceneCompletionObserved=false;
};
enum class EClockStatus : std::uint8_t
{
    Ok, NotConfigured, InvalidIdentity, InvalidTime, IncompleteStep, PhysicsFault, StaleStep, OverlappingStep
};
struct FWaterClock
{
    std::uint64_t BodyGeneration=0, Epoch=0, CallbackSequence=0;
    double RunOriginSeconds=0, CompletedSimulationTimeSeconds=0;
    bool bConfigured=false, bHasCompletedStep=false;

    // Explicit new run/reset. The caller must first retire the prior physics
    // registration and keep material/provider activation disabled until publication.
    bool Begin(std::uint64_t InBodyGeneration, std::uint64_t InEpoch, double ExplicitRunOriginSeconds) noexcept
    {
        if (!InBodyGeneration || !InEpoch || !std::isfinite(ExplicitRunOriginSeconds)
            || std::abs(ExplicitRunOriginSeconds)>1e12) return false;
        *this={}; BodyGeneration=InBodyGeneration; Epoch=InEpoch;
        RunOriginSeconds=ExplicitRunOriginSeconds; CompletedSimulationTimeSeconds=ExplicitRunOriginSeconds;
        bConfigured=true; return true;
    }
    EClockStatus Advance(const FCompletedPhysicsStep& Step) noexcept
    {
        if (!bConfigured) return EClockStatus::NotConfigured;
        if (Step.BodyGeneration!=BodyGeneration || Step.Epoch!=Epoch || !Step.CallbackSequence) return EClockStatus::InvalidIdentity;
        if (!Step.bPostIntegrateObserved || !Step.bSceneCompletionObserved
            || Step.ObservedLatestCompletedSequence!=Step.CallbackSequence) return EClockStatus::IncompleteStep;
        if (Step.Faults) return EClockStatus::PhysicsFault;
        const double Completed=Step.SimulationTimeSeconds+Step.DeltaSeconds;
        if (!std::isfinite(Step.SimulationTimeSeconds) || !std::isfinite(Step.DeltaSeconds)
            || Step.DeltaSeconds<=0 || !std::isfinite(Completed) || std::abs(Completed)>1e12
            || Step.SimulationTimeSeconds<RunOriginSeconds-1e-8) return EClockStatus::InvalidTime;
        if (bHasCompletedStep && Step.CallbackSequence<=CallbackSequence) return EClockStatus::StaleStep;
        if (bHasCompletedStep && (Step.SimulationTimeSeconds<CompletedSimulationTimeSeconds-1e-8
            || Completed<=CompletedSimulationTimeSeconds)) return EClockStatus::OverlappingStep;
        CallbackSequence=Step.CallbackSequence; CompletedSimulationTimeSeconds=Completed; bHasCompletedStep=true;
        return EClockStatus::Ok;
    }
};
static_assert(std::is_trivially_copyable_v<FCompletedPhysicsStep>);
static_assert(std::is_trivially_copyable_v<FWaterClock>);
}
