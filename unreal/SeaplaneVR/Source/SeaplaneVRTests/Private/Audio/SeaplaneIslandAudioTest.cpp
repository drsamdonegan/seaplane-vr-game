#if WITH_DEV_AUTOMATION_TESTS
#include "Audio/SeaplaneIslandAudioSubsystem.h"
#include "Audio/SeaplaneAudioMath.h"
#include "Audio/SeaplaneEngineSynthComponent.h"
#include "Components/AudioComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Flight/SeaplaneFlightModelComponent.h"
#include "Journey/SeaplaneJourneyAircraft.h"
#include "Misc/AutomationTest.h"
#include "Sound/SoundWave.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneIslandAudioTest,"SeaplaneVR.Audio.Island",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneIslandAudioTest::RunTest(const FString&)
{
    using namespace SeaplaneAudio;
    TestEqual(TEXT("Breeze is full near the island"),DistanceGain(200,32000,80000),1.f);
    TestEqual(TEXT("Breeze is silent after flying away"),DistanceGain(90000,32000,80000),0.f);
    const TArray<FVector> Edges{FVector(0,0,30),FVector(2000,0,30),FVector(2000,0,30),FVector(2000,2000,30)};
    TestTrue(TEXT("Surf follows the closest beach segment, not the island centre"),
        ClosestShore(FVector(1000,500,170),Edges).Equals(FVector(1000,0,30),.001));
    TestTrue(TEXT("Engine tone rises with solved RPM"),RpmPitch(1900)>RpmPitch(600));
    const auto* Defaults=GetDefault<USeaplaneIslandAudioSubsystem>();
    TestTrue(TEXT("Only production map is configured"),Defaults->Maps.Num()==1 && Defaults->Maps[0]==TEXT("/Game/SeaplaneVR/Maps/L_IslandJourney_V1"));
    TestEqual(TEXT("All78 baked shore edges retain both endpoints, including shared joins"),Defaults->ShoreSegments.Num(),156);
    TestTrue(TEXT("Bird calls have quiet intervals"),Defaults->BirdMinSeconds>=10 && Defaults->BirdMaxSeconds>Defaults->BirdMinSeconds);
    for (const TCHAR* Name : {TEXT("SW_ShallowWaves"),TEXT("SW_GentleBreeze"),TEXT("SW_Leaves"),TEXT("SW_BirdChirp"),TEXT("SW_EngineStart"),TEXT("SW_EngineRun")})
    {
        const FString Path=FString::Printf(TEXT("/Game/SeaplaneVR/Audio/Island_V1/%s.%s"),Name,Name);
        auto* Sound=LoadObject<USoundWave>(nullptr,*Path);
        if (!TestNotNull(*Path,Sound)) return false;
        TestEqual(TEXT("Directional source is mono"),Sound->NumChannels,1);
        const bool Loop=FString(Name)!=TEXT("SW_BirdChirp") && FString(Name)!=TEXT("SW_EngineStart");
        TestEqual(TEXT("Ambience/run loop, startup/bird one-shot"),bool(Sound->bLooping),Loop);
        TestTrue(TEXT("Nonempty imported recording"),Sound->Duration>1);
    }
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(true).CreatePhysicsScene(true)
        .RequiresHitProxies(false).CreateNavigation(false).CreateAISystem(false).CreateFXSystem(false)
        .ShouldSimulatePhysics(false).SetTransactional(false);
    UWorld* World=UWorld::CreateWorld(EWorldType::Game,false,FName(TEXT("AudioAutomation")),nullptr,true,ERHIFeatureLevel::Num,&Init);
    if (!TestNotNull(TEXT("Test world"),World)) return false;
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    auto* Plane=World->SpawnActor<ASeaplaneJourneyAircraft>();
    auto* Audio=World->GetSubsystem<USeaplaneIslandAudioSubsystem>();
    Audio->Maps.Add(World->GetOutermost()->GetName());
    Audio->OnWorldBeginPlay(*World);
    TestEqual(TEXT("Six managed voices, never one voice per tree"),Audio->GetSourceCount(),6);
    if (Audio->GetSourceCount()==6)
    {
        const auto& Attenuation=Audio->GetSource(0)->AttenuationOverrides;
        const FTransform Origin(FVector::ZeroVector);
        TestTrue(TEXT("Native surf attenuation is audible at beach"),Attenuation.Evaluate(Origin,FVector(100,0,0))>.9f);
        TestEqual(TEXT("Native surf attenuation is silent far inland"),Attenuation.Evaluate(Origin,FVector(10000,0,0)),0.f);
        const auto& TreeAttenuation=Audio->GetSource(2)->AttenuationOverrides;
        TestEqual(TEXT("Native leaves attenuation is silent away from trees"),TreeAttenuation.Evaluate(Origin,FVector(5000,0,0)),0.f);
        const int32 BirdRandomBefore=Audio->BirdRandom.GetCurrentSeed();
        const float BirdCountdownBefore=Audio->BirdCountdown;
        int32 QuietFrames=0,Gusts=0;
        float PreviousGain=0,PreviousTransition=0;
        bool WasGusting=false,BoundsValid=true,TransitionsSmooth=true,IntervalsValid=true;
        for (int32 Frame=1;Frame<=2400;++Frame)
        {
            const float Gain=Audio->AdvanceBreeze(.1f);
            BoundsValid &= Gain>=0 && Gain<=1;
            TransitionsSmooth &= FMath::Abs(Gain-PreviousGain)<.06f;
            if (Gain==0) ++QuietFrames;
            if (WasGusting!=Audio->bBreezeGusting)
            {
                const float Elapsed=Frame*.1f-PreviousTransition;
                const float Min=WasGusting?Audio->BreezeMinGustSeconds:Audio->BreezeMinQuietSeconds;
                const float Max=WasGusting?Audio->BreezeMaxGustSeconds:Audio->BreezeMaxQuietSeconds;
                IntervalsValid &= Elapsed>=Min-.11f && Elapsed<=Max+.11f;
                PreviousTransition=Frame*.1f;
                if (Audio->bBreezeGusting) ++Gusts;
            }
            WasGusting=Audio->bBreezeGusting; PreviousGain=Gain;
        }
        TestTrue(TEXT("Breeze has several occasional gusts and is silent most of the time"),Gusts>=4 && QuietFrames>1440);
        TestTrue(TEXT("Gusts remain within their gain ceiling"),BoundsValid);
        TestTrue(TEXT("Gusts enter and leave silence gently"),TransitionsSmooth);
        TestTrue(TEXT("Quiet gaps and gust durations respect the configured ranges"),IntervalsValid);
        TestEqual(TEXT("Breeze does not consume bird randomness"),Audio->BirdRandom.GetCurrentSeed(),BirdRandomBefore);
        TestEqual(TEXT("Breeze does not change bird countdown"),Audio->BirdCountdown,BirdCountdownBefore);
        // Inject completed snapshots only into this isolated, non-simulating test aircraft.
        auto& T=const_cast<FSeaplaneFlightTelemetry&>(Plane->FlightModel->GetTelemetry());
        T.bCompletedPhysicsValid=true;T.CompletedBodyWorld=FTransform(FVector(100,200,300));
        T.EngineMode=0;T.EngineRpm=0;Audio->UpdateEngine(.1f);
        TestEqual(TEXT("No automatic startup at spawn"),Audio->GetStartupCount(),0);
        T.EngineMode=1;Audio->UpdateEngine(.1f);
        T.EngineMode=2;T.EngineRpm=200;Audio->UpdateEngine(.1f);Audio->UpdateEngine(.1f);
        TestEqual(TEXT("Prime/crank produces exactly one startup"),Audio->GetStartupCount(),1);
        T.EngineMode=3;T.EngineRpm=600;Audio->UpdateEngine(.1f);
        TestTrue(TEXT("Run bed engages with solved running state"),Audio->bRunPlaying);
        const auto Idle=Audio->EngineDrone->GetParameters();
        // Sub-100 ms ticks must publish targets even without a player controller.
        T.EngineRpm=900;Audio->Tick(1.f/90);
        TestEqual(TEXT("Engine receives every frame, independent of ambience/listener"),Audio->EngineDrone->GetParameters().Rpm,900.0);
        TestTrue(TEXT("Startup follows the aircraft transform"),Audio->GetSource(4)->GetAttachParent()==Plane->GetRootComponent());
        TestTrue(TEXT("Continuous emitter follows the aircraft transform"),Audio->EngineDrone->GetAttachParent()==Plane->GetRootComponent());
        const FVector BeforeMove=Audio->EngineDrone->GetComponentLocation();
        Plane->SetActorLocation(Plane->GetActorLocation()+FVector(500,0,0),false,nullptr,ETeleportType::TeleportPhysics);
        TestTrue(TEXT("Emitter follows movement immediately, with no audio polling tick"),
            Audio->EngineDrone->GetComponentLocation().Equals(BeforeMove+FVector(500,0,0),.01));
        TestEqual(TEXT("Configured wear reaches the audio thread targets"),Audio->EngineDrone->GetParameters().Wear,double(Audio->EngineWear));
        T.EngineRpm=1900;T.EngineTorqueNm=2100;T.PropellerLoadNm=2000;
        for (int32 I=0;I<10;++I) Audio->UpdateEngine(.1f);
        const auto Cruise=Audio->EngineDrone->GetParameters();
        TestTrue(TEXT("Continuous engine voice receives solved RPM and actual torque load"),Cruise.Rpm>Idle.Rpm&&Cruise.Load>Idle.Load);
        TestEqual(TEXT("Engine sample playback pitch stays neutral; synthesis owns frequency"),Audio->GetSource(5)->PitchMultiplier,1.f);
        T.WetProbes=4;T.WaterFormAndSkinDragN=3000;Audio->UpdateEngine(.1f);
        TestTrue(TEXT("Actual hull drag adds water sound"),Audio->EngineDrone->GetParameters().Water>.5);
        T.WetProbes=0;T.AirspeedMps=40;Audio->UpdateEngine(.1f);
        TestTrue(TEXT("Liftoff clears hull sound and exposes airflow"),Audio->EngineDrone->GetParameters().Water==0&&Audio->EngineDrone->GetParameters().Air>0);
        T.EngineMode=4;T.EngineRpm=300;Audio->UpdateEngine(.1f);
        TestTrue(TEXT("Stopping rotor remains audible during coast"),Audio->bRunPlaying);
        T.EngineMode=0;T.EngineRpm=0;Audio->UpdateEngine(.1f);
        TestFalse(TEXT("Stopped rotor silences run bed"),Audio->bRunPlaying);
        T.EngineMode=1;Audio->UpdateEngine(.1f);
        TestEqual(TEXT("A later ignition triggers a new startup"),Audio->GetStartupCount(),2);
        T.EngineMode=2;T.EngineRpm=200;Audio->UpdateEngine(.1f);
        TestEqual(TEXT("Cranking keeps the procedural rotor turning through ignition"),Audio->EngineDrone->GetParameters().Rpm,200.0);
        TestEqual(TEXT("Cranking does not invent combustion"),Audio->EngineDrone->GetParameters().Combustion,0.0);
        T.bCompletedPhysicsValid=false;Audio->UpdateEngine(.1f);
        TestFalse(TEXT("Invalid telemetry cannot keep run sound alive"),Audio->bRunPlaying);
        const auto Silent=Audio->EngineDrone->GetParameters();
        TestTrue(TEXT("Invalid telemetry also clears water and airflow targets"),Silent.Rpm==0&&Silent.Water==0&&Silent.Air==0);
    }
    World->DestroyWorld(false);
    TestEqual(TEXT("Teardown releases all sound components"),Audio->GetSourceCount(),0);
    GEngine->DestroyWorldContext(World);
    return !HasAnyErrors();
}
#endif
