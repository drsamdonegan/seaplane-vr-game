#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "SeaplaneAircraftPresentationComponent.generated.h"

class ASeaplaneJourneyAircraft;
class UStaticMeshComponent;
class USceneComponent;

// Opt-in Journey BP component. Reads completed physics and the existing router;
// affects only authored NoCollision visual parts. The diagnostic pawn is untouched.
UCLASS(ClassGroup=(Seaplane), meta=(BlueprintSpawnableComponent))
class SEAPLANEVR_API USeaplaneAircraftPresentationComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    USeaplaneAircraftPresentationComponent();
    virtual void BeginPlay() override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType,
        FActorComponentTickFunction* ThisTickFunction) override;

    // Match VRExplorerCharacter's reviewed hand travels. These do not change input.
    UPROPERTY(EditAnywhere, Category="Presentation|Controls") double StickTravelCm = 12.0;
    UPROPERTY(EditAnywhere, Category="Presentation|Controls") double ThrottleTravelCm = 18.0;
    // Recovered Stick mesh: 45 cm tall, saved origin at its centre, base at -22.5.
    UPROPERTY(EditAnywhere, Category="Presentation|Controls") double StickHeightCm = 45.0;
    UPROPERTY(EditAnywhere, Category="Presentation|Controls") FVector StickBaseLocalCm = FVector(0, 0, -22.5);
    // Retained serialized legacy settings; ignored by solver-driven presentation.
    UPROPERTY(EditAnywhere, Category="Presentation|Propeller") double VisualIdleFraction = 0.3;
    UPROPERTY(EditAnywhere, Category="Presentation|Propeller") double VisualSpoolUpSeconds = 0.35;
    UPROPERTY(EditAnywhere, Category="Presentation|Propeller") double VisualSpoolDownSeconds = 0.8;
    // Completed solver RPM mirror. The separate authored tachometer is still INOP.
    UPROPERTY(Transient, BlueprintReadOnly, Category="Presentation|Propeller") double VisualRpm = 0;
    UPROPERTY(Transient, BlueprintReadOnly, Category="Presentation") bool bPresentationReady = false;
    UPROPERTY(Transient, BlueprintReadOnly, Category="Presentation") FString PresentationError;

private:
    enum EPart : uint8 { AileronL, AileronR, Elevator, Rudder, Stick, Throttle, PropHub, PropDisc, PartCount };
    struct FPart
    {
        TWeakObjectPtr<UStaticMeshComponent> Component;
        TWeakObjectPtr<USceneComponent> Parent;
        FTransform Rest;
    };
    FPart Parts[PartCount];
    TWeakObjectPtr<ASeaplaneJourneyAircraft> Aircraft;
    uint64 BodyGeneration = 0, Epoch = 0, CallbackSequence = 0;
    double LastCompletedSeconds = 0, PropPhaseRad = 0;
    bool bHaveClock = false;

    bool ValidateParts(FString& Reason) const;
    bool ValidateSettings() const;
    void Fail(const FString& Reason);
    void NeutralVisuals();
    void ApplyControls(double Pitch, double Roll, double Yaw, double ThrottleValue, double DeflectionRad);
};
