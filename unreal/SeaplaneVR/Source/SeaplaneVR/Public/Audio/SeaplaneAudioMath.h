#pragma once
#include "CoreMinimal.h"
#include "Flight/SeaplanePowerplant.h"

namespace SeaplaneAudio
{
inline float DistanceGain(double Distance, double Inner, double Outer)
{
    if (!FMath::IsFinite(Distance) || Outer <= Inner) return 0;
    const double T = FMath::Clamp((Distance-Inner)/(Outer-Inner),0.0,1.0);
    return static_cast<float>(1-T*T*(3-2*T));
}
inline FVector ClosestShore(const FVector& Listener, const TArray<FVector>& Edges)
{
    FVector Best = FVector::ZeroVector; double D = TNumericLimits<double>::Max();
    for (int32 I=0; I+1<Edges.Num(); I+=2)
    {
        const FVector P = FMath::ClosestPointOnSegment(Listener,Edges[I],Edges[I+1]);
        const double Candidate=FVector::DistSquared(Listener,P);
        if (Candidate<D) { D=Candidate; Best=P; }
    }
    return Best;
}
inline bool IsStarting(int32 Mode)
{
    return Mode==static_cast<int32>(SeaplanePowerplant::EMode::Prime)
        || Mode==static_cast<int32>(SeaplanePowerplant::EMode::Crank);
}
inline float RpmPitch(double Rpm)
{
    return FMath::IsFinite(Rpm) ? FMath::Lerp(.72f,1.35f,static_cast<float>(FMath::Clamp((Rpm-600)/1300,0.0,1.0))) : .72f;
}
}
