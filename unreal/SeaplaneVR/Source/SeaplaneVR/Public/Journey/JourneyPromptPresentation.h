#pragma once

#include "CoreMinimal.h"
#include "Components/StereoLayerComponent.h"
#include "GameFramework/HUD.h"
#include "JourneyPromptPresentation.generated.h"

class UCanvas;
class UCanvasRenderTarget2D;

// Reflected compatibility component for saved assets. All prompt surfaces are
// permanently disabled; gameplay diagnostics belong to the explorer instead.
UCLASS(ClassGroup=(Journey), meta=(BlueprintSpawnableComponent))
class SEAPLANEVR_API UJourneyPromptLayer : public UStereoLayerComponent
{
    GENERATED_BODY()
public:
    UJourneyPromptLayer(const FObjectInitializer& ObjectInitializer);
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
    void ShowPrompt(const FString& Text, bool bPersistent);
    void ShowTutorial(const FString& Text);
    bool IsPromptVisible() const;
    bool IsDesktopPrompt() const { return bDesktop; }
    FString GetPromptText() const;
    static void DrawPrompt(UCanvas* Canvas, const FString& Text, FVector2D Origin, FVector2D Size);

private:
    UFUNCTION() void Paint(UCanvas* Canvas, int32 Width, int32 Height);
    UPROPERTY(Transient) TObjectPtr<UCanvasRenderTarget2D> PromptTexture;
    FString Message;
    FString Tutorial,LastPaintedText;
    bool bPaintPending=false;
    double HideAtSeconds = 0;
    bool bHold = true, bDesktop = false;
};

UCLASS()
class SEAPLANEVR_API AJourneyPromptHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
};
