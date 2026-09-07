#include "Journey/SeaplaneInstrumentComponent.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Journey/SeaplaneJourneyAircraft.h"

DEFINE_LOG_CATEGORY_STATIC(LogSeaplaneInstruments, Log, All);

USeaplaneInstrumentComponent::USeaplaneInstrumentComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.TickGroup = TG_PostUpdateWork;
    PrimaryComponentTick.bTickEvenWhenPaused = false;
}

bool USeaplaneInstrumentComponent::ValidateParts(FString& Reason) const
{
    const auto* Owner = Aircraft.Get();
    if (!Owner || !Owner->PhysicsBody || !Panel.IsValid() || Panel->GetAttachParent() != Owner->PhysicsBody)
    { Reason = TEXT("instrument panel owner/parent missing"); return false; }
    auto Valid = [Owner](const UStaticMeshComponent* C)
    {
        return C && C->GetOwner() == Owner && C->IsRegistered() && C->GetStaticMesh()
            && C->GetMobility() == EComponentMobility::Movable && !C->IsSimulatingPhysics()
            && !C->BodyInstance.bAutoWeld && C->GetCollisionEnabled() == ECollisionEnabled::NoCollision
            && C->GetRelativeScale3D().Equals(FVector::OneVector, 1e-6) && !C->GetRelativeTransform().ContainsNaN();
    };
    if (!Valid(Panel.Get()) || !Valid(DataFlag.Get()) || DataFlag->GetAttachParent() != Panel.Get())
    { Reason = TEXT("panel or DATA flag violates nonphysical visual contract"); return false; }
    for (const auto& Needle : Needles)
        if (!Valid(Needle.Get()) || Needle->GetAttachParent() != Panel.Get())
        { Reason = TEXT("needle violates nonphysical visual contract"); return false; }
    return true;
}

void USeaplaneInstrumentComponent::SetDataVisible(bool bValid)
{
    bInstrumentDataValid = bValid;
    for (auto& Needle : Needles)
        if (Needle.IsValid()) { Needle->SetVisibility(bValid, false); Needle->SetHiddenInGame(!bValid, false); }
    if (DataFlag.IsValid()) { DataFlag->SetVisibility(!bValid, false); DataFlag->SetHiddenInGame(bValid, false); }
}

bool USeaplaneInstrumentComponent::ConfigurePanelBounds(FString& Reason)
{
    // Thin independent query boxes were falsely occluded by nearby cockpit
    // geometry on D3D11. All dial parts live within the panel, so cull them as
    // one panel-sized group. Do not disable global culling or enlarge the world.
    if (Panel->bUseAttachParentBound)
    { Reason = TEXT("instrument Panel must own its bounds"); return false; }
    const FBox PanelBox = Panel->GetStaticMesh()->GetBoundingBox();
    auto Enclosed = [&PanelBox](const FBox& Box)
    {
        return Box.IsValid && !Box.Min.ContainsNaN() && !Box.Max.ContainsNaN()
            && PanelBox.IsInsideOrOn(Box.Min) && PanelBox.IsInsideOrOn(Box.Max);
    };
    for (uint8 I = 0; I < SeaplaneInstruments::Count; ++I)
        if (!Enclosed(SeaplaneInstruments::NeedleSweepBounds(Needles[I]->GetStaticMesh()->GetBoundingBox(), Rest[I])))
        { Reason = TEXT("full needle sweep escapes Panel bounds"); return false; }
    if (!Enclosed(DataFlag->GetStaticMesh()->GetBoundingBox().TransformBy(DataFlag->GetRelativeTransform())))
    { Reason = TEXT("DATA placard escapes Panel bounds"); return false; }
    auto Share = [](UStaticMeshComponent* C)
    {
        C->bUseAttachParentBound = true;
        C->UpdateBounds();
        C->MarkRenderTransformDirty();
    };
    for (auto& Needle : Needles) Share(Needle.Get());
    Share(DataFlag.Get());
    return true;
}

