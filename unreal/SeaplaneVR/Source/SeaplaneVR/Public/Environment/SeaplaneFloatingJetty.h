#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SeaplaneFloatingJetty.generated.h"

class UStaticMeshComponent;

// One anchored deck assembly plus a shore link. All visible pieces and collision
// belong to the same two movable mesh components; there are no loose simulated parts.
UCLASS()
class SEAPLANEVR_API ASeaplaneFloatingJetty : public AActor
{
    GENERATED_BODY()
public:
    ASeaplaneFloatingJetty();
    virtual void OnConstruction(const FTransform& Transform) override;
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    UFUNCTION(CallInEditor,BlueprintCallable,Category="Jetty") bool RefreshEditorPose();

    UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Category="Jetty") TObjectPtr<USceneComponent> AnchorRoot;
    UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Category="Jetty") TObjectPtr<UStaticMeshComponent> FloatingDeck;
    UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Category="Jetty") TObjectPtr<UStaticMeshComponent> ShoreLink;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Jetty") FVector ShoreHingeLocalCm=FVector(0,2400,102);
    UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Jetty") FVector DeckContactLocalCm=FVector(0,1300,45);
    UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Jetty",meta=(ClampMin="100")) double ShoreLinkLengthCm=1100;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Jetty|Motion",meta=(ClampMin="0",ClampMax="10")) double BobAmplitudeCm=2.5;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Jetty|Motion",meta=(ClampMin="1")) double BobPeriodSeconds=5.7;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Jetty|Motion",meta=(ClampMin="0",ClampMax="1")) double RollAmplitudeDegrees=.12;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Jetty|Motion",meta=(ClampMin="1")) double RollPeriodSeconds=7.3;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Jetty|Motion",meta=(ClampMin="0",ClampMax="10")) double MaxSurfaceTiltDegrees=3;
    UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Transient,Category="Jetty|Diagnostics") bool bWaterSampleValid=false;
    UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Transient,Category="Jetty|Diagnostics") double LastWaterHeightCm=0;

private:
    bool ApplyPose(double TimeSeconds, double WaterHeightCm, const FVector& Normal);
    FTransform AnchorWorld;
};
