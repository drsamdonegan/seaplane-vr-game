#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "Flight/SeaplanePowerplant.h"
#include "Flight/SeaplaneMassProperties.h"
#include "SeaplaneAircraftDataAsset.generated.h"

class UStaticMesh;

// Effective volume and pressure-area samples. Positions describe the shaped keel, not
// the four visual debug markers. SI units; eight hull strips and two tip-float panels.
USTRUCT(BlueprintType)
struct FSeaplaneWaterPanel
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FVector OffsetM = FVector::ZeroVector;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float VolumeM3 = 0.0f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float HeightM = 1.0f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float AreaM2 = 0.0f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bPlaning = false;
    // Inward unit normal to the local longitudinal keel tangent. Each strip
    // represents both sides of the keel, so its effective transverse normal is zero.
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FVector PlaningNormalBody = FVector::UpVector;

    FSeaplaneWaterPanel() = default;
    FSeaplaneWaterPanel(FVector Position, float Volume, float Height, float Area, bool bPressure)
        : OffsetM(Position), VolumeM3(Volume), HeightM(Height), AreaM2(Area), bPlaning(bPressure) {}
};

// Version 1 is an uncalibrated fictional design; see docs/vr/POWERPLANT_IMPLEMENTATION.md.
// Diameter and rated RPM remain the existing aircraft-level fields.
USTRUCT(BlueprintType)
struct FSeaplanePowerplantDesign
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 Version = 1;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 BladeCount = 2;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double BrakePowerW = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double IdleRpm = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double WarningRpm = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double FuelCutRpm = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double LimitRpm = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double ShaftInertiaKgm2 = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double StarterTorqueNm = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double FiringRpm = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double PrimeSeconds = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double CrankTimeoutSeconds = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double MechanicalDragNm = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double MechanicalDragNmPerRadps2 = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double RootRadiusFraction = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double RootChordM = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double TipChordM = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double PitchM = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double LiftSlopePerRad = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double LiftLimit = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double Drag0 = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double Drag90 = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) double RotationSense = 0;
    FSeaplanePowerplantDesign()
    {
        const SeaplanePowerplant::FTuning D;
        BrakePowerW=D.BrakePowerW;
        IdleRpm=D.IdleRpm;
        WarningRpm=D.WarningRpm;
        FuelCutRpm=D.FuelCutRpm;
        LimitRpm=D.LimitRpm;
        ShaftInertiaKgm2=D.ShaftInertiaKgm2;
        StarterTorqueNm=D.StarterTorqueNm;
        FiringRpm=D.FiringRpm;
        PrimeSeconds=D.PrimeSeconds;
        CrankTimeoutSeconds=D.CrankTimeoutSeconds;
        MechanicalDragNm=D.MechanicalDragNm;
        MechanicalDragNmPerRadps2=D.MechanicalDragNmPerRadps2;
        RootRadiusFraction=D.RootRadiusFraction;
        RootChordM=D.RootChordM;
        TipChordM=D.TipChordM;
        PitchM=D.PitchM;
        LiftSlopePerRad=D.LiftSlopePerRad;
        LiftLimit=D.LiftLimit;
        Drag0=D.Drag0;
        Drag90=D.Drag90;
        RotationSense=D.RotationSense;
    }
    SeaplanePowerplant::FTuning ToPOD() const
    {
        SeaplanePowerplant::FTuning D;
        D.BladeCount=static_cast<std::uint32_t>(BladeCount);
        D.BrakePowerW=BrakePowerW;
        D.IdleRpm=IdleRpm;
        D.WarningRpm=WarningRpm;
        D.FuelCutRpm=FuelCutRpm;
        D.LimitRpm=LimitRpm;
        D.ShaftInertiaKgm2=ShaftInertiaKgm2;
        D.StarterTorqueNm=StarterTorqueNm;
        D.FiringRpm=FiringRpm;
        D.PrimeSeconds=PrimeSeconds;
        D.CrankTimeoutSeconds=CrankTimeoutSeconds;
        D.MechanicalDragNm=MechanicalDragNm;
        D.MechanicalDragNmPerRadps2=MechanicalDragNmPerRadps2;
        D.RootRadiusFraction=RootRadiusFraction;
        D.RootChordM=RootChordM;
        D.TipChordM=TipChordM;
        D.PitchM=PitchM;
        D.LiftSlopePerRad=LiftSlopePerRad;
        D.LiftLimit=LiftLimit;
        D.Drag0=Drag0;
        D.Drag90=Drag90;
        D.RotationSense=RotationSense;
        return D;
    }
};

