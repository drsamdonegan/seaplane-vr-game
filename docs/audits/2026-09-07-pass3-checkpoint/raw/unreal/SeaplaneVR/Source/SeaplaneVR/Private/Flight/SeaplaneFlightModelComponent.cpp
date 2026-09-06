#include "Flight/SeaplaneFlightModelComponent.h"

#include "Components/PrimitiveComponent.h"
#include "Engine/World.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Flight/SeaplaneAircraftDataAsset.h"
#include "Flight/SeaplaneAircraftBodyComponent.h"
#include "Misc/CoreDelegates.h"
#include "Water/SeaplaneHydrodynamicsComponent.h"
#include "Water/WaterSurfaceSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogSeaplaneFlight, Log, All);

namespace
{
constexpr float CmPerM = 100.0f;
// Unreal force units are kg*cm/s^2 (1 N = 100), torque kg*cm^2/s^2 (1 N*m = 10000).
constexpr float ForceScale = 100.0f;
constexpr float TorqueScale = 10000.0f;
}

USeaplaneFlightModelComponent::USeaplaneFlightModelComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.TickGroup = TG_PrePhysics;
    PostPhysicsTick.Target = this;
    PostPhysicsTick.bCanEverTick = true;
    PostPhysicsTick.TickGroup = TG_PostPhysics;
    PostPhysicsTick.EndTickGroup = TG_PostPhysics;
    CustomPhysics.BindUObject(this, &USeaplaneFlightModelComponent::CalculateCustomPhysics);
}

void USeaplaneFlightModelComponent::Configure(UPrimitiveComponent* InBody, USeaplaneAircraftDataAsset* InData,
    UFlightInputRouterComponent* InInput, USeaplaneHydrodynamicsComponent* InHydro, bool bLegacyImmediateDiagnostic)
{
    check(IsInGameThread());
    if (!RetirePhysics()) return;
    if (auto* Prior = Cast<USeaplaneAircraftBodyComponent>(Body))
    {
        Prior->BeforePhysicsStateDestroy.Remove(BodyDestroyHandle);
        Prior->MassPropertiesChanged.Remove(MassChangedHandle);
    }
    Body = InBody;
    Data = InData;
    Input = InInput;
    Hydro = InHydro;
    bLegacyDiagnostic = bLegacyImmediateDiagnostic;
    bEnding = false; bActivationFailed = false;
    bActive.Store(true);
    if (!Data || (bLegacyDiagnostic && (Data->MassProperties.bEnabled || !Data->AeroMomentReferenceM.IsZero()
        || Data->BuoyancyGeometryVersion!=0 || Data->WaterPanels.ContainsByPredicate(
            [](const FSeaplaneWaterPanel& P) { return !P.PlaningNormalBody.Equals(FVector::UpVector,1e-8); }))))
    {
        UE_LOG(LogSeaplaneFlight, Error, TEXT("FLIGHT_ACTIVATION_REFUSED missing data or authored mass/water/reference in legacy diagnostic"));
        bActivationFailed = true; bActive.Store(false); return;
    }
    if (!bLegacyDiagnostic)
    {
        auto* ManagedBody = Cast<USeaplaneAircraftBodyComponent>(Body);
        if (!ManagedBody)
        {
            UE_LOG(LogSeaplaneFlight, Error, TEXT("FLIGHT_ACTIVATION_REFUSED requires body with pre-destruction retirement hook"));
            bActivationFailed = true; return;
        }
        FString MassError;
        if (!ManagedBody->ConfigureMassProperties(Data->MassProperties, Data->MassKg, MassError))
        {
            UE_LOG(LogSeaplaneFlight, Error, TEXT("FLIGHT_ACTIVATION_REFUSED mass properties: %s"), *MassError);
            bActivationFailed = true; return;
        }
        BodyDestroyHandle = ManagedBody->BeforePhysicsStateDestroy.AddLambda([this]()
        {
            ensureMsgf(RetirePhysics(), TEXT("Flight callback could not detach before body destruction"));
            bResetRequested = true;
        });
        MassChangedHandle = ManagedBody->MassPropertiesChanged.AddLambda([this]()
        {
            ensureMsgf(RetirePhysics(), TEXT("Flight callback could not detach after mass recalculation"));
            bResetRequested = true;
        });
        if (!WorldTearDownHandle.IsValid()) WorldTearDownHandle = FWorldDelegates::OnWorldBeginTearDown.AddUObject(this, &USeaplaneFlightModelComponent::OnWorldTearDown);
        if (!DeactivatedHandle.IsValid()) DeactivatedHandle = FCoreDelegates::ApplicationWillDeactivateDelegate.AddUObject(this, &USeaplaneFlightModelComponent::OnApplicationDeactivated);
        if (!ReactivatedHandle.IsValid()) ReactivatedHandle = FCoreDelegates::ApplicationHasReactivatedDelegate.AddUObject(this, &USeaplaneFlightModelComponent::OnApplicationReactivated);
    }
    RequestNeutralReset();
    UE_LOG(LogSeaplaneFlight, Display, TEXT("FLIGHT_EXECUTION_PATH mode=%s"),
        bLegacyDiagnostic ? TEXT("legacy_immediate_diagnostic") : TEXT("synchronous_chaos"));
}

void USeaplaneFlightModelComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    if (Body == nullptr || Data == nullptr || !bActive.Load())
    {
        return;
    }
    if (!bLegacyDiagnostic) { TickSolverPath(); return; }
    if (Water == nullptr)
    {
        Water = GetWorld() ? GetWorld()->GetSubsystem<UWaterSurfaceSubsystem>() : nullptr;
    }

    // game-thread snapshot for the physics thread
    SubstepInputs.Pitch = Input ? Input->GetPitch() : 0.0f;
    SubstepInputs.Roll = Input ? Input->GetRoll() : 0.0f;
    SubstepInputs.Yaw = Input ? Input->GetYaw() : 0.0f;
    SubstepInputs.Throttle = Input ? Input->GetThrottle() : 0.0f;
    SubstepInputs.bEngine = Input ? Input->IsEngineRunning() : false;
    SubstepInputs.WorldTime = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.0;

    // telemetry from the last step
    const FTransform TM = Body->GetComponentTransform();
    const FRotator Rot = TM.Rotator();
    Telemetry.AirspeedMps = LastAirspeed;
    Telemetry.AltitudeM = TM.GetLocation().Z / CmPerM;
    Telemetry.AlphaDeg = FMath::RadiansToDegrees(LastAlphaRad);
    Telemetry.BetaDeg = FMath::RadiansToDegrees(LastBetaRad);
    Telemetry.PitchDeg = Rot.Pitch;
    Telemetry.RollDeg = Rot.Roll;
    Telemetry.HeadingDeg = Rot.Yaw;
    Telemetry.ThrustN = LastThrustN;
    Telemetry.LiftN = LastLiftN;
    Telemetry.BuoyancyN = LastBuoyancyN;
    Telemetry.PlaningLiftN = LastPlaningLiftN;
    Telemetry.WaterFormAndSkinDragN = LastWaterDragN;
    Telemetry.DisplacedVolumeM3 = LastDisplacedVolumeM3;
    Telemetry.WettedAreaM2 = LastWettedAreaM2;
    Telemetry.ClampedWaterPanels = LastClampedWaterPanels;
    Telemetry.WetProbes = LastWetProbes;
    Telemetry.Substeps = SubstepCount.Load();
    Telemetry.bSawNonFinite = bNonFinite.Load();
    if (Hydro)
    {
        Hydro->LastWetProbes = LastWetProbes;
    }

    FBodyInstance* BI = Body->GetBodyInstance();
    if (BI != nullptr && BI->IsInstanceSimulatingPhysics())
    {
        Body->WakeAllRigidBodies();
        BI->AddCustomPhysics(CustomPhysics);
    }
}

void USeaplaneFlightModelComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    bEnding = true;
    ensure(RetirePhysics());
    bActive.Store(false);
    FWorldDelegates::OnWorldBeginTearDown.Remove(WorldTearDownHandle);
    FCoreDelegates::ApplicationWillDeactivateDelegate.Remove(DeactivatedHandle);
    FCoreDelegates::ApplicationHasReactivatedDelegate.Remove(ReactivatedHandle);
    WorldTearDownHandle.Reset(); DeactivatedHandle.Reset(); ReactivatedHandle.Reset();
    if (auto* Managed = Cast<USeaplaneAircraftBodyComponent>(Body))
    {
        Managed->BeforePhysicsStateDestroy.Remove(BodyDestroyHandle);
        Managed->MassPropertiesChanged.Remove(MassChangedHandle);
    }
    Super::EndPlay(EndPlayReason);
}

void USeaplaneFlightModelComponent::CalculateCustomPhysics(float DeltaTime, FBodyInstance* BI)
{
    if (!bActive.Load() || BI == nullptr || Data == nullptr || !FMath::IsFinite(DeltaTime) || DeltaTime <= 0.0f)
    {
        return;
    }
    ++SubstepCount;
    const USeaplaneAircraftDataAsset& D = *Data;
    const FSubstepInputs In = SubstepInputs;

    const FTransform TM = BI->GetUnrealWorldTransform_AssumesLocked();
    const FVector VelWorldM = BI->GetUnrealWorldVelocity_AssumesLocked() / CmPerM;
    const FVector OmegaWorld = BI->GetUnrealWorldAngularVelocityInRadians_AssumesLocked();
    if (VelWorldM.ContainsNaN() || OmegaWorld.ContainsNaN())
    {
        bNonFinite.Store(true);
        return;
    }

    // body frame: X forward, Y right, Z up
    const FVector Vb = TM.InverseTransformVectorNoScale(VelWorldM);
    const FVector Wb = TM.InverseTransformVectorNoScale(OmegaWorld);   // p, q, r about body X, Y, Z
    const float V = Vb.Size();
    const float Q = 0.5f * D.AirDensity * V * V;                       // dynamic pressure, Pa
    const float Alpha = (V > 0.5f) ? FMath::Atan2(-Vb.Z, FMath::Max(Vb.X, 0.1f)) : 0.0f;
    const float Beta = (V > 0.5f) ? FMath::Atan2(Vb.Y, FMath::Max(Vb.X, 0.1f)) : 0.0f;

    FVector ForceB = FVector::ZeroVector;    // N, body frame
    FVector MomentB = FVector::ZeroVector;   // N*m, in the "nose-up / roll-right / yaw-right" convention

    // ---- thrust ------------------------------------------------------------------------------
    float Thrust = 0.0f;
    if (In.bEngine)
    {
        const float Falloff = 1.0f - D.ThrustFalloff * FMath::Clamp(V / FMath::Max(D.ThrustVRefMps, 1.0f), 0.0f, 1.0f);
        Thrust = In.Throttle * D.ThrustMaxN * FMath::Max(Falloff, 0.1f);
    }
    ForceB += FVector(Thrust, 0.0f, 0.0f);

    // ---- aerodynamics --------------------------------------------------------------------------
    float Lift = 0.0f;
    if (V > 0.5f)
    {
        const FVector Vhat = Vb / V;
        const float CL = FMath::Clamp(D.CL0 + D.CLAlphaPerRad * Alpha, -D.CLMax, D.CLMax);
        const float CD = D.CD0 + D.InducedK * CL * CL;
        Lift = Q * D.WingAreaM2 * CL;
        const float Drag = Q * D.WingAreaM2 * CD;
        const float Side = Q * D.WingAreaM2 * D.CYBeta * Beta;
        // lift is perpendicular to the airflow in the plane of symmetry: (v x y_body) has that direction
        FVector LiftDir = FVector::CrossProduct(Vhat, FVector::RightVector);
        if (!LiftDir.Normalize())
        {
            LiftDir = FVector::UpVector;
        }
        ForceB += LiftDir * Lift - Vhat * Drag + FVector::RightVector * Side;

        const float Sb = D.WingAreaM2 * D.WingSpanM;
        const float Sc = D.WingAreaM2 * D.WingChordM;
        const float RateScaleB = D.WingSpanM / (2.0f * V);
        const float RateScaleC = D.WingChordM / (2.0f * V);
        const float dE = In.Pitch * FMath::DegreesToRadians(D.MaxControlDeflectionDeg);
        const float dA = In.Roll * FMath::DegreesToRadians(D.MaxControlDeflectionDeg);
        const float dR = In.Yaw * FMath::DegreesToRadians(D.MaxControlDeflectionDeg);
        // rates in the same sign convention as the moments
        const float p = D.RollTorqueSign * Wb.X;
        const float q = D.PitchTorqueSign * Wb.Y;
        const float r = D.YawTorqueSign * Wb.Z;
        MomentB.Y = Q * Sc * (D.Cm0 + D.CmAlpha * Alpha + D.CmQ * q * RateScaleC + D.CmDeltaE * dE);
        MomentB.X = Q * Sb * (D.ClBeta * Beta + D.ClP * p * RateScaleB + D.ClDeltaA * dA);
        MomentB.Z = Q * Sb * (D.CnBeta * Beta + D.CnR * r * RateScaleB + D.CnDeltaR * dR);
    }
    else
    {
        // at rest on the water the controls still need a little authority for taxiing tests: none
        // in Pass 0 -- the rudder works only through the air. Recorded, not hidden.
    }

    // ---- water -----------------------------------------------------------------------------------
    int32 WetProbes = 0;
    FVector HydroForceWorld = FVector::ZeroVector;
    FVector HydroTorqueWorld = FVector::ZeroVector;
    LastBuoyancyN = LastPlaningLiftN = LastWaterDragN = 0.0f;
    LastDisplacedVolumeM3 = LastWettedAreaM2 = 0.0f;
    LastClampedWaterPanels = 0;
    if (Hydro != nullptr && Water != nullptr)
    {
        const USeaplaneHydrodynamicsComponent::FProbeReport R = Hydro->Accumulate(BI, D, Water, In.WorldTime);
        WetProbes = R.WetProbes;
        HydroForceWorld = R.ForceN;
        HydroTorqueWorld = R.TorqueNm;
        LastBuoyancyN = R.BuoyancyN;
        LastPlaningLiftN = R.PlaningLiftN;
        LastWaterDragN = R.DragN;
        LastDisplacedVolumeM3 = R.DisplacedVolumeM3;
        LastWettedAreaM2 = R.WettedAreaM2;
        LastClampedWaterPanels = R.ClampedPanels;
    }

    // ---- one force, one torque -------------------------------------------------------------------
    const FVector TorqueB(D.RollTorqueSign * MomentB.X, D.PitchTorqueSign * MomentB.Y, D.YawTorqueSign * MomentB.Z);
    const FVector TotalForceWorld = TM.TransformVectorNoScale(ForceB) + HydroForceWorld;
    const FVector TotalTorqueWorld = TM.TransformVectorNoScale(TorqueB) + HydroTorqueWorld;
    if (TotalForceWorld.ContainsNaN() || TotalTorqueWorld.ContainsNaN())
    {
        bNonFinite.Store(true);
        return;
    }
    BI->AddForce(TotalForceWorld * ForceScale, false, false);
    BI->AddTorqueInRadians(TotalTorqueWorld * TorqueScale, false, false);

    LastThrustN = Thrust;
    LastLiftN = Lift;
    LastAlphaRad = Alpha;
    LastBetaRad = Beta;
    LastAirspeed = V;
    LastWetProbes = WetProbes;
}
