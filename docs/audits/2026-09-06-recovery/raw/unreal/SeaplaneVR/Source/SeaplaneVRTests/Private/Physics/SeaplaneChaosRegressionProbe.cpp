#include "Physics/SeaplaneChaosRegressionProbe.h"

#include "Components/BoxComponent.h"
#include "HAL/PlatformAtomics.h"
#include "Physics/Experimental/PhysInterface_Chaos.h"
#include "PhysicsEngine/BodyInstance.h"
#include "PhysicsEngine/PhysicsConstraintComponent.h"
#include "PhysicsPublic.h"

DEFINE_LOG_CATEGORY_STATIC(LogSeaplaneChaosRegression, Log, All);

namespace
{
constexpr float TargetMassKg = 925.0f;
const FVector TargetInertiaKgCm2(2200000.0, 4800000.0, 5600000.0);
const FVector TargetComCm(12.0, -4.0, 6.0);
const FQuat TargetPrincipalAxes(FVector::UpVector, FMath::DegreesToRadians(5.0));

bool NearlyEqualTransform(const FTransform& Actual, const FTransform& Expected)
{
    return Actual.GetTranslation().Equals(Expected.GetTranslation(), 0.05)
        && Actual.GetRotation().Equals(Expected.GetRotation(), 1.0e-4);
}
}

class FSeaplaneChaosRegressionBridge final
{
public:
    FSeaplaneChaosRegressionBridge()
    {
        CustomPhysics.BindRaw(this, &FSeaplaneChaosRegressionBridge::Calculate);
    }

    FCalculateCustomPhysics& GetDelegate()
    {
        return CustomPhysics;
    }

    void Deactivate()
    {
        bActive.Store(false);
    }

    int32 GetCallbackCount() const
    {
        return CallbackCount.Load();
    }

    int32 GetInFlightCount() const
    {
        return InFlightCount.Load();
    }

    bool SawOnlyFiniteDeltas() const
    {
        return bOnlyFiniteDeltas.Load();
    }

private:
    void Calculate(float DeltaTime, FBodyInstance* BodyInstance)
    {
        ++InFlightCount;
        struct FScopeExit final
        {
            explicit FScopeExit(TAtomic<int32>& InCount) : Count(InCount) {}
            ~FScopeExit() { --Count; }
            TAtomic<int32>& Count;
        } ScopeExit(InFlightCount);

        if (!bActive.Load())
        {
            return;
        }
        if (!FMath::IsFinite(DeltaTime) || DeltaTime <= 0.0f || BodyInstance == nullptr)
        {
            bOnlyFiniteDeltas.Store(false);
            return;
        }

        ++CallbackCount;
        BodyInstance->AddForce(FVector(0.0, 0.0, 1000.0), false, false);
    }

    FCalculateCustomPhysics CustomPhysics;
    TAtomic<int32> CallbackCount{0};
    TAtomic<int32> InFlightCount{0};
    TAtomic<bool> bActive{true};
    TAtomic<bool> bOnlyFiniteDeltas{true};
};

void FSeaplaneChaosRegressionBridgeDeleter::operator()(
    FSeaplaneChaosRegressionBridge* Ptr) const
{
    delete Ptr;
}

ASeaplaneChaosRegressionProbe::ASeaplaneChaosRegressionProbe()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickGroup = TG_PrePhysics;

    PhysicsBody = CreateDefaultSubobject<UBoxComponent>(TEXT("PhysicsBody"));
    SetRootComponent(PhysicsBody);
    PhysicsBody->InitBoxExtent(FVector(50.0, 25.0, 10.0));
    PhysicsBody->SetCollisionProfileName(TEXT("PhysicsActor"));
    PhysicsBody->SetGenerateOverlapEvents(false);
    PhysicsBody->SetMobility(EComponentMobility::Movable);

    Constraint = CreateDefaultSubobject<UPhysicsConstraintComponent>(TEXT("Constraint"));
    Constraint->SetupAttachment(PhysicsBody);
    Constraint->SetDisableCollision(true);
    Constraint->SetLinearXLimit(ELinearConstraintMotion::LCM_Locked, 0.0f);
    Constraint->SetLinearYLimit(ELinearConstraintMotion::LCM_Locked, 0.0f);
    Constraint->SetLinearZLimit(ELinearConstraintMotion::LCM_Locked, 0.0f);
    Constraint->SetAngularSwing1Limit(EAngularConstraintMotion::ACM_Locked, 0.0f);
    Constraint->SetAngularSwing2Limit(EAngularConstraintMotion::ACM_Locked, 0.0f);
    Constraint->SetAngularTwistLimit(EAngularConstraintMotion::ACM_Locked, 0.0f);
}

