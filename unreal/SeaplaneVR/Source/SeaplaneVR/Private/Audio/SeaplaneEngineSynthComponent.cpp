#include "Audio/SeaplaneEngineSynthComponent.h"

namespace
{
class FEngineGenerator final : public ISoundGenerator
{
public:
    FEngineGenerator(double Rate,TSharedPtr<FSeaplaneEngineAudioTargets,ESPMode::ThreadSafe> InTargets)
        :Drone(Rate),Targets(MoveTemp(InTargets)){}
    virtual int32 OnGenerateAudio(float* Out,int32 Count) override
    {
        Drone.SetTarget({Targets->Rpm.load(),Targets->Combustion.load(),Targets->Load.load(),Targets->Water.load(),Targets->Air.load(),Targets->Wear.load()});
        Drone.Render(Out,Count);return Count;
    }
    virtual int32 GetNumChannels() const override {return 1;}
private:
    SeaplaneEngineAudio::FDrone Drone;
    TSharedPtr<FSeaplaneEngineAudioTargets,ESPMode::ThreadSafe> Targets;
};
}
USeaplaneEngineSynthComponent::USeaplaneEngineSynthComponent(const FObjectInitializer& Initializer):Super(Initializer)
{
    NumChannels=1;bAutoActivate=false;bAutoDestroy=false;bStopWhenOwnerDestroyed=true;
    Targets=MakeShared<FSeaplaneEngineAudioTargets,ESPMode::ThreadSafe>();
}
void USeaplaneEngineSynthComponent::SetParameters(const SeaplaneEngineAudio::FParameters& P)
{
    Targets->Rpm.store(P.Rpm);Targets->Combustion.store(P.Combustion);Targets->Load.store(P.Load);
    Targets->Water.store(P.Water);Targets->Air.store(P.Air);
    Targets->Wear.store(P.Wear);
}
SeaplaneEngineAudio::FParameters USeaplaneEngineSynthComponent::GetParameters() const
{
    return {Targets->Rpm.load(),Targets->Combustion.load(),Targets->Load.load(),Targets->Water.load(),Targets->Air.load(),Targets->Wear.load()};
}
ISoundGeneratorPtr USeaplaneEngineSynthComponent::CreateSoundGenerator(const FSoundGeneratorInitParams& Params)
{
    return MakeShared<FEngineGenerator,ESPMode::ThreadSafe>(Params.SampleRate,Targets);
}
