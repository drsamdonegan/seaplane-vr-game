#if WITH_DEV_AUTOMATION_TESTS
#include "Combat/SeaplaneGunsComponent.h"
#include "Combat/SeaplaneRivalAircraft.h"
#include "Journey/SeaplaneJourneyAircraft.h"
#include "Journey/VRExplorerCharacter.h"
#include "Components/BoxComponent.h"
#include "Flight/SeaplaneFlightModelComponent.h"
#include "MotionControllerComponent.h"
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "Engine/DamageEvents.h"
#include "Misc/AutomationTest.h"

namespace
{
struct FCombatWorld
{
    UWorld* World;
    FCombatWorld()
    {
        const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).CreatePhysicsScene(true)
            .ShouldSimulatePhysics(false).CreateNavigation(false).CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
        World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
        GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    }
    ~FCombatWorld() { GEngine->DestroyWorldContext(World);World->DestroyWorld(false);World->ReleasePhysicsScene(); }
};
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneCombatGunTest,"SeaplaneVR.Combat.TwinForwardProjectiles",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneCombatGunTest::RunTest(const FString&)
{
    FCombatWorld TestWorld;auto* World=TestWorld.World;
    auto* Shooter=World->SpawnActor<ASeaplaneRivalAircraft>();
    auto* Victim=World->SpawnActor<ASeaplaneRivalAircraft>();
    const FTransform Pose(FRotator(12,57,0),FVector(0,0,20000));
    Shooter->SetActorTransform(Pose);
    Victim->SetActorTransform(FTransform(Pose.GetRotation(),Pose.TransformPosition(FVector(3000,0,0))));
    // Two separate muzzles run parallel to the rotated aircraft, regardless of aim/head position.
    TestTrue(TEXT("Muzzles are on opposite sides"),Shooter->Guns->MuzzleLeftCm.Y<0 && Shooter->Guns->MuzzleRightCm.Y>0);
    const auto Left=Pose.InverseTransformPosition(Shooter->Guns->MuzzleWorld(0));
    TestTrue(TEXT("Muzzle follows full aircraft transform"),Left.Equals(Shooter->Guns->MuzzleLeftCm,.01));
    Shooter->Guns->SetFiring(true);
    Shooter->Guns->TickComponent(.001f,LEVELTICK_All,nullptr);
    TestEqual(TEXT("One trigger fires both guns"),Shooter->Guns->RoundsFired,2);
    Shooter->Guns->SetFiring(false);
    Shooter->Guns->TickComponent(.08f,LEVELTICK_All,nullptr);
    TestTrue(TEXT("Swept bullets hit the rotated wing without tunnelling"),Victim->Guns->Health<100);
    TestEqual(TEXT("Both parallel bullets hit"),Shooter->Guns->Hits,2);
    TestEqual(TEXT("Release stops adding rounds"),Shooter->Guns->RoundsFired,2);
    Shooter->Guns->SetFiring(true);Shooter->Guns->TickComponent(.001f,LEVELTICK_All,nullptr);
    TestEqual(TEXT("Tapping cannot bypass cooldown"),Shooter->Guns->RoundsFired,2);
    Shooter->Guns->TickComponent(4.f,LEVELTICK_All,nullptr);
    TestTrue(TEXT("Hitch cannot create an unbounded backlog"),Shooter->Guns->RoundsFired<=4 && Shooter->Guns->LiveProjectileCount()<=2);
    Shooter->Guns->SetFiring(false);Shooter->Guns->TickComponent(4.f,LEVELTICK_All,nullptr);
    TestEqual(TEXT("Expired projectiles are reclaimed"),Shooter->Guns->LiveProjectileCount(),0);
    // A solid occluder between gun and aircraft must absorb both shots.
    Victim->Guns->Repair();
    auto* Blocker=World->SpawnActor<ASeaplaneRivalAircraft>();
    Blocker->SetActorTransform(FTransform(Pose.GetRotation(),Pose.TransformPosition(FVector(1500,0,0))));
    Shooter->Guns->SetFiring(true);Shooter->Guns->TickComponent(.1f,LEVELTICK_All,nullptr);
    TestEqual(TEXT("Occlusion prevents damage behind the first hit"),Victim->Guns->Health,100.f);
    FDamageEvent Damage;Victim->TakeDamage(1000,Damage,nullptr,Shooter);
    TestTrue(TEXT("Destroyed rival enters falling state and stops firing"),Victim->State==ESeaplaneRivalState::ShotDown && !Victim->Guns->IsFiring());
    return !HasAnyErrors();
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneCombatInputTest,"SeaplaneVR.Combat.StickTriggerOwnership",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneCombatInputTest::RunTest(const FString&)
{
    FCombatWorld TestWorld;auto* World=TestWorld.World;
    auto* E=World->SpawnActor<AVRExplorerCharacter>();auto* A=World->SpawnActor<ASeaplaneJourneyAircraft>();
    A->PhysicsBody->SetSimulatePhysics(false);A->SetActorLocation(FVector(0,0,20000));
    A->StickGripInPhysics=FTransform(FVector(130,0,58));A->ThrottleGripInPhysics=FTransform(FVector(120,-45,55));
    E->Aircraft=A;E->State=EExplorerState::Seated;E->bFlatDevelopment=false;E->InputEpoch=A->ClaimControls(E);
    for(bool& Guard:E->bAnalogReleaseRequired) Guard=false;
    const auto Grab=[&](int32 Hand)
    {
        auto* Grip=Hand==0?E->LeftGrip.Get():E->RightGrip.Get();
        Grip->SetWorldLocation(A->GetActorTransform().TransformPosition(A->StickGripInPhysics.GetLocation()));
        E->GrabLocal[Hand]=A->StickGripInPhysics.GetLocation();E->GripValues[Hand]=1;
        E->bGrabbed[Hand]=true;E->bGripArmed[Hand]=false;E->HandControl[Hand]=ECockpitControl::Stick;
        E->StickRotationAtGrab=FQuat::Identity;E->UpdateControls(.01f);
    };
    Grab(1);E->HandleAction(FInputActionValue(1.f),EJourneyAction::UseRight);E->UpdateControls(.01f);
    TestTrue(TEXT("Right trigger fires while right hand owns stick"),A->Guns->IsFiring());
    E->HandleCanceledAction(FInputActionValue(1.f),EJourneyAction::UseRight);E->UpdateControls(.01f);
    TestFalse(TEXT("Canceled nonzero input stops firing"),A->Guns->IsFiring());
    E->HandleAction(FInputActionValue(1.f),EJourneyAction::UseRight);E->GripValues[1]=0;E->UpdateControls(.01f);
    TestFalse(TEXT("Releasing grip stops firing even with trigger held"),A->Guns->IsFiring());
    Grab(1);
    TestFalse(TEXT("Regrabbing with trigger held requires trigger release"),A->Guns->IsFiring());
    E->HandleReleasedAction(FInputActionValue(0.f),EJourneyAction::UseRight);E->UpdateControls(.01f);
    E->GripValues[1]=0;E->UpdateControls(.01f);Grab(0);
    E->HandleAction(FInputActionValue(1.f),EJourneyAction::UseLeft);E->UpdateControls(.01f);
    TestTrue(TEXT("Left hand can also fire while holding stick"),A->Guns->IsFiring());
    E->HandControl[0]=ECockpitControl::Throttle;E->UpdateControls(.01f);
    TestFalse(TEXT("Throttle-hand trigger is not a gun trigger"),A->Guns->IsFiring());
    Grab(0);E->bStickFireArmed[0]=true;E->UpdateControls(.01f);
    E->ClearControls();TestFalse(TEXT("Focus/context teardown stops guns immediately"),A->Guns->IsFiring());
    E->InputEpoch=A->ClaimControls(E);
    auto* Rival=World->SpawnActor<ASeaplaneRivalAircraft>();Rival->InitializeFrom(A);
    Rival->SetActorLocationAndRotation(FVector(-50000,0,20000),FRotator::ZeroRotator);
    TestTrue(TEXT("Occupied plane in the rival's forward view can be spotted"),Rival->CanSeeTarget());
    Rival->Tick(.1f);
    TestTrue(TEXT("Sight enters attack and enables an aligned burst"),Rival->State==ESeaplaneRivalState::Attack && Rival->Guns->IsFiring());
    auto* Wall=World->SpawnActor<ASeaplaneRivalAircraft>();
    Wall->SetActorLocation(FVector(-25000,0,20000));Wall->Body->SetBoxExtent(FVector(1000,10000,10000));
    TestFalse(TEXT("Solid terrain/building occlusion blocks spotting"),Rival->CanSeeTarget());
    Wall->Destroy();
    A->SetActorLocation(FVector(1000000,0,20000));Rival->Tick(.1f);
    TestTrue(TEXT("Lost sight enters search and stops the guns"),Rival->State==ESeaplaneRivalState::Search && !Rival->Guns->IsFiring());
    for(int32 I=0;I<110;++I) Rival->Tick(.1f);
    TestTrue(TEXT("Search timeout returns to patrol"),Rival->State==ESeaplaneRivalState::Patrol);
    A->SetActorLocation(FVector::ZeroVector);Rival->SetActorLocationAndRotation(FVector(-50000,0,10000),FRotator::ZeroRotator);
    E->State=EExplorerState::OnFoot;TestFalse(TEXT("Shore exploration cannot be targeted"),Rival->CanSeeTarget());
    E->ClearControls();
    E->Aircraft=nullptr;
    return !HasAnyErrors();
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneCombatPatrolTest,"SeaplaneVR.Combat.PatrolAndIntercept",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneCombatPatrolTest::RunTest(const FString&)
{
    FCombatWorld TestWorld;auto* R=TestWorld.World->SpawnActor<ASeaplaneRivalAircraft>();
    R->InitializeFrom(nullptr);
    TestTrue(TEXT("Starts well above the sea"),R->GetActorLocation().Z>=20000);
    TestTrue(TEXT("Patrol loop closes"),R->PatrolPoint(0).Equals(R->PatrolPoint(2*UE_DOUBLE_PI),.01));
    const FVector Home=FRotator(0,-R->PatrolHeadingDegrees,0).RotateVector(-R->PatrolCenterCm);
    const FVector Island=FRotator(0,-R->PatrolHeadingDegrees,0).RotateVector(FVector(234000,312000,0)-R->PatrolCenterCm);
    const auto Inside=[&](const FVector& P){return FMath::Square(P.X/R->PatrolRadiiCm.X)+FMath::Square(P.Y/R->PatrolRadiiCm.Y)<1;};
    TestTrue(TEXT("Both islands are inside the patrol circuit"),Inside(Home)&&Inside(Island));
    double Travel=0;const FVector Start=R->GetActorLocation();FVector Prev=Start;
    for(int32 I=0;I<3600;++I) { R->Tick(.1f);Travel+=FVector::Dist(Prev,R->GetActorLocation());Prev=R->GetActorLocation(); }
    TestTrue(TEXT("Unalerted patrol stays airborne through a full circuit"),R->State==ESeaplaneRivalState::Patrol&&R->GetActorLocation().Z>=R->MinimumAltitudeCm);
    TestTrue(TEXT("Rival keeps moving around the islands"),Travel>2000000 && FVector::Dist(Start,Prev)>10000);
    const FVector Aim=R->InterceptPoint(FVector::ZeroVector,FVector(70000,0,0),FVector(0,6000,0),70000);
    TestTrue(TEXT("Lead accounts for moving targets"),Aim.Y>6000 && Aim.Y<6100);
    TestTrue(TEXT("Stationary aim remains directly at target"),R->InterceptPoint(FVector::ZeroVector,FVector(50000,0,0),FVector::ZeroVector,70000).Equals(FVector(50000,0,0)));
    return !HasAnyErrors();
}
#endif
