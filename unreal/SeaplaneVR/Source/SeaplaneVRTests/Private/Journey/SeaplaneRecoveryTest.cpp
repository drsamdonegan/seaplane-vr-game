#if WITH_DEV_AUTOMATION_TESTS
#include "Journey/RecoveryWorldSubsystem.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "Misc/AutomationTest.h"
#include "SeaplaneDockAccessTest.h"
#include <limits>

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneRecoveryCollisionTest,"SeaplaneVR.Journey.RecoveryCollision",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneRecoveryCollisionTest::RunTest(const FString&)
{
    if(!TestSeaplaneDockAccess(*this))return false;
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).RequiresHitProxies(false)
        .CreatePhysicsScene(true).ShouldSimulatePhysics(false).CreateNavigation(false)
        .CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
    UWorld* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    if (!TestNotNull(TEXT("Actual collision world"),World)) return false;
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    auto Box=[&](const FVector& Position,const FVector& Half,const TCHAR* Profile)
    {
        auto* A=World->SpawnActor<AActor>();auto* C=NewObject<UBoxComponent>(A);
        A->SetRootComponent(C);A->AddInstanceComponent(C);C->InitBoxExtent(Half);
        C->SetMobility(EComponentMobility::Static);C->SetCollisionProfileName(Profile);
        C->SetWorldLocation(Position);C->RegisterComponent();return C;
    };
    auto* Floor=Box(FVector(0,0,90),FVector(500,500,10),TEXT("IslandTraversalQuery"));
    FActorSpawnParameters Spawn;Spawn.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    auto* Character=World->SpawnActor<ACharacter>(FVector(-5000,0,-2000),FRotator::ZeroRotator,Spawn);
    Character->GetCapsuleComponent()->SetCapsuleSize(30,88);
    const FTransform Head(FRotator(12,34,-8),FVector(40,-35,175));
    const FTransform Marker(FRotator(0,90,0),FVector(0,0,190));
    const FQuat Basis(FVector::UpVector,FMath::DegreesToRadians(25.0));
    FTransform Destination,Origin;FString Reason;
    auto Check=[&](const FTransform& View)
    { return URecoveryWorldSubsystem::ResolveShore(Character,Marker,View,Basis,15,Destination,Origin,Reason); };
    const FTransform Before=Character->GetActorTransform();
    TestTrue(TEXT("Authored shore is reachable from distant deep-water position"),Check(Head));
    TestTrue(TEXT("Native floor places the same canonical standing capsule"),Destination.GetLocation().Equals(FVector(0,0,190),.01));
    TestTrue(TEXT("Query does not move the player"),Character->GetActorTransform().Equals(Before));
    const FTransform WorldHead=Head*Origin*Destination;
    TestTrue(TEXT("Measured floor and roomscale XY preserved without moving the tracked pose"),
        WorldHead.GetLocation().Equals(FVector(0,0,262),.01));
    TestTrue(TEXT("Physical orientation survives the authored shore yaw"),
        WorldHead.GetRotation().Equals(Destination.GetRotation()*Basis*Head.GetRotation(),1e-6));
    Floor->SetCollisionProfileName(TEXT("BlockAll"));TestFalse(TEXT("Generic floor cannot authorize recovery"),Check(Head));
    Floor->SetCollisionProfileName(TEXT("IslandTraversalQuery"));
    Floor->SetWorldRotation(FRotator(55,0,0));TestFalse(TEXT("Actual steep floor rejected"),Check(Head));
    Floor->SetWorldRotation(FRotator::ZeroRotator);
    Floor->SetBoxExtent(FVector(10,500,10));TestFalse(TEXT("Incomplete sole support rejected"),Check(Head));
    Floor->SetBoxExtent(FVector(500,500,10));
    auto* HeadBlock=Box(FVector(0,0,320),FVector(30,30,5),TEXT("BlockAll"));
    TestFalse(TEXT("Tall physical head volume independently collides above capsule"),Check(FTransform(FVector(0,0,235))));
    HeadBlock->GetOwner()->Destroy();
    auto* BodyBlock=Box(FVector(20,0,150),FVector(15,15,35),TEXT("BlockAll"));
    TestFalse(TEXT("Live body blocker rejects recovery"),Check(Head));BodyBlock->GetOwner()->Destroy();
    TestTrue(TEXT("Removal restores actual clear shore"),Check(Head));
    TestFalse(TEXT("Nonfinite tracking floor rejected"),URecoveryWorldSubsystem::ResolveShore(Character,Marker,Head,Basis,
        std::numeric_limits<double>::quiet_NaN(),Destination,Origin,Reason));
    Floor->SetWorldLocation(FVector(0,0,-30));
    TestFalse(TEXT("Authored point over submerged floor rejected"),URecoveryWorldSubsystem::ResolveShore(Character,
        FTransform(FVector(0,0,70)),Head,Basis,15,Destination,Origin,Reason));
    Character->Destroy();Floor->GetOwner()->Destroy();GEngine->DestroyWorldContext(World);World->DestroyWorld(false);World->ReleasePhysicsScene();
    return !HasAnyErrors();
}
#endif
