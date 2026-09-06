#pragma once
#include <cmath>

namespace SeaplaneMooring
{
struct FConditions
{
    bool bSeatedOwner=false, bCompletedControls=false, bBerthKnown=false;
    bool bReviewedStowedGangway=false, bGangwayEmpty=false, bEngineStopped=false;
    double LinearSpeedCmS=0, AngularSpeedDegS=0, TiltDegrees=0;
    double Throttle=0, MooringSocketDistanceCm=0, BerthHeadingErrorDeg=0;
};
// Bounded fixed-world fixture policy. These are explicit transition limits, not
// a rope/cleat/mooring simulation or evidence that the gangway can animate/stow.
enum class ERefusal { None, Ownership, Physics, Berth, Gangway, Moving, Throttle, ReturnLocation, Engine };
inline ERefusal Check(const FConditions& C, bool bCapture) noexcept
{
    if (!C.bSeatedOwner) return ERefusal::Ownership;
    if (!C.bCompletedControls) return ERefusal::Physics;
    if (!C.bBerthKnown) return ERefusal::Berth;
    if (!C.bReviewedStowedGangway || !C.bGangwayEmpty) return ERefusal::Gangway;
    if (!std::isfinite(C.LinearSpeedCmS) || !std::isfinite(C.AngularSpeedDegS) || !std::isfinite(C.TiltDegrees)
        || C.LinearSpeedCmS<0 || C.AngularSpeedDegS<0 || C.TiltDegrees<0
        || C.LinearSpeedCmS>20 || C.AngularSpeedDegS>3 || C.TiltDegrees>8) return ERefusal::Moving;
    if (!std::isfinite(C.Throttle) || C.Throttle<0 || C.Throttle>0.001) return ERefusal::Throttle;
    if (bCapture && (!std::isfinite(C.MooringSocketDistanceCm) || !std::isfinite(C.BerthHeadingErrorDeg)
        || C.MooringSocketDistanceCm<0 || C.MooringSocketDistanceCm>50 || std::abs(C.BerthHeadingErrorDeg)>8)) return ERefusal::ReturnLocation;
    if (bCapture && !C.bEngineStopped) return ERefusal::Engine;
    return ERefusal::None;
}
}
