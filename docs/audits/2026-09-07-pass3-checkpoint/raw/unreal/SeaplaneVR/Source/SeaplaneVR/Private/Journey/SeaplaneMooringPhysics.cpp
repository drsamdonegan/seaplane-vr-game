#include "Journey/SeaplaneMooringPhysics.h"
#include "Journey/SeaplaneSeatMath.h"
#include "Components/PrimitiveComponent.h"
#include "PhysicsEngine/PhysicsConstraintComponent.h"

namespace SeaplaneMooringPhysics
{
bool ValidSettings(const FSettings& S)
{
    return FMath::IsFinite(S.CaptureDistanceCm)&&S.CaptureDistanceCm>0&&S.CaptureDistanceCm<=50
        &&FMath::IsFinite(S.CaptureHeadingDeg)&&S.CaptureHeadingDeg>0&&S.CaptureHeadingDeg<=15
        &&FMath::IsFinite(S.CaptureSpeedCmS)&&S.CaptureSpeedCmS>0&&S.CaptureSpeedCmS<=50
        &&FMath::IsFinite(S.HorizontalTravelCm)&&S.HorizontalTravelCm>0&&S.HorizontalTravelCm<=50
        &&FMath::IsFinite(S.YawTravelDeg)&&S.YawTravelDeg>0&&S.YawTravelDeg<=15
        &&FMath::IsFinite(S.LinearStiffness)&&S.LinearStiffness>0
        &&FMath::IsFinite(S.LinearDamping)&&S.LinearDamping>0
        &&FMath::IsFinite(S.AngularStiffness)&&S.AngularStiffness>0
        &&FMath::IsFinite(S.AngularDamping)&&S.AngularDamping>0;
}
static bool ValidMass(const FSeaplaneNativeMassProperties& M)
{
    const auto& I=M.PrincipalInertiaKgm2;
    return M.bValid&&FMath::IsFinite(M.MassKg)&&M.MassKg>0
        &&SeaplaneSeatMath::IsRigid(M.MassFrameLocal)&&!I.ContainsNaN()&&I.GetMin()>0
        &&I.X+I.Y>I.Z&&I.X+I.Z>I.Y&&I.Y+I.Z>I.X;
}
double KineticEnergyJ(const FTransform& BodyWorld,const FSeaplaneNativeMassProperties& M,
    const FVector& V,const FVector& W)
{
    if (!ValidMass(M)||!SeaplaneSeatMath::IsRigid(BodyWorld)||V.ContainsNaN()||W.ContainsNaN()) return -1;
    const FQuat PrincipalWorld=(BodyWorld.GetRotation()*M.MassFrameLocal.GetRotation()).GetNormalized();
    const FVector Omega=PrincipalWorld.UnrotateVector(W);
    return .5*M.MassKg*V.SizeSquared()*.0001
        +.5*FVector::DotProduct(Omega*M.PrincipalInertiaKgm2,Omega);
}
bool PlanCapture(const FTransform& BodyWorld,const FTransform& Anchor,const FVector& Bow,
    const FSeaplaneNativeMassProperties& M,const FVector& V,const FVector& W,
    const FSettings& S,FCapturePlan& Out,FString& Reason)
{
    Out={};
    if (!ValidSettings(S)||!ValidMass(M)||!SeaplaneSeatMath::IsRigid(BodyWorld)
        ||!SeaplaneSeatMath::IsRigid(Anchor)||Bow.ContainsNaN()||V.ContainsNaN()||W.ContainsNaN()
        ||!Anchor.GetUnitAxis(EAxis::Z).Equals(FVector::UpVector,1e-6))
    { Reason=TEXT("Invalid mooring pose, mass, settings or level dock anchor");return false; }
    const double Distance=FVector::Dist(BodyWorld.TransformPosition(Bow),Anchor.GetLocation());
    const double Yaw=FRotator::NormalizeAxis(Anchor.Rotator().Yaw-BodyWorld.Rotator().Yaw);
    if (Distance>S.CaptureDistanceCm||FMath::Abs(Yaw)>S.CaptureHeadingDeg||V.Size()>=S.CaptureSpeedCmS)
    { Reason=TEXT("Bring the bow within the berth, align the aircraft and slow to capture speed");return false; }
    FCapturePlan P;P.BodyWorld=BodyWorld;
    P.BodyWorld.SetRotation((FQuat(FVector::UpVector,FMath::DegreesToRadians(Yaw))*BodyWorld.GetRotation()).GetNormalized());
    FVector Delta=Anchor.GetLocation()-P.BodyWorld.TransformPosition(Bow);Delta.Z=0;
    if (Delta.Size()>S.CaptureDistanceCm)
    { Reason=TEXT("Heading correction would move the aircraft beyond the capture distance");return false; }
    P.BodyWorld.AddToTranslation(Delta);P.TranslationCm=Delta.Size();P.YawCorrectionDeg=Yaw;
    P.VelocityCmS=FVector(0,0,V.Z);P.AngularVelocityRadS=FVector(W.X,W.Y,0);
    P.EnergyBeforeJ=KineticEnergyJ(BodyWorld,M,V,W);
    P.EnergyAfterJ=KineticEnergyJ(P.BodyWorld,M,P.VelocityCmS,P.AngularVelocityRadS);
    // Removing a world-axis velocity can increase energy for a rotated, coupled
    // inertia tensor. Check the full before/after frames, not just squared speeds.
    if (!FMath::IsFinite(P.EnergyBeforeJ)||!FMath::IsFinite(P.EnergyAfterJ)
        ||P.EnergyBeforeJ<0||P.EnergyAfterJ<0||P.EnergyAfterJ>P.EnergyBeforeJ+1e-9)
    { Reason=TEXT("Let the aircraft settle before securing the mooring");return false; }
    Out=P;Reason.Reset();return true;
}
bool BindTether(UPrimitiveComponent& Aircraft,UPrimitiveComponent& Dock,UPhysicsConstraintComponent& C,
    const FVector& Bow,const FTransform& Anchor,const FSettings& S,FString& Reason)
{
    check(IsInGameThread());
    if (!ValidSettings(S)||Bow.ContainsNaN()||!SeaplaneSeatMath::IsRigid(Anchor)
        ||!Anchor.GetUnitAxis(EAxis::Z).Equals(FVector::UpVector,1e-6)
        ||!Aircraft.IsRegistered()||!Dock.IsRegistered()||!C.IsRegistered()
        ||Aircraft.GetOwner()==Dock.GetOwner()||Aircraft.GetWorld()!=Dock.GetWorld()||C.GetWorld()!=Aircraft.GetWorld()
        ||!Aircraft.IsSimulatingPhysics()||Dock.IsSimulatingPhysics()||Dock.GetMobility()!=EComponentMobility::Movable
        ||Dock.GetCollisionEnabled()!=ECollisionEnabled::PhysicsOnly||!Dock.GetBodyInstance()
        ||!Dock.GetBodyInstance()->IsValidBodyInstance()||!Dock.GetPhysicsLinearVelocity().IsNearlyZero(1e-8)
        ||!Dock.GetPhysicsAngularVelocityInRadians().IsNearlyZero(1e-8)
        ||!SeaplaneSeatMath::IsRigid(Aircraft.GetComponentTransform())||!SeaplaneSeatMath::IsRigid(Dock.GetComponentTransform())
        ||(C.ConstraintInstance.IsValidConstraintInstance()&&!C.IsBroken()))
    { Reason=TEXT("Tether needs an inactive reusable joint and a separate stationary kinematic dock body");return false; }
    for (int32 Channel=0;Channel<ECC_MAX;++Channel)
        if (Dock.GetCollisionResponseToChannel(static_cast<ECollisionChannel>(Channel))!=ECR_Ignore)
        { Reason=TEXT("Dock constraint body must ignore collision");return false; }
    C.SetDisableCollision(true);C.ConstraintInstance.DisableProjection();C.ConstraintInstance.DisableMassConditioning();
    C.ConstraintInstance.SetParentDominates(false);C.ConstraintInstance.SetShockPropagationParams(false,0);
    // Constraint X is world-up: free linear X is heave, twist is yaw. The two
    // swing axes permit roll/pitch; horizontal Y/Z tether the bow to the pier.
    C.SetLinearXLimit(LCM_Free,0);C.SetLinearYLimit(LCM_Limited,S.HorizontalTravelCm);C.SetLinearZLimit(LCM_Limited,S.HorizontalTravelCm);
    C.SetAngularTwistLimit(ACM_Limited,S.YawTravelDeg);C.SetAngularSwing1Limit(ACM_Free,0);C.SetAngularSwing2Limit(ACM_Free,0);
    C.ConstraintInstance.SetSoftLinearLimitParams(true,S.LinearStiffness,S.LinearDamping,0,0);
    C.ConstraintInstance.SetSoftTwistLimitParams(true,S.AngularStiffness,S.AngularDamping,0,0);
    C.SetLinearDriveAccelerationMode(false);C.SetLinearPositionDrive(false,true,true);C.SetLinearVelocityDrive(false,true,true);
    C.SetLinearPositionTarget(FVector::ZeroVector);C.SetLinearVelocityTarget(FVector::ZeroVector);
    C.SetLinearDriveParams(S.LinearStiffness,S.LinearDamping,0);
    C.SetAngularOrientationDrive(false,false);C.SetAngularVelocityDriveTwistAndSwing(false,false);C.SetAngularVelocityDriveSLERP(false);
    const FQuat Frame=FRotationMatrix::MakeFromXY(FVector::UpVector,Anchor.GetUnitAxis(EAxis::X)).ToQuat();
    C.SetWorldTransform(FTransform(Frame,Anchor.GetLocation()));
    C.SetConstrainedComponents(&Aircraft,NAME_None,&Dock,NAME_None);
    C.SetConstraintReferenceFrame(EConstraintFrame::Frame1,FTransform(
        (Aircraft.GetComponentQuat().Inverse()*Frame).GetNormalized(),Bow));
    C.SetConstraintReferenceFrame(EConstraintFrame::Frame2,FTransform(
        (Dock.GetComponentQuat().Inverse()*Frame).GetNormalized(),Dock.GetComponentTransform().InverseTransformPosition(Anchor.GetLocation())));
    if (!C.ConstraintInstance.IsValidConstraintInstance()||C.IsBroken())
    { Reason=TEXT("Compliant tether initialization failed");return false; }
    Reason.Reset();return true;
}
bool ReleaseTether(UPhysicsConstraintComponent& C,FString& Reason)
{
    check(IsInGameThread());
    if (!C.IsRegistered()||!C.ConstraintInstance.IsValidConstraintInstance()||C.IsBroken())
    { Reason=TEXT("No active tether to release");return false; }
    C.BreakConstraint();
    if (!C.IsBroken()) { Reason=TEXT("Tether release failed");return false; }
    Reason.Reset();return true;
}
}