// Every number the aircraft's physics reads. SI units throughout (metres, kilograms, newtons,
// seconds); the components convert to Unreal's centimetres exactly once at the boundary
// (D-008). Geometry/mass originate in scripts/aircraft/s21_params.json. These class defaults
// are the active fallback when no DA is assigned. The planing coefficients below are an
// unaccepted source candidate; authored DA provenance/calibration remains a P1.H requirement.
UCLASS(BlueprintType)
class SEAPLANEVR_API USeaplaneAircraftDataAsset : public UPrimaryDataAsset
{
    GENERATED_BODY()

public:
    // ---- mass and geometry ----------------------------------------------------------------
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mass") float MassKg = 1400.0f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mass") FSeaplaneMassProperties MassProperties;
    // Optional cooked convex contact geometry in body-datum centimetres. It never
    // supplies buoyancy, aerodynamic forces or authored mass properties.
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Collision") TObjectPtr<UStaticMesh> PhysicsCollisionMesh;
    // Legacy fixture box half-extents, metres about the body datum. The COM may differ.
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mass") FVector HullHalfExtentM = FVector(4.1f, 0.6f, 0.7f);
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Wing") float WingAreaM2 = 17.85f;   // 10.5 x 1.7
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Wing") float WingSpanM = 10.5f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Wing") float WingChordM = 1.7f;

    // ---- aerodynamics (Pass 0: one lifting surface, linear CL, quadratic drag) ------------
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero") float AirDensity = 1.225f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero") float CLAlphaPerRad = 5.0f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero") float CLMax = 1.4f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero") float CL0 = 0.2f;       // camber: lift at zero alpha
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero") float CD0 = 0.035f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero") float InducedK = 0.06f;   // CD = CD0 + k CL^2
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero") float CYBeta = -0.5f;     // side force per rad of sideslip

    // These aerodynamic coefficient moments are about this fixed body-space datum.
    // The kernel shifts their resultant to the live COM with r cross F once.
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") FVector AeroMomentReferenceM = FVector::ZeroVector;
    // moments, non-dimensional, "nose-up / roll-right / yaw-right positive"
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float Cm0 = 0.02f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float CmAlpha = -0.8f;    // static pitch stability
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float CmQ = -12.0f;       // pitch rate damping
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float CmDeltaE = 0.9f;    // elevator power
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float ClBeta = -0.08f;    // dihedral effect
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float ClP = -0.45f;       // roll damping
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float ClDeltaA = 0.16f;   // aileron power
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float CnBeta = 0.09f;     // weathervane
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float CnR = -0.14f;       // yaw damping
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float CnDeltaR = 0.08f;   // rudder power

    // Torque axis signs: +1 or -1 so that "nose-up / roll-right / yaw-right positive" maps onto
    // Unreal's body axes. Measured by the flight smoke test, never assumed (GAME-RUNBOOK P0.H1).
    // +Rotator pitch (nose up) maps to -Y angular-vector torque in Unreal. Keep rate
    // conversion paired with torque conversion so CmQ remains dissipative for either sign.
    // Source-grounded candidate; the isolated dry-axis engine test must confirm it.
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float PitchTorqueSign = -1.0f;
    // Rotator roll has the same axis-angle inversion as pitch (Rotator.h:26-32).
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float RollTorqueSign = -1.0f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float YawTorqueSign = 1.0f;

    // Solver-owned powerplant. The old thrust coefficients below are retained only
    // for the explicitly requested legacy immediate diagnostic, never production.
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Engine") FSeaplanePowerplantDesign PowerplantDesign;
    // Measured PropDisc centre, relative to the body origin (not the live COM).
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Engine") FVector PropellerStationM = FVector(-1.05,0,1.95);
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Engine") float ThrustMaxN = 8000.0f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Engine") float ThrustFalloff = 0.5f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Engine") float ThrustVRefMps = 90.0f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Engine") float PropRpmMax = 1900.0f;
    // Authored prop disc diameter; effective tail coverage is a bounded design estimate,
    // not aircraft calibration. Ideal far-wake pressure increment is thrust / disc area.
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Engine|Propwash", meta = (ClampMin = "0.1")) float PropDiameterM = 2.4f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Engine|Propwash", meta = (ClampMin = "0.0", ClampMax = "1.0")) float RudderPropwashFraction = 0.7f;

    // ---- hydrodynamics: geometry-aware displacement and continuous planing -----------------
    // Version 1 replaces panel displacement with these closed outward triangles.
    // The panel pressure/drag/damping model remains independently configured.
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water|Buoyancy") int32 BuoyancyGeometryVersion = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water|Buoyancy") TArray<FVector> BuoyancyVerticesM;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water|Buoyancy") TArray<FIntVector> BuoyancyTriangles;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water") float WaterDensity = 1000.0f;
    // X forward / Y right / Z up. Keel samples follow the L1 hull's 8.2m envelope,
    // raised afterbody and -0.4m step. Effective volumes remain tuning candidates.
    // Aft-of-step hull panels retain hydrostatic support but have no planing pressure.
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water") TArray<FSeaplaneWaterPanel> WaterPanels = {
        FSeaplaneWaterPanel(FVector(-3.5875f, 0.0f, 0.32012f), 0.10368f, 1.0f, 0.23039f, false),
        FSeaplaneWaterPanel(FVector(-2.5625f, 0.0f, -0.07131f), 0.25266f, 1.0f, 0.56147f, false),
        FSeaplaneWaterPanel(FVector(-1.5375f, 0.0f, -0.32749f), 0.39528f, 1.0f, 0.87839f, false),
        FSeaplaneWaterPanel(FVector(-0.5125f, 0.0f, -0.39000f), 0.51674f, 1.0f, 1.14832f, false),
        FSeaplaneWaterPanel(FVector(0.5125f, 0.0f, -0.55000f), 0.55350f, 1.0f, 1.23000f, true),
        FSeaplaneWaterPanel(FVector(1.5375f, 0.0f, -0.53271f), 0.55097f, 1.0f, 1.22438f, true),
        FSeaplaneWaterPanel(FVector(2.5625f, 0.0f, -0.39124f), 0.47508f, 1.0f, 1.05573f, true),
        FSeaplaneWaterPanel(FVector(3.5875f, 0.0f, -0.01474f), 0.21223f, 1.0f, 0.47162f, true),
        FSeaplaneWaterPanel(FVector(0.1f, -4.4f, -0.55f), 0.08f, 0.4f, 0.45f, true),
        FSeaplaneWaterPanel(FVector(0.1f, 4.4f, -0.55f), 0.08f, 0.4f, 0.45f, true)};
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water") float PlaningWettingDepthM = 0.15f;
    // Effective pressure coefficient against bottom-incidence angle, degrees. This
    // bounded design curve is not claimed as a validated Savitsky/S.21 coefficient set.
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water") TArray<FVector2D> PlaningLiftCurve = {
        FVector2D(0.0f, 0.0f), FVector2D(2.0f, 0.025f), FVector2D(4.0f, 0.05f),
        FVector2D(6.0f, 0.075f), FVector2D(10.0f, 0.11f), FVector2D(16.0f, 0.12f)};
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water") float PlaningSkinFrictionCd = 0.004f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water") float WaterLateralDragMultiplier = 4.0f;
    // Existing per-0.6m3 coefficients retain their scale when the panel count changes.
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water") float WaterReferenceVolumeM3 = 0.6f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water") float ProbeDampingNsPerM = 2500.0f;
    // per wet probe, horizontal. 400 capped the takeoff run at 7.5 m/s under full thrust (smoke
    // test cycle 1, 2026-09-04: 4 x 400 x 7.5 x 0.58 immersion ~ 7 kN = thrust); a hull's linear
    // (viscous) term is small next to the quadratic one, so 40.
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water") float WaterLinearDragNsPerM = 40.0f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water") float WaterQuadDragCdA = 0.01f;       // per wet probe: 0.5 rho CdA v^2
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water") float MaxProbeForceN = 60000.0f;      // clamp, keeps a bad frame from launching the hull

    // Rate-limited elevator bias. Candidate defaults, not calibrated S.21 trim hardware.
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Controls|Trim", meta=(ClampMin="0", ClampMax="1")) float MaxPitchTrim = 0.25f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Controls|Trim", meta=(ClampMin="0", ClampMax="1")) float PitchTrimPerSecond = 0.05f;

    // ---- limits --------------------------------------------------------------------------------
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Limits") float MaxControlDeflectionDeg = 20.0f;
};
