#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "SeaplaneCockpitInteractionComponent.generated.h"

class ASeaplaneJourneyAircraft;
class UPrimitiveComponent;
class UTextRenderComponent;
class UMaterialInstanceDynamic;
struct FHitResult;

enum class ECockpitControl : uint8 { None, Engine, Mooring, Ramp, TrimUp, TrimDown, Exit, Recenter, Throttle, Stick, Rudder };

// Runtime cockpit hardware. Only the explorer can operate it; visuals never own
// input or apply forces. Selection has no physics shapes or welded components.
UCLASS(ClassGroup=(Journey))
class SEAPLANEVR_API USeaplaneCockpitInteractionComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    USeaplaneCockpitInteractionComponent();
    virtual void BeginPlay() override;
    void Initialize();
    void UpdateVisuals(bool EngineCommand, float Throttle, float Rudder, float TrimRate, ECockpitControl LeftHover, ECockpitControl RightHover);
    ECockpitControl Pick(AActor* Player, const FTransform& Aim, const FVector& HandWorld,
        float Throttle, float Rudder, FHitResult& Hit, bool GrabsOnly=false) const;
    FTransform GripInPhysics(ECockpitControl Id, float Throttle=0, float Rudder=0) const;
    static bool IsGrabbable(ECockpitControl Id);
    static const TCHAR* Name(ECockpitControl Id);
    static FString Instruction(ECockpitControl Id);
    bool IsReady() const { return bReady; }
    static constexpr float RudderTravelCm=10;
private:
    TWeakObjectPtr<ASeaplaneJourneyAircraft> Aircraft;
    struct FControl
    {
        ECockpitControl Id=ECockpitControl::None;
        FVector Position=FVector::ZeroVector, Extent=FVector(3,6,4);
        TWeakObjectPtr<UPrimitiveComponent> Moving;
        TWeakObjectPtr<UPrimitiveComponent> Stem;
        TWeakObjectPtr<UMaterialInstanceDynamic> CueMaterial;
        FTransform Rest=FTransform::Identity;
        bool bFollowsImportedHandle=false;
        bool bHovered=false;
    };
    TArray<FControl> Controls;
    UPROPERTY(Transient) TArray<TObjectPtr<UActorComponent>> Hardware;
    bool bReady=false;
};
