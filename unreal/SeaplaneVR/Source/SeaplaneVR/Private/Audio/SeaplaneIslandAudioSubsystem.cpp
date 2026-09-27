#include "Audio/SeaplaneIslandAudioSubsystem.h"
#include "Audio/SeaplaneAudioMath.h"
#include "Audio/SeaplaneEngineSynthComponent.h"
#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Flight/SeaplaneFlightModelComponent.h"
#include "Flight/SeaplaneAircraftDataAsset.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/WorldSettings.h"
#include "Journey/SeaplaneJourneyAircraft.h"
#include "Sound/SoundWave.h"

DEFINE_LOG_CATEGORY_STATIC(LogIslandAudio, Log, All);

bool USeaplaneIslandAudioSubsystem::DoesSupportWorldType(EWorldType::Type Type) const
{
    return Type==EWorldType::Game || Type==EWorldType::PIE;
}

void USeaplaneIslandAudioSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
    Super::OnWorldBeginPlay(InWorld);
    FString Map=InWorld.GetOutermost()->GetName();
    // Strip only Unreal's PIE package prefix, preserving exact production map names.
    Map=UWorld::RemovePIEPrefix(Map);
    if (!bEnabled || !Maps.Contains(Map) || InWorld.GetNetMode()==NM_DedicatedServer) return;
    if (ShoreSegments.Num()<2 || ShoreSegments.Num()%2!=0) return;
    for (TActorIterator<ASeaplaneJourneyAircraft> It(&InWorld); It; ++It) { Aircraft=*It; break; }
    GatherTrees();
    const TCHAR* Names[]{TEXT("SW_ShallowWaves"),TEXT("SW_GentleBreeze"),TEXT("SW_Leaves"),
        TEXT("SW_BirdChirp"),TEXT("SW_EngineStart")};
    for (int32 I=0; I<EngineRun; ++I)
    {
        const FString Path=FString::Printf(TEXT("/Game/SeaplaneVR/Audio/Island_V1/%s.%s"),Names[I],Names[I]);
        USoundWave* Sound=LoadObject<USoundWave>(nullptr,*Path);
        if (!Sound)
        {
            UE_LOG(LogIslandAudio,Error,TEXT("Missing island sound: %s"),*Path);
            for (const auto& Existing:Sources) if (Existing) Existing->DestroyComponent();
            Sources.Empty(); return;
        }
        UAudioComponent* C=NewObject<UAudioComponent>(InWorld.GetWorldSettings());
        C->bAutoActivate=false; C->bAutoDestroy=false; C->bStopWhenOwnerDestroyed=true;
        C->bAllowSpatialization=I!=Breeze; C->bOverrideAttenuation=true;
        FSoundAttenuationSettings& A=C->AttenuationOverrides;
        A.bAttenuate=I!=Breeze; A.bSpatialize=I!=Breeze;
        A.bEnableOcclusion=false; A.bEnableReverbSend=false;
        A.DistanceAlgorithm=EAttenuationDistanceModel::NaturalSound;
        A.AttenuationShapeExtents=FVector(I>=EngineStart?250:400,0,0);
        A.FalloffDistance=I==Waves?ShoreRangeCm:I==Leaves?TreeRangeCm:I==Bird?BirdRangeCm:30000;
        A.NonSpatializedRadiusStart=100; A.NonSpatializedRadiusEnd=400;
        C->SetSound(Sound); C->SetVolumeMultiplier(0); C->RegisterComponentWithWorld(&InWorld);
        Sources.Add(C);
    }
    EngineDrone=NewObject<USeaplaneEngineSynthComponent>(InWorld.GetWorldSettings());
    EngineDrone->bAllowSpatialization=true;EngineDrone->bOverrideAttenuation=true;
    EngineDrone->AttenuationOverrides=Sources[EngineStart]->AttenuationOverrides;
    EngineDrone->RegisterComponentWithWorld(&InWorld);
    EngineDrone->SetVolumeMultiplier(EngineVolume);
    Sources.Add(EngineDrone->GetAudioComponent());
    if (auto* Plane=Aircraft.Get())
    {
        const FVector Station=Plane->Data?Plane->Data->PropellerStationM*100:FVector::ZeroVector;
        // Follow the rendered aircraft continuously, including cockpit/listener
        // motion and recovery teleports; never leave an emitter at a 10 Hz pose.
        Sources[EngineStart]->AttachToComponent(Plane->GetRootComponent(),FAttachmentTransformRules::KeepRelativeTransform);
        Sources[EngineStart]->SetRelativeLocation(Station);
        EngineDrone->AttachToComponent(Plane->GetRootComponent(),FAttachmentTransformRules::KeepRelativeTransform);
        EngineDrone->SetRelativeLocation(Station);
    }
    EngineDrone->Start();
    BirdRandom.Initialize(BirdSeed); BirdCountdown=BirdRandom.FRandRange(BirdMinSeconds,BirdMaxSeconds);
    BreezeRandom.Initialize(BreezeSeed);
    BreezeCountdown=BreezeRandom.FRandRange(FMath::Max(1.f,BreezeMinQuietSeconds),
        FMath::Max(FMath::Max(1.f,BreezeMinQuietSeconds),BreezeMaxQuietSeconds));
    bActive=true;
    UE_LOG(LogIslandAudio,Display,TEXT("ISLAND_AUDIO_READY sources=%d shore_segments=%d tree_points=%d aircraft=%s"),
        Sources.Num(),ShoreSegments.Num()/2,TreePoints.Num(),*GetNameSafe(Aircraft.Get()));
}

