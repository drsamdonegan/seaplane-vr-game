#pragma once
#include "CoreMinimal.h"

// Render-only consequences of the recovered L1 axes. No plant/input state writes.
namespace SeaplanePresentationMath
{
inline FQuat AileronLeft(double CommandRad) { return FQuat(FVector::RightVector, -CommandRad); }
inline FQuat AileronRight(double CommandRad) { return FQuat(FVector::RightVector, CommandRad); }
inline FQuat Elevator(double CommandRad) { return FQuat(FVector::RightVector, CommandRad); }
inline FQuat Rudder(double CommandRad) { return FQuat(FVector::UpVector, -CommandRad); }
// Source blade leading edge and the source-Y reflection establish this direction.
inline FQuat Propeller(double PhaseRad) { return FQuat(FVector::ForwardVector, -PhaseRad); }

inline FTransform AroundPivot(const FTransform& Rest, const FQuat& Rotation,
    const FVector& LocalPivot = FVector::ZeroVector)
{
    // Authoring requires unit scale. Rotate about the saved mesh-local hinge/base,
    // not its geometry bounds centre; always compose from Rest (never last frame).
    return FTransform(Rest.GetRotation() * Rotation,
        Rest.GetTranslation() + Rest.GetRotation().RotateVector(LocalPivot - Rotation.RotateVector(LocalPivot)),
        Rest.GetScale3D());
}
inline FQuat Stick(double Pitch, double Roll, double TravelCm, double HeightCm)
{
    const double X = -Pitch * TravelCm, Y = Roll * TravelCm;
    return FQuat::FindBetweenNormals(FVector::UpVector,
        FVector(X, Y, FMath::Sqrt(FMath::Max(0.0, HeightCm * HeightCm - X * X - Y * Y))) / HeightCm);
}

// RPM is a presentation proxy, not measured engine RPM. Exact exponential phase
// integration gives the same rotation for one interval or subdivisions of it.
inline void AdvanceVisualRotor(double TargetRpm, double DeltaSeconds, double TimeConstant,
    double& VisualRpm, double& PhaseRad)
{
    const double Decay = FMath::Exp(-DeltaSeconds / TimeConstant);
    const double Revolutions = (TargetRpm * DeltaSeconds
        + (VisualRpm - TargetRpm) * TimeConstant * (1.0 - Decay)) / 60.0;
    VisualRpm = TargetRpm + (VisualRpm - TargetRpm) * Decay;
    PhaseRad = FMath::Fmod(PhaseRad + Revolutions * 2.0 * UE_DOUBLE_PI, 2.0 * UE_DOUBLE_PI);
}
}
