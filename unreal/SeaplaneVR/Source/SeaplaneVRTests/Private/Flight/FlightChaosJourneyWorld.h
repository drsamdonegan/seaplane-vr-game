#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "FlightChaosJourneyWorld.generated.h"

// Only the exact client test loads this mode. No default pawn can collide with the
// test aircraft or write its router; the production aircraft itself is unchanged.
UCLASS()
class ASeaplaneFlightChaosJourneyGameMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ASeaplaneFlightChaosJourneyGameMode();
};