void USeaplaneIslandAudioSubsystem::GatherTrees()
{
    TSet<FIntVector> Cells;
    for (TActorIterator<AActor> It(GetWorld()); It; ++It)
    {
        if (It->IsHidden()) continue;
        TInlineComponentArray<UStaticMeshComponent*> Meshes(*It);
        for (UStaticMeshComponent* C : Meshes)
        {
            if (!C->GetStaticMesh() || !C->IsVisible() || C->bHiddenInGame) continue;
            const FString Name=C->GetStaticMesh()->GetName();
            if (!Name.Contains(TEXT("Tree")) && !Name.Contains(TEXT("Pine")) && !Name.Contains(TEXT("Canopy"))
                && !Name.Contains(TEXT("Broadleaf"))) continue;
            auto Add=[&](const FTransform& T)
            {
                // Small fixed cells bound CPU work while following actual instance placement.
                const FVector P=T.TransformPosition(C->GetStaticMesh()->GetBoundingBox().GetCenter());
                const FIntVector Cell(FMath::FloorToInt(P.X/800),FMath::FloorToInt(P.Y/800),FMath::FloorToInt(P.Z/800));
                if (!Cells.Contains(Cell)) { Cells.Add(Cell); TreePoints.Add(P); }
            };
            if (auto* Instances=Cast<UInstancedStaticMeshComponent>(C))
            {
                for (int32 I=0;I<Instances->GetInstanceCount();++I)
                { FTransform T; if (Instances->GetInstanceTransform(I,T,true)) Add(T); }
            }
            else Add(C->GetComponentTransform());
        }
    }
}

UAudioComponent* USeaplaneIslandAudioSubsystem::GetSource(int32 Index) const
{
    return Sources.IsValidIndex(Index)?Sources[Index].Get():nullptr;
}

void USeaplaneIslandAudioSubsystem::Tick(float DeltaTime)
{
    if (!bActive) return;
    // Engine response is independent of the slower shoreline/tree/bird scan and
    // remains current even while the listener is being created or replaced.
    UpdateEngine(DeltaTime);
    Accumulated+=DeltaTime;
    if (Accumulated<.1f) return;
    const float Dt=Accumulated; Accumulated=0;
    APlayerController* PC=GetWorld()->GetFirstPlayerController();
    if (!PC) return;
    FVector Listener,Front,Right; PC->GetAudioListenerPosition(Listener,Front,Right);
    if (Listener.ContainsNaN()) return;
    const FVector Shore=SeaplaneAudio::ClosestShore(Listener,ShoreSegments);
    FVector Tree=Listener; double TreeDistance=TNumericLimits<double>::Max();
    TArray<int32,TInlineAllocator<64>> Nearby;
    for (int32 I=0;I<TreePoints.Num();++I)
    {
        const double D=FVector::Distance(Listener,TreePoints[I]);
        if (D<TreeDistance) { TreeDistance=D; Tree=TreePoints[I]; }
        if (D<BirdRangeCm) Nearby.Add(I);
    }
    auto Loop=[&](ESource Index,FVector Position,float Volume)
    {
        UAudioComponent* C=Sources[Index]; C->SetWorldLocation(Position);
        C->SetVolumeMultiplier(FMath::FInterpTo(C->VolumeMultiplier,Volume,Dt,2));
        if (Volume>0 && !C->IsPlaying()) C->FadeIn(.8f,1);
    };
    Loop(Waves,Shore,WavesVolume);
    const float IslandGain=SeaplaneAudio::DistanceGain(FVector::Distance(Listener,Shore),BreezeRangeCm*.4,BreezeRangeCm);
    const float BreezeGain=AdvanceBreeze(Dt)*IslandGain;
    Sources[Breeze]->SetWorldLocation(Listener);
    Sources[Breeze]->SetVolumeMultiplier(BreezeVolume*BreezeGain);
    if (BreezeGain>0 && !Sources[Breeze]->IsPlaying()) Sources[Breeze]->Play();
    else if (BreezeGain<=0 && Sources[Breeze]->IsPlaying()) Sources[Breeze]->Stop();
    Loop(Leaves,Tree,TreePoints.IsEmpty()?0:LeavesVolume);
    BirdCountdown-=Dt;
    if (BirdCountdown<=0)
    {
        BirdCountdown=BirdRandom.FRandRange(FMath::Max(5.f,BirdMinSeconds),FMath::Max(BirdMinSeconds,BirdMaxSeconds));
        if (!Nearby.IsEmpty() && !Sources[Bird]->IsPlaying())
        {
            Sources[Bird]->SetWorldLocation(TreePoints[Nearby[BirdRandom.RandRange(0,Nearby.Num()-1)]]);
            Sources[Bird]->SetVolumeMultiplier(BirdVolume); Sources[Bird]->SetPitchMultiplier(BirdRandom.FRandRange(.96f,1.04f));
            Sources[Bird]->Play(); ++BirdCount;
        }
    }
}

