#pragma once
#include "CoreMinimal.h"
#include "Components/SynthComponent.h"
#include "Audio/SeaplaneEngineDrone.h"
#include <atomic>
#include "SeaplaneEngineSynthComponent.generated.h"

// Independent bounded audio targets. No physics or UObject is read on the mixer.
struct FSeaplaneEngineAudioTargets
{
    std::atomic<double> Rpm{0},Combustion{0},Load{0},Water{0},Air{0},Wear{.65};
};
UCLASS()
class SEAPLANEVR_API USeaplaneEngineSynthComponent : public USynthComponent
{
    GENERATED_BODY()
public:
    USeaplaneEngineSynthComponent(const FObjectInitializer& Initializer);
    void SetParameters(const SeaplaneEngineAudio::FParameters& Parameters);
    SeaplaneEngineAudio::FParameters GetParameters() const;
protected:
    virtual ISoundGeneratorPtr CreateSoundGenerator(const FSoundGeneratorInitParams& Params) override;
private:
    TSharedPtr<FSeaplaneEngineAudioTargets,ESPMode::ThreadSafe> Targets;
};
