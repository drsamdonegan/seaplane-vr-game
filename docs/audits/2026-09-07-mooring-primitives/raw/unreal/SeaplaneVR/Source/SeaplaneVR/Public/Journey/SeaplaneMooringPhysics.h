#pragma once
#include "CoreMinimal.h"
#include "Flight/SeaplaneMassProperties.h"

class UPrimitiveComponent;
class UPhysicsConstraintComponent;

// Game-thread primitives for the compliant mooring implementation. The caller owns
// request/solver acknowledgement, clearance/fade and PrePhysics scheduling.
namespace SeaplaneMooringPhysics
{
struct FSettings
{
    double CaptureDistanceCm=50, CaptureHeadingDeg=15, CaptureSpeedCmS=50;
    float HorizontalTravelCm=20, YawTravelDeg=8;
    float LinearStiffness=2000, LinearDamping=3000;
    float AngularStiffness=5000, AngularDamping=500;
};
struct FCapturePlan
{
    FTransform BodyWorld;
    FVector VelocityCmS=FVector::ZeroVector, AngularVelocityRadS=FVector::ZeroVector;
    double EnergyBeforeJ=0, EnergyAfterJ=0, TranslationCm=0, YawCorrectionDeg=0;
};
SEAPLANEVR_API bool ValidSettings(const FSettings& Settings);
SEAPLANEVR_API double KineticEnergyJ(const FTransform& BodyWorld,
    const FSeaplaneNativeMassProperties& Mass,const FVector& VelocityCmS,const FVector& AngularVelocityRadS);
// Static dock only. Preserve world Z, roll/pitch and their velocities. Refuse any
// candidate that exceeds either correction limit or increases full-tensor energy.
SEAPLANEVR_API bool PlanCapture(const FTransform& BodyWorld,const FTransform& DockAnchorWorld,
    const FVector& BowBodyCm,const FSeaplaneNativeMassProperties& Mass,
    const FVector& VelocityCmS,const FVector& AngularVelocityRadS,
    const FSettings& Settings,FCapturePlan& Out,FString& Reason);
// One reusable component and an actual, separate, collisionless kinematic dock body.
// Does not move the aircraft or alter its velocities; capture must precede binding.
SEAPLANEVR_API bool BindTether(UPrimitiveComponent& Aircraft,UPrimitiveComponent& DockBody,
    UPhysicsConstraintComponent& Constraint,const FVector& BowBodyCm,
    const FTransform& DockAnchorWorld,const FSettings& Settings,FString& Reason);
SEAPLANEVR_API bool ReleaseTether(UPhysicsConstraintComponent& Constraint,FString& Reason);
}
