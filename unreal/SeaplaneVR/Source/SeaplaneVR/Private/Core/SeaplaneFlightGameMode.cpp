#include "Core/SeaplaneFlightGameMode.h"

#include "Camera/CameraComponent.h"
#include "Components/SceneComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Flight/SeaplaneAircraft.h"
#include "Flight/FlightInputRouterComponent.h"
#include "GenericPlatform/GenericPlatformMisc.h"
#include "GameFramework/Controller.h"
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

void ASeaplaneFlightGameMode::RestartPlayer(AController* NewPlayer)
{
    if (!IsValid(NewPlayer))
    {
        UE_LOG(LogSeaplaneGameMode, Error, TEXT("P0_J1_BOOT FAIL reason=invalid_controller"));
        return;
    }

    const FTransform MooringTransform = GetMooringTransform();
    ASeaplaneAircraft* Aircraft = Cast<ASeaplaneAircraft>(NewPlayer->GetPawn());
    if (NewPlayer->GetPawn() != nullptr && Aircraft == nullptr)
    {
        UE_LOG(LogSeaplaneGameMode, Error,
            TEXT("P0_J1_BOOT FAIL reason=wrong_existing_pawn pawn=%s"),
            *GetNameSafe(NewPlayer->GetPawn()));
        return;
    }

    if (Aircraft == nullptr)
    {
        RestartPlayerAtTransform(NewPlayer, MooringTransform);
        Aircraft = Cast<ASeaplaneAircraft>(NewPlayer->GetPawn());
    }
    else
    {
        NewPlayer->SetControlRotation(MooringRotation);
    }

    if (Aircraft == nullptr)
    {
        UE_LOG(LogSeaplaneGameMode, Error,
            TEXT("P0_J1_BOOT FAIL reason=aircraft_spawn_or_possession_failed pawn=%s"),
            *GetNameSafe(NewPlayer->GetPawn()));
        return;
    }

    Aircraft->SetSpawnTransform(MooringTransform);
    Aircraft->ResetToTransform(MooringTransform);

    int32 AircraftCount = 0;
    for (TActorIterator<ASeaplaneAircraft> It(GetWorld()); It; ++It)
    {
        ++AircraftCount;
    }
    const bool bPossessed = NewPlayer->GetPawn() == Aircraft && Aircraft->GetController() == NewPlayer;
    const bool bEngineOff = Aircraft->GetInputRouter() != nullptr
        && !Aircraft->GetInputRouter()->IsEngineRunning();
    const bool bCameraAtSeat = Aircraft->GetVRCamera() != nullptr
        && Aircraft->GetSeatTrackingOrigin() != nullptr
        && Aircraft->GetVRCamera()->GetAttachParent() == Aircraft->GetSeatTrackingOrigin()
        && Aircraft->GetVRCamera()->GetRelativeTransform().Equals(FTransform::Identity, 0.01f);
    const bool bBootOk = bPossessed && bEngineOff && bCameraAtSeat && AircraftCount == 1;
    UE_LOG(LogSeaplaneGameMode, Log,
        TEXT("P0_J1_BOOT %s map=%s aircraft_count=%d possessed=%s engine=%s camera_at_seat=%s "
             "location_cm=(X=%.3f,Y=%.3f,Z=%.3f) rotation_deg=(P=%.3f,Y=%.3f,R=%.3f)"),
        bBootOk ? TEXT("PASS") : TEXT("FAIL"),
        *GetWorld()->GetMapName(), AircraftCount,
        bPossessed ? TEXT("true") : TEXT("false"),
        bEngineOff ? TEXT("off") : TEXT("on_or_missing"),
        bCameraAtSeat ? TEXT("true") : TEXT("false"),
        MooringLocationCm.X, MooringLocationCm.Y, MooringLocationCm.Z,
        MooringRotation.Pitch, MooringRotation.Yaw, MooringRotation.Roll);
    if (!bBootOk)
    {
        UE_LOG(LogSeaplaneGameMode, Error, TEXT("P0_J1_BOOT_INVARIANT_FAILED"));
    }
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
