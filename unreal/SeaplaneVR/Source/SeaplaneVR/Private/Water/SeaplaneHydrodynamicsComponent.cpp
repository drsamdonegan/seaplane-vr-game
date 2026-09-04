#include "Water/SeaplaneHydrodynamicsComponent.h"

#include "Flight/SeaplaneAircraftDataAsset.h"
#include "PhysicsEngine/BodyInstance.h"
#include "Water/WaterSurfaceSubsystem.h"

namespace
{
constexpr float GravityMps2 = 9.81f;
constexpr float CmPerM = 100.0f;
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

    for (const FVector& OffsetM : Data.ProbeOffsetsM)
    {
        const FVector ProbeWorld = BodyTM.TransformPosition(OffsetM * CmPerM);
        const FWaterSurfaceSample Surface = Provider->SampleSurface(FVector2D(ProbeWorld.X, ProbeWorld.Y), WorldTime);
        const float DepthM = (Surface.Z - ProbeWorld.Z) / CmPerM;
        if (DepthM <= 0.0f)
        {
            continue;
        }
        const float Immersion = FMath::Clamp(DepthM / FMath::Max(Data.ProbeHeightM, 0.01f), 0.0f, 1.0f);
        ++Report.WetProbes;
        Report.MaxImmersion = FMath::Max(Report.MaxImmersion, Immersion);

        // velocity of the probe point relative to the water, m/s
        const FVector PointVelCm = Body->GetUnrealWorldVelocityAtPoint_AssumesLocked(ProbeWorld);
        const FVector RelVelM = (PointVelCm - Surface.Velocity) / CmPerM;

        // hydrostatic lift + vertical damping, along the surface normal (up for flat water)
        const float Lift = Data.WaterDensity * GravityMps2 * Data.ProbeVolumeM3 * Immersion;
        const float Damping = -Data.ProbeDampingNsPerM * FVector::DotProduct(RelVelM, Surface.Normal);
        FVector ForceN = Surface.Normal * (Lift + Damping);

        // horizontal drag, scaled by immersion so a lifting hull sheds it
        FVector Horizontal = RelVelM - Surface.Normal * FVector::DotProduct(RelVelM, Surface.Normal);
        const float Speed = Horizontal.Size();
        if (Speed > KINDA_SMALL_NUMBER)
        {
            const float Drag = Immersion * (Data.WaterLinearDragNsPerM * Speed
                + 0.5f * Data.WaterDensity * Data.WaterQuadDragCdA * Speed * Speed);
            ForceN -= Horizontal / Speed * Drag;
        }

        ForceN = ForceN.GetClampedToMaxSize(Data.MaxProbeForceN);
        Report.ForceN += ForceN;
        const FVector ArmM = (ProbeWorld - Com) / CmPerM;
        Report.TorqueNm += FVector::CrossProduct(ArmM, ForceN);
    }
    return Report;
}
