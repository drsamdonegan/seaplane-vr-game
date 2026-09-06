#include "Flight/SeaplaneAircraftBodyComponent.h"
#include "PhysicsEngine/BodyInstance.h"
#include "Physics/Experimental/PhysInterface_Chaos.h"

bool FSeaplaneMassProperties::Validate(double AircraftMassKg, FString& Error) const
{
    if (!bEnabled) { Error.Reset(); return true; }
    const FVector& I = PrincipalInertiaKgm2;
    if (Version != 1 || !FMath::IsFinite(ReferenceMassKg) || ReferenceMassKg <= 0
        || !FMath::IsFinite(AircraftMassKg) || FMath::Abs(AircraftMassKg-ReferenceMassKg) > .001
        || CenterOfMassBodyM.ContainsNaN() || I.ContainsNaN() || I.GetMin() <= 0
        || I.X+I.Y <= I.Z || I.X+I.Z <= I.Y || I.Y+I.Z <= I.X
        || PrincipalAxesBody.ContainsNaN() || FMath::Abs(PrincipalAxesBody.SizeSquared()-1) > 1e-8)
    { Error=TEXT("Invalid version, mass, COM, principal inertia or unit mass-frame quaternion"); return false; }
    Error.Reset(); return true;
}

bool USeaplaneAircraftBodyComponent::ConfigureMassProperties(const FSeaplaneMassProperties& Candidate,
    double AircraftMassKg, FString& Error)
{
    check(IsInGameThread());
    if (!Candidate.Validate(AircraftMassKg, Error)) return false;
    if (Candidate.bEnabled && (!GetComponentScale().Equals(FVector::OneVector, 1e-6)
        || BodyInstance.WeldParent || !BodyInstance.IsValidBodyInstance()))
    { Error=TEXT("Authored mass requires an existing, unwelded, unit-scale body"); return false; }
    const FSeaplaneMassProperties Previous=ConfiguredMass;
    ConfiguredMass=Candidate;
    if (!Candidate.bEnabled)
    {
        if (Previous.bEnabled) BodyInstance.UpdateMassProperties();
        Error.Reset(); return true;
    }
    if (ApplyMassProperties() && VerifyMassProperties(AircraftMassKg, Error)) return true;
    ConfiguredMass=Previous;
    if (Previous.bEnabled) ApplyMassProperties(); else BodyInstance.UpdateMassProperties();
    if (Error.IsEmpty()) Error=TEXT("Native mass write failed");
    return false;
}

bool USeaplaneAircraftBodyComponent::ApplyMassProperties()
{
    check(IsInGameThread());
    if (!ConfiguredMass.bEnabled) return true;
    if (!GetComponentScale().Equals(FVector::OneVector,1e-6) || BodyInstance.WeldParent
        || !BodyInstance.IsValidBodyInstance()) return false;
    // Authored inertia must also be the inertia used by contact/joint solves.
    // Preserve this setting through body recreation, not only the current handle.
    BodyInstance.SetInertiaConditioningEnabled(false);
    // SI -> Unreal conversion occurs once. The shape and component frame stay intact.
    return FPhysicsCommand::ExecuteWrite(BodyInstance.ActorHandle, [this](const FPhysicsActorHandle& Handle)
    {
        FPhysicsInterface::SetMass_AssumesLocked(Handle, ConfiguredMass.ReferenceMassKg);
        FPhysicsInterface::SetMassSpaceInertiaTensor_AssumesLocked(Handle, ConfiguredMass.PrincipalInertiaKgm2*10000.0);
        FPhysicsInterface::SetComLocalPose_AssumesLocked(Handle,
            FTransform(ConfiguredMass.PrincipalAxesBody, ConfiguredMass.CenterOfMassBodyM*100.0));
    });
}

bool USeaplaneAircraftBodyComponent::VerifyMassProperties(double AircraftMassKg, FString& Error) const
{
    check(IsInGameThread());
    if (!ConfiguredMass.Validate(AircraftMassKg, Error)) return false;
    if (!ConfiguredMass.bEnabled) return true;
    bool bMatches=false;
    if (!GetComponentScale().Equals(FVector::OneVector,1e-6) || BodyInstance.WeldParent
        || !BodyInstance.IsValidBodyInstance())
    { Error=TEXT("Authored mass body is invalid, welded or scaled"); return false; }
    FPhysicsCommand::ExecuteRead(BodyInstance.ActorHandle, [&](const FPhysicsActorHandle& Handle)
    {
        const FTransform MassPose=FPhysicsInterface::GetComTransformLocal_AssumesLocked(Handle);
        const FVector Inertia=FPhysicsInterface::GetLocalInertiaTensor_AssumesLocked(Handle);
        bMatches=!BodyInstance.IsInertiaConditioningEnabled()
            &&!FPhysicsInterface::IsInertiaConditioningEnabled_AssumesLocked(Handle)
            &&FMath::Abs(FPhysicsInterface::GetMass_AssumesLocked(Handle)-AircraftMassKg)<.01
            && MassPose.GetLocation().Equals(ConfiguredMass.CenterOfMassBodyM*100.0, .0002)
            && MassPose.GetRotation().GetNormalized().AngularDistance(ConfiguredMass.PrincipalAxesBody)<1e-5
            && Inertia.Equals(ConfiguredMass.PrincipalInertiaKgm2*10000.0,10.0);
    });
    if (!bMatches) { Error=TEXT("Native mass, COM or principal tensor differs from authored model"); return false; }
    Error.Reset(); return true;
}

FSeaplaneNativeMassProperties USeaplaneAircraftBodyComponent::GetNativeMassProperties() const
{
    check(IsInGameThread());
    FSeaplaneNativeMassProperties Result;
    if (BodyInstance.IsValidBodyInstance())
        FPhysicsCommand::ExecuteRead(BodyInstance.ActorHandle, [&](const FPhysicsActorHandle& Handle)
        {
            Result.MassKg=FPhysicsInterface::GetMass_AssumesLocked(Handle);
            Result.bInertiaConditioningEnabled=FPhysicsInterface::IsInertiaConditioningEnabled_AssumesLocked(Handle);
            Result.MassFrameLocal=FPhysicsInterface::GetComTransformLocal_AssumesLocked(Handle);
            Result.PrincipalInertiaKgm2=FPhysicsInterface::GetLocalInertiaTensor_AssumesLocked(Handle)*.0001;
            Result.bValid=true;
        });
    return Result;
}

void USeaplaneAircraftBodyComponent::OnMassRecalculated(FBodyInstance* Instance)
{
    check(IsInGameThread());
    if (Instance==&BodyInstance && ConfiguredMass.bEnabled)
    {
        // Engine mass recalculation must not silently replace the aircraft by a box.
        ApplyMassProperties();
        MassPropertiesChanged.Broadcast(); // retire before the next solver step
    }
}

void USeaplaneAircraftBodyComponent::OnCreatePhysicsState()
{
    Super::OnCreatePhysicsState();
    BodyInstance.OnRecalculatedMassProperties().Remove(MassRecalculatedHandle);
    MassRecalculatedHandle=BodyInstance.OnRecalculatedMassProperties().AddUObject(this,
        &USeaplaneAircraftBodyComponent::OnMassRecalculated);
    ApplyMassProperties();
}

void USeaplaneAircraftBodyComponent::OnDestroyPhysicsState()
{
    check(IsInGameThread());
    EndContactCapture();
    BeforePhysicsStateDestroy.Broadcast();
    BodyInstance.OnRecalculatedMassProperties().Remove(MassRecalculatedHandle);
    MassRecalculatedHandle.Reset();
    Super::OnDestroyPhysicsState();
}
