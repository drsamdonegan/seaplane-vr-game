#pragma once
#include "CoreMinimal.h"

namespace SeaplaneCockpitControls
{
// Both a translated hand and a wrist tilted about the acquired grip operate the
// stick. Measure in the aircraft frame, relative to acquisition, so banking the
// aircraft or grabbing with a different wrist orientation cannot add a command.
inline FVector2D StickFromHand(const FVector& AtGrab, const FVector& Now,
    const FQuat& RotationAtGrab, const FQuat& RotationNow, double TravelCm, double TiltDegrees)
{
    const FVector Delta = (Now - AtGrab) / FMath::Max(TravelCm, 1.0);
    const FVector Tilt = (RotationNow * RotationAtGrab.Inverse()).RotateVector(FVector::UpVector);
    const double TiltRange = FMath::Sin(FMath::DegreesToRadians(FMath::Clamp(TiltDegrees, 5.0, 60.0)));
    const auto Dominant = [](double Position, double Angle)
    {
        return FMath::Clamp(FMath::Abs(Position) >= FMath::Abs(Angle) ? Position : Angle, -1.0, 1.0);
    };
    // Choose the stronger signal per axis instead of doubling a normal lever arc.
    return FVector2D(Dominant(Delta.Y, Tilt.Y / TiltRange), Dominant(-Delta.X, -Tilt.X / TiltRange));
}

// One authored rail in the idle grip's local X direction. Input acquisition and
// presentation share this pose so a retained throttle can be grabbed where it is.
inline FTransform ThrottlePose(const FTransform& Idle, double Value, double TravelCm)
{
    FTransform Result = Idle;
    Result.AddToTranslation(Idle.GetRotation().RotateVector(FVector(Value * TravelCm, 0, 0)));
    return Result;
}

inline double ThrottleFromHand(const FTransform& Idle, const FVector& HandAtGrab,
    const FVector& HandNow, double ValueAtGrab, double TravelCm)
{
    const double AlongRail = FVector::DotProduct(HandNow - HandAtGrab, Idle.GetUnitAxis(EAxis::X));
    return FMath::Clamp(ValueAtGrab + AlongRail / FMath::Max(TravelCm, 1.0), 0.0, 1.0);
}
}