ASeaplaneChaosRegressionProbe::~ASeaplaneChaosRegressionProbe() = default;

void ASeaplaneChaosRegressionProbe::BeginPlay()
{
    Super::BeginPlay();
    check(IsInGameThread());

    PhysicsBody->SetEnableGravity(false);
    PhysicsBody->SetLinearDamping(0.0f);
    PhysicsBody->SetAngularDamping(0.0f);
    PhysicsBody->SetSimulatePhysics(true);

    if (!ConfigureAndVerifyMassProperties())
    {
        return;
    }

    Constraint->SetWorldLocation(PhysicsBody->GetComponentLocation());
    Constraint->SetConstrainedComponents(PhysicsBody, NAME_None, nullptr, NAME_None);
    bConstraintActivated = !Constraint->IsBroken();
    if (!bConstraintActivated)
    {
        Fail(TEXT("Pre-created constraint did not activate."));
        return;
    }

    Bridge.Reset(new FSeaplaneChaosRegressionBridge());
}

void ASeaplaneChaosRegressionProbe::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    check(IsInGameThread());
    if (HasFailed() || bPassed || !Bridge.IsValid())
    {
        return;
    }

    if (!Bridge->SawOnlyFiniteDeltas())
    {
        Fail(TEXT("Custom-physics callback observed an invalid substep delta/body."));
        return;
    }

    if (!bConstraintBroken && Bridge->GetCallbackCount() >= 3)
    {
        PreRecreateCallbackCount = Bridge->GetCallbackCount();
        Constraint->BreakConstraint();
        bConstraintBroken = Constraint->IsBroken();
        if (!bConstraintBroken)
        {
            Fail(TEXT("Pre-created constraint did not report broken after BreakConstraint."));
            return;
        }
        if (!RecreateBodyAndBridge())
        {
            return;
        }
    }

    if (bBodyRecreated && Bridge->GetCallbackCount() >= 3)
    {
        bPassed = Bridge->SawOnlyFiniteDeltas()
            && Bridge->GetInFlightCount() == 0
            && PreRecreateCallbackCount >= 3;
        if (!bPassed)
        {
            Fail(TEXT("Post-recreation callback/lifetime invariants did not pass."));
        }
        return;
    }

    RegisterForSubsteps();
}

void ASeaplaneChaosRegressionProbe::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    if (Bridge.IsValid())
    {
        const bool bFenced = FenceBridge(false);
        if (!bFenced || Bridge->GetInFlightCount() != 0)
        {
            UE_LOG(LogSeaplaneChaosRegression, Error,
                TEXT("Bridge teardown could not prove zero callbacks in flight; "
                     "leaking the test bridge to prevent a raw-delegate use-after-free."));
            static_cast<void>(Bridge.Release());
        }
        else
        {
            Bridge.Reset();
        }
    }
    Super::EndPlay(EndPlayReason);
}