void USeaplaneInstrumentComponent::Fail(const FString& Reason)
{
    SetDataVisible(false);
    bInstrumentsReady = false; InstrumentError = Reason;
    SetComponentTickEnabled(false);
    UE_LOG(LogSeaplaneInstruments, Error, TEXT("SEAPLANE_INSTRUMENTS_FAILED %s: %s"), *GetPathName(), *Reason);
}

void USeaplaneInstrumentComponent::BeginPlay()
{
    Super::BeginPlay();
    Aircraft = Cast<ASeaplaneJourneyAircraft>(GetOwner());
    if (!Aircraft.IsValid() || !Aircraft->FlightModel) { Fail(TEXT("Journey flight model required")); return; }
    TArray<USeaplaneInstrumentComponent*> Presenters; GetOwner()->GetComponents(Presenters);
    if (Presenters.Num() != 1) { Fail(TEXT("exactly one instrument presenter required")); return; }
    static const TCHAR* Names[]{TEXT("Airspeed"),TEXT("Altitude"),TEXT("VerticalSpeed"),TEXT("Heading"),TEXT("Sideslip"),TEXT("RPM")};
    TArray<UStaticMeshComponent*> Components; GetOwner()->GetComponents(Components);
    for (auto* C : Components)
    {
        if (C->ComponentHasTag(TEXT("seaplane-part:Panel")))
        {
            if (Panel.IsValid()) { Fail(TEXT("duplicate Panel tag")); return; }
            Panel = C;
        }
        int32 Matches = 0;
        for (uint8 I = 0; I < SeaplaneInstruments::Count; ++I)
            if (C->ComponentHasTag(FName(FString(TEXT("seaplane-instrument:")) + Names[I])))
            {
                if (++Matches > 1 || Needles[I].IsValid()) { Fail(TEXT("ambiguous needle tag")); return; }
                Needles[I] = C; Rest[I] = C->GetRelativeTransform();
            }
        if (C->ComponentHasTag(TEXT("seaplane-instrument:DataFlag")))
        {
            if (Matches || DataFlag.IsValid()) { Fail(TEXT("ambiguous DATA flag tag")); return; }
            DataFlag = C;
        }
    }
    FString Reason;
    if (!ValidateParts(Reason)) { Fail(Reason); return; }
    if (!ConfigurePanelBounds(Reason)) { Fail(Reason); return; }
    SetDataVisible(false);
    AddTickPrerequisiteActor(GetOwner());
    bInstrumentsReady = true;
    UE_LOG(LogSeaplaneInstruments, Display, TEXT("SEAPLANE_INSTRUMENTS_READY %s; six completed-physics instruments; shaft RPM"), *GetPathName());
}

void USeaplaneInstrumentComponent::TickComponent(float DeltaTime, ELevelTick TickType,
    FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    if (!bInstrumentsReady) return;
    FString Reason;
    if (!ValidateParts(Reason)) { Fail(Reason); return; }
    auto* Flight = Aircraft->FlightModel.Get();
    if (!Flight) { Fail(TEXT("flight model removed")); return; }
    const auto Publication = State.Update(Flight->GetTelemetry(), Flight->GetCompletedPhysicsStep(), DeltaTime);
    if (Publication == SeaplaneInstruments::EPublication::Invalid) { SetDataVisible(false); return; }
    if (Publication == SeaplaneInstruments::EPublication::Hold) return;
    const auto& R = State.Readings;
    AirspeedKnots = R.Values[SeaplaneInstruments::Airspeed]; AltitudeFeet = R.Values[SeaplaneInstruments::Altitude];
    VerticalSpeedFpm = R.Values[SeaplaneInstruments::VerticalSpeed]; HeadingDeg = R.Values[SeaplaneInstruments::Heading];
    SideslipDeg = R.Values[SeaplaneInstruments::Sideslip]; EngineRpm = R.Values[SeaplaneInstruments::RPM];
    for (uint8 I = 0; I < SeaplaneInstruments::Count; ++I)
    {
        FTransform Pose = Rest[I];
        Pose.SetRotation(Rest[I].GetRotation() * SeaplaneInstruments::NeedleRotation(R.AnglesDeg[I]));
        Needles[I]->SetRelativeTransform(Pose, false);
    }
    SetDataVisible(true);
}
