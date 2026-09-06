#include "Water/SeaplaneHydrodynamicsComponent.h"

#include "Flight/SeaplaneAircraftDataAsset.h"
#include "PhysicsEngine/BodyInstance.h"
#include "Water/WaterSurfaceSubsystem.h"

namespace
{
constexpr float GravityMps2 = 9.81f;
constexpr float CmPerM = 100.0f;

float PressureCoefficient(const TArray<FVector2D>& Curve, float AngleDeg)
{
    if (Curve.Num() == 0 || AngleDeg <= 0.0f) return 0.0f;
    FVector2D Previous(0.0f, 0.0f);
    for (const FVector2D& Key : Curve)
    {
        if (Key.X < Previous.X || Key.Y < 0.0f || Key.ContainsNaN()) return 0.0f;
        if (AngleDeg <= Key.X && Key.X > Previous.X)
            return FMath::Lerp(Previous.Y, Key.Y, (AngleDeg - Previous.X) / (Key.X - Previous.X));
        Previous = Key;
    }
    return Previous.Y;
}
}

USeaplaneHydrodynamicsComponent::FProbeReport USeaplaneHydrodynamicsComponent::Accumulate(
    const FBodyInstance* Body, const USeaplaneAircraftDataAsset& Data,
    const UWaterSurfaceSubsystem* Water, double WorldTime) const
{
    FProbeReport Report;
    if (Body == nullptr || Water == nullptr)
    {
        return Report;
    }
    const IWaterSurfaceProvider* Provider = Water->GetProvider();
    if (Provider == nullptr)
    {
        return Report;
    }

    const FTransform BodyTM = Body->GetUnrealWorldTransform_AssumesLocked();
    const FVector Com = Body->GetCOMPosition();   // world cm
    const FVector BodyForward = BodyTM.GetUnitAxis(EAxis::X);
    const FVector BottomNormal = BodyTM.GetUnitAxis(EAxis::Z);

    for (const FSeaplaneWaterPanel& Panel : Data.WaterPanels)
    {
        const FVector ProbeWorld = BodyTM.TransformPosition(Panel.OffsetM * CmPerM);
        const FWaterSurfaceSample Surface = Provider->SampleSurface(FVector2D(ProbeWorld.X, ProbeWorld.Y), WorldTime);
        const float DepthM = (Surface.Z - ProbeWorld.Z) / CmPerM;
        if (DepthM <= 0.0f)
        {
            continue;
        }
        const float Immersion = FMath::Clamp(DepthM / FMath::Max(Panel.HeightM, 0.01f), 0.0f, 1.0f);
        const float Contact = FMath::Clamp(DepthM / FMath::Max(Data.PlaningWettingDepthM, 0.01f), 0.0f, 1.0f);
        const float VolumeScale = Panel.VolumeM3 / FMath::Max(Data.WaterReferenceVolumeM3, 0.01f);
        ++Report.WetProbes;
        Report.MaxImmersion = FMath::Max(Report.MaxImmersion, Immersion);

        // velocity of the probe point relative to the water, m/s
        const FVector PointVelCm = Body->GetUnrealWorldVelocityAtPoint_AssumesLocked(ProbeWorld);
        const FVector RelVelM = (PointVelCm - Surface.Velocity) / CmPerM;

        // hydrostatic lift + vertical damping, along the surface normal (up for flat water)
        const float Lift = Data.WaterDensity * GravityMps2 * Panel.VolumeM3 * Immersion;
        const float Damping = -Data.ProbeDampingNsPerM * VolumeScale * Contact
            * FVector::DotProduct(RelVelM, Surface.Normal);
        // No finite damping impulse at first contact, and no unbounded water suction on exit.
        FVector ForceN = Surface.Normal * FMath::Max(0.0f, Lift + Damping);

        // horizontal drag, scaled by immersion so a lifting hull sheds it
        FVector Horizontal = RelVelM - Surface.Normal * FVector::DotProduct(RelVelM, Surface.Normal);
        const float Speed = Horizontal.Size();
        if (Speed > KINDA_SMALL_NUMBER)
        {
            const float Drag = VolumeScale * Immersion * (Data.WaterLinearDragNsPerM * Speed
                + 0.5f * Data.WaterDensity * Data.WaterQuadDragCdA * Speed * Speed);
            ForceN -= Horizontal / Speed * Drag;
            Report.DragN += Drag;
        }

        // Planing pressure acts normal to the bottom only while water enters it. Its
        // backward component is the pressure drag: do not add Lift*tan(trim) a second time.
        // Thus pressure dot relative velocity <= 0, including pitch/heave at this panel.
        const float ForwardSpeed = FVector::DotProduct(RelVelM, BodyForward);
        const float IncomingSpeed = -FVector::DotProduct(RelVelM, BottomNormal);
        const float WetArea = FMath::Max(Panel.AreaM2, 0.0f) * Contact;
        if (Panel.bPlaning && ForwardSpeed > 0.0f && IncomingSpeed > 0.0f
            && FVector::DotProduct(BottomNormal, Surface.Normal) > 0.0f)
        {
            const float Incidence = FMath::RadiansToDegrees(FMath::Atan2(IncomingSpeed, ForwardSpeed));
            const float Pressure = 0.5f * Data.WaterDensity * ForwardSpeed * ForwardSpeed
                * WetArea * PressureCoefficient(Data.PlaningLiftCurve, Incidence);
            ForceN += BottomNormal * Pressure;
            Report.PlaningLiftN += Pressure * FVector::DotProduct(BottomNormal, Surface.Normal);
        }

        if (Speed > KINDA_SMALL_NUMBER)
        {
            const float Friction = 0.5f * Data.WaterDensity * Data.PlaningSkinFrictionCd * WetArea * Speed * Speed;
            ForceN -= Horizontal / Speed * Friction;
            Report.DragN += Friction;
        }
        FVector Longitudinal = BodyForward - Surface.Normal * FVector::DotProduct(BodyForward, Surface.Normal);
        if (Longitudinal.Normalize())
        {
            const FVector Lateral = Horizontal - Longitudinal * FVector::DotProduct(Horizontal, Longitudinal);
            ForceN -= Lateral * (Data.WaterLinearDragNsPerM * VolumeScale * Immersion
                * FMath::Max(0.0f, Data.WaterLateralDragMultiplier - 1.0f));
        }

        if (ForceN.SizeSquared() > FMath::Square(Data.MaxProbeForceN)) ++Report.ClampedPanels;
        ForceN = ForceN.GetClampedToMaxSize(Data.MaxProbeForceN);
        Report.ForceN += ForceN;
        const FVector ArmM = (ProbeWorld - Com) / CmPerM;
        Report.TorqueNm += FVector::CrossProduct(ArmM, ForceN);
        Report.BuoyancyN += Lift;
        Report.DisplacedVolumeM3 += Panel.VolumeM3 * Immersion;
        Report.WettedAreaM2 += WetArea;
    }
    return Report;
}
