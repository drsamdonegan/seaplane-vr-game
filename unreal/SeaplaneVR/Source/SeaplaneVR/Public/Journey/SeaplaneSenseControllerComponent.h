#pragma once
#include "CoreMinimal.h"
#include "Components/SceneComponent.h"
#include "InputCoreTypes.h"
#include "SeaplaneSenseControllerComponent.generated.h"

class UProceduralMeshComponent;
class UTextRenderComponent;
class UMaterialInstanceDynamic;
class UPlayerInput;

// Uses the Sense render models already installed by the local PlayStation driver.
// No driver models are copied into the game archive or source repository.
UCLASS()
class SEAPLANEVR_API USeaplaneSenseControllerComponent : public USceneComponent
{
    GENERATED_BODY()
public:
    USeaplaneSenseControllerComponent();
    void Initialize(bool bLeftHand);
    void Update(const FVector& Eye, const FVector& ViewForward, const UPlayerInput* Input, bool bTracked, bool bSeated, bool bGrabbing);
    bool HasControllerModel() const { return ModelParts.Num()>0; }
    int32 GetButtonCount() const { return Buttons.Num(); }
    int32 GetVertexCount() const { return VertexCount; }
private:
    struct FButton
    {
        FKey Key;
        FString Name,FootAction,SeatAction;
        FVector Anchor;
        int32 Part=INDEX_NONE;
        bool bDown=false,bKnown=false;
    };
    UPROPERTY(Transient) TArray<TObjectPtr<UProceduralMeshComponent>> ModelParts;
    UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Materials;
    UPROPERTY(Transient) TArray<TObjectPtr<UTextRenderComponent>> Labels;
    UPROPERTY(Transient) TArray<TObjectPtr<UProceduralMeshComponent>> Leaders;
    TArray<FLinearColor> RestColors;
    TArray<FButton> Buttons;
    bool bLeft=false;
    int32 VertexCount=0;
};
