#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "SeaplanePointerComponent.generated.h"

class UStaticMeshComponent;
class UMaterialInstanceDynamic;

// A visible aim ray. Selection always repeats the world query on the click frame.
UCLASS(ClassGroup=(Journey))
class SEAPLANEVR_API USeaplanePointerComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    USeaplanePointerComponent();
    virtual void BeginPlay() override;
    bool UpdateRay(const FTransform& Aim, AActor* Target, float RangeCm);
    void Hide();
    static bool TraceSelectable(UWorld* World, AActor* Owner, const FTransform& Aim,
        AActor* Target, float RangeCm, FHitResult& Hit);
private:
    UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Ray;
    UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Dot;
    UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> Material;
};
