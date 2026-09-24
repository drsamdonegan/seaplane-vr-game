#include "Journey/JourneyPromptPresentation.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

// The player explicitly disabled ALL tips and the grey text panel. Keep the
// reflected component/API for saved assets, but never allocate or present UI.
UJourneyPromptLayer::UJourneyPromptLayer(const FObjectInitializer& Initializer):Super(Initializer)
{
    SetVisibility(false);bLiveTexture=true;
}
void UJourneyPromptLayer::BeginPlay()
{
    Super::BeginPlay();
    bDesktop=FParse::Param(FCommandLine::Get(),TEXT("flat"));
    SetVisibility(false);SetTexture(nullptr);PromptTexture=nullptr;
}
void UJourneyPromptLayer::EndPlay(const EEndPlayReason::Type Reason)
{
    SetVisibility(false);SetTexture(nullptr);PromptTexture=nullptr;
    Super::EndPlay(Reason);
}
void UJourneyPromptLayer::ShowPrompt(const FString&,bool)
{
    Message.Reset();SetVisibility(false);
}
void UJourneyPromptLayer::ShowTutorial(const FString&)
{
    Tutorial.Reset();SetVisibility(false);
}
bool UJourneyPromptLayer::IsPromptVisible() const {return false;}
FString UJourneyPromptLayer::GetPromptText() const {return FString();}
void UJourneyPromptLayer::TickComponent(float Dt,ELevelTick Tick,FActorComponentTickFunction* Function)
{
    SetVisibility(false);
    Super::TickComponent(Dt,Tick,Function);
}
void UJourneyPromptLayer::Paint(UCanvas*,int32,int32) {}
void UJourneyPromptLayer::DrawPrompt(UCanvas*,const FString&,FVector2D,FVector2D) {}
void AJourneyPromptHUD::DrawHUD() {Super::DrawHUD();}
