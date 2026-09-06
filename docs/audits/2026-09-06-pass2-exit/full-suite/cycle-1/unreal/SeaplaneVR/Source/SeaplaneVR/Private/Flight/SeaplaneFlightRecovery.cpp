#include "Flight/SeaplaneFlightModelComponent.h"
#include "Flight/SeaplaneAircraftBodyComponent.h"
#include "Flight/SeaplaneAircraftDataAsset.h"
#include "Flight/SeaplaneFlightSnapshots.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Components/PrimitiveComponent.h"
#include "Engine/World.h"
#include "PhysicsEngine/PhysicsConstraintComponent.h"
#include "UObject/UObjectIterator.h"

DEFINE_LOG_CATEGORY_STATIC(LogSeaplaneRecoveryPhysics, Log, All);

int32 USeaplaneFlightModelComponent::GetPendingPhysicsRetirementCount() const
{
    check(IsInGameThread());
    int32 Count=0;
    for (const auto& Ticket : Retirements) if (Ticket.IsPending()) ++Count;
    return Count;
}

bool USeaplaneFlightModelComponent::ResetRigidStateForRecovery(const FTransform& TargetWorld, FString& Reason)
{
    check(IsInGameThread());
    auto Reject=[&](const TCHAR* Text) { Reason=Text; return false; };
    // All refusals before retirement leave the running body/router/telemetry untouched.
    if (TargetWorld.ContainsNaN() || !TargetWorld.GetRotation().IsNormalized()
        || !TargetWorld.GetScale3D().Equals(FVector::OneVector,1e-6))
        return Reject(TEXT("Recovery pose must be finite, normalized and unit scale"));
    if (bEnding || bLegacyDiagnostic || !bActive.Load() || !GetWorld() || GetWorld()->IsPaused()
        || !GetWorld()->GetPhysicsScene() || !IsValid(Data) || !IsValid(Input)
        || !IsValid(Body) || !Cast<USeaplaneAircraftBodyComponent>(Body)
        || !Body->IsRegistered() || !Body->IsSimulatingPhysics()
        || !Body->IsPhysicsStateCreated() || !Body->GetBodyInstance()
        || !Body->GetBodyInstance()->IsValidBodyInstance())
        return Reject(TEXT("Recovery requires the live managed synchronous aircraft body"));
    SeaplaneFlightKernel::FTuningSnapshot Tuning;
    if (!SeaplaneFlightSnapshots::CopyTuningOnGameThread(*Data,Tuning,Reason)) return false;
    // Inspect real live constraints, including a component owned by another actor.
    // A caller's boolean or a cleared input command is not proof of detachment.
    for (TObjectIterator<UPhysicsConstraintComponent> It; It; ++It)
    {
        if (!IsValid(*It) || It->GetWorld()!=GetWorld() || !It->IsRegistered()
            || !It->ConstraintInstance.IsValidConstraintInstance() || It->IsBroken()) continue;
        UPrimitiveComponent* A=nullptr; UPrimitiveComponent* B=nullptr; FName BoneA,BoneB;
        It->GetConstrainedComponents(A,BoneA,B,BoneB);
        if (A==Body || B==Body) return Reject(TEXT("Release the actual aircraft constraint before spatial recovery"));
    }
    const uint64 PreviousGeneration=BodyGeneration;
    if (!RetirePhysics()) return Reject(TEXT("Previous physics callback has not detached; recovery held"));
    // The managed pre-destruction hook uses the same retirement barrier. Recreating
    // the physics state also retires old contacts/solver accumulators; no UObject,
    // input producer, mesh, collision profile or aircraft actor is replaced.
    RequestNeutralReset();
    Body->SetWorldTransform(TargetWorld,false,nullptr,ETeleportType::TeleportPhysics);
    Body->RecreatePhysicsState();
    Body->SetMassOverrideInKg(NAME_None,Data->MassKg,true);
    Body->SetPhysicsLinearVelocity(FVector::ZeroVector,false);
    Body->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector,false);
    FBodyInstance* BI=Body->GetBodyInstance();
    if (BI && BI->IsValidBodyInstance())
    {
        BI->ClearForces(); BI->ClearTorques(); Body->WakeAllRigidBodies();
    }
    Telemetry={}; CompletedStep={}; LatestStep={};
    bNonFinite.Store(false); bResetRequested=true; bResetPublished=false; bResumePublished=false;
    ResetAckFrame=0;
    // Preserve the application's focus suspension. A fresh generation still needs
    // Reset -> completed acknowledgement -> a later neutral resume before controls.
    bActivationFailed=!BI || !BI->IsValidBodyInstance() || !Body->IsSimulatingPhysics();
    if (bActivationFailed) return Reject(TEXT("Recovery body recreation failed; controls remain disabled"));
    Reason.Reset();
    UE_LOG(LogSeaplaneRecoveryPhysics,Display,
        TEXT("RECOVERY_BODY_RECREATED previous_generation=%llu target=%s completion_pending=true"),
        PreviousGeneration,*TargetWorld.ToString());
    return true;
}
