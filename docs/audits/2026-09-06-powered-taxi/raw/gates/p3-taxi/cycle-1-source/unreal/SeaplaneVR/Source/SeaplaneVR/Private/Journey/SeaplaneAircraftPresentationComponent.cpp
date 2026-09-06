#include "Journey/SeaplaneAircraftPresentationComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/BoxComponent.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Flight/SeaplaneAircraftDataAsset.h"
#include "Flight/SeaplaneFlightModelComponent.h"
#include "Journey/SeaplaneJourneyAircraft.h"
#include "Journey/SeaplanePresentationMath.h"
#include "Journey/SeaplaneCockpitControlMath.h"

DEFINE_LOG_CATEGORY_STATIC(LogSeaplanePresentation, Log, All);

USeaplaneAircraftPresentationComponent::USeaplaneAircraftPresentationComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.TickGroup = TG_PostUpdateWork;
    PrimaryComponentTick.bTickEvenWhenPaused = false;
}

bool USeaplaneAircraftPresentationComponent::ValidateSettings() const
{
    const double Values[]{StickTravelCm, ThrottleTravelCm, StickHeightCm, VisualIdleFraction,
        VisualSpoolUpSeconds, VisualSpoolDownSeconds};
    for (double V : Values) if (!FMath::IsFinite(V)) return false;
    return !StickBaseLocalCm.ContainsNaN() && StickTravelCm > 0 && ThrottleTravelCm > 0
        && StickHeightCm > FMath::Sqrt(2.0) * StickTravelCm
        && VisualIdleFraction >= 0 && VisualIdleFraction <= 1
        && VisualSpoolUpSeconds > 0 && VisualSpoolDownSeconds > 0;
}

bool USeaplaneAircraftPresentationComponent::ValidateParts(FString& Reason) const
{
    const auto* Owner = Aircraft.Get();
    if (!Owner || !Owner->PhysicsBody) { Reason = TEXT("Journey owner/body missing"); return false; }
    for (uint8 I = 0; I < PartCount; ++I)
    {
        const auto* C = Parts[I].Component.Get();
        const auto* ExpectedParent = I == PropDisc ? static_cast<const USceneComponent*>(Parts[PropHub].Component.Get())
            : static_cast<const USceneComponent*>(Owner->PhysicsBody.Get());
        if (!C || C->GetOwner() != Owner || !C->IsRegistered() || !C->GetStaticMesh()
            || C->GetAttachParent() != ExpectedParent || C->GetAttachParent() != Parts[I].Parent.Get()
            || C->GetMobility() != EComponentMobility::Movable || C->IsSimulatingPhysics()
            || C->BodyInstance.bAutoWeld || C->GetCollisionEnabled() != ECollisionEnabled::NoCollision
            || !C->GetRelativeScale3D().Equals(FVector::OneVector, 1e-6)
            || C->GetRelativeTransform().ContainsNaN())
        { Reason = FString::Printf(TEXT("invalid visual part %u (mesh/parent/scale/mobility/nonphysical contract)"), I); return false; }
    }
    return true;
}

void USeaplaneAircraftPresentationComponent::Fail(const FString& Reason)
{
    bPresentationReady = false;
    PresentationError = Reason;
    VisualRpm = 0;
    SetComponentTickEnabled(false);
    // Do not move a component after its nonphysical contract has been invalidated.
    UE_LOG(LogSeaplanePresentation, Error, TEXT("SEAPLANE_PRESENTATION_FAILED %s: %s"), *GetPathName(), *Reason);
}