float USeaplaneIslandAudioSubsystem::AdvanceBreeze(float DeltaSeconds)
{
    BreezeCountdown-=DeltaSeconds;
    while (BreezeCountdown<=0)
    {
        bBreezeGusting=!bBreezeGusting;
        if (bBreezeGusting)
        {
            const float Min=FMath::Max(2.f,BreezeMinGustSeconds);
            BreezeDuration=BreezeRandom.FRandRange(Min,FMath::Max(Min,BreezeMaxGustSeconds));
            BreezePeak=BreezeRandom.FRandRange(.7f,1.f);
            BreezeCountdown+=BreezeDuration;
        }
        else
        {
            const float Min=FMath::Max(1.f,BreezeMinQuietSeconds);
            BreezeCountdown+=BreezeRandom.FRandRange(Min,FMath::Max(Min,BreezeMaxQuietSeconds));
        }
    }
    if (!bBreezeGusting) return 0;
    // Rounded fade in/out over the entire gust, with silence between gusts.
    const float Phase=FMath::Clamp(1-BreezeCountdown/BreezeDuration,0.f,1.f);
    return BreezePeak*FMath::Square(FMath::Sin(PI*Phase));
}

void USeaplaneIslandAudioSubsystem::UpdateEngine(float DeltaSeconds)
{
    auto* Plane=Aircraft.Get();
    if (!Plane || !Plane->FlightModel)
    {
        Sources[EngineStart]->Stop(); EngineDrone->SetParameters({}); bWasStarting=false; bRunPlaying=false; return;
    }
    const auto& T=Plane->FlightModel->GetTelemetry();
    const bool Valid=T.bCompletedPhysicsValid && FMath::IsFinite(T.EngineRpm) && !T.CompletedBodyWorld.ContainsNaN();
    const bool Starting=Valid && SeaplaneAudio::IsStarting(T.EngineMode);
    if (Starting && !bWasStarting)
    {
        Sources[EngineStart]->SetVolumeMultiplier(EngineVolume); Sources[EngineStart]->Play(); ++StartupCount;
    }
    const bool Running=Valid && T.EngineMode==static_cast<int32>(SeaplanePowerplant::EMode::Run);
    if (!Starting && !Running && bWasStarting) Sources[EngineStart]->FadeOut(.25f,0);
    if (Running && bWasStarting) Sources[EngineStart]->FadeOut(.6f,0);
    const auto Design=Plane->Data?Plane->Data->PowerplantDesign.ToPOD():SeaplanePowerplant::FTuning{};
    const double RatedTorque=Design.BrakePowerW/(FMath::Max(1.0,Design.RatedRpm)*2*PI/60);
    auto Parameters=SeaplaneEngineAudio::FromTelemetry(Valid,Running,T.EngineRpm,T.EngineTorqueNm,
        T.PropellerLoadNm,RatedTorque,T.WaterFormAndSkinDragN,T.WetProbes,T.AirspeedMps);
    Parameters.Wear=EngineWear;
    // The quiet procedural rotor follows cranking RPM underneath the starter,
    // retaining phase and speed when combustion catches and the recording fades.
    EngineDrone->SetParameters(Parameters);
    bRunPlaying=Valid&&!Starting&&T.EngineRpm>50;
    bWasStarting=Starting;
}

TStatId USeaplaneIslandAudioSubsystem::GetStatId() const
{
    RETURN_QUICK_DECLARE_CYCLE_STAT(USeaplaneIslandAudioSubsystem,STATGROUP_Tickables);
}

void USeaplaneIslandAudioSubsystem::Deinitialize()
{
    bActive=false;
    for (int32 I=0;I<EngineRun&&I<Sources.Num();++I)
        if (const auto& C=Sources[I]) { C->Stop(); C->DestroyComponent(); }
    if(EngineDrone){EngineDrone->Stop();EngineDrone->DestroyComponent();EngineDrone=nullptr;}
    Sources.Empty(); TreePoints.Empty(); Aircraft.Reset();
    Super::Deinitialize();
}
