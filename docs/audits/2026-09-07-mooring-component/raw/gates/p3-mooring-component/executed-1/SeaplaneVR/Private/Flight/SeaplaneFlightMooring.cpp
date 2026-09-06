#include "Flight/SeaplaneFlightModelComponent.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Components/PrimitiveComponent.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Physics/Experimental/PhysScene_Chaos.h"
#include "PBDRigidsSolver.h"

using namespace SeaplanePhysicsBridge;

void USeaplaneFlightModelComponent::NeutralizeRouter()
{
    if (!Input) return;
    Input->SetPitch(0); Input->SetRoll(0); Input->SetYaw(0);
    Input->SetThrottle(0); Input->SetEngineRunning(false); Input->SetPitchTrimRate(0);
}

bool USeaplaneFlightModelComponent::RequestMooringTransition(UActorComponent* Requester,
    EGameThreadTransition Kind, FSeaplaneMooringOperation Validate,
    FSeaplaneMooringOperation Apply, FSeaplaneMooringFinished Finished,
    FGameThreadTransitionToken& OutToken, FString& Reason)
{
    check(IsInGameThread());
    OutToken = {};
    const auto* World = GetWorld();
    const auto* Scene = World ? World->GetPhysicsScene() : nullptr;
    if (bDispatchingMooringCallback || HasPendingMooringTransition() || !IsMooringTransition(Kind)
        || !IsValid(Requester) || !Requester->IsRegistered() || Requester->GetOwner() != GetOwner()
        || !IsValid(GetOwner()) || GetOwner()->IsActorBeingDestroyed() || Requester->GetWorld() != World
        || !Validate.IsBound() || !Apply.IsBound() || !Finished.IsBound()
        || bLegacyDiagnostic || bEnding || bActivationFailed || bSuspended || bResetRequested
        || !bActive.Load() || !Adapter || !bResumePublished || !World || World->IsPaused()
        || !Scene || !Scene->GetSolver() || !IsValid(Body) || !Body->IsRegistered()
        || !Body->IsSimulatingPhysics() || !Telemetry.bControlsReady || !Telemetry.bCompletedPhysicsValid
        || LatestStep.BodyGeneration != BodyGeneration || LatestStep.Epoch != InputEpoch
        || FMath::Abs(Scene->GetSolver()->GetSolverTime()-Telemetry.CompletedSimulationTimeSeconds) > 1e-5
        || InputEpoch == MAX_uint64 || MooringSequence == MAX_uint64)
    {
        Reason = TEXT("Mooring requires one live registered owner and fresh ready synchronous physics");
        return false;
    }
    Mooring.Requester = Requester;
    Mooring.Token = {BodyGeneration, InputEpoch+1, ++MooringSequence, Kind};
    Mooring.Validate = MoveTemp(Validate); Mooring.Apply = MoveTemp(Apply); Mooring.Finished = MoveTemp(Finished);
    Mooring.Phase = EMooringPhase::AwaitAck;
    OutToken = Mooring.Token;
    NeutralizeRouter(); bResetRequested = true; Telemetry.bControlsReady = false;
    Body->WakeAllRigidBodies(); Reason.Reset();
    return true;
}

bool USeaplaneFlightModelComponent::CancelMooringTransition(UActorComponent* Requester)
{
    check(IsInGameThread());
    if (!Requester || !HasPendingMooringTransition() || Mooring.Requester.Get() != Requester) return false;
    CancelPendingMooring(TEXT("Mooring requester cancelled"));
    return true;
}

void USeaplaneFlightModelComponent::FinishMooringTransition(ESeaplaneMooringResult Result, const FString& Reason)
{
    check(IsInGameThread());
    if (!HasPendingMooringTransition()) return;
    auto Finished = Mooring.Finished;
    const auto Token = Mooring.Token;
    const bool bOwnerAlive = Mooring.Requester.IsValid() && IsValid(GetOwner()) && !GetOwner()->IsActorBeingDestroyed();
    // Clear before notifying: callbacks may suspend/reset/retire this component.
    Mooring = {}; NeutralizeRouter();
    if (Result != ESeaplaneMooringResult::Completed)
    { bResetRequested = true; Telemetry.bControlsReady = false; }
    if (bOwnerAlive && Finished.IsBound())
    {
        TGuardValue<bool> Guard(bDispatchingMooringCallback, true);
        Finished.Execute(Token, Result, Reason);
    }
}

void USeaplaneFlightModelComponent::CancelPendingMooring(const FString& Reason)
{
    FinishMooringTransition(Mooring.bSceneOperationInvoked
        ? ESeaplaneMooringResult::SceneStateUnverified : ESeaplaneMooringResult::Cancelled, Reason);
}