void USeaplaneAircraftPresentationComponent::BeginPlay()
{
    Super::BeginPlay();
    Aircraft = Cast<ASeaplaneJourneyAircraft>(GetOwner());
    if (!Aircraft.IsValid() || !ValidateSettings()) { Fail(TEXT("Journey owner or presentation settings invalid")); return; }
    TArray<USeaplaneAircraftPresentationComponent*> Presenters;
    GetOwner()->GetComponents(Presenters);
    if (Presenters.Num() != 1) { Fail(TEXT("expected one presentation component")); return; }
    static const TCHAR* Names[PartCount]{TEXT("AileronL"), TEXT("AileronR"), TEXT("Elevator"), TEXT("Rudder"),
        TEXT("Stick"), TEXT("Throttle"), TEXT("PropHub"), TEXT("PropDisc")};
    TArray<UStaticMeshComponent*> Components;
    GetOwner()->GetComponents(Components);
    for (auto* C : Components)
    {
        int32 Matches = 0;
        for (uint8 I = 0; I < PartCount; ++I)
            if (C->ComponentHasTag(FName(FString(TEXT("seaplane-part:")) + Names[I])))
            {
                if (++Matches > 1 || Parts[I].Component.IsValid()) { Fail(TEXT("ambiguous canonical part tags")); return; }
                Parts[I].Component = C;
                Parts[I].Parent = C->GetAttachParent();
                Parts[I].Rest = C->GetRelativeTransform();
            }
    }
    FString Reason;
    if (!ValidateParts(Reason)) { Fail(Reason); return; }
    // No reviewed blurred prop material exists. Keep the obsolete opaque disc hidden
    // and inherit its parent's rotation exactly once; never animate it independently.
    Parts[PropDisc].Component->SetHiddenInGame(true, false);
    Parts[PropDisc].Component->SetVisibility(false, false);
    AddTickPrerequisiteActor(GetOwner()); // Journey tick already follows FlightModel's completed publication.
    bPresentationReady = true;
    UE_LOG(LogSeaplanePresentation, Display, TEXT("SEAPLANE_PRESENTATION_READY %s; VisualRpm is a proxy; PropDisc hidden"), *GetPathName());
}

void USeaplaneAircraftPresentationComponent::ApplyControls(double Pitch, double Roll, double Yaw,
    double ThrottleValue, double DeflectionRad)
{
    using namespace SeaplanePresentationMath;
    const FQuat Rotations[]{AileronLeft(Roll * DeflectionRad), AileronRight(Roll * DeflectionRad),
        SeaplanePresentationMath::Elevator(Pitch * DeflectionRad), SeaplanePresentationMath::Rudder(Yaw * DeflectionRad),
        SeaplanePresentationMath::Stick(Pitch, Roll, StickTravelCm, StickHeightCm)};
    for (uint8 I = AileronL; I <= Stick; ++I)
        Parts[I].Component->SetRelativeTransform(AroundPivot(Parts[I].Rest, Rotations[I],
            I == Stick ? StickBaseLocalCm : FVector::ZeroVector), false);
    const FTransform Lever = SeaplaneCockpitControls::ThrottlePose(Parts[Throttle].Rest, ThrottleValue, ThrottleTravelCm);
    Parts[Throttle].Component->SetRelativeTransform(Lever, false);
}

void USeaplaneAircraftPresentationComponent::NeutralVisuals()
{
    ApplyControls(0, 0, 0, 0, 0);
    VisualRpm = 0;
    bHaveClock = false; // fresh arm establishes its own visual baseline; no pause catch-up.
}

