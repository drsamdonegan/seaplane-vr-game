#pragma once
#include "CoreMinimal.h"

namespace SeaplaneFlightTutorial
{
enum class EStep : uint8 { Gangway, Mooring, Engine, Hands, Takeoff, Flight };
struct FProgress
{
    bool bGangwayStowed=false,bMoored=true,bEngine=false;
    bool bUsedStick=false,bUsedThrottle=false,bAirborne=false;
};
inline EStep Next(const FProgress& P)
{
    if (!P.bGangwayStowed) return EStep::Gangway;
    if (P.bMoored) return EStep::Mooring;
    if (!P.bEngine) return EStep::Engine;
    if (P.bAirborne) return EStep::Flight;
    if (!P.bUsedStick||!P.bUsedThrottle) return EStep::Hands;
    return EStep::Takeoff;
}
inline const TCHAR* Text(EStep Step)
{
    switch (Step)
    {
    case EStep::Gangway: return TEXT("Flight guide 1/6: Release L1 and R1. Keep engine off and throttle at idle. Point your RIGHT controller at the ramp; when green, pull R2 to raise it.");
    case EStep::Mooring: return TEXT("Flight guide 2/6: Keep throttle at idle. Press Square to release the mooring.");
    case EStep::Engine: return TEXT("Flight guide 3/6: Press Cross to start the engine. Keep throttle at idle while finding the controls.");
    case EStep::Hands: return TEXT("Flight guide 4/6: Hold R1 near the stick; pull back for nose up, move sideways to bank. Hold L1 near the throttle; push forward for power.");
    case EStep::Takeoff: return TEXT("Flight guide 5/6: Steer toward clear water with the left stick. Smoothly advance the throttle. As speed builds, gently pull the flight stick back.");
    default: return TEXT("Flight guide 6/6: Airborne. Ease the stick toward centre and make small corrections. Circle trims nose up; Triangle trims down. Throttle controls power.");
    }
}
}
