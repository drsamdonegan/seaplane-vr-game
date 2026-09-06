#pragma once
#include "CoreMinimal.h"

namespace SeaplaneCockpitControls
{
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