bool ASeaplaneChaosRegressionProbe::ConfigureAndVerifyMassProperties()
{
    FBodyInstance* BodyInstance = PhysicsBody->GetBodyInstance();
    if (BodyInstance == nullptr)
    {
        Fail(TEXT("Physics body instance was not created."));
        return false;
    }

    float ActualMassKg = 0.0f;
    FVector ActualInertia = FVector::ZeroVector;
    FTransform ActualCom = FTransform::Identity;
    bool bConditioningEnabled = true;
    const FTransform TargetComTransform(TargetPrincipalAxes, TargetComCm);
    const bool bExecuted = FPhysicsCommand::ExecuteWrite(
        BodyInstance->ActorHandle,
        [&](const FPhysicsActorHandle& Actor)
        {
            FPhysicsInterface::SetMass_AssumesLocked(Actor, TargetMassKg);
            FPhysicsInterface::SetMassSpaceInertiaTensor_AssumesLocked(
                Actor, TargetInertiaKgCm2);
            FPhysicsInterface::SetComLocalPose_AssumesLocked(Actor, TargetComTransform);
            FPhysicsInterface::SetInertiaConditioningEnabled_AssumesLocked(Actor, false);

            ActualMassKg = FPhysicsInterface::GetMass_AssumesLocked(Actor);
            ActualInertia = FPhysicsInterface::GetLocalInertiaTensor_AssumesLocked(Actor);
            ActualCom = FPhysicsInterface::GetComTransformLocal_AssumesLocked(Actor);
            bConditioningEnabled =
                FPhysicsInterface::IsInertiaConditioningEnabled_AssumesLocked(Actor);
        });

    if (!bExecuted)
    {
        Fail(TEXT("FPhysicsCommand::ExecuteWrite rejected the body handle."));
        return false;
    }
    if (!FMath::IsNearlyEqual(ActualMassKg, TargetMassKg, 0.01f)
        || !ActualInertia.Equals(TargetInertiaKgCm2, 1.0)
        || !NearlyEqualTransform(ActualCom, TargetComTransform)
        || bConditioningEnabled)
    {
        Fail(FString::Printf(
            TEXT("Mass-property readback mismatch: mass=%g inertia=%s COM=%s conditioning=%s"),
            ActualMassKg,
            *ActualInertia.ToString(),
            *ActualCom.ToString(),
            bConditioningEnabled ? TEXT("on") : TEXT("off")));
        return false;
    }
    return true;
}

bool ASeaplaneChaosRegressionProbe::FenceBridge(bool bRequireValidBody)
{
    if (!Bridge.IsValid())
    {
        return true;
    }
    Bridge->Deactivate();
    FBodyInstance* BodyInstance = PhysicsBody->GetBodyInstance();
    if (BodyInstance == nullptr)
    {
        return !bRequireValidBody && Bridge->GetInFlightCount() == 0;
    }

    const bool bExecuted = FPhysicsCommand::ExecuteWrite(
        BodyInstance->ActorHandle,
        [](const FPhysicsActorHandle&) {});
    return (bExecuted || !bRequireValidBody) && Bridge->GetInFlightCount() == 0;
}

bool ASeaplaneChaosRegressionProbe::RecreateBodyAndBridge()
{
    if (!FenceBridge(true))
    {
        Fail(TEXT("Physics write fence did not reach zero callbacks in flight."));
        return false;
    }

    Bridge.Reset();
    PhysicsBody->RecreatePhysicsState();
    PhysicsBody->SetSimulatePhysics(true);
    if (!ConfigureAndVerifyMassProperties())
    {
        return false;
    }

    Bridge.Reset(new FSeaplaneChaosRegressionBridge());
    bBodyRecreated = true;
    return true;
}

void ASeaplaneChaosRegressionProbe::RegisterForSubsteps()
{
    FBodyInstance* BodyInstance = PhysicsBody->GetBodyInstance();
    if (BodyInstance == nullptr)
    {
        Fail(TEXT("Physics body disappeared while registering custom physics."));
        return;
    }
    PhysicsBody->WakeAllRigidBodies();
    BodyInstance->AddCustomPhysics(Bridge->GetDelegate());
}

void ASeaplaneChaosRegressionProbe::Fail(FString&& Message)
{
    if (Failure.IsEmpty())
    {
        Failure = MoveTemp(Message);
        UE_LOG(LogSeaplaneChaosRegression, Error, TEXT("%s"), *Failure);
    }
}

int32 ASeaplaneChaosRegressionProbe::GetPostRecreateCallbackCount() const
{
    return Bridge.IsValid() ? Bridge->GetCallbackCount() : 0;
}