bool USeaplaneFlightModelComponent::IsMooringContextReady() const
{
    const auto* Requester = Mooring.Requester.Get();
    const auto* World = GetWorld();
    const auto* Scene = World ? World->GetPhysicsScene() : nullptr;
    return Requester && Requester->IsRegistered() && Requester->GetOwner() == GetOwner()
        && IsValid(GetOwner()) && !GetOwner()->IsActorBeingDestroyed() && Requester->GetWorld() == World
        && World && !World->IsPaused() && !bSuspended && !bEnding && !bActivationFailed && !bResetRequested
        && Adapter && IsValid(Body) && Body->IsRegistered() && Body->IsSimulatingPhysics()
        && Mooring.Token.BodyGeneration == BodyGeneration && Mooring.Token.Epoch == InputEpoch
        && Telemetry.bCompletedPhysicsValid && LatestStep.Transition.Matches(Mooring.Token)
        && Scene && Scene->GetSolver()
        && FMath::Abs(Scene->GetSolver()->GetSolverTime()-Telemetry.CompletedSimulationTimeSeconds) <= 1e-5;
}

void USeaplaneFlightModelComponent::ObserveMooringAfterPhysics()
{
    if (!HasPendingMooringTransition()) return;
    if (!IsMooringContextReady()) { CancelPendingMooring(TEXT("Mooring lost its completed physics or owner")); return; }
    if (Mooring.Phase == EMooringPhase::AwaitAck && LatestStep.bWaitingForResume && ResetAckFrame)
    {
        const auto Token = Mooring.Token;
        auto Validate = Mooring.Validate;
        FString Reason;
        bool bValid = false;
        { TGuardValue<bool> Guard(bDispatchingMooringCallback, true); bValid = Validate.IsBound() && Validate.Execute(Token, Reason); }
        // Reentrant reset/retirement is a cancellation, never permission to continue.
        if (!Mooring.Token.Matches(Token)) return;
        if (!bValid || !IsMooringContextReady()) { CancelPendingMooring(Reason.IsEmpty() ? TEXT("Mooring post-physics revalidation refused") : Reason); return; }
        Mooring.Phase = EMooringPhase::Validated; Mooring.ValidatedFrame = ExternalFrame;
    }
    else if (Mooring.Phase == EMooringPhase::AwaitObservation && !LatestStep.bWaitingForResume
        && LatestStep.CallbackSequence > Mooring.AppliedAfterCallback && Telemetry.bControlsReady)
    {
        FinishMooringTransition(ESeaplaneMooringResult::Completed, FString());
    }
}

void USeaplaneFlightModelComponent::AdvanceMooringBeforePhysics()
{
    if (!HasPendingMooringTransition()) return;
    NeutralizeRouter();
    const auto* Requester = Mooring.Requester.Get();
    if (!Requester || !Requester->IsRegistered() || !IsValid(GetOwner()) || GetOwner()->IsActorBeingDestroyed()
        || bSuspended || bEnding || bActivationFailed || Mooring.Token.BodyGeneration != BodyGeneration)
    { CancelPendingMooring(TEXT("Mooring owner or body became unavailable")); return; }
    if (Mooring.Phase != EMooringPhase::Validated || ExternalFrame <= Mooring.ValidatedFrame) return;
    if (!IsMooringContextReady() || GetWorld()->TickGroup != TG_PrePhysics
        || !Adapter->CanApplyTransition_External(Mooring.Token, ExternalFrame))
    { CancelPendingMooring(TEXT("Mooring scene-write boundary is not ready")); return; }
    const auto Token = Mooring.Token;
    auto Validate = Mooring.Validate;
    FString Reason;
    bool bValid = false;
    { TGuardValue<bool> Guard(bDispatchingMooringCallback, true); bValid = Validate.IsBound() && Validate.Execute(Token, Reason); }
    if (!Mooring.Token.Matches(Token)) return;
    if (!bValid || !IsMooringContextReady() || !Adapter->CanApplyTransition_External(Token, ExternalFrame))
    { CancelPendingMooring(Reason.IsEmpty() ? TEXT("Mooring pre-physics revalidation refused") : Reason); return; }
    auto Apply = Mooring.Apply;
    Mooring.Phase = EMooringPhase::Applying; Mooring.bSceneOperationInvoked = true;
    bool bApplied = false;
    { TGuardValue<bool> Guard(bDispatchingMooringCallback, true); bApplied = Apply.IsBound() && Apply.Execute(Token, Reason); }
    if (!Mooring.Token.Matches(Token)) return;
    // Scene mutation cannot be rolled back by inventing a pose or adding energy.
    // Failed/uncertain application retires physics and reports uncertainty to keep fade held.
    if (!bApplied || !IsMooringContextReady() || !Adapter->CompleteTransition_External(Token, ExternalFrame))
    {
        bActivationFailed = true;
        CancelPendingMooring(Reason.IsEmpty() ? TEXT("Mooring scene application lost its completion fence") : Reason);
        ensure(RetirePhysics()); return;
    }
    Mooring.Phase = EMooringPhase::AwaitObservation;
    Mooring.AppliedAfterCallback = LatestStep.CallbackSequence;
}
