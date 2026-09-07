#pragma once
#include "SeaplaneMooringPhysicsTest.h"
#include "Engine/StaticMesh.h"
#include "Engine/OverlapResult.h"
#include "PhysicsEngine/BodySetup.h"
#include "Physics/Experimental/PhysInterface_Chaos.h"

inline bool TestSeaplaneAircraftCollision(FAutomationTestBase& Test)
{
    auto* Mesh=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/SeaplaneVR/Aircraft/Journey/Traversal_V1/SM_S21_CockpitTraversal.SM_S21_CockpitTraversal"));
    auto* Data=LoadObject<USeaplaneAircraftDataAsset>(nullptr,TEXT("/Game/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.DA_JourneyFixtureAircraft"));
    if (!Test.TestNotNull(TEXT("Actual saved compound aircraft mesh"),Mesh)
        || !Test.TestNotNull(TEXT("Actual production mass model"),Data)) return false;
    auto* Setup=Mesh->GetBodySetup();
    if (!Test.TestNotNull(TEXT("Actual cooked setup"),Setup)) return false;
    Test.TestEqual(TEXT("Authored compound has26convexes"),Setup->AggGeom.ConvexElems.Num(),26);
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).RequiresHitProxies(false)
        .CreatePhysicsScene(true).ShouldSimulatePhysics(true).CreateNavigation(false).CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    if(!Test.TestNotNull(TEXT("Compound collision physics world"),World))return false;
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    auto* Plane=World->SpawnActor<AActor>();auto* StepActor=World->SpawnActor<AActor>();
    auto* Body=NewObject<USeaplaneAircraftBodyComponent>(Plane);Plane->SetRootComponent(Body);Plane->AddInstanceComponent(Body);
    Body->InitBoxExtent(FVector(410,60,70));Body->SetMobility(EComponentMobility::Movable);
    Body->SetCollisionProfileName(TEXT("PhysicsActor"));Body->RegisterComponent();
    Body->SetSimulatePhysics(true);Body->SetEnableGravity(false);
    auto* Step=NewObject<UBoxComponent>(StepActor);StepActor->SetRootComponent(Step);StepActor->AddInstanceComponent(Step);
    Step->InitBoxExtent(FVector(15.000137329101562,35.0006103515625,8.000003814697266));
    Step->SetWorldLocation(FVector(8590.000137329102,-15300,91.99999713897705));
    Step->SetCollisionProfileName(TEXT("BlockAll"));Step->RegisterComponent();
    // Exact retained null-run pose and full boarding-step volume, not just sampled rays.
    const FTransform Berth(FQuat(.03029981418290861,-.030277188632456407,.706457132581209,.7064584438833839),
        FVector(8664.998204922724,-15564.027175718871,21.043307308163293));
    FComponentQueryParams Query(SCENE_QUERY_STAT(AircraftCollisionTest),Plane);
    auto Overlap=[&](const FTransform& Pose){TArray<FOverlapResult> Hits;return Body->ComponentOverlapMulti(Hits,World,
        Pose.GetLocation(),Pose.GetRotation(),Body->GetCollisionObjectType(),Query);};
    Test.TestTrue(TEXT("Legacy box reproduces full-volume berth obstruction"),Overlap(Berth));
    FString Error;
    Test.TestTrue(TEXT("Use actual cooked convex geometry"),Body->ConfigureCollisionGeometry(Mesh,FVector(410,60,70),Error));
    Test.TestTrue(TEXT("Single body uses shared cooked setup without rewriting it"),
        Body->GetBodySetup()==Setup&&Body->BodyInstance.IsValidBodyInstance()&&!Body->BodyInstance.WeldParent
        &&Setup->AggGeom.GetElementCount()==26&&Setup->AggGeom.BoxElems.IsEmpty());
    int32 NativeShapes=0;
    FPhysicsCommand::ExecuteRead(Body->BodyInstance.ActorHandle,[&](const FPhysicsActorHandle& Handle)
        {NativeShapes=FPhysicsInterface::GetNumShapes(Handle);});
    Test.TestEqual(TEXT("One Chaos actor contains26actual native shapes"),NativeShapes,26);
    Test.TestFalse(TEXT("Compound clears complete measured step at null berth pose"),Overlap(Berth));
    Step->SetWorldLocation(FVector(0,400,120));
    Test.TestTrue(TEXT("Actual wing outside legacy box blocks recovery query"),Overlap(FTransform::Identity));
    Test.TestTrue(TEXT("Legacy box for negative control"),Body->ConfigureCollisionGeometry(nullptr,FVector(410,60,70),Error));
    Test.TestFalse(TEXT("Box misses wing obstacle"),Overlap(FTransform::Identity));
    Test.TestTrue(TEXT("Compound restores"),Body->ConfigureCollisionGeometry(Mesh,FVector(410,60,70),Error));
    Body->SetMassOverrideInKg(NAME_None,Data->MassKg,true);
    Test.TestTrue(TEXT("Production authored mass applied to compound"),Body->ConfigureMassProperties(Data->MassProperties,Data->MassKg,Error));
    bool bRetiredBeforeTerm=false;
    auto Handle=Body->BeforePhysicsStateDestroy.AddLambda([&](){bRetiredBeforeTerm=Body->BodyInstance.IsValidBodyInstance();});
    Test.TestFalse(TEXT("Live flight binding prevents shape mutation"),Body->ConfigureCollisionGeometry(nullptr,FVector(410,60,70),Error));
    Body->RecreatePhysicsState();
    Test.TestTrue(TEXT("Compound recreation retires callback before TermBody"),bRetiredBeforeTerm);
    Test.TestTrue(TEXT("Recreated compound preserves authored COM and tensor"),Body->VerifyMassProperties(Data->MassKg,Error));
    Body->BeforePhysicsStateDestroy.Remove(Handle);
    auto* Empty=NewObject<UStaticMesh>();
    Test.TestFalse(TEXT("Explicit invalid asset cannot silently fall back"),Body->ConfigureCollisionGeometry(Empty,FVector(410,60,70),Error));
    Test.TestTrue(TEXT("Rejected asset preserves old native setup"),Body->GetBodySetup()==Setup&&Body->VerifyMassProperties(Data->MassKg,Error));
    // Actual solved impact using the compound body and bounded native recorder.
    Step->UnregisterComponent();Step->SetWorldLocation(FVector(0,0,-90));Step->InitBoxExtent(FVector(1000,1000,10));Step->RegisterComponent();
    Body->SetWorldTransform(FTransform::Identity,false,nullptr,ETeleportType::TeleportPhysics);
    Body->SetPhysicsLinearVelocity(FVector(0,0,-100));Body->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
    Test.TestTrue(TEXT("Compound impact recorder starts"),Body->BeginContactCapture(512));Body->WakeAllRigidBodies();
    auto* Scene=World->GetPhysicsScene();const auto* Physics=GetDefault<UPhysicsSettings>();
    for(int I=0;I<180;++I){const FVector Gravity=FVector::ZeroVector;const float Dt=1.f/180.f;
        Scene->SetUpForFrame(&Gravity,Dt,0,Dt,Physics->MaxSubstepDeltaTime,Physics->MaxSubsteps,true);
        Scene->StartFrame();Scene->WaitPhysScenes();Scene->EndFrame();}
    const auto Contacts=Body->GetContactCapture();bool bActualImpact=false;
    for(const auto& Hit:Contacts.Records) bActualImpact|=Hit.OtherComponentPath==Step->GetPathName()&&Hit.NormalImpulseKgCmS.Size()>0;
    Test.TestTrue(TEXT("Cooked compound delivers real solved contact impulse"),bActualImpact&&!Contacts.bOverflow);
    Test.TestTrue(TEXT("Solved contact retains authored mass"),Body->VerifyMassProperties(Data->MassKg,Error));
    Test.AddInfo(FString::Printf(TEXT("AIRCRAFT_COMPOUND_NATIVE convexes=%d impacts=%d real_impact=%s"),
        Setup->AggGeom.ConvexElems.Num(),Contacts.Records.Num(),bActualImpact?TEXT("true"):TEXT("false")));
    Body->EndContactCapture();Plane->Destroy();StepActor->Destroy();GEngine->DestroyWorldContext(World);World->DestroyWorld(false);
    return !Test.HasAnyErrors();
}
