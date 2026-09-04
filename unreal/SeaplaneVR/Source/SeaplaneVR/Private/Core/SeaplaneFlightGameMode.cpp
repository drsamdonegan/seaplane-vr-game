#include "Core/SeaplaneFlightGameMode.h"

#include "Flight/SeaplaneAircraft.h"

ASeaplaneFlightGameMode::ASeaplaneFlightGameMode()
{
    DefaultPawnClass = ASeaplaneAircraft::StaticClass();
}
