#pragma once
#include "SeaplaneMooringPhysicsTest.h"

inline bool TestSeaplaneContactCapture(FAutomationTestBase& Test)
{
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).RequiresHitProxies(false)
        .CreatePhysicsScene(true).ShouldSimulatePhysics(true).CreateNavigation(false).CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    if(!Test.TestNotNull(TEXT("Contact observation physics world"),World)) return false;
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    auto* Plane=World->SpawnActor<AActor>();auto* FloorActor=World->SpawnActor<AActor>();
    auto* Body=NewObject<USeaplaneAircraftBodyComponent>(Plane);Plane->SetRootComponent(Body);Plane->AddInstanceComponent(Body);
    Body->InitBoxExtent(FVector(20));Body->SetMobility(EComponentMobility::Movable);
    Body->SetCollisionProfileName(TEXT("PhysicsActor"));Body->SetWorldLocation(FVector(0,0,80));
    Body->RegisterComponent();Body->SetSimulatePhysics(true);Body->SetEnableGravity(false);
    auto* Floor=NewObject<UBoxComponent>(FloorActor);FloorActor->SetRootComponent(Floor);FloorActor->AddInstanceComponent(Floor);
    Floor->InitBoxExtent(FVector(500,500,10));Floor->SetCollisionProfileName(TEXT("BlockAll"));Floor->RegisterComponent();
    auto* Scene=World->GetPhysicsScene();const auto* Physics=GetDefault<UPhysicsSettings>();
    auto Step=[&](){const FVector Gravity=FVector::ZeroVector;const float Dt=1.f/180.f;
        Scene->SetUpForFrame(&Gravity,Dt,0,Dt,Physics->MaxSubstepDeltaTime,Physics->MaxSubsteps,true);
        Scene->StartFrame();Scene->WaitPhysScenes();Scene->EndFrame();};
    Test.TestFalse(TEXT("Contact capture disabled by default"),Body->GetContactCapture().bActive);
    Test.TestFalse(TEXT("Invalid contact capacity refused"),Body->BeginContactCapture(0));
    const auto Before=Body->GetComponentTransform();const auto Velocity=Body->GetPhysicsLinearVelocity();
    Test.TestTrue(TEXT("Native contact capture begins"),Body->BeginContactCapture(64));
    Test.TestFalse(TEXT("Duplicate capture refuses without resetting"),Body->BeginContactCapture(64));
    Test.TestTrue(TEXT("Observation does not move body or velocity"),Body->GetComponentTransform().Equals(Before)
        &&Body->GetPhysicsLinearVelocity()==Velocity);
    Body->SetPhysicsLinearVelocity(FVector(0,0,-100));Body->WakeAllRigidBodies();
    for(int I=0;I<180;++I)Step();
    const auto Captured=Body->GetContactCapture();
    Test.TestTrue(TEXT("Real physics impact delivers native notification"),Captured.Records.Num()>0);
    bool bFloorHit=false;
    for(const auto& Hit:Captured.Records)
        bFloorHit|=Hit.OtherComponentPath==Floor->GetPathName()&&Hit.NormalImpulseKgCmS.Size()>0
            &&!Hit.PointCm.ContainsNaN()&&!Hit.Normal.ContainsNaN();
    Test.TestTrue(TEXT("Native record identifies impacted floor and nonzero impulse"),bFloorHit);
    Body->EndContactCapture();Body->EndContactCapture();
    Test.TestTrue(TEXT("Ending restores notification flag and preserves evidence"),
        !Body->BodyInstance.bNotifyRigidBodyCollision&&!Body->GetContactCapture().bActive
        &&Body->GetContactCapture().Records.Num()==Captured.Records.Num());
    // Synthetic notifications below exercise only bounds/lifecycle, after the real hit above.
    Body->SetNotifyRigidBodyCollision(true);Test.TestTrue(TEXT("Second observation starts"),Body->BeginContactCapture(1));
    FHitResult Synthetic;
    Body->OnComponentHit.Broadcast(Body,FloorActor,Floor,FVector(1,0,0),Synthetic);
    Body->OnComponentHit.Broadcast(Body,FloorActor,Floor,FVector(1,0,0),Synthetic);
    Test.TestTrue(TEXT("Capacity is bounded with explicit overflow"),Body->GetContactCapture().bOverflow&&Body->GetContactCapture().Records.Num()==1);
    Body->RecreatePhysicsState();
    Test.TestTrue(TEXT("Recreation ends observation and retains prior true notification flag"),
        !Body->GetContactCapture().bActive&&Body->BodyInstance.bNotifyRigidBodyCollision);
    const int32 Count=Body->GetContactCapture().Records.Num();
    Body->OnComponentHit.Broadcast(Body,FloorActor,Floor,FVector(1,0,0),Synthetic);
    Test.TestEqual(TEXT("Retired delegate cannot append"),Body->GetContactCapture().Records.Num(),Count);
    Test.AddInfo(FString::Printf(TEXT("CONTACT_CAPTURE_NATIVE records=%d actual_floor_hit=%s"),Captured.Records.Num(),bFloorHit?TEXT("true"):TEXT("false")));
    Plane->Destroy();FloorActor->Destroy();GEngine->DestroyWorldContext(World);World->DestroyWorld(false);
    return !Test.HasAnyErrors();
}
