#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "SeaplaneJourneyBootObserver.generated.h"

class FJsonObject;

// Development packaged shore-boot observation only. No Automation registration, input
// injection, possession, state transition, floor repair, camera or material mutation.
// CLI: -SeaplaneJourneyBootObserver -SeaplaneJourneyBootRunId=<ASCII id>
// -SeaplaneJourneyBootOutput=<absolute NEW directory>
// -SeaplaneJourneyBootInputHash=<host snapshot SHA256> -flat -NoHMD
// Launch WITHOUT a map/game override, so actual default boot is observed.
// Writes result.json and shore-startup.png; 30 s native deadline, graceful exit 0/1.
UCLASS()
class SEAPLANEVR_API USeaplaneJourneyBootObserver : public UGameInstanceSubsystem
{
    GENERATED_BODY()
public:
    virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
    virtual void Initialize(FSubsystemCollectionBase& Collection) override;
    virtual void Deinitialize() override;
private:
    bool TickObserver(float DeltaSeconds);
    bool Observe();
    void ResetPhysicsObservations();
    void OnScreenshot(int32 Width, int32 Height, const TArray<FColor>& Colors);
    void Finish(bool bPass, const FString& Reason);
    FString RunId, Directory, InputHash, ScreenshotPath;
    TSharedPtr<FJsonObject> Checks, Observations;
    FTSTicker::FDelegateHandle TickerHandle;
    FDelegateHandle ScreenshotHandle;
    double StartedAt = 0, ReadySince = -1;
    uint64 FirstReadyFrame = 0, CaptureRequestedFrame = 0, CaptureCallbackFrame = 0;
    uint64 PhysicsGeneration = 0, PhysicsEpoch = 0, FirstPhysicsSequence = 0, LastPhysicsSequence = 0;
    double FirstPhysicsSeconds = 0, LastPhysicsSeconds = 0;
    int32 DistinctPhysicsSamples = 0;
    int32 CaptureCallbacks = 0, CaptureWidth = 0, CaptureHeight = 0;
    bool bDirectoryOwned = false, bRequestedCapture = false, bCaptureSaved = false, bFinished = false;
};
