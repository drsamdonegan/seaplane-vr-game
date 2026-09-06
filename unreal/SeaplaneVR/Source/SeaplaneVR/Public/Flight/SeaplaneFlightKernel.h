#pragma once

#include <cstdint>
#include <type_traits>
#include "Flight/SeaplanePowerplant.h"

// Standard-library-only value seam. No UObject, engine container, body handle,
// ownership pointer, allocation, global clock or force submission is permitted here.
#if defined(SEAPLANEVR_API)
#define SEAPLANE_FLIGHT_KERNEL_API SEAPLANEVR_API
#else
#define SEAPLANE_FLIGHT_KERNEL_API
#endif

namespace SeaplaneFlightKernel
{
constexpr std::uint32_t MaxPanels = 16;
constexpr std::uint32_t MaxCurveKeys = 16;
struct FVec3 { double X = 0, Y = 0, Z = 0; };
struct FQuat { double X = 0, Y = 0, Z = 0, W = 1; };

struct FRigidState
{
    // Position is the aircraft/body origin; velocity belongs to the COM.
    FVec3 PositionWorldM, CenterOfMassWorldM;
    FVec3 LinearVelocityWorldMps, AngularVelocityWorldRadps;
    FQuat RotationBodyToWorld;
};
struct FCommand
{
    float Pitch = 0, Roll = 0, Yaw = 0, Throttle = 0;
    bool bEngine = false;
    float PitchTrimRate = 0; // -1 nose down / +1 nose up; integrated only by the solver
};
struct FPanel
{
    FVec3 OffsetM;
    float VolumeM3 = 0, HeightM = 0, AreaM2 = 0;
    bool bPlaning = false;
    FVec3 PlaningNormalBody{0,0,1}; // symmetric longitudinal strip; unit, Y=0, Z>0
};
struct FCurveKey { float AngleDeg = 0, Coefficient = 0; };
constexpr std::uint32_t MaxBuoyancyVertices = 512, MaxBuoyancyTriangles = 1024;
struct FBuoyancyVertex { float X = 0, Y = 0, Z = 0; };
struct FBuoyancyTriangle { std::uint16_t A = 0, B = 0, C = 0; };
struct FBuoyancyGeometry
{
    // Zero retains historical panel displacement. Version 1 is an outward closed
    // boundary in body metres. Prepare on the game thread before publication.
    std::uint32_t Version = 0, VertexCount = 0, TriangleCount = 0;
    double TotalVolumeM3 = 0;
    FBuoyancyVertex Vertices[MaxBuoyancyVertices]{};
    FBuoyancyTriangle Triangles[MaxBuoyancyTriangles]{};
};
struct FBuoyancyVolume
{
    double VolumeM3 = 0;
    FVec3 CenterRelativeWorldM; // relative to body origin, rotated to world axes
};
// Full closed-edge/orientation/volume check once at immutable snapshot creation.
SEAPLANE_FLIGHT_KERNEL_API bool PrepareBuoyancyGeometry(FBuoyancyGeometry&) noexcept;
// Cheap shape/finite/index checks for every callback; topology is immutable.
SEAPLANE_FLIGHT_KERNEL_API bool ValidateBuoyancyGeometry(const FBuoyancyGeometry&) noexcept;
SEAPLANE_FLIGHT_KERNEL_API bool SubmergedBuoyancyVolume(const FRigidState&,
    const FBuoyancyGeometry&, double WaterHeightM, FBuoyancyVolume&) noexcept;
struct FTuningSnapshot
{
    float MassKg = 0;
    float WingAreaM2 = 0;
    float WingSpanM = 0;
    float WingChordM = 0;
    float AirDensity = 0;
    float CLAlphaPerRad = 0;
    float CLMax = 0;
    float CL0 = 0;
    float CD0 = 0;
    float InducedK = 0;
    float CYBeta = 0;
    float Cm0 = 0;
    float CmAlpha = 0;
    float CmQ = 0;
    float CmDeltaE = 0;
    float ClBeta = 0;
    float ClP = 0;
    float ClDeltaA = 0;
    float CnBeta = 0;
    float CnR = 0;
    float CnDeltaR = 0;
    float PitchTorqueSign = 0;
    float RollTorqueSign = 0;
    float YawTorqueSign = 0;
    float ThrustMaxN = 0;
    float ThrustFalloff = 0;
    float ThrustVRefMps = 0;
    float PropRpmMax = 0;
    float PropDiameterM = 0;
    float RudderPropwashFraction = 0; // zero explicitly disables the optional contribution
    float WaterDensity = 0;
    float PlaningWettingDepthM = 0;
    float PlaningSkinFrictionCd = 0;
    float WaterLateralDragMultiplier = 0;
    float WaterReferenceVolumeM3 = 0;
    float ProbeDampingNsPerM = 0;
    float WaterLinearDragNsPerM = 0;
    float WaterQuadDragCdA = 0;
    float MaxProbeForceN = 0;
    float MaxControlDeflectionDeg = 0;
    float MaxPitchTrim = 0, PitchTrimPerSecond = 0; // normalized elevator bias; zero disables trim
    SeaplanePowerplant::FTuning Powerplant;
    FVec3 PropellerStationM;
    FVec3 AeroMomentReferenceM;
    FVec3 HullHalfExtentM;
    FBuoyancyGeometry BuoyancyGeometry;
    std::uint32_t PanelCount = 0, CurveCount = 0;
    FPanel Panels[MaxPanels]{};
    FCurveKey Curve[MaxCurveKeys]{};
};
// One body generation owns this mechanical setting. Neutral input/focus resets stop
// the rate but retain trim; a new physics body starts at zero.
struct FControlState { double PitchTrim = 0; };
SEAPLANE_FLIGHT_KERNEL_API bool AdvanceControls(const FCommand&, const FTuningSnapshot&,
    double DeltaSeconds, FControlState&, FCommand& Applied) noexcept;

enum class EWaterKind : std::uint8_t { Disabled = 0, Flat = 1 };
struct FWaterSnapshot
{
    EWaterKind Kind = EWaterKind::Flat;
    // Flat horizontal plane at ReferenceTimeSeconds. A vertical uniform-water
    // velocity translates its height linearly; production flat provider uses zero.
    double HeightM = 0, ReferenceTimeSeconds = 0;
    FVec3 NormalWorld{0, 0, 1}, VelocityWorldMps;
};
// One pure sample at one panel position and solver timestamp. Later generated
// waves can replace SampleWater's internals without entering the force equations.
struct FWaterSample
{
    double HeightM = 0;
    FVec3 NormalWorld{0, 0, 1}, VelocityWorldMps;
};
enum class EStatus : std::uint8_t
{
    Ok, InvalidRigidState, InvalidCommand, InvalidTuning, InvalidWater, InvalidTime, InvalidPowerplant, NonFiniteOutput
};
struct FPanelOutput
{
    FVec3 PositionWorldM, ArmWorldM, RelativeVelocityWorldMps, ForceWorldN, TorqueWorldNm;
    float DepthM = 0, Immersion = 0, WettedAreaM2 = 0;
    float BuoyancyN = 0, NormalDampingN = 0, PlaningLiftN = 0, FormDragN = 0, SkinDragN = 0;
    double PressureRelativePowerW = 0;
    bool bWet = false, bClamped = false;
};
struct FOutput
{
    EStatus Status = EStatus::Ok;
    FVec3 ForceWorldN, TorqueWorldNm; // Excludes engine gravity and body angular damping.
    FVec3 HydroForceWorldN, HydroTorqueWorldNm;
    FVec3 PowerplantTorqueBodyNm;
    SeaplanePowerplant::FOutput Powerplant;
    // Pre-integration sampled state, coherent with this force evaluation. This is
    // not the completed physics pose for GT seat or presentation interpolation.
    FRigidState RigidState;
    double SimulationTimeSeconds = 0, DeltaSeconds = 0;
    float AirspeedMps = 0, AlphaRad = 0, BetaRad = 0, ThrustN = 0, LiftN = 0;
    float BuoyancyN = 0, PlaningLiftN = 0, WaterFormAndSkinDragN = 0;
    float DisplacedVolumeM3 = 0, WettedAreaM2 = 0, MaxImmersion = 0;
    std::uint32_t WetProbes = 0, ClampedPanels = 0, PanelCount = 0;
    FPanelOutput Panels[MaxPanels]{};
};
// Validation is also called by Evaluate. Invalid inputs return false and a zero
// wrench with an explicit status; a caller must reject that diagnostic, not claim
// a successful zero-force step. Snapshot publication must be all-or-nothing.
SEAPLANE_FLIGHT_KERNEL_API bool ValidateRigidState(const FRigidState&) noexcept;
SEAPLANE_FLIGHT_KERNEL_API bool ValidateCommand(const FCommand&) noexcept;
SEAPLANE_FLIGHT_KERNEL_API bool ValidateTuning(const FTuningSnapshot&) noexcept;
SEAPLANE_FLIGHT_KERNEL_API bool ValidateWater(const FWaterSnapshot&) noexcept;
SEAPLANE_FLIGHT_KERNEL_API bool SampleWater(const FWaterSnapshot&, const FVec3& PositionWorldM,
    double SimulationTimeSeconds, FWaterSample&) noexcept;
// Propeller-point axial velocity includes live COM offset and body rotation.
SEAPLANE_FLIGHT_KERNEL_API bool PropellerInflow(const FRigidState&, const FTuningSnapshot&, double& AxialMps) noexcept;
SEAPLANE_FLIGHT_KERNEL_API bool Evaluate(const FRigidState&, const FCommand&, const SeaplanePowerplant::FOutput&,
    const FTuningSnapshot&, const FWaterSnapshot&, double SimulationTimeSeconds,
    double DeltaSeconds, FOutput&) noexcept;

static_assert(std::is_trivially_copyable_v<FVec3>);
static_assert(std::is_trivially_copyable_v<FQuat>);
static_assert(std::is_trivially_copyable_v<FRigidState>);
static_assert(std::is_trivially_copyable_v<FCommand>);
static_assert(std::is_trivially_copyable_v<FControlState>);
static_assert(std::is_trivially_copyable_v<FTuningSnapshot>);
static_assert(std::is_trivially_copyable_v<FWaterSnapshot>);
static_assert(std::is_trivially_copyable_v<FWaterSample>);
static_assert(std::is_trivially_copyable_v<FOutput>);
}
#undef SEAPLANE_FLIGHT_KERNEL_API
