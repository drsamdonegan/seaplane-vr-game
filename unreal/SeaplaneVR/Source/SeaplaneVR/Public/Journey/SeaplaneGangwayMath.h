#pragma once
#include <algorithm>
#include <cmath>

// Centimetres and positive progress 0..90 degrees toward the pinned STOW matrix.
// X' = cos(a)X - sin(a)Z; Z' = sin(a)X + cos(a)Z. No Euler-sign inference.
namespace SeaplaneGangwayMath
{
constexpr double Pi=3.14159265358979323846;
constexpr double JointToleranceCm=0.002; // Retained source dock tolerance: 20 micrometres.
struct FPoint { double X=0,Y=0,Z=0; };
struct FBounds { FPoint Min,Max; };
inline bool Finite(FPoint P) { return std::isfinite(P.X)&&std::isfinite(P.Y)&&std::isfinite(P.Z); }
inline bool Valid(FBounds B) { return Finite(B.Min)&&Finite(B.Max)&&B.Max.X>B.Min.X&&B.Max.Y>B.Min.Y&&B.Max.Z>B.Min.Z; }
inline FPoint Rotate(FPoint P,double Degrees)
{
    const double A=Degrees*Pi/180.0,C=std::cos(A),S=std::sin(A);
    return {C*P.X-S*P.Z,P.Y,S*P.X+C*P.Z};
}
inline bool PreservesHingeHalfSpace(FBounds B)
{
    return Valid(B)&&B.Min.X>=-JointToleranceCm&&B.Max.Z<=JointToleranceCm;
}
inline double RadiusFromHinge(FBounds B)
{
    const double X=std::max(std::abs(B.Min.X),std::abs(B.Max.X));
    const double Y=std::max(std::abs(B.Min.Y),std::abs(B.Max.Y));
    const double Z=std::max(std::abs(B.Min.Z),std::abs(B.Max.Z));
    return std::sqrt(X*X+Y*Y+Z*Z);
}
inline double ArcPadding(double RadiusCm,double DeltaDegrees)
{
    if (!std::isfinite(RadiusCm)||RadiusCm<=0||!std::isfinite(DeltaDegrees)||DeltaDegrees<0||DeltaDegrees>0.500001) return -1;
    // Every point on the angular interval lies within this Euclidean distance of
    // its midpoint pose. Isotropic OBB inflation therefore covers the whole arc.
    return RadiusCm*(DeltaDegrees*Pi/360.0)+JointToleranceCm;
}
inline bool SphereOverlaps(FBounds B,FPoint Center,double RadiusCm)
{
    if (!Valid(B)||!Finite(Center)||!std::isfinite(RadiusCm)||RadiusCm<0) return true;
    const double X=std::max({B.Min.X-Center.X,0.0,Center.X-B.Max.X});
    const double Y=std::max({B.Min.Y-Center.Y,0.0,Center.Y-B.Max.Y});
    const double Z=std::max({B.Min.Z-Center.Z,0.0,Center.Z-B.Max.Z});
    return X*X+Y*Y+Z*Z<=RadiusCm*RadiusCm;
}
struct FAdvance { double Degrees=0; bool bMove=false,bStop=false; };
inline FAdvance Advance(double Current,double Target,double DeltaSeconds,bool bAuthority,bool bClear)
{
    if (!std::isfinite(Current)||!std::isfinite(Target)||!std::isfinite(DeltaSeconds)||Current<0||Current>90
        ||(Target!=0&&Target!=90)||DeltaSeconds<0||!bAuthority||!bClear) return {Current,false,true};
    const double Step=std::min(DeltaSeconds,0.05)*30.0;
    const double Next=Target>Current?std::min(Target,Current+Step):std::max(Target,Current-Step);
    return {Next,Next!=Current,false};
}
}
