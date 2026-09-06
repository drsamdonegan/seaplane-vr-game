#if WITH_DEV_AUTOMATION_TESTS
#include "Journey/SeaplaneTeleportComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "Misc/AutomationTest.h"
#include <limits>

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneTeleportMathTest,"SeaplaneVR.Journey.TeleportTracking",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneTeleportMathTest::RunTest(const FString&)
{
    const FQuat Actor(FVector::UpVector,FMath::DegreesToRadians(-70.0));
    const FQuat Basis(FVector::UpVector,FMath::DegreesToRadians(25.0));
    const FTransform Head(FRotator(12,34,-8),FVector(40,-35,175));
    const FTransform Origin=USeaplaneTeleportComponent::TrackingOriginAtLanding(Basis,Head.GetLocation(),15,88);
    const FTransform Capsule(Actor,FVector(100,-200,190));
    const FTransform WorldHead=Head*Origin*Capsule;
    TestTrue(TEXT("Roomscale XY is centred at destination without a second tracked offset"),
        WorldHead.GetLocation().Equals(FVector(100,-200,262),1e-6));
    TestTrue(TEXT("Physical floor produces 160cm eye height"),FMath::Abs(WorldHead.GetLocation().Z-(190-88)-160)<1e-6);
    TestTrue(TEXT("Tracked orientation is preserved across intentional translation"),
        WorldHead.GetRotation().Equals(Actor*Basis*Head.GetRotation(),1e-6));
    const auto Crouched=USeaplaneTeleportComponent::TrackingOriginAtLanding(Basis,FVector(-20,80,95),15,88);
    TestTrue(TEXT("Physical crouch remains80cm above floor"),
        (Crouched.TransformPosition(FVector(-20,80,95))).Equals(FVector(0,0,-8),1e-6));
    FSeaplaneTeleportSettings S;
    TestTrue(TEXT("Reviewed defaults are finite and bounded"),S.IsValid());
    S.MaxRangeCm=std::numeric_limits<float>::quiet_NaN();TestFalse(TEXT("NaN tuning rejects teleport"),S.IsValid());
    S=FSeaplaneTeleportSettings();S.ArcSegments=100000;TestFalse(TEXT("Unbounded query work rejected"),S.IsValid());
    S=FSeaplaneTeleportSettings();S.ClearanceCm=0;TestFalse(TEXT("Zero capsule margin rejected"),S.IsValid());
    return !HasAnyErrors();
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneTeleportCollisionTest,"SeaplaneVR.Journey.TeleportCollision",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneTeleportCollisionTest::RunTest(const FString&)
{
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
    auto* Character=World->SpawnActor<ACharacter>(FVector(-300,0,190),FRotator::ZeroRotator,Spawn);
    Character->GetCapsuleComponent()->SetCapsuleSize(30,88);
    auto HitFloor=[&]()
    {
        FHitResult Hit;FCollisionQueryParams Q(SCENE_QUERY_STAT(TeleportTest),false,Character);
        World->LineTraceSingleByChannel(Hit,FVector(0,0,500),FVector(0,0,-300),ECC_Pawn,Q);return Hit;
    };
    FSeaplaneTeleportSettings S;FVector Destination;FString Reason;
    auto Check=[&](const FVector& Head=FVector(0,0,82))
    {return USeaplaneTeleportComponent::ResolveLanding(World,Character,HitFloor(),Head,S,Destination,Reason);};
    TestTrue(TEXT("Dry broad approved floor permits an actual capsule destination"),Check());
    TestTrue(TEXT("Capsule rests88cm plus2cm clearance above100cm floor"),Destination.Equals(FVector(0,0,190),.01));
    Floor->SetCollisionProfileName(TEXT("BlockAll"));TestFalse(TEXT("Generic blocking floor is not an approved teleport surface"),Check());
    Floor->SetCollisionProfileName(TEXT("IslandTraversalQuery"));
    Floor->SetWorldRotation(FRotator(55,0,0));TestFalse(TEXT("Native steep ramp hit rejected"),Check());
    Floor->SetWorldRotation(FRotator::ZeroRotator);
    Floor->SetWorldLocation(FVector(0,0,-30));TestFalse(TEXT("Submerged seabed is not a teleport shortcut"),Check());
    Floor->SetWorldLocation(FVector(0,0,90));
    Floor->SetBoxExtent(FVector(10,500,10));TestFalse(TEXT("Narrow ledge lacks full sole support"),Check());
    Floor->SetBoxExtent(FVector(500,500,10));
    const FHitResult SavedFloor=HitFloor();
    auto* HeadBlock=Box(FVector(0,0,350),FVector(30,30,5),TEXT("BlockAll"));
    TestFalse(TEXT("Head volume above the capsule is independently checked"),
        USeaplaneTeleportComponent::ResolveLanding(World,Character,SavedFloor,FVector(0,0,160),S,Destination,Reason));
    HeadBlock->GetOwner()->Destroy();
    auto* BodyBlock=Box(FVector(20,0,150),FVector(15,15,35),TEXT("BlockAll"));
    TestFalse(TEXT("Inserted actual body obstruction invalidates a cached floor hit"),
        USeaplaneTeleportComponent::ResolveLanding(World,Character,SavedFloor,FVector(0,0,82),S,Destination,Reason));
    BodyBlock->GetOwner()->Destroy();
    TestTrue(TEXT("Removing obstruction restores native destination validity"),Check());
    S.MaxRangeCm=100;TestFalse(TEXT("Out of range destination rejected"),Check());
    Character->Destroy();Floor->GetOwner()->Destroy();GEngine->DestroyWorldContext(World);World->DestroyWorld(false);World->ReleasePhysicsScene();
    return !HasAnyErrors();
}
#endif
