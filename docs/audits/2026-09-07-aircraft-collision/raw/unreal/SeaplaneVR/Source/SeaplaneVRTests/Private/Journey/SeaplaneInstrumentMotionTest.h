#pragma once
#include "Journey/SeaplaneInstrumentComponent.h"
#include "Journey/SeaplaneJourneyAircraft.h"
#include "Flight/SeaplaneAircraftDataAsset.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Physics/Experimental/PhysScene_Chaos.h"
#include "PhysicsEngine/PhysicsSettings.h"

namespace
{
// Actual saved bindings: gates/mcp/p3-tachometer-apply-1/result.json.
// Dry, zero-gravity component fixture. This verifies solved motion -> real
// presenter/meshes, not world tick scheduling, pixels, flight or headset use.
bool TestInstrumentComponentMotion(FAutomationTestBase& Test)
{
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).RequiresHitProxies(false)
        .CreatePhysicsScene(true).ShouldSimulatePhysics(true).CreateNavigation(false)
        .CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
    UWorld* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    if (!Test.TestNotNull(TEXT("Instrument motion integration world"),World)) return false;
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    auto* Aircraft=World->SpawnActor<ASeaplaneJourneyAircraft>();
    if (!Test.TestNotNull(TEXT("Instrument fixture actor"),Aircraft))
    { GEngine->DestroyWorldContext(World);World->DestroyWorld(false);return false; }
    auto* Presenter=NewObject<USeaplaneInstrumentComponent>(Aircraft);
    Aircraft->AddInstanceComponent(Presenter);
    const bool bPassed=[&]()
    {
        Aircraft->Data=LoadObject<USeaplaneAircraftDataAsset>(nullptr,TEXT("/Game/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.DA_JourneyFixtureAircraft"));
        if (!Test.TestNotNull(TEXT("Actual production aircraft data"),Aircraft->Data.Get())) return false;
        struct FPart { const TCHAR* Name; const TCHAR* Tag; const TCHAR* Mesh; FVector Position; };
        const FPart Parts[]{
            {TEXT("Panel"),TEXT("seaplane-part:Panel"),TEXT("/Game/SeaplaneVR/Aircraft/Tachometer_V1/Panel.Panel"),FVector(160,0,69.99999904632568)},
            {TEXT("Needle_Airspeed"),TEXT("seaplane-instrument:Airspeed"),TEXT("/Game/SeaplaneVR/Aircraft/Instruments_V1/Needle_Airspeed.Needle_Airspeed"),FVector(.4846038818359375,-20.5,6.879356384277344)},
            {TEXT("Needle_Altitude"),TEXT("seaplane-instrument:Altitude"),TEXT("/Game/SeaplaneVR/Aircraft/Instruments_V1/Needle_Altitude.Needle_Altitude"),FVector(.4846038818359375,20.5,6.879356384277344)},
            {TEXT("Needle_VerticalSpeed"),TEXT("seaplane-instrument:VerticalSpeed"),TEXT("/Game/SeaplaneVR/Aircraft/Instruments_V1/Needle_VerticalSpeed.Needle_VerticalSpeed"),FVector(-5.71539306640625,-20.5,-3.8593597412109375)},
            {TEXT("Needle_Heading"),TEXT("seaplane-instrument:Heading"),TEXT("/Game/SeaplaneVR/Aircraft/Instruments_V1/Needle_Heading.Needle_Heading"),FVector(-5.71539306640625,0,-3.8593597412109375)},
            {TEXT("Needle_Sideslip"),TEXT("seaplane-instrument:Sideslip"),TEXT("/Game/SeaplaneVR/Aircraft/Instruments_V1/Needle_Sideslip.Needle_Sideslip"),FVector(-5.71539306640625,20.5,-3.8593597412109375)},
            {TEXT("Needle_RPM"),TEXT("seaplane-instrument:RPM"),TEXT("/Game/SeaplaneVR/Aircraft/Tachometer_V1/Needle_RPM.Needle_RPM"),FVector(.4846038818359375,0,6.879356384277344)},
            {TEXT("InstrumentDataFlag"),TEXT("seaplane-instrument:DataFlag"),TEXT("/Game/SeaplaneVR/Aircraft/Instruments_V1/InstrumentDataFlag.InstrumentDataFlag"),FVector(-2.857879638671875,0,1.6500015258789062)}
        };
        UStaticMeshComponent* Components[8]{};
        for (int32 I=0;I<8;++I)
        {
            auto* Mesh=LoadObject<UStaticMesh>(nullptr,Parts[I].Mesh);
            if (!Test.TestNotNull(Parts[I].Mesh,Mesh)) return false;
            auto* C=NewObject<UStaticMeshComponent>(Aircraft,FName(Parts[I].Name));Components[I]=C;
            C->SetMobility(EComponentMobility::Movable);C->BodyInstance.bAutoWeld=false;
            C->SetCollisionEnabled(ECollisionEnabled::NoCollision);C->SetStaticMesh(Mesh);
            USceneComponent* Parent=I==0?static_cast<USceneComponent*>(Aircraft->PhysicsBody.Get()):Components[0];
            C->SetupAttachment(Parent);
            C->SetRelativeLocation(Parts[I].Position);C->ComponentTags.Add(FName(Parts[I].Tag));
            Aircraft->AddInstanceComponent(C);C->RegisterComponent();
        }
        auto* Body=Aircraft->PhysicsBody.Get();auto* Flight=Aircraft->FlightModel.Get();auto* Router=Aircraft->InputRouter.Get();
        Body->SetBoxExtent(Aircraft->Data->HullHalfExtentM*100,true);
        Body->SetMassOverrideInKg(NAME_None,Aircraft->Data->MassKg,true);
        Body->SetEnableGravity(false);Body->SetWorldLocation(FVector(0,0,10000));
        Flight->Configure(Body,Aircraft->Data,Router,nullptr);
        Presenter->RegisterComponent();Presenter->RegisterAllComponentTickFunctions(true);Presenter->BeginPlay();
        if (!Test.TestTrue(TEXT("Real presenter initializes eight saved meshes"),Presenter->bInstrumentsReady)) return false;
        auto* Scene=World->GetPhysicsScene();const auto* Settings=GetDefault<UPhysicsSettings>();
        auto Tick=[&](float Dt)
        {
            Flight->TickComponent(Dt,LEVELTICK_All,nullptr);
            const FVector Gravity=FVector::ZeroVector;
            Scene->SetUpForFrame(&Gravity,Dt,0,Dt,Settings->MaxSubstepDeltaTime,Settings->MaxSubsteps,true);
            Scene->StartFrame();Scene->WaitPhysScenes();Scene->EndFrame();
            Flight->PublishAfterPhysics();Presenter->TickComponent(Dt,LEVELTICK_All,nullptr);
        };
        Tick(1.f/90);Tick(1.f/90);
        const FVector Start=Body->GetComponentLocation();
        double Minimum[6],Maximum[6],RotationTravel[6]{};FQuat Previous[6];
        for (int32 I=0;I<6;++I)
        { Minimum[I]=1e20;Maximum[I]=-1e20;Previous[I]=Components[I+1]->GetRelativeRotation().Quaternion(); }
        int32 Observations=0;
        for (int32 Frame=0;Frame<1080;++Frame)
        {
            const float Dt=Frame%3==0?1.f/60:Frame%3==1?1.f/90:1.f/120;
            // Normal router commands drive the single kernel. No post-start body
            // transform, velocity, force injection or telemetry writes are used.
            Router->SetEngineRunning(true);Router->SetThrottle(.6f);
            Router->SetPitch(Frame<360?.08f:Frame<720?-.08f:.08f);
            Router->SetYaw(Frame<360?.2f:Frame<720?-.2f:.2f);Tick(Dt);
            const auto& T=Flight->GetTelemetry();
            if (!Presenter->bInstrumentsReady || !Presenter->bInstrumentDataValid || !T.bCompletedPhysicsValid)
            { Test.AddError(FString::Printf(TEXT("Actual instrument motion failed at frame%d: %s"),Frame,*Presenter->InstrumentError));return false; }
            const double Expected[]{double(T.AirspeedMps)*3600/1852,double(T.AltitudeM)/.3048,
                T.VelocityWorldMps.Z*60/.3048,FMath::Fmod(double(T.HeadingDeg)+360,360),double(T.BetaDeg),double(T.EngineRpm)};
            const double Actual[]{Presenter->AirspeedKnots,Presenter->AltitudeFeet,Presenter->VerticalSpeedFpm,Presenter->HeadingDeg,Presenter->SideslipDeg,Presenter->EngineRpm};
            const double Angles[]{225-270*FMath::Clamp(Expected[0]/160,0.,1.),225-270*FMath::Clamp(Expected[1]/6000,0.,1.),
                225-270*FMath::Clamp((Expected[2]+2000)/4000,0.,1.),90-Expected[3],160-140*FMath::Clamp((Expected[4]+30)/60,0.,1.),225-.09*FMath::Clamp(Expected[5],0.,3000.)};
            for (int32 I=0;I<6;++I)
            {
                auto* C=Components[I+1];
                const FQuat Rotation(FVector(FMath::Sqrt(3.)/2,0,-.5),FMath::DegreesToRadians(Angles[I]));
                const FTransform ExpectedWorld=FTransform(Rotation,Parts[I+1].Position)*Components[0]->GetComponentTransform();
                if (FMath::Abs(Actual[I]-Expected[I])>1e-6 || !C->IsVisible() || C->bHiddenInGame
                    || !C->GetComponentTransform().Equals(ExpectedWorld,1e-4)
                    || C->GetCollisionEnabled()!=ECollisionEnabled::NoCollision || C->IsSimulatingPhysics())
                { Test.AddError(FString::Printf(TEXT("Instrument%d differs from completed motion at frame%d"),I,Frame));return false; }
                Minimum[I]=FMath::Min(Minimum[I],Actual[I]);Maximum[I]=FMath::Max(Maximum[I],Actual[I]);
                RotationTravel[I]+=FMath::RadiansToDegrees(Previous[I].AngularDistance(C->GetRelativeRotation().Quaternion()));
                Previous[I]=C->GetRelativeRotation().Quaternion();
            }
            if (Components[7]->IsVisible() || !Components[7]->bHiddenInGame)
            { Test.AddError(TEXT("Valid actual motion left DATA INOP visible"));return false; }
            ++Observations;
        }
        Test.TestTrue(TEXT("Real multi-axis body motion observed"),FVector::Dist(Body->GetComponentLocation(),Start)>1000);
        for (int32 I=0;I<6;++I)
        {
            Test.TestTrue(*FString::Printf(TEXT("Instrument%d traverses an actual needle range"),I),RotationTravel[I]>.1);
            Test.AddInfo(FString::Printf(TEXT("INSTRUMENT_MOTION_RANGE index=%d min=%.6f max=%.6f needle_travel_deg=%.6f"),I,Minimum[I],Maximum[I],RotationTravel[I]));
        }
        const FVector BeforeVelocity=Body->GetPhysicsLinearVelocity(),BeforeAngular=Body->GetPhysicsAngularVelocityInRadians();
        const uint64 BeforeSequence=Flight->GetCompletedPhysicsStep().CallbackSequence;
        // Stall the real producer instead of forging a telemetry failure.
        Presenter->TickComponent(.3f,LEVELTICK_All,nullptr);Presenter->TickComponent(.21f,LEVELTICK_All,nullptr);
        bool bHidden=!Presenter->bInstrumentDataValid && Components[7]->IsVisible() && !Components[7]->bHiddenInGame;
        for (int32 I=1;I<=6;++I) bHidden &= !Components[I]->IsVisible() && Components[I]->bHiddenInGame;
        Test.TestTrue(TEXT("Awake producer stall hides needles and shows DATA INOP"),bHidden);
        Test.TestTrue(TEXT("Presenter leaves controls and completed body motion unchanged"),
            Body->GetPhysicsLinearVelocity().Equals(BeforeVelocity,0) && Body->GetPhysicsAngularVelocityInRadians().Equals(BeforeAngular,0)
            && Flight->GetCompletedPhysicsStep().CallbackSequence==BeforeSequence && Router->IsEngineRunning() && Router->GetThrottle()==.6f);
        Flight->RequestNeutralReset();Tick(1.f/90);
        Test.TestTrue(TEXT("Actual neutral reset restores instruments before controls rearm"),
            Presenter->bInstrumentDataValid && !Flight->GetTelemetry().bControlsReady && !Router->IsEngineRunning());
        const double CoastStart=Presenter->EngineRpm;
        Test.TestTrue(TEXT("Neutral reset retains actual moving shaft on tachometer"),CoastStart>5 && FMath::Abs(CoastStart-Flight->GetTelemetry().EngineRpm)<1e-6);
        for (int32 Frame=0;Frame<180;++Frame)
        {
            Tick(1.f/90);
            const double Rpm=Flight->GetTelemetry().EngineRpm;
            const FQuat Expected(FVector(FMath::Sqrt(3.)/2,0,-.5),FMath::DegreesToRadians(225-.09*FMath::Clamp(Rpm,0.,3000.)));
            if (!Presenter->bInstrumentDataValid || FMath::Abs(Presenter->EngineRpm-Rpm)>1e-6
                || Components[6]->GetRelativeRotation().Quaternion().AngularDistance(Expected)>1e-6
                || Router->IsEngineRunning())
            { Test.AddError(TEXT("Tachometer failed actual engine-off coast observation"));return false; }
        }
        Test.TestTrue(TEXT("Engine-off shaft speed changes after reset without a visual zero snap"),FMath::Abs(CoastStart-Presenter->EngineRpm)>10);
        Test.AddInfo(FString::Printf(TEXT("TACHOMETER_COAST start_rpm=%.6f end_rpm=%.6f observations=180"),CoastStart,Presenter->EngineRpm));
        Test.TestTrue(TEXT("Later completed frame retains recovered instrument data"),Presenter->bInstrumentDataValid && Flight->GetTelemetry().bControlsReady);
        if (!Test.HasAnyErrors()) Test.AddInfo(FString::Printf(TEXT("INSTRUMENT_COMPONENT_MOTION_PASS observations=%d input=production_router gravity=0 pixel_or_device_acceptance=false"),Observations));
        return !Test.HasAnyErrors();
    }();
    if (Presenter->HasBegunPlay()) Presenter->EndPlay(EEndPlayReason::Destroyed);
    Test.TestTrue(TEXT("Instrument fixture retires solver before teardown"),Aircraft->FlightModel->RetirePhysics());
    Aircraft->Destroy();GEngine->DestroyWorldContext(World);World->DestroyWorld(false);World->ReleasePhysicsScene();
    return bPassed;
}
}
