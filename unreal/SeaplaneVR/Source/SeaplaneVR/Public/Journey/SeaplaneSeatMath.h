#pragma once

#include "CoreMinimal.h"

// These arguments follow the spec's column-vector notation. Unreal A * B applies A
// first, then B, so Compose(Parent, Local) deliberately returns Local * Parent.
namespace SeaplaneSeatMath
{
inline FTransform Compose(const FTransform& Parent, const FTransform& Local)
{
    return Local * Parent;
}

inline bool IsRigid(const FTransform& Pose)
{
    return !Pose.ContainsNaN() && Pose.GetRotation().IsNormalized()
        && Pose.GetScale3D().Equals(FVector::OneVector, 1.e-5);
}

struct FSeatFrame
{
    FTransform CharacterWorld;
    FTransform TrackingWorld;
    FTransform OriginRelative;
};

inline FSeatFrame Solve(const FTransform& PhysicsWorld, const FTransform& BaseInPhysics,
    const FTransform& EyeInPhysics, const FTransform& CalibratedHeadInTracking)
{
    FSeatFrame Result;
    Result.CharacterWorld = Compose(PhysicsWorld, BaseInPhysics);
    Result.TrackingWorld = Compose(Compose(PhysicsWorld, EyeInPhysics), CalibratedHeadInTracking.Inverse());
    Result.OriginRelative = Compose(Result.CharacterWorld.Inverse(), Result.TrackingWorld);
    return Result;
}

inline FTransform PreserveHeadAcrossReferenceReset(const FTransform& OldHeadWorld,
    const FTransform& NewHeadInTracking)
{
    return Compose(OldHeadWorld, NewHeadInTracking.Inverse());
}

inline FTransform CalibrationForTrackingWorld(const FTransform& PhysicsWorld,
    const FTransform& EyeInPhysics, const FTransform& TrackingWorld)
{
    return Compose(TrackingWorld.Inverse(), Compose(PhysicsWorld, EyeInPhysics));
}

// A floor reference remains gravity-aligned even if the person tilts their head
// or changes height between the reset notification and the next usable pose.
// Preserve horizontal placement/heading and the old floor plane, not stale head
// pitch, roll or height. Works in an aircraft's banked tracking basis as well.
inline FTransform PreserveFloorAcrossReferenceReset(const FTransform& OldTrackingWorld,
    const FTransform& OldHeadWorld,const FTransform& NewHeadInTracking,double OldFloorZ,double NewFloorZ)
{
    const FTransform OldHead=Compose(OldTrackingWorld.Inverse(),OldHeadWorld);
    const FVector OldForward=OldHead.GetUnitAxis(EAxis::X),NewForward=NewHeadInTracking.GetUnitAxis(EAxis::X);
    const double Yaw=(OldForward.SizeSquared2D()>.01&&NewForward.SizeSquared2D()>.01)
        ?FMath::FindDeltaAngleDegrees(NewForward.Rotation().Yaw,OldForward.Rotation().Yaw):0.;
    const FQuat Rotation=FRotator(0,Yaw,0).Quaternion();
    const FVector RotatedHead=Rotation.RotateVector(NewHeadInTracking.GetLocation());
    const FVector Offset(OldHead.GetLocation().X-RotatedHead.X,OldHead.GetLocation().Y-RotatedHead.Y,OldFloorZ-NewFloorZ);
    return Compose(OldTrackingWorld,FTransform(Rotation,Offset));
}
}
