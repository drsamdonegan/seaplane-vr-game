// Explicit opt-in desktop evidence driver. It exercises the production bay's
// pick/grab/place/use methods; it does not claim tracked-controller acceptance.
#if !UE_BUILD_SHIPPING
#include "Maintenance/SeaplaneMaintenanceBay.h"
#include "Camera/CameraActor.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/StaticMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "Containers/Ticker.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/Character.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "UnrealClient.h"

namespace
{
struct FRepairReviewRun
{
    TWeakObjectPtr<UWorld> World;
    TWeakObjectPtr<ASeaplaneMaintenanceBay> Bay;
    FString Output;TArray<FString> Failures;
    float Seconds=0;int Stage=0;
    void Shot(const TCHAR* Name){FScreenshotRequest::RequestScreenshot(Output/TEXT("view-")+Name+TEXT(".png"),false,false);}
    void Check(bool Passed,const FString& Name){if(!Passed)Failures.Add(Name);}
    void Transfer(int Part,bool Fit)
    {
        FString Why;const FTransform Original=Bay->PartPose(Part);
        FTransform Aim(Original.GetRotation(),Original.GetLocation()-FVector(60,0,0));FHitResult Hit;
        Check(Bay->Pick(Aim,Original.GetLocation(),true,Hit)==Part,FString::Printf(TEXT("pick_%d"),Part));
        Check(Bay->TryGrab(Part,Part%2,Original,Why),FString::Printf(TEXT("grab_%d"),Part));
        FTransform Destination=Fit?Bay->TargetPose(Part):Original;
        if(!Fit)Destination.AddToTranslation(FVector(0,-60,25));
        Bay->MoveHeld(Part%2,Destination);Check(Bay->Release(Part%2,Why),TEXT("release"));
        Check(Bay->GetRepairState().Installed[Part]==Fit,FString::Printf(TEXT("placement_%d"),Part));
    }
    bool Tick(float Dt)
    {
        if(!World.IsValid()||!Bay.IsValid())return false;
        auto* PC=World->GetFirstPlayerController();if(!PC)return true;
        if(PC->PlayerCameraManager)PC->PlayerCameraManager->StopCameraFade();
        if(APawn* Pawn=PC->GetPawn())Pawn->SetActorTickEnabled(false);
        Seconds+=FMath::Min(Dt,.1f);
        static const float At[]={1,2,5,8,9,10,11,12,13,14,15,21,23};
        if(Stage>=UE_ARRAY_COUNT(At)||Seconds<At[Stage])return true;
        FString Why;
        switch(Stage)
        {
        case 0:
            if(const ACharacter* Player=Cast<ACharacter>(PC->GetPawn()))
            {
                const auto* Capsule=Player->GetCapsuleComponent();
                FCollisionQueryParams Query(SCENE_QUERY_STAT(RepairSpawn),false,Player);
                Check(!World->OverlapBlockingTestByChannel(Player->GetActorLocation(),FQuat::Identity,ECC_Pawn,
                    FCollisionShape::MakeCapsule(Capsule->GetScaledCapsuleRadius(),Capsule->GetScaledCapsuleHalfHeight()),Query),TEXT("player_spawn_clear"));
            }
            else Check(false,TEXT("player_spawned"));
            Shot(TEXT("closed"));break;
        case 1:Bay->Use(6,Why);Check(Bay->GetRepairState().Running,TEXT("fault_test_started"));break;
        case 2:Shot(TEXT("rough-idle"));Check(!Bay->GetRepairState().Complete,TEXT("old_plug_not_repaired"));Bay->Use(6,Why);break;
        case 3:Bay->Use(4,Why);Bay->Use(5,Why);Transfer(0,false);Shot(TEXT("cowling-off"));break;
        case 4:Transfer(1,false);Shot(TEXT("lead-off"));break;
        case 5:Transfer(2,false);Shot(TEXT("plug-removed"));break;
        case 6:Transfer(3,true);Shot(TEXT("new-plug"));break;
        case 7:Transfer(1,true);break;
        case 8:Transfer(0,true);break;
        case 9:Bay->Use(4,Why);Bay->Use(5,Why);Shot(TEXT("reassembled"));break;
        case 10:Bay->Use(6,Why);break;
        case 11:Check(Bay->GetRepairState().Complete,TEXT("repair_completed"));Shot(TEXT("complete"));break;
        case 12:
        {
            FString Errors;for(const FString& Error:Failures){if(!Errors.IsEmpty())Errors+=TEXT(",");Errors+=TEXT("\"")+Error+TEXT("\"");}
            const FString Report=FString::Printf(TEXT("{\"result\":\"%s\",\"scope\":\"Packaged/native bay methods and placement; not physical VR input or subjective fun\",\"failures\":[%s],\"state\":%s}"),
                Failures.IsEmpty()?TEXT("PASS"):TEXT("FAIL"),*Errors,*Bay->RepairSnapshot());
            FFileHelper::SaveStringToFile(Report,*(Output/TEXT("repair-review.json")));
            FPlatformMisc::RequestExit(false);return false;
        }
        }
        ++Stage;return true;
    }
};
FAutoConsoleCommandWithWorldAndArgs RepairReviewCommand(TEXT("Seaplane.RepairReview"),
    TEXT("Run the opt-in flat workshop repair evidence sequence into an absolute output directory."),
    FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args,UWorld* World)
    {
        if(!World||Args.Num()!=1||FPaths::IsRelative(Args[0])||!FParse::Param(FCommandLine::Get(),TEXT("flat")))return;
        TActorIterator<ASeaplaneMaintenanceBay> Bay(World);if(!Bay)return;
        auto Run=MakeShared<FRepairReviewRun>();Run->World=World;Run->Bay=*Bay;Run->Output=Args[0];
        IFileManager::Get().MakeDirectory(*Run->Output,true);
        for(TActorIterator<ACameraActor> Camera(World);Camera;++Camera)
            if(Camera->ActorHasTag(TEXT("RepairReviewService")))
                if(auto* PC=World->GetFirstPlayerController()){PC->SetViewTarget(*Camera);break;}
        FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Run](float Dt){return Run->Tick(Dt);}));
    }));
}
#endif
