#pragma once

#include "Journey/SeaplaneSeatMath.h"
#include "Components/SceneComponent.h"

namespace SeaplaneGangwayPose
{
inline void SetHingeRotation(USceneComponent& MovingRoot, double Degrees)
{
    // This hinge has one authored +pitch degree of freedom. Quat::Rotator snaps
    // pitches near 90 degrees to the pole. Seed the public conversion cache with
    // the known pitch so SceneComponent preserves the requested pose while its
    // ordinary move propagates to children and physics. No tolerance is widened.
    FRotationConversionCache Cache;
    const FQuat Rotation = Cache.RotatorToQuat(FRotator(Degrees, 0, 0));
    MovingRoot.SetRelativeRotationCache(Cache);
    MovingRoot.SetRelativeRotation(Rotation, false, nullptr, ETeleportType::TeleportPhysics);
}

inline bool SamePose(const FTransform& A, const FTransform& B)
{
    // Chaos float quaternions retain the rotation when widened to double but
    // need normalization before dot/acos. Validate first: a corrupt transform
    // must never be repaired into an accepted pose by GetNormalized().
    return SeaplaneSeatMath::IsRigid(A) && SeaplaneSeatMath::IsRigid(B)
        && FVector::Dist(A.GetLocation(), B.GetLocation()) <= 0.02
        && A.GetRotation().GetNormalized().AngularDistance(B.GetRotation().GetNormalized()) <= 1e-4;
}
}
