#pragma once
#include "Journey/RecoveryWorldSubsystem.h"
#include "Components/StaticMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/BoxComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "Misc/AutomationTest.h"
#if WITH_EDITOR
#include "StaticMeshCompiler.h"
#endif

inline bool TestSeaplaneDockAccess(FAutomationTestBase& Test)
{
    auto* DeckMesh=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/SeaplaneVR/Island/NavRuntime_V1/COLQ_SM_NAV_Dock_Crossarm.COLQ_SM_NAV_Dock_Crossarm"));
    auto* PlaneMesh=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/SeaplaneVR/Aircraft/Journey/Traversal_V1/SM_S21_CockpitTraversal.SM_S21_CockpitTraversal"));
    if(!Test.TestNotNull(TEXT("Saved dock query mesh"),DeckMesh)||!Test.TestNotNull(TEXT("Saved aircraft traversal"),PlaneMesh))return false;
    // LoadObject can leave editor meshes compiling. StaticMeshComponent deliberately
    // skips native physics creation until that work finishes (UE5.8).
    Test.AddInfo(FString::Printf(TEXT("DOCK_MESH_LOAD deck_compiling=%d aircraft_compiling=%d"),DeckMesh->IsCompiling(),PlaneMesh->IsCompiling()));
#if WITH_EDITOR
    UStaticMesh* Pending[]={DeckMesh,PlaneMesh};FStaticMeshCompilingManager::Get().FinishCompilation(Pending);
#endif
    if(!Test.TestFalse(TEXT("Saved deck compilation completed"),DeckMesh->IsCompiling())
        ||!Test.TestFalse(TEXT("Saved aircraft compilation completed"),PlaneMesh->IsCompiling()))return false;
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).RequiresHitProxies(false)
        .CreatePhysicsScene(true).ShouldSimulatePhysics(false).CreateNavigation(false).CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    if(!Test.TestNotNull(TEXT("Dock query world"),World))return false;
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    auto Mesh=[&](UStaticMesh* Asset,const FTransform& Pose,const TCHAR* Profile)
    {
        auto* A=World->SpawnActor<AActor>();auto* C=NewObject<UStaticMeshComponent>(A);A->SetRootComponent(C);A->AddInstanceComponent(C);
        C->SetStaticMesh(Asset);C->SetMobility(EComponentMobility::Movable);C->BodyInstance.bAutoWeld=false;
        C->SetCollisionProfileName(Profile);C->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        C->SetWorldTransform(Pose);C->RegisterComponent();return C;
    };
    const FVector Hinge(8065.000152587891,-15219.999694824219,120.00000476837158);
    auto* Deck=Mesh(DeckMesh,FTransform(Hinge),TEXT("IslandTraversalQuery"));
    auto* Plane=Mesh(PlaneMesh,FTransform(FRotator(0,90,0),FVector(8665.000152587891,-15569.999694824219,11.667000859975815)),TEXT("BlockAll"));
    Test.TestTrue(TEXT("Real dock native query body exists"),Deck->BodyInstance.IsValidBodyInstance());
    Test.TestTrue(TEXT("Real aircraft native query body exists"),Plane->BodyInstance.IsValidBodyInstance());
    FActorSpawnParameters Spawn;Spawn.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    auto* Character=World->SpawnActor<ACharacter>(FVector(-5000,0,-2000),FRotator::ZeroRotator,Spawn);
    Character->GetCapsuleComponent()->SetCapsuleSize(30,88);
    const FTransform Before=Character->GetActorTransform();
    const FTransform Head(FRotator(12,34,-8),FVector(40,-35,175));
    const FQuat Basis(FVector::UpVector,FMath::DegreesToRadians(25.0));
    const FTransform Floors[]={FTransform(FRotator(0,90,0),FVector(8525,-15270,120)),FTransform(FRotator(0,90,0),FVector(8410,-15220,120))};
    FTransform Capsule,Origin;FString Reason;
    auto Resolve=[&](const FTransform& Floor,const FTransform& View,UPrimitiveComponent* Support)
        {return URecoveryWorldSubsystem::ResolveDock(Character,Support,Floor,View,Basis,15,Capsule,Origin,Reason);};
    int32 Queries=0;
    // Geometry envelope only. No claim that the current mooring allows or controls these poses.
    for(double Heave:{-40.0,0.0,40.0})for(double Pitch:{-8.0,0.0,8.0})for(double Roll:{-8.0,0.0,8.0})
    {
        Plane->SetWorldTransform(FTransform(FRotator(Pitch,90,Roll),FVector(8665.000152587891,-15569.999694824219,11.667000859975815+Heave)));
        for(const auto& Floor:Floors)
        {
            const bool Clear=Resolve(Floor,Head,Deck);
            Test.TestTrue(FString::Printf(TEXT("Actual dock/aircraft geometry clears exit at heave%.0f pitch%.0f roll%.0f: %s"),Heave,Pitch,Roll,*Reason),Clear);
            if(Clear)
            {
                Test.TestTrue(TEXT("Landing remains on dock despite aircraft motion"),Capsule.GetLocation().Equals(Floor.GetLocation()+FVector(0,0,90),.01));
                Test.TestTrue(TEXT("Actual tracked head uses the restored on-foot frame"),(Head*Origin*Capsule).GetLocation().Equals(Floor.GetLocation()+FVector(0,0,162),.01));
                ++Queries;
            }
        }
    }
    Test.TestEqual(TEXT("Both exits across27actual aircraft poses"),Queries,54);
    Test.TestTrue(TEXT("All queries preserve explorer pose"),Character->GetActorTransform().Equals(Before));
    Plane->SetWorldTransform(FTransform(FRotator(4.892766,90,0),FVector(8665,-15564.033499,21.028181)));
    Test.TestFalse(TEXT("Old aircraft-following floor35cm above deck is refused, not snapped down"),Resolve(FTransform(FRotator(0,90,0),FVector(8525,-15274.366729,154.558101)),Head,Deck));
    Test.TestTrue(TEXT("Fixed dock floor remains usable at measured settled aircraft pose"),Resolve(Floors[0],Head,Deck));
    Test.TestFalse(TEXT("Missing named support refused"),Resolve(Floors[0],Head,nullptr));
    Test.TestFalse(TEXT("Aircraft geometry cannot substitute for dock support"),Resolve(Floors[0],Head,Plane));
    Test.TestFalse(TEXT("Deck edge without full sole support refused"),Resolve(FTransform(FVector(8574,-15220,120)),Head,Deck));
    Deck->SetCollisionEnabled(ECollisionEnabled::NoCollision);Test.TestFalse(TEXT("Disabled real deck refused"),Resolve(Floors[0],Head,Deck));
    // Changing CollisionEnabled invalidates the named profile in BodyInstance.
    // Restore the actual reviewed profile, not only its query-enabled flag.
    Deck->SetCollisionProfileName(TEXT("IslandTraversalQuery"));
    Test.TestTrue(TEXT("Deck collision/profile restoration reopens actual landing"),Resolve(Floors[0],Head,Deck));
    auto* Blocker=World->SpawnActor<AActor>();auto* Box=NewObject<UBoxComponent>(Blocker);Blocker->SetRootComponent(Box);Blocker->AddInstanceComponent(Box);
    Box->InitBoxExtent(FVector(30,30,5));Box->SetWorldLocation(FVector(8525,-15270,350));Box->SetCollisionProfileName(TEXT("BlockAll"));Box->RegisterComponent();
    Test.TestTrue(TEXT("Ordinary head fits below ceiling above capsule"),Resolve(Floors[0],Head,Deck));
    Test.TestFalse(TEXT("Tall tracked head above capsule detects actual ceiling"),Resolve(Floors[0],FTransform(FVector(0,0,235)),Deck));
    Box->UnregisterComponent();Box->InitBoxExtent(FVector(15,15,35));Box->SetWorldLocation(FVector(8545,-15270,190));Box->RegisterComponent();
    Test.TestFalse(TEXT("Actual body obstruction prevents landing"),Resolve(Floors[0],Head,Deck));
    Blocker->Destroy();Test.TestTrue(TEXT("Blocker removal restores landing"),Resolve(Floors[0],Head,Deck));
    Test.AddInfo(FString::Printf(TEXT("DOCK_ACCESS_NATIVE supported_exits=%d aircraft_poses=27 floor_z_cm=120 capsule_z_cm=210"),Queries));
    Character->Destroy();Plane->GetOwner()->Destroy();Deck->GetOwner()->Destroy();GEngine->DestroyWorldContext(World);World->DestroyWorld(false);World->ReleasePhysicsScene();
    return !Test.HasAnyErrors();
}
