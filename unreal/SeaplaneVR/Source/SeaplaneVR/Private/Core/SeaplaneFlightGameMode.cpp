#include "Core/SeaplaneFlightGameMode.h"

#include "Engine/World.h"
#include "Flight/SeaplaneAircraft.h"
#include "GenericPlatform/GenericPlatformMisc.h"
#include "HAL/PlatformTime.h"
#include "Misc/CommandLine.h"
#include "Misc/Paths.h"
#include "TimerManager.h"
#include "UnrealClient.h"

DEFINE_LOG_CATEGORY_STATIC(LogSeaplaneGameMode, Log, All);

ASeaplaneFlightGameMode::ASeaplaneFlightGameMode()
{
    PrimaryActorTick.bCanEverTick = true;
    DefaultPawnClass = ASeaplaneAircraft::StaticClass();
}

void ASeaplaneFlightGameMode::BeginPlay()
{
    Super::BeginPlay();
    float DelaySec = 0.0f;
    if (FParse::Value(FCommandLine::Get(), TEXT("StereoShot="), DelaySec) && DelaySec > 0.0f)
    {
        FString RequestedName;
        FParse::Value(FCommandLine::Get(), TEXT("StereoShotName="), RequestedName);
        StereoShotName = FPaths::GetBaseFilename(FPaths::GetCleanFilename(RequestedName));
        if (StereoShotName.IsEmpty())
        {
            StereoShotName = TEXT("StereoPair");
        }
        ScreenshotProcessedHandle = FScreenshotRequest::OnScreenshotRequestProcessed().AddUObject(
            this, &ASeaplaneFlightGameMode::OnStereoShotProcessed);
        StereoShotScheduledSeconds = FPlatformTime::Seconds();
        StereoShotDeadlineSeconds = StereoShotScheduledSeconds + static_cast<double>(DelaySec);
        bStereoShotPending = true;
        UE_LOG(LogSeaplaneGameMode, Log,
            TEXT("-StereoShot: scheduled name=%s delay_wall=%.1f"), *StereoShotName, DelaySec);
    }
}

void ASeaplaneFlightGameMode::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (bStereoShotPending && FPlatformTime::Seconds() >= StereoShotDeadlineSeconds)
    {
        bStereoShotPending = false;
        TakeStereoShot();
    }
}

void ASeaplaneFlightGameMode::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    bStereoShotPending = false;
    if (ScreenshotProcessedHandle.IsValid())
    {
        FScreenshotRequest::OnScreenshotRequestProcessed().Remove(ScreenshotProcessedHandle);
        ScreenshotProcessedHandle.Reset();
    }
    Super::EndPlay(EndPlayReason);
}

void ASeaplaneFlightGameMode::TakeStereoShot()
{
    FScreenshotRequest::RequestScreenshot(StereoShotName, false, false);
    const double ElapsedWallSeconds = FPlatformTime::Seconds() - StereoShotScheduledSeconds;
    UE_LOG(LogSeaplaneGameMode, Log,
        TEXT("-StereoShot: requested name=%s elapsed_wall=%.3f path=%s"),
        *StereoShotName, ElapsedWallSeconds, *FScreenshotRequest::GetFilename());
}

void ASeaplaneFlightGameMode::OnStereoShotProcessed()
{
    if (ScreenshotProcessedHandle.IsValid())
    {
        FScreenshotRequest::OnScreenshotRequestProcessed().Remove(ScreenshotProcessedHandle);
        ScreenshotProcessedHandle.Reset();
    }
    UE_LOG(LogSeaplaneGameMode, Log,
        TEXT("-StereoShot: processed name=%s; quitting"), *StereoShotName);
    FGenericPlatformMisc::RequestExit(false);
}
