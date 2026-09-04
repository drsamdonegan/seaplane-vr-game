#pragma once

#include "CoreMinimal.h"
#include "Core/SeaplaneVRGameModeBase.h"
#include "SeaplaneFlightGameMode.generated.h"

// The game mode that puts the player in the aircraft. It remains separate from the project's
// global default so explicit art/test map URLs do not inherit a gameplay pawn. Normal default-map
// boot selects it through GameMapsSettings.LocalMapOptions; tools can also select it on the URL:
//   L_Island?game=/Script/SeaplaneVR.SeaplaneFlightGameMode
//
// -StereoShot=<seconds>: after that much monotonic wall time, request one screenshot of the whole
// window (both eyes under -emulatestereo) and quit only after screenshot processing -- the G-VR-0
// gate (scripts/game/vr_pair_check.ps1). -StereoShotName owns the exact output file.
UCLASS()
class SEAPLANEVR_API ASeaplaneFlightGameMode : public ASeaplaneVRGameModeBase
{
    GENERATED_BODY()

public:
    ASeaplaneFlightGameMode();
    virtual void RestartPlayer(AController* NewPlayer) override;
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

    FTransform GetMooringTransform() const { return FTransform(MooringRotation, MooringLocationCm); }

protected:
    UPROPERTY(Config, EditDefaultsOnly, Category = "Boot")
    FVector MooringLocationCm = FVector(-686.619f, -2056.375f, -3.333f);

    UPROPERTY(Config, EditDefaultsOnly, Category = "Boot")
    FRotator MooringRotation = FRotator(0.0f, 117.242f, 0.0f);

private:
    void TakeStereoShot();
    void OnStereoShotProcessed();
    FDelegateHandle ScreenshotProcessedHandle;
    FString StereoShotName;
    double StereoShotScheduledSeconds = 0.0;
    double StereoShotDeadlineSeconds = 0.0;
    bool bStereoShotPending = false;
};
