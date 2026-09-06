#pragma once
#include <cstdint>
#include <type_traits>

#ifndef SEAPLANEVR_API
#define SEAPLANE_POWERPLANT_API
#else
#define SEAPLANE_POWERPLANT_API SEAPLANEVR_API
#endif

// Allocation-free SI powerplant. Configuration is copied before solver activation;
// only the solver advances FState. Values below are fictional design estimates,
// not measured S.21/engine/propeller calibration (design version 1).
namespace SeaplanePowerplant
{
enum class EMode : std::uint8_t { Off, Prime, Crank, Run, Stop };
enum class EStatus : std::uint8_t { Ok, InvalidInput, InvalidState, InductionFailure, StartTimeout, Overspeed };
struct FTuning
{
    double BrakePowerW=450000, RatedRpm=1900, IdleRpm=600;
    double WarningRpm=2100, FuelCutRpm=2200, LimitRpm=2600;
    double ShaftInertiaKgm2=12, StarterTorqueNm=450, FiringRpm=400;
    double PrimeSeconds=.35, CrankTimeoutSeconds=6;
    double MechanicalDragNm=35, MechanicalDragNmPerRadps2=.001;
    double DiameterM=2.4, RootRadiusFraction=.15, RootChordM=.34, TipChordM=.18, PitchM=3;
    double LiftSlopePerRad=5.7, LiftLimit=1.35, Drag0=.015, Drag90=1.7;
    std::uint32_t BladeCount=2;
    double RotationSense=-1; // physical -X: matches the authored blade leading-edge direction
};
struct FState
{
    EMode Mode=EMode::Off;
    double ModeSeconds=0, OmegaRadps=0, PhaseRad=0;
};
struct FPropellerLoads
{
    double ThrustN=0, AirTorqueNm=0, InducedVelocityMps=0;
    double ProfileDissipationW=0, MomentumResidualN=0;
};
struct FOutput
{
    EStatus Status=EStatus::Ok;
    EMode Mode=EMode::Off;
    double Rpm=0, PhaseRad=0, EngineTorqueNm=0, MechanicalTorqueNm=0;
    double MountReactionNm=0, AngularMomentumKgm2ps=0, ShaftAccelerationRadps2=0;
    // Interval-average loads for the one aircraft wrench submission. Propeller
    // below is an end-state diagnostic, not the load applied over this interval.
    double AppliedThrustN=0, AppliedAirTorqueNm=0;
    double BrakePowerW=0, RotorEnergyJ=0;
    bool bOverspeedWarning=false, bFuelLimited=false, bNonReverseStop=false;
    FPropellerLoads Propeller;
};
SEAPLANE_POWERPLANT_API bool Validate(const FTuning&) noexcept;
SEAPLANE_POWERPLANT_API bool Propeller(const FTuning&, double DensityKgm3, double AxialSpeedMps,
    double OmegaRadps, FPropellerLoads&) noexcept;
// All-or-nothing state update. Ordinary switch-off coasts/windmills. Explicit
// recovery initialization belongs to the caller. Neutral epochs retain shaft state.
SEAPLANE_POWERPLANT_API bool Advance(const FTuning&, double DensityKgm3, double AxialSpeedMps,
    bool bStart, double Throttle, double DeltaSeconds, FState&, FOutput&) noexcept;
static_assert(std::is_trivially_copyable_v<FTuning> && std::is_trivially_copyable_v<FState>
    && std::is_trivially_copyable_v<FOutput>);
}
#undef SEAPLANE_POWERPLANT_API
