#pragma once

#include "CoreMinimal.h"
#include "Core/SeaplaneVRGameModeBase.h"
#include "SeaplaneFlightGameMode.generated.h"

// The game mode that puts the player in the aircraft. Deliberately NOT the project's global
// default: another pipeline renders L_Island through -game and must not inherit a box-plane at
// its PlayerStart. Select it per map (world settings, set by rebuild_world.ps1) or on the URL:
//   L_Island?game=/Script/SeaplaneVR.SeaplaneFlightGameMode
UCLASS()
class SEAPLANEVR_API ASeaplaneFlightGameMode : public ASeaplaneVRGameModeBase
{
    GENERATED_BODY()

public:
    ASeaplaneFlightGameMode();
};
