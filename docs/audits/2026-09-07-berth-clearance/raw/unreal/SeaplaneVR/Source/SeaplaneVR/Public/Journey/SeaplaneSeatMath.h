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
}
