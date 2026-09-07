#include "Water/WaterSurfaceSubsystem.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Water/FlatWaterProvider.h"
#include "Water/GeneratedWaterProvider.h"
#include "Water/WaveMPCV1.generated.h"
#include "SeaplaneVR.h"

namespace
{
using namespace SeaplaneWaterWaves;
bool GetWaveCollection(UWorld* World, UMaterialParameterCollection* Collection,
    UMaterialParameterCollectionInstance*& Out, FString& Error)
{
    if (!IsInGameThread() || !World || !Collection
        || Collection->GetPathName()!=TEXT("/Game/SeaplaneVR/Water/MPC_WaveV1.MPC_WaveV1"))
    { Error=TEXT("WaveV1 requires its versioned MPC and the game thread."); return false; }
    const IConsoleVariable* Defer=IConsoleManager::Get().FindConsoleVariable(TEXT("r.DeferUpdateRenderStates"));
    if (!Defer || Defer->GetInt()!=1)
    { Error=TEXT("WaveV1 requires deferred MPC updates for one coherent packet publication."); return false; }
    TArray<FName> Scalars,Vectors;
    Collection->GetParameterNames(Scalars,false); Collection->GetParameterNames(Vectors,true);
    if (Scalars.Num()!=1 || Scalars[0]!=FName(UTF8_TO_TCHAR(WaveV1ReadyName)) || Vectors.Num()!=static_cast<int32>(WaveV1VectorCount))
    { Error=TEXT("WaveV1 MPC parameter inventory does not match the generated contract."); return false; }
    for (unsigned I=0; I<WaveV1VectorCount; ++I)
        if (!Vectors.Contains(FName(UTF8_TO_TCHAR(WaveV1VectorNames[I]))))
        { Error=TEXT("WaveV1 MPC is missing a generated vector parameter."); return false; }
    Out=World->GetParameterCollectionInstance(Collection);
    if (!Out || !Out->IsCollectionValid() || Out->GetCollection()!=Collection)
    { Error=TEXT("WaveV1 MPC instance is unavailable for this world."); return false; }
    return true;
}
bool SetReady(UMaterialParameterCollectionInstance* Instance, float Value)
{
    const FName Name(UTF8_TO_TCHAR(WaveV1ReadyName)); float Readback=-1;
    return Instance->SetScalarParameterValue(Name,Value) && Instance->GetScalarParameterValue(Name,Readback) && Readback==Value;
}
bool PublishPacket(UMaterialParameterCollectionInstance* Instance, const FWaveMPCPacket& Packet)
{
    if (!SetReady(Instance,0)) return false;
    for (unsigned I=0; I<WaveV1VectorCount; ++I)
    {
        const auto& V=Packet.Vectors[I]; const FLinearColor Expected(V.X,V.Y,V.Z,V.W);
        const FName Name(UTF8_TO_TCHAR(WaveV1VectorNames[I])); FLinearColor Observed;
        if (!Instance->SetVectorParameterValue(Name,Expected) || !Instance->GetVectorParameterValue(Name,Observed)
            || Observed!=Expected) return false;
    }
    if (!SetReady(Instance,1)) return false;
    // Setters defer; enqueue one complete uniform-buffer payload after all readback.
    Instance->DeferredUpdateRenderState(false); return true;
}
}

bool UWaterSurfaceSubsystem::PrepareWaveV1Run(const SeaplaneWaterWaves::FWaterWaveSnapshot& Source,
    uint64 BodyGeneration,uint64 Epoch,double ExplicitRunOriginSeconds,UMaterialParameterCollection* Collection,FString& Error)
{
    using namespace SeaplaneWaterWaves;
    if (!IsInGameThread() || !bWaveV1Requested || PreparedWaveProvider || !Cast<UFlatWaterProvider>(ProviderObject.Get()))
    { Error=TEXT("PrepareWaveV1Run requires explicit opt-in, a retired prior run and the flat starting provider."); return false; }
    auto Candidate=Source; Candidate.TimeOriginSeconds=ExplicitRunOriginSeconds;
    SeaplaneWaterSync::FWaterClock CandidateClock;
    if (!SeaplaneWaveValidate(Candidate) || !CandidateClock.Begin(BodyGeneration,Epoch,ExplicitRunOriginSeconds))
    { Error=TEXT("WaveV1 snapshot or explicit clock identity is invalid."); return false; }
    UMaterialParameterCollectionInstance* Instance=nullptr;
    if (!GetWaveCollection(GetWorld(),Collection,Instance,Error)) return false;
    UGeneratedWaterProvider* Provider=NewObject<UGeneratedWaterProvider>(this);
    if (!Provider->ConfigureOnGameThread(Candidate) || !SetReady(Instance,0))
    { Error=TEXT("WaveV1 provider preparation or Ready=0 readback failed."); return false; }
    Instance->DeferredUpdateRenderState(false);
    FlatSeaLevelBeforeWaveCm=CastChecked<UFlatWaterProvider>(ProviderObject.Get())->SeaLevelCm;
    PreparedWaveProvider=Provider; WaveCollection=Collection; WaveClock=CandidateClock;
    UE_LOG(LogSeaplaneWater,Display,TEXT("WAVE_V1_PREPARED schema=%s equations=%s body=%llu epoch=%llu origin_s=%.9f acceptance_eligible=false"),
        UTF8_TO_TCHAR(WaveV1SchemaHash),UTF8_TO_TCHAR(WaveV1EquationHash),BodyGeneration,Epoch,ExplicitRunOriginSeconds);
    Error.Reset(); return true;
}

