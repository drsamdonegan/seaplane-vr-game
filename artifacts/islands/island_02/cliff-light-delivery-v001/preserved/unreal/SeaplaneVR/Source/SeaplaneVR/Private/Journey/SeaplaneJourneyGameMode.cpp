#include "Journey/SeaplaneJourneyGameMode.h"
#include "Combat/SeaplaneRivalAircraft.h"

#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "UObject/Package.h"
#include "EngineUtils.h"
#include "Flight/SeaplaneAircraft.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerStart.h"
#include "Journey/SeaplaneJourneyAircraft.h"
#include "Journey/VRExplorerCharacter.h"
#include "Journey/JourneyPromptPresentation.h"

DEFINE_LOG_CATEGORY_STATIC(LogJourneyBoot, Log, All);

ASeaplaneJourneyGameMode::ASeaplaneJourneyGameMode()
{
    DefaultPawnClass = AVRExplorerCharacter::StaticClass();
    PlayerControllerClass = ASeaplaneVRPlayerController::StaticClass();
    HUDClass = AJourneyPromptHUD::StaticClass();
}

void ASeaplaneJourneyGameMode::StartPlay()
{
    Super::StartPlay();
    // Map actors must have completed BeginPlay/configuration before readiness is evaluated.
    for (FConstPlayerControllerIterator It = GetWorld()->GetPlayerControllerIterator(); It; ++It)
        if (APlayerController* PC = It->Get(); PC && !PC->GetPawn()) RestartPlayer(PC);
    if(bEnableAerialCombat && GetWorld()->GetOutermost()->GetName().EndsWith(TEXT("L_IslandJourney_V1")))
    {
        ASeaplaneJourneyAircraft* PlayerAircraft=nullptr;
        int32 PlayerAircraftCount=0;
        for(TActorIterator<ASeaplaneJourneyAircraft> It(GetWorld());It;++It) { PlayerAircraft=*It; ++PlayerAircraftCount; }
        TActorIterator<ASeaplaneRivalAircraft> Existing(GetWorld());
        if(PlayerAircraftCount==1 && !Existing)
        {
            auto* Rival=GetWorld()->SpawnActor<ASeaplaneRivalAircraft>();
            if(Rival) Rival->InitializeFrom(PlayerAircraft);
        }
    }
}
void ASeaplaneJourneyGameMode::HandleStartingNewPlayer_Implementation(APlayerController* NewPlayer)
{
    if (GetWorld()->HasBegunPlay()) Super::HandleStartingNewPlayer_Implementation(NewPlayer);
}

void ASeaplaneJourneyGameMode::RestartPlayer(AController* NewPlayer)
{
    if (!NewPlayer) return;
    int32 AircraftCount = 0, ExplorerCount = 0;
    ASeaplaneJourneyAircraft* Aircraft = nullptr;
    for (TActorIterator<ASeaplaneAircraft> It(GetWorld()); It; ++It)
    {
        UE_LOG(LogJourneyBoot, Error, TEXT("JOURNEY_BOOT_REFUSED legacy aircraft pawn in production-path world"));
        return;
    }
    for (TActorIterator<ASeaplaneJourneyAircraft> It(GetWorld()); It; ++It) { Aircraft = *It; ++AircraftCount; }
    for (TActorIterator<AVRExplorerCharacter> It(GetWorld()); It; ++It) ++ExplorerCount;
    FString Reason;
    if (AircraftCount != 1 || !Aircraft || !Aircraft->IsSetupReady(Reason))
    {
        UE_LOG(LogJourneyBoot, Error, TEXT("JOURNEY_BOOT_REFUSED independent_aircraft=%d detail=%s"), AircraftCount, *Reason);
        return;
    }
    if (AVRExplorerCharacter* Existing = Cast<AVRExplorerCharacter>(NewPlayer->GetPawn()))
    {
        if (ExplorerCount == 1) Existing->SetApproachAircraft(Aircraft);
        else UE_LOG(LogJourneyBoot, Error, TEXT("JOURNEY_BOOT_REFUSED duplicate explorer"));
        return;
    }
    if (NewPlayer->GetPawn() || ExplorerCount != 0)
    {
        UE_LOG(LogJourneyBoot, Error, TEXT("JOURNEY_BOOT_REFUSED second pawn/rig")); return;
    }
    AActor* Start = FindPlayerStart(NewPlayer);
    const AVRExplorerCharacter* Defaults = GetDefaultPawnClassForController(NewPlayer)
        ? Cast<AVRExplorerCharacter>(GetDefaultPawnClassForController(NewPlayer)->GetDefaultObject()) : nullptr;
    if (!Start || !Defaults || !Defaults->InputConfig || !Defaults->InputConfig->Validate(Reason))
    {
        UE_LOG(LogJourneyBoot, Error, TEXT("JOURNEY_BOOT_REFUSED supported PlayerStart and configured explorer/input assets required: %s"), *Reason);
        return;
    }
    const UCapsuleComponent* Capsule = Defaults->GetCapsuleComponent();
    FCollisionQueryParams Query(SCENE_QUERY_STAT(JourneySpawn), false, Start);
    const FCollisionShape Shape = FCollisionShape::MakeCapsule(Capsule->GetUnscaledCapsuleRadius(), Capsule->GetUnscaledCapsuleHalfHeight());
    FHitResult Floor;
    const FVector Location = Start->GetActorLocation();
    if (GetWorld()->OverlapBlockingTestByChannel(Location, FQuat::Identity, ECC_Pawn, Shape, Query)
        || !GetWorld()->SweepSingleByChannel(Floor, Location, Location - FVector(0, 0, 15), FQuat::Identity, ECC_Pawn, Shape, Query)
        || Floor.bStartPenetrating || Floor.ImpactNormal.Z < Defaults->GetCharacterMovement()->GetWalkableFloorZ())
    {
        UE_LOG(LogJourneyBoot, Error, TEXT("JOURNEY_BOOT_REFUSED PlayerStart has no clear supported capsule")); return;
    }
    RestartPlayerAtPlayerStart(NewPlayer, Start);
    if (AVRExplorerCharacter* Explorer = Cast<AVRExplorerCharacter>(NewPlayer->GetPawn()))
    {
        Explorer->SetApproachAircraft(Aircraft);
        UE_LOG(LogJourneyBoot, Log, TEXT("JOURNEY_BOOT_SOURCE_SLICE one_possessed_explorer=true one_independent_aircraft=true acceptance=UNVERIFIED"));
    }
}
