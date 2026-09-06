#pragma once
#include "Journey/SeaplaneMooringPhysics.h"
#include "Flight/SeaplaneAircraftBodyComponent.h"
#include "Flight/SeaplaneAircraftDataAsset.h"
#include "Components/SphereComponent.h"
#include "PhysicsEngine/PhysicsConstraintComponent.h"
#include "PhysicsEngine/PhysicsSettings.h"
#include "Physics/Experimental/PhysScene_Chaos.h"
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "Misc/AutomationTest.h"

inline bool TestSeaplaneMooringPhysics(FAutomationTestBase& Test)
{
    namespace M=SeaplaneMooringPhysics;
    M::FSettings Settings;M::FCapturePlan P;FString Reason;
    FSeaplaneNativeMassProperties Mass;Mass.bValid=true;Mass.MassKg=1000;
    Mass.PrincipalInertiaKgm2=FVector(100,100,100);
    const FTransform Pose(FRotator(4,0,3),FVector(0,0,1000));const FVector Bow(400,0,0);
    const FTransform Anchor(FQuat::Identity,Pose.TransformPosition(Bow)+FVector(10,10,0));
    const FVector V(10,20,30),W(.1,.2,.05);
    Test.TestTrue(TEXT("Bounded capture plan"),M::PlanCapture(Pose,Anchor,Bow,Mass,V,W,Settings,P,Reason));
    Test.TestTrue(TEXT("Capture preserves heave, roll and pitch pose and velocities"),
        P.BodyWorld.GetLocation().Z==Pose.GetLocation().Z
        &&FMath::Abs(P.BodyWorld.Rotator().Pitch-Pose.Rotator().Pitch)<1e-8
        &&FMath::Abs(P.BodyWorld.Rotator().Roll-Pose.Rotator().Roll)<1e-8
        &&P.VelocityCmS==FVector(0,0,30)&&P.AngularVelocityRadS==FVector(.1,.2,0));
    Test.TestTrue(TEXT("Independent translational and spherical rotational energy"),
        FMath::Abs(P.EnergyBeforeJ-72.625)<1e-8&&FMath::Abs(P.EnergyAfterJ-47.5)<1e-8);
    auto Coupled=Mass;Coupled.PrincipalInertiaKgm2=FVector(4000,6000,6000);
    Coupled.MassFrameLocal.SetRotation(FQuat(FVector::RightVector,UE_DOUBLE_PI/4));
    const FVector CoupledOmega(.1,0,-.02);
    const double Before=M::KineticEnergyJ(FTransform::Identity,Coupled,{},CoupledOmega);
    const double After=M::KineticEnergyJ(FTransform::Identity,Coupled,{},FVector(.1,0,0));
    Test.TestTrue(TEXT("Coupled inertia counterexample actually increases energy when yaw is removed"),After>Before+.5);
    Test.TestFalse(TEXT("Capture rejects full-tensor energy increase"),M::PlanCapture(
        FTransform::Identity,FTransform::Identity,{},Coupled,{},CoupledOmega,Settings,P,Reason));
    Test.TestTrue(TEXT("Rejected capture emits no plan"),P.EnergyBeforeJ==0&&P.BodyWorld.Equals(FTransform::Identity));
    Test.TestTrue(TEXT("Exact50cm position boundary allowed"),M::PlanCapture(FTransform::Identity,FTransform(FVector(50,0,0)),{},Mass,{}, {},Settings,P,Reason));
    Test.TestFalse(TEXT("Outside50cm refused"),M::PlanCapture(FTransform::Identity,FTransform(FVector(50.001,0,0)),{},Mass,{}, {},Settings,P,Reason));
    Test.TestFalse(TEXT("Capture speed must be below0.5m/s"),M::PlanCapture(FTransform::Identity,FTransform::Identity,{},Mass,FVector(50,0,0),{},Settings,P,Reason));
    Test.TestTrue(TEXT("Exact15degree heading boundary allowed"),M::PlanCapture(FTransform::Identity,FTransform(FRotator(0,15,0)),{},Mass,{}, {},Settings,P,Reason));
    Test.TestFalse(TEXT("Outside15degrees refused"),M::PlanCapture(FTransform::Identity,FTransform(FRotator(0,15.001,0)),{},Mass,{}, {},Settings,P,Reason));
    auto Bad=Settings;Bad.LinearDamping=-1;Test.TestFalse(TEXT("Negative tether damping refused"),M::ValidSettings(Bad));
    if(Test.HasAnyErrors())return false;

    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).RequiresHitProxies(false)
        .CreatePhysicsScene(true).ShouldSimulatePhysics(true).CreateNavigation(false).CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
    UWorld* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    if(!Test.TestNotNull(TEXT("Native mooring world"),World))return false;
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    auto* Plane=World->SpawnActor<AActor>();auto* Pier=World->SpawnActor<AActor>();
    auto* Body=NewObject<USeaplaneAircraftBodyComponent>(Plane);Plane->SetRootComponent(Body);Plane->AddInstanceComponent(Body);
    Body->InitBoxExtent(FVector(410,60,70));Body->SetMobility(EComponentMobility::Movable);
    Body->SetCollisionProfileName(TEXT("PhysicsActor"));Body->RegisterComponent();Body->SetSimulatePhysics(true);Body->SetEnableGravity(false);
    Body->SetLinearDamping(0);Body->SetAngularDamping(0);Body->SetWorldLocation(FVector(0,0,10000));
    auto* Data=LoadObject<USeaplaneAircraftDataAsset>(nullptr,TEXT("/Game/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.DA_JourneyFixtureAircraft"));
    if(!Test.TestNotNull(TEXT("Current aircraft data"),Data)) {GEngine->DestroyWorldContext(World);World->DestroyWorld(false);return false;}
    Test.TestTrue(TEXT("Actual authored mass/frame configured"),Body->ConfigureMassProperties(Data->MassProperties,Data->MassKg,Reason));
    Test.TestFalse(TEXT("Native aircraft inertia conditioning is disabled"),Body->GetNativeMassProperties().bInertiaConditioningEnabled);
    Body->BodyInstance.SetInertiaConditioningEnabled(true);
    Test.TestTrue(TEXT("Negative control really enables native conditioning"),Body->GetNativeMassProperties().bInertiaConditioningEnabled);
    Test.TestFalse(TEXT("Conditioned solver cannot claim authored inertia"),Body->VerifyMassProperties(Data->MassKg,Reason));
    Test.TestTrue(TEXT("Reconfiguration restores authored solver inertia"),Body->ConfigureMassProperties(Data->MassProperties,Data->MassKg,Reason));
    auto* Dock=NewObject<USphereComponent>(Pier);Pier->SetRootComponent(Dock);Pier->AddInstanceComponent(Dock);
    Dock->InitSphereRadius(1);Dock->SetMobility(EComponentMobility::Movable);Dock->SetCollisionEnabled(ECollisionEnabled::PhysicsOnly);
    Dock->SetCollisionResponseToAllChannels(ECR_Ignore);Dock->SetHiddenInGame(true);Dock->SetSimulatePhysics(false);
    Dock->RegisterComponent();Dock->SetWorldLocation(FVector(400,0,10000));
    auto* Joint=NewObject<UPhysicsConstraintComponent>(Plane);Plane->AddInstanceComponent(Joint);Joint->RegisterComponent();
    auto* Scene=World->GetPhysicsScene();const auto* Physics=GetDefault<UPhysicsSettings>();
    const auto Step=[&]() {const FVector Gravity=FVector::ZeroVector;const float Dt=1.f/180.f;
        Scene->SetUpForFrame(&Gravity,Dt,0,Dt,Physics->MaxSubstepDeltaTime,Physics->MaxSubsteps,true);
        Scene->StartFrame();Scene->WaitPhysScenes();Scene->EndFrame();};
    Step();
    const auto Reset=[&](const FVector& Velocity,const FVector& Omega){
        if(Joint->ConstraintInstance.IsValidConstraintInstance()&&!Joint->IsBroken())Test.TestTrue(TEXT("Prior tether releases"),M::ReleaseTether(*Joint,Reason));
        Body->SetWorldLocationAndRotation(FVector(0,0,10000),FQuat::Identity,false,nullptr,ETeleportType::TeleportPhysics);
        Body->SetPhysicsLinearVelocity(Velocity);Body->SetPhysicsAngularVelocityInRadians(Omega);Body->WakeAllRigidBodies();};
    const auto Bind=[&](){return M::BindTether(*Body,*Dock,*Joint,Bow,Dock->GetComponentTransform(),Settings,Reason);};
    Reset(FVector(0,0,20),{});Test.TestTrue(TEXT("Actual two-body tether binds"),Bind());
    const auto JointId=Joint->GetUniqueID();const double InitialZ=Body->GetComponentLocation().Z;
    for(int I=0;I<360&&!Test.HasAnyErrors();++I)Step();
    const double Heave=Body->GetComponentLocation().Z-InitialZ;
    Test.TestTrue(TEXT("Native tether leaves vertical translation free"),FMath::Abs(Heave-40)<.1);
    Test.TestTrue(TEXT("Constraint does not condition mass or project poses"),!Joint->ConstraintInstance.IsMassConditioningEnabled()&&!Joint->ConstraintInstance.ProfileInstance.bEnableProjection);
    double Angles[2]={};
    for(int Axis=0;Axis<2;++Axis)
    {
        Reset({},Axis==0?FVector(.05,0,0):FVector(0,.05,0));Test.TestTrue(TEXT("Rocking tether binds"),Bind());
        for(int I=0;I<120&&!Test.HasAnyErrors();++I)Step();
        Angles[Axis]=FMath::Abs(Axis==0?Body->GetComponentRotation().Roll:Body->GetComponentRotation().Pitch);
        Test.TestTrue(TEXT("Native tether permits roll and pitch motion"),Angles[Axis]>.5);
    }
    for(int I=0;I<100&&!Test.HasAnyErrors();++I)
    {
        Reset(FVector(10,0,20),FVector(.01,.02,.005));const auto NativeMass=Body->GetNativeMassProperties();
        Test.TestTrue(TEXT("Repeated physical capture plans"),M::PlanCapture(Body->GetComponentTransform(),Dock->GetComponentTransform(),Bow,
            NativeMass,Body->GetPhysicsLinearVelocity(),Body->GetPhysicsAngularVelocityInRadians(),Settings,P,Reason));
        Body->SetWorldTransform(P.BodyWorld,false,nullptr,ETeleportType::TeleportPhysics);
        Body->SetPhysicsLinearVelocity(P.VelocityCmS);Body->SetPhysicsAngularVelocityInRadians(P.AngularVelocityRadS);
        Test.TestTrue(TEXT("Repeated physical tether binds"),Bind());Step();
        const auto BeforeV=Body->GetPhysicsLinearVelocity(),BeforeW=Body->GetPhysicsAngularVelocityInRadians();
        Test.TestTrue(TEXT("Repeated tether release"),M::ReleaseTether(*Joint,Reason));
        Test.TestTrue(TEXT("Release neither teleports nor changes velocities"),
            Body->GetPhysicsLinearVelocity().Equals(BeforeV,1e-10)&&Body->GetPhysicsAngularVelocityInRadians().Equals(BeforeW,1e-10));
        Test.TestTrue(TEXT("Mass frame and joint identity survive release"),Body->VerifyMassProperties(Data->MassKg,Reason)&&Joint->GetUniqueID()==JointId);
    }
    Test.AddInfo(FString::Printf(TEXT("MOORING_NATIVE_TETHER heave_cm=%.9f roll_deg=%.9f pitch_deg=%.9f repeated_cycles=100 mass_kg=%.1f"),Heave,Angles[0],Angles[1],Data->MassKg));
    Body->RecreatePhysicsState();
    Test.TestTrue(TEXT("Recreated body retains actual unconditioned mass/frame"),
        Body->VerifyMassProperties(Data->MassKg,Reason)&&!Body->GetNativeMassProperties().bInertiaConditioningEnabled);
    if(Joint->ConstraintInstance.IsValidConstraintInstance()&&!Joint->IsBroken())M::ReleaseTether(*Joint,Reason);
    Plane->Destroy();Pier->Destroy();GEngine->DestroyWorldContext(World);World->DestroyWorld(false);
    return !Test.HasAnyErrors();
}
