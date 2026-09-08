#include "Journey/JourneyPromptPresentation.h"
#include "Journey/SeaplaneTeleportComponent.h"

#include "CanvasItem.h"
#include "Engine/Canvas.h"
#include "Engine/CanvasRenderTarget2D.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "Misc/CommandLine.h"
#include "Misc/App.h"
#include "Misc/Parse.h"

UJourneyPromptLayer::UJourneyPromptLayer(const FObjectInitializer& ObjectInitializer)
    : Super(ObjectInitializer)
{
    StereoLayerType = SLT_FaceLocked;
    Shape = ObjectInitializer.CreateDefaultSubobject<UStereoLayerShapeQuad>(this, TEXT("PromptQuad"));
    SetRelativeLocation(FVector(150, 0, -25));
    SetQuadSize(FVector2D(110, 34.375));
    SetPriority(100);
    bSupportsDepth = false;
    bNoAlphaChannel = true;
    // Instructions change throughout play. OpenXR static-image swapchains may
    // only be acquired once; updating one again can cause CALL_ORDER_INVALID.
    bLiveTexture = true;
    SetVisibility(false);
}

void UJourneyPromptLayer::BeginPlay()
{
    bLiveTexture = true; // Also override a previously serialized component default.
    Super::BeginPlay();
    bDesktop = FParse::Param(FCommandLine::Get(), TEXT("flat"));
    // No render resource is allocated for commandlet/NullRHI physics fixtures.
    if (!bDesktop && FApp::CanEverRender())
    {
        PromptTexture = UCanvasRenderTarget2D::CreateCanvasRenderTarget2D(this, UCanvasRenderTarget2D::StaticClass(), 1024, 320);
        if (PromptTexture)
        {
            PromptTexture->ClearColor = FLinearColor(0.015f, 0.025f, 0.035f, 1);
            PromptTexture->OnCanvasRenderTargetUpdate.AddDynamic(this, &UJourneyPromptLayer::Paint);
            SetTexture(PromptTexture);
            PromptTexture->FastUpdateResource();
            MarkTextureForUpdate();
        }
    }
}

void UJourneyPromptLayer::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    SetVisibility(false);
    SetTexture(nullptr);
    if (PromptTexture) PromptTexture->OnCanvasRenderTargetUpdate.RemoveDynamic(this, &UJourneyPromptLayer::Paint);
    PromptTexture = nullptr;
    Super::EndPlay(EndPlayReason);
}

void UJourneyPromptLayer::ShowPrompt(const FString& Text, bool bPersistent)
{
    const bool bChanged = Message != Text;
    Message = Text;
    bHold = bPersistent;
    HideAtSeconds = GetWorld() ? GetWorld()->GetRealTimeSeconds() + 8.0 : 0;
    bPaintPending |= bChanged;
    SetVisibility(!bDesktop && PromptTexture && IsPromptVisible());
}

bool UJourneyPromptLayer::IsPromptVisible() const
{
    return !GetPromptText().IsEmpty();
}

void UJourneyPromptLayer::ShowTutorial(const FString& Text)
{
    bPaintPending |= Tutorial!=Text;
    Tutorial=Text;
}

FString UJourneyPromptLayer::GetPromptText() const
{
    const bool bMessageVisible=bHold||(GetWorld()&&GetWorld()->GetRealTimeSeconds()<HideAtSeconds);
    const FString Current=bMessageVisible?Message:FString();
    return Current.IsEmpty()?Tutorial:Tutorial.IsEmpty()?Current:Current+TEXT("\n\n")+Tutorial;
}

void UJourneyPromptLayer::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    // Coalesce multiple state/pointer/tutorial messages into one repaint per frame.
    // Keep the same RHI texture rather than reallocating it on each instruction.
    const FString Displayed=GetPromptText();
    if (Displayed!=LastPaintedText) bPaintPending=true;
    if (bPaintPending&&PromptTexture)
    {
        PromptTexture->FastUpdateResource();
        MarkTextureForUpdate();
        LastPaintedText=Displayed;bPaintPending=false;
    }
    SetVisibility(!bDesktop && PromptTexture && IsPromptVisible());
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
}

void UJourneyPromptLayer::DrawPrompt(UCanvas* Canvas, const FString& Text, FVector2D Origin, FVector2D Size)
{
    if (!Canvas || !GEngine || Text.IsEmpty()) return;
    FCanvasTileItem Panel(Origin, Size, FLinearColor(0.015f, 0.025f, 0.035f, 1));
    Panel.BlendMode = SE_BLEND_Opaque;
    Canvas->DrawItem(Panel);
    UFont* Font = GEngine->GetMediumFont();
    if (!Font) return;
    const float Scale = FMath::Clamp(static_cast<float>(Size.X / 1024.0), 0.65f, 1.25f) * 1.35f;
    const float Margin = 24.0f * Scale;
    TArray<FString> Paragraphs;
    Text.ParseIntoArray(Paragraphs,TEXT("\n"),false);
    TArray<FString> Lines;
    float TextWidth = 0, TextHeight = 0;
    for (const FString& Paragraph : Paragraphs)
    {
        TArray<FString> Words;Paragraph.ParseIntoArrayWS(Words);
        FString Current;
        if (Words.IsEmpty()) { Lines.Add(TEXT(""));continue; }
        for (const FString& Word : Words)
        {
            const FString Candidate = Current.IsEmpty() ? Word : Current + TEXT(" ") + Word;
            Canvas->StrLen(Font, Candidate, TextWidth, TextHeight, true);
            if (!Current.IsEmpty() && TextWidth * Scale > Size.X - Margin * 2)
            {
                Lines.Add(Current);
                Current = Word;
            }
            else Current = Candidate;
        }
        if (!Current.IsEmpty()) Lines.Add(Current);
    }
    float Y = Origin.Y + Margin;
    for (const FString& Line : Lines)
    {
        Canvas->SetDrawColor(FColor(238, 244, 246));
        const float Height = Canvas->DrawText(Font, Line, Origin.X + Margin, Y, Scale, Scale);
        Y += FMath::Max(Height, 20.0f * Scale) + 8.0f * Scale;
    }
}

void UJourneyPromptLayer::Paint(UCanvas* Canvas, int32 Width, int32 Height)
{
    DrawPrompt(Canvas, GetPromptText(), FVector2D::ZeroVector, FVector2D(Width, Height));
}

void AJourneyPromptHUD::DrawHUD()
{
    Super::DrawHUD();
    const APawn* Pawn = GetOwningPawn();
    const UJourneyPromptLayer* Prompt = Pawn ? Pawn->FindComponentByClass<UJourneyPromptLayer>() : nullptr;
    if (!Canvas || !Prompt || !Prompt->IsDesktopPrompt() || !Prompt->IsPromptVisible()) return;
    const FVector2D Size(FMath::Min(Canvas->ClipX - 48.0f, 1024.0f), 210);
    const USeaplaneTeleportComponent* Teleport = Pawn->FindComponentByClass<USeaplaneTeleportComponent>();
    // Landing feedback occupies the lower view. Keep the existing wrapping/legibility
    // bounds, but put instructions above the horizon while the player is aiming.
    const float Y = Teleport && Teleport->IsEngaged() ? 24.0f : FMath::Max(24.0f, Canvas->ClipY - Size.Y - 32.0f);
    const FVector2D Origin((Canvas->ClipX - Size.X) * 0.5f, Y);
    UJourneyPromptLayer::DrawPrompt(Canvas, Prompt->GetPromptText(), Origin, Size);
}