void USeaplaneAircraftPresentationComponent::TickComponent(float DeltaTime, ELevelTick TickType,
    FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    FString Reason;
    if (!bPresentationReady) return;
    if (!ValidateParts(Reason) || !ValidateSettings()) { Fail(Reason.IsEmpty() ? TEXT("settings invalidated") : Reason); return; }
    auto* Owner = Aircraft.Get();
    if (!Owner->FlightModel || !Owner->InputRouter || !Owner->Data) { Fail(TEXT("flight/router/data missing")); return; }
    const auto& T = Owner->FlightModel->GetTelemetry();
    const auto Step = Owner->FlightModel->GetCompletedPhysicsStep();
    const double Completed = Step.SimulationTimeSeconds + Step.DeltaSeconds;
    if (!T.bCompletedPhysicsValid || !T.bControlsReady || T.bSawNonFinite || Step.Faults
        || !Step.bPostIntegrateObserved || !Step.bSceneCompletionObserved || !Step.BodyGeneration || !Step.Epoch
        || !Step.CallbackSequence || Step.CallbackSequence != Step.ObservedLatestCompletedSequence
        || !FMath::IsFinite(Completed) || !FMath::IsFinite(Step.DeltaSeconds) || Step.DeltaSeconds <= 0
        || !FMath::IsFinite(T.CompletedSimulationTimeSeconds)
        || FMath::Abs(Completed - T.CompletedSimulationTimeSeconds) > 1e-7)
    { NeutralVisuals(); return; }
    // Duplicate publication (including pause/sleep) holds all presentation state.
    if (bHaveClock && BodyGeneration == Step.BodyGeneration && Epoch == Step.Epoch
        && CallbackSequence == Step.CallbackSequence && Completed == LastCompletedSeconds) return;
    const bool bNewClock = !bHaveClock || BodyGeneration != Step.BodyGeneration || Epoch != Step.Epoch;
    const double Dt = bNewClock ? 0 : Completed - LastCompletedSeconds;
    if (!bNewClock && (Step.CallbackSequence <= CallbackSequence || Dt <= 0))
    { NeutralVisuals(); return; }
    if (bNewClock) VisualRpm = 0;
    BodyGeneration = Step.BodyGeneration; Epoch = Step.Epoch; CallbackSequence = Step.CallbackSequence;
    LastCompletedSeconds = Completed; bHaveClock = true;

    const auto* D = Owner->Data.Get();
    const auto* Input = Owner->InputRouter.Get();
    const double Values[]{Input->GetPitch(), Input->GetRoll(), Input->GetYaw(), Input->GetThrottle(), T.ThrustN,
        T.AirspeedMps, D->MaxControlDeflectionDeg, D->PropRpmMax, D->ThrustMaxN, D->ThrustFalloff, D->ThrustVRefMps};
    for (double V : Values) if (!FMath::IsFinite(V)) { Fail(TEXT("nonfinite presentation input")); return; }
    if (D->MaxControlDeflectionDeg < 0 || D->MaxControlDeflectionDeg > 90 || D->PropRpmMax < 0
        || D->ThrustMaxN <= 0 || D->ThrustVRefMps <= 0 || D->ThrustFalloff < 0 || D->ThrustFalloff > 1)
    { Fail(TEXT("invalid presentation data bounds")); return; }
    ApplyControls(FMath::Clamp(double(Input->GetPitch()), -1.0, 1.0), FMath::Clamp(double(Input->GetRoll()), -1.0, 1.0),
        FMath::Clamp(double(Input->GetYaw()), -1.0, 1.0), FMath::Clamp(double(Input->GetThrottle()), 0.0, 1.0),
        FMath::DegreesToRadians(double(D->MaxControlDeflectionDeg)));

    // Reconstruct consumed throttle from the current plant's completed thrust. This
    // is only a visual spool proxy; the plant has no shaft-speed/prop governor state.
    const double AvailableThrust = D->ThrustMaxN * FMath::Max(0.1,
        1.0 - D->ThrustFalloff * FMath::Clamp(double(T.AirspeedMps) / FMath::Max(double(D->ThrustVRefMps), 1.0), 0.0, 1.0));
    const double Fraction = FMath::Clamp(double(T.ThrustN) / AvailableThrust, 0.0, 1.0);
    const double TargetRpm = Input->IsEngineRunning()
        ? D->PropRpmMax * FMath::Lerp(VisualIdleFraction, 1.0, Fraction) : 0;
    SeaplanePresentationMath::AdvanceVisualRotor(TargetRpm, Dt,
        TargetRpm > VisualRpm ? VisualSpoolUpSeconds : VisualSpoolDownSeconds, VisualRpm, PropPhaseRad);
    Parts[PropHub].Component->SetRelativeTransform(SeaplanePresentationMath::AroundPivot(Parts[PropHub].Rest,
        SeaplanePresentationMath::Propeller(PropPhaseRad)), false);
}
