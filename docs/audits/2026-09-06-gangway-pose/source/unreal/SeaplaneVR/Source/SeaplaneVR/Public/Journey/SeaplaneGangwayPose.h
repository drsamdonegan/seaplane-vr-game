#pragma once

#include "Journey/SeaplaneSeatMath.h"

namespace SeaplaneGangwayPose
{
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
