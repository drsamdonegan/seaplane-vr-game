#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Journey/SeaplaneInstrumentMath.h"
#include "SeaplaneInstrumentComponent.generated.h"

class ASeaplaneJourneyAircraft;
class UStaticMeshComponent;

// Opt-in per-aircraft visual presentation. No global MPC, physics or input writes.
UCLASS(ClassGroup=(Seaplane), meta=(BlueprintSpawnableComponent))
class SEAPLANEVR_API USeaplaneInstrumentComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    USeaplaneInstrumentComponent();
    virtual void BeginPlay() override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType,
        FActorComponentTickFunction* ThisTickFunction) override;

    UPROPERTY(Transient, BlueprintReadOnly, Category="Instruments") bool bInstrumentsReady = false;
    UPROPERTY(Transient, BlueprintReadOnly, Category="Instruments") bool bInstrumentDataValid = false;
    UPROPERTY(Transient, BlueprintReadOnly, Category="Instruments") FString InstrumentError;
    UPROPERTY(Transient, BlueprintReadOnly, Category="Instruments") double AirspeedKnots = 0;
    UPROPERTY(Transient, BlueprintReadOnly, Category="Instruments") double AltitudeFeet = 0;
    UPROPERTY(Transient, BlueprintReadOnly, Category="Instruments") double VerticalSpeedFpm = 0;
    UPROPERTY(Transient, BlueprintReadOnly, Category="Instruments") double HeadingDeg = 0;
    UPROPERTY(Transient, BlueprintReadOnly, Category="Instruments") double SideslipDeg = 0;
    UPROPERTY(Transient, BlueprintReadOnly, Category="Instruments") double EngineRpm = 0;

private:
    TWeakObjectPtr<ASeaplaneJourneyAircraft> Aircraft;
    TWeakObjectPtr<UStaticMeshComponent> Panel;
    TWeakObjectPtr<UStaticMeshComponent> Needles[SeaplaneInstruments::Count];
    TWeakObjectPtr<UStaticMeshComponent> DataFlag;
    FTransform Rest[SeaplaneInstruments::Count];
    SeaplaneInstruments::FState State;
    bool ValidateParts(FString& Reason) const;
    bool ConfigurePanelBounds(FString& Reason);
    void SetDataVisible(bool bValid);
    void Fail(const FString& Reason);
};
