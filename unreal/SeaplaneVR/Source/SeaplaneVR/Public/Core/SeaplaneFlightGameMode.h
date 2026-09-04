#pragma once

#include "CoreMinimal.h"
#include "Core/SeaplaneVRGameModeBase.h"
#include "SeaplaneFlightGameMode.generated.h"

// The game mode that puts the player in the aircraft. Deliberately NOT the project's global
// default: another pipeline renders L_Island through -game and must not inherit a box-plane at
// its PlayerStart. Select it per map (world settings, set by rebuild_world.ps1) or on the URL:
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
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
    void TakeStereoShot();
    void OnStereoShotProcessed();
    FDelegateHandle ScreenshotProcessedHandle;
    FString StereoShotName;
    double StereoShotScheduledSeconds = 0.0;
    double StereoShotDeadlineSeconds = 0.0;
    bool bStereoShotPending = false;
};
