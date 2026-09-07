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
    case EStep::Gangway: return TEXT("Flight guide 1/6: Engine OFF, power 0%, release your grips. Point at the cockpit RAMP switch and click the front trigger to raise it.");
    case EStep::Mooring: return TEXT("Flight guide 2/6: Keep throttle at idle. Point at the MOORING control and click the front trigger to release it.");
    case EStep::Engine: return TEXT("Flight guide 3/6: Select the cockpit ENGINE switch once. Wait for RUNNING and rising RPM before adding power.");
    case EStep::Starting: return TEXT("Engine is starting. Wait for RUNNING and rising RPM. Selecting ENGINE again stops it. Keep power low until ready.");
    case EStep::StartFailed: return TEXT("Engine did not start. Select ENGINE to switch OFF, then select it again to retry. Wait for RUNNING before adding power.");
    case EStep::Hands: return TEXT("Flight guide 4/6: Reach or point at a handle; hold that hand's grip button. Push THROTTLE forward for power. Pull/tilt FLIGHT STICK back for nose up, sideways to bank. Release the grip to let go.");
    case EStep::Takeoff: return TEXT("Flight guide 5/6: Grab the RUDDER lever beside your left thigh; move left/right to steer. Release to centre. Line up in clear water, advance THROTTLE, then gently pull back as speed builds.");
    default: return TEXT("Flight guide 6/6: Ease the FLIGHT STICK toward centre. For trim, point at TRIM UP or TRIM DOWN and hold the front trigger; release to stop. THROTTLE controls power.");
    }
}
}
