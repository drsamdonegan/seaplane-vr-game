#pragma once
#include "CoreMinimal.h"

// Geometry-only anchored motion. The caller supplies the world's shared water sample.
// This never moves an aircraft, player, provider or physics constraint.
namespace SeaplaneJettyPose
{
struct FMotion
{
    double BobAmplitudeCm=2.5, BobPeriodSeconds=5.7;
    double RollAmplitudeDegrees=.12, RollPeriodSeconds=7.3, MaxSurfaceTiltDegrees=3;
};

inline bool Floating(const FTransform& Anchor, double WaterZ, const FVector& WaterNormal,
    double Time, const FMotion& Motion, FTransform& Out)
{
    if (Anchor.ContainsNaN() || !Anchor.GetScale3D().Equals(FVector::OneVector,.00001)
        || !FMath::IsFinite(WaterZ) || WaterNormal.ContainsNaN() || WaterNormal.SizeSquared()<.1
        || !FMath::IsFinite(Time) || !FMath::IsFinite(Motion.BobAmplitudeCm)
        || Motion.BobAmplitudeCm<0 || Motion.BobAmplitudeCm>10
        || !FMath::IsFinite(Motion.BobPeriodSeconds) || Motion.BobPeriodSeconds<1
        || !FMath::IsFinite(Motion.RollAmplitudeDegrees) || Motion.RollAmplitudeDegrees<0 || Motion.RollAmplitudeDegrees>1
        || !FMath::IsFinite(Motion.RollPeriodSeconds) || Motion.RollPeriodSeconds<1
        || !FMath::IsFinite(Motion.MaxSurfaceTiltDegrees) || Motion.MaxSurfaceTiltDegrees<0 || Motion.MaxSurfaceTiltDegrees>10)
        return false;
    const FVector Normal=WaterNormal.GetSafeNormal();
    if (Normal.Z<=0) return false;
    const double Tilt=FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(Normal.Z,-1.0,1.0)));
    const FQuat Surface=FQuat::Slerp(FQuat::Identity,FQuat::FindBetweenNormals(FVector::UpVector,Normal),
        Tilt>UE_SMALL_NUMBER?FMath::Min(1.0,Motion.MaxSurfaceTiltDegrees/Tilt):0.0);
    const double Roll=Motion.RollAmplitudeDegrees*FMath::Sin(2*PI*Time/Motion.RollPeriodSeconds);
    FVector Location=Anchor.GetLocation();
    Location.Z+=WaterZ+Motion.BobAmplitudeCm*FMath::Sin(2*PI*Time/Motion.BobPeriodSeconds);
    // Local Y is the jetty's long axis; small roll is around that axis.
    const FQuat Rotation=(Surface*Anchor.GetRotation()*FQuat(FVector::YAxisVector,FMath::DegreesToRadians(Roll))).GetNormalized();
    Out=FTransform(Rotation,Location,FVector::OneVector);
    return !Out.ContainsNaN();
}

inline bool ShoreLink(const FVector& FixedHinge, const FVector& FloatingContact,
    double AuthoredLengthCm, FTransform& Out)
{
    if (FixedHinge.ContainsNaN() || FloatingContact.ContainsNaN()
        || !FMath::IsFinite(AuthoredLengthCm) || AuthoredLengthCm<100) return false;
    const FVector Delta=FloatingContact-FixedHinge;
    const double Length=Delta.Size();
    if (!FMath::IsFinite(Length) || Length<AuthoredLengthCm*.8 || Length>AuthoredLengthCm*1.2
        || Delta.Size2D()<AuthoredLengthCm*.5) return false;
    // Mesh top starts at the shore hinge and extends along local -Y.
    Out=FTransform(FRotationMatrix::MakeFromYZ(-Delta/Length,FVector::UpVector).ToQuat(),
        FixedHinge,FVector(1,Length/AuthoredLengthCm,1));
    return !Out.ContainsNaN();
}
}
