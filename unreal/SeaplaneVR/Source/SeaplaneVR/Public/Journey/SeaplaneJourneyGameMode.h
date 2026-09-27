#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerController.h"
#include "SeaplaneJourneyGameMode.generated.h"

UCLASS()
class SEAPLANEVR_API ASeaplaneVRPlayerController : public APlayerController
{
    GENERATED_BODY()
};

// Opt-in map-owned integration only. This does not replace the current default-map or
// diagnostic mode. The map must contain exactly one reviewed independent journey aircraft
// and a supported PlayerStart, and the configured Explorer BP supplies the canonical input DA.
UCLASS(Config=Game)
class SEAPLANEVR_API ASeaplaneJourneyGameMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ASeaplaneJourneyGameMode();
    UPROPERTY(Config, EditDefaultsOnly, Category="Combat") bool bEnableAerialCombat = false;
    virtual void StartPlay() override;
    virtual void HandleStartingNewPlayer_Implementation(APlayerController* NewPlayer) override;
    virtual void RestartPlayer(AController* NewPlayer) override;
};