bool UWaterSurfaceSubsystem::BuildPhysicsSnapshot(SeaplaneWaterWaves::FWaterWaveSnapshot& Out,FString& Error) const
{
    using namespace SeaplaneWaterWaves;
    if (!IsInGameThread()) { Error=TEXT("Water physics snapshots must be copied on the game thread."); return false; }
    if (PreparedWaveProvider)
    {
        if (!PreparedWaveProvider->BuildPhysicsSnapshot(Out)) { Error=TEXT("Prepared wave snapshot is unavailable."); return false; }
        Error.Reset(); return true;
    }
    if (const UFlatWaterProvider* Flat=Cast<UFlatWaterProvider>(ProviderObject.Get()))
    {
        auto Candidate=SeaplaneWaveDefaults(); Candidate.SeaLevelM=Flat->SeaLevelCm/100.0;
        for (WUInt I=0;I<Candidate.WaveCount;++I) Candidate.Waves[I].AmplitudeM=0;
        if (!SeaplaneWaveValidate(Candidate)) { Error=TEXT("Flat provider contains invalid sea level."); return false; }
        Out=Candidate; Error.Reset(); return true;
    }
    Error=TEXT("Active provider does not support a pure physics snapshot; no flat fallback was substituted."); return false;
}

bool UWaterSurfaceSubsystem::PublishCompletedWaveStep(const SeaplaneWaterSync::FCompletedPhysicsStep& Step,
    double AnchorWorldXM,double AnchorWorldYM,FString& Error)
{
    using namespace SeaplaneWaterWaves;
    if (!IsInGameThread() || !PreparedWaveProvider)
    { Error=TEXT("No prepared WaveV1 run on the game thread."); return false; }
    auto CandidateClock=WaveClock;
    const auto Status=CandidateClock.Advance(Step);
    if (Status!=SeaplaneWaterSync::EClockStatus::Ok)
    { Error=FString::Printf(TEXT("WaveV1 rejected incomplete, stale or faulted clock publication (%d)."),static_cast<int32>(Status)); return false; }
    FWaterWaveSnapshot Snapshot; FWaveMPCPacket Packet;
    if (!PreparedWaveProvider->BuildPhysicsSnapshot(Snapshot)
        || !BuildWaveV1Packet(Snapshot,AnchorWorldXM,AnchorWorldYM,CandidateClock.CompletedSimulationTimeSeconds,Packet))
    { Error=TEXT("WaveV1 packet evaluation/rebase failed."); return false; }
    UMaterialParameterCollectionInstance* Instance=nullptr;
    if (!GetWaveCollection(GetWorld(),WaveCollection,Instance,Error)) return false;
    if (!PublishPacket(Instance,Packet))
    {
        SetReady(Instance,0); Instance->DeferredUpdateRenderState(false);
        Error=TEXT("WaveV1 packet/readback failed; stop the run before another physics step."); return false;
    }
    const bool bFirst=!WaveClock.bHasCompletedStep;
    WaveClock=CandidateClock; ProviderObject=PreparedWaveProvider.Get();
    if (bFirst) UE_LOG(LogSeaplaneWater,Display,TEXT("WAVE_V1_ACTIVE body=%llu epoch=%llu callback=%llu completed_s=%.9f acceptance_eligible=false"),
        Step.BodyGeneration,Step.Epoch,Step.CallbackSequence,WaveClock.CompletedSimulationTimeSeconds);
    Error.Reset(); return true;
}

bool UWaterSurfaceSubsystem::EndWaveV1Run(bool bRetirementFenceObserved,FString& Error)
{
    if (!IsInGameThread() || !bRetirementFenceObserved)
    { Error=TEXT("EndWaveV1Run requires the physics retirement fence before changing provider or clock."); return false; }
    if (!PreparedWaveProvider) { Error.Reset(); return true; }
    UMaterialParameterCollectionInstance* Instance=nullptr;
    if (!GetWaveCollection(GetWorld(),WaveCollection,Instance,Error) || !SetReady(Instance,0)) return false;
    Instance->DeferredUpdateRenderState(false);
    UFlatWaterProvider* Flat=NewObject<UFlatWaterProvider>(this); Flat->SeaLevelCm=FlatSeaLevelBeforeWaveCm;
    ProviderObject=Flat; PreparedWaveProvider=nullptr; WaveCollection=nullptr; WaveClock={};
    Error.Reset(); return true;
}
