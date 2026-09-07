#pragma once
#include "CoreMinimal.h"

namespace SeaplaneFlightTutorial
{
enum class EStep : uint8 { Gangway, Mooring, Engine, Hands, Takeoff, Flight, Starting, StartFailed };
struct FProgress
{
    bool bGangwayStowed=false,bMoored=true,bEngine=false,bStarting=false,bStartFailed=false;
    bool bUsedStick=false,bUsedThrottle=false,bAirborne=false;
};
inline EStep Next(const FProgress& P)
{
    if (!P.bGangwayStowed) return EStep::Gangway;
    if (P.bMoored) return EStep::Mooring;
    if (!P.bEngine) return P.bStartFailed?EStep::StartFailed:P.bStarting?EStep::Starting:EStep::Engine;
    if (P.bAirborne) return EStep::Flight;
    if (!P.bUsedStick||!P.bUsedThrottle) return EStep::Hands;
    return EStep::Takeoff;
}
inline const TCHAR* Text(EStep Step)
{
    switch (Step)
    {
    case EStep::Gangway: return TEXT("Flight guide 1/6: Engine OFF, power 0%, release L1/R1. Point RIGHT at the ramp; pull R2 when green to raise it.");
    case EStep::Mooring: return TEXT("Flight guide 2/6: Keep throttle at idle. Press Square to release the mooring.");
    case EStep::Engine: return TEXT("Flight guide 3/6: Press Cross ONCE to start. Wait for RUNNING. Releasing the mooring alone gives no engine power.");
    case EStep::Starting: return TEXT("Engine is starting. Wait for RUNNING and rising RPM. Cross again would stop it. Keep power low until ready.");
    case EStep::StartFailed: return TEXT("Engine did not start. Cross switches the command OFF; press it again to retry. Wait for RUNNING before adding power.");
    case EStep::Hands: return TEXT("Flight guide 4/6: L1 + move throttle forward, OR LEFT thumbstick up/down for power. R1 + tilt/move the stick: back = nose up, sideways = bank. LEFT thumbstick left/right steers on water.");
    case EStep::Takeoff: return TEXT("Flight guide 5/6: LEFT thumbstick left/right steers on water; banking alone will not taxi-turn. Line up in clear water, increase power to 100%, then gently pull back as speed builds.");
    default: return TEXT("Flight guide 6/6: Airborne. Ease the stick toward centre and make small corrections. Circle trims nose up; Triangle trims down. Throttle controls power.");
    }
}
}
