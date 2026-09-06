#include "Flight/SeaplaneChaosAdapter.h"

#include "Chaos/ChaosScene.h"
#include "Chaos/Framework/PhysicsSolverBase.h"
#include "Chaos/SimCallbackObject.h"
#include "Framework/Threading.h"
#include "PBDRigidsSolver.h"
#include "PhysicsProxy/SingleParticlePhysicsProxy.h"

using namespace SeaplanePhysicsBridge;
namespace Kernel = SeaplaneFlightKernel;
namespace
{
Kernel::FVec3 ToSI(const Chaos::FVec3& V, double Scale = 1.0)
{ return {V.X * Scale, V.Y * Scale, V.Z * Scale}; }
bool FiniteVector(const Kernel::FVec3& V)
{ return FMath::IsFinite(V.X) && FMath::IsFinite(V.Y) && FMath::IsFinite(V.Z); }
class FCallbackGuard
{
public:
    explicit FCallbackGuard(FLifetimeState& InState) : State(InState)
    { State.InFlight.fetch_add(1, std::memory_order_acq_rel); }
    ~FCallbackGuard() { State.InFlight.fetch_sub(1, std::memory_order_release); }
private:
    FLifetimeState& State;
};
}

// The engine template allocates its default outputs on demand. We never call its input
// or output pool API: both project queues are preallocated and bounded instead.
class FSeaplaneIntegrationCallback final : public Chaos::TSimCallbackObject<
    Chaos::FSimCallbackNoInput, Chaos::FSimCallbackNoOutput,
    Chaos::ESimCallbackOptions::PreIntegrate | Chaos::ESimCallbackOptions::PostIntegrate
        | Chaos::ESimCallbackOptions::ParticleUnregister>
{
public:
    FSeaplaneIntegrationCallback(TSharedRef<FBuffers, ESPMode::ThreadSafe> InBuffers,
        Chaos::FSingleParticlePhysicsProxy* InProxy, uint64 InGeneration,
        const Kernel::FTuningSnapshot& InTuning, const Kernel::FWaterSnapshot& InWater, double InMaximumDelta, double InMaximumCommandAge)
        : Shared(InBuffers), Proxy(InProxy), Commands(InGeneration, InMaximumCommandAge), Tuning(InTuning), Water(InWater),
          MaximumDelta(InMaximumDelta), StatName(TEXT("SeaplaneIntegrationCallback"))
    {
#if STATS
        // The engine wrapper lazily creates a dynamic stat. Prime it on the GT before
        // callback registration, rather than allocate it on the first solver call.
        (void)GetStatId();
#endif
    }
    virtual ~FSeaplaneIntegrationCallback() override
    {
        // Destructor is invoked by solver retirement, never by the facade. Shared storage
        // stays alive until this last callback owner releases it, even after facade teardown.
        ensure(!bForcePending);
        ensure(Shared->Lifetime.InFlight.load(std::memory_order_acquire) == 0);
        Shared->Lifetime.Retired.store(true, std::memory_order_release);
    }
    virtual FName GetFNameForStatId() const override { return StatName; }

    // Facade calls this only after stopping publication and waiting the synchronous
    // scene completion barrier. It never races an internal body read or force cleanup.
    bool DetachBody_AssumesSceneIdle_External()
    {
        check(IsInGameThread());
        if (!Shared->Lifetime.Stopped.load(std::memory_order_acquire)
            || Shared->Lifetime.InFlight.load(std::memory_order_acquire) || bForcePending || bStepPending) return false;
        Proxy = nullptr;
        Shared->Lifetime.BodyDetached.store(true, std::memory_order_release);
        return true;
    }

private:
    // UE 5.8's shared simulation-callback list also dispatches PreSimulate for
    // integration callbacks. The base implementation asserts; force work belongs
    // exclusively to PreIntegrate, so acknowledge this engine hook without work.
    virtual void OnPreSimulate_Internal() override {}

    virtual void OnPreIntegrate_Internal() override
    {
        FCallbackGuard Guard(Shared->Lifetime);
        if (Shared->Lifetime.Stopped.load(std::memory_order_acquire)) return;
        Pending = {};
        Pending.CallbackSequence = ++CallbackSequence;
        Shared->CallbacksStarted.store(CallbackSequence, std::memory_order_release);
        Pending.SimulationTimeSeconds = GetSimTime_Internal();
        Pending.DeltaSeconds = GetDeltaTime_Internal();
        Pending.bOnGameThread = IsInGameThread();
#if PHYSICS_THREAD_CONTEXT
        Pending.bPhysicsContextKnown = true;
        Pending.bInPhysicsContext = Chaos::IsInPhysicsThreadContext();
#endif
        if (bForcePending) { Commands.Fault(EFault::CallbackPairMismatch); return; }
        bStepPending = true;
        const uint32 ProducerFaults = Shared->Lifetime.ProducerFaults.exchange(0, std::memory_order_acq_rel);
        if (ProducerFaults) { Commands.Faults |= ProducerFaults; Commands.bWaitingForResume = true; }
        FCommandPacket Packet;
        const uint64 PreviousEpoch = Commands.Epoch;
        while (Shared->Commands.Pop(Packet)) Commands.Consume(Packet, Pending.SimulationTimeSeconds);
        if (Commands.Epoch != PreviousEpoch) bHadStep = false;
        const double Dt = Pending.DeltaSeconds, Time = Pending.SimulationTimeSeconds;
        if (!FMath::IsFinite(Dt) || Dt <= 0 || Dt > MaximumDelta + 1e-6 || !FMath::IsFinite(Time))
        { Commands.Fault(EFault::InvalidDelta); FinishMetadata(); return; }
        // PreIntegrate's delta is assigned by Chaos at solver-step scope. Refuse a
        // repeated/nonmatching stamp rather than claim multiple integration deltas.
        if (bHadStep && FMath::Abs(Time - (PreviousTime + PreviousDelta)) > 1e-5)
        { Commands.Fault(EFault::SolverClockMismatch); FinishMetadata(); return; }
        PreviousTime = Time; PreviousDelta = Dt; bHadStep = true;
        if (!Shared->Outputs.CanPush())
        { Commands.Fault(EFault::OutputOverflow); FinishMetadata(); return; }
        Chaos::FRigidBodyHandle_Internal* Handle = Proxy ? Proxy->GetPhysicsThreadAPI() : nullptr;
        if (!Handle || (Handle->ObjectState() != Chaos::EObjectStateType::Dynamic
            && Handle->ObjectState() != Chaos::EObjectStateType::Sleeping))
        { Commands.Fault(EFault::BodyUnavailable); FinishMetadata(); return; }
        Kernel::FCommand Controls{};
        // Neutral sleeping is a valid physical state, not a missing body. Commands
        // and reset publication wake on the GT; this internal wake closes the gap
        // if Chaos put the body to sleep during an earlier substep of that frame.
        Commands.Read(Time, Controls);
        const bool bNewReset = Commands.Epoch != PreviousEpoch;
        if (Handle->ObjectState() == Chaos::EObjectStateType::Sleeping
            && (bNewReset || !IsNeutral(Controls) || PowerplantState.OmegaRadps>0))
        {
            // Public internal proxy API uses the evolution's object-state helper;
            // never mutate the raw particle flag or its island list directly.
            Handle->SetObjectState(Chaos::EObjectStateType::Dynamic, true, false);
            Pending.bWokeForCommand = true;
        }
        Pending.bBodySleeping = Handle->ObjectState() == Chaos::EObjectStateType::Sleeping;
        const auto X = Handle->X();
        const auto R = Handle->R();
        Kernel::FRigidState Body{};
        Body.PositionWorldM = ToSI(X, 0.01);
        Body.RotationBodyToWorld = {R.X, R.Y, R.Z, R.W};
        Body.CenterOfMassWorldM = ToSI(X + R.RotateVector(Handle->CenterOfMass()), 0.01);
        Body.LinearVelocityWorldMps = ToSI(Handle->V(), 0.01);
        Body.AngularVelocityWorldRadps = ToSI(Handle->W());
        // A reset/invalid/expired command means neutral controls. Passive hydro/aero
        // still runs; reset is not an instruction to remove buoyancy or teleport a body.
        auto CandidateControls = ControlState;
        auto CandidatePowerplant = PowerplantState;
        SeaplanePowerplant::FOutput Powerplant;
        double AxialSpeed=0;
        Kernel::FCommand AppliedControls;
        // Neutral epochs cut fuel/start commands but preserve physical shaft
        // momentum. Only a fresh body generation initializes the rotor at rest.
        if (!Kernel::AdvanceControls(Controls, Tuning, Dt, CandidateControls, AppliedControls)
            || !Kernel::PropellerInflow(Body,Tuning,AxialSpeed)
            || !SeaplanePowerplant::Advance(Tuning.Powerplant,Tuning.AirDensity,AxialSpeed,
                AppliedControls.bEngine,AppliedControls.Throttle,Dt,CandidatePowerplant,Powerplant)
            || !Kernel::Evaluate(Body, AppliedControls, Powerplant, Tuning, Water, Time, Dt, Pending.Kernel)
            || !FiniteVector(Pending.Kernel.ForceWorldN) || !FiniteVector(Pending.Kernel.TorqueWorldNm))
        { Pending.PowerplantStatus=Powerplant.Status; Commands.Fault(EFault::InvalidKernelOutput); Pending.Kernel = {}; FinishMetadata(); return; }
        ControlState = CandidateControls;
        PowerplantState = CandidatePowerplant;
        Pending.PitchTrim = static_cast<float>(ControlState.PitchTrim);
        Pending.EffectivePitch = AppliedControls.Pitch;
        // Keep a sleeping, neutral body stable. Telemetry still describes a real
        // completed callback; no force was submitted and bAppliedForce stays false.
        // Moving water is explicitly unsupported by this default-flat registration.
        if (Pending.bBodySleeping) { FinishMetadata(); return; }
        const auto& F = Pending.Kernel.ForceWorldN;
        const auto& T = Pending.Kernel.TorqueWorldNm;
        const Chaos::FVec3 BeforeA = Handle->Acceleration(), BeforeW = Handle->AngularAcceleration();
        const Chaos::FVec3 ForceUE = Chaos::FVec3(F.X, F.Y, F.Z) * 100.0;
        const Chaos::FVec3 TorqueUE = Chaos::FVec3(T.X, T.Y, T.Z) * 10000.0;
        if (BeforeA.ContainsNaN() || BeforeW.ContainsNaN() || ForceUE.ContainsNaN() || TorqueUE.ContainsNaN())
        { Commands.Fault(EFault::InvalidKernelOutput); FinishMetadata(); return; }
        Handle->AddForce(ForceUE, false);
        Handle->AddTorque(TorqueUE, false);
        // AddForce/AddTorque accumulate acceleration. Record ONLY our contribution,
        // then remove it after integration so an evolution substep cannot accumulate it
        // twice. Gravity/external forces and the integrated velocities are not overwritten.
        AddedAcceleration = Handle->Acceleration() - BeforeA;
        AddedAngularAcceleration = Handle->AngularAcceleration() - BeforeW;
        if (AddedAcceleration.ContainsNaN() || AddedAngularAcceleration.ContainsNaN())
        {
            Handle->SetAcceleration(BeforeA, false); Handle->SetAngularAcceleration(BeforeW, false);
            Commands.Fault(EFault::InvalidKernelOutput); FinishMetadata(); return;
        }
        bForcePending = true; Pending.bAppliedForce = true;
        FinishMetadata();
    }

    virtual void OnPostIntegrate_Internal() override
    {
        FCallbackGuard Guard(Shared->Lifetime);
        if (!bStepPending) return;
        if (bForcePending)
        {
            if (auto* Handle = Proxy ? Proxy->GetPhysicsThreadAPI() : nullptr)
            {
                Handle->SetAcceleration(Handle->Acceleration() - AddedAcceleration, false);
                Handle->SetAngularAcceleration(Handle->AngularAcceleration() - AddedAngularAcceleration, false);
            }
            else Commands.Fault(EFault::BodyUnavailable);
            bForcePending = false;
        }
        Pending.bPostIntegrateObserved = true;
        FinishMetadata();
        if (!Shared->Outputs.Push(Pending)) Commands.Fault(EFault::OutputOverflow);
        bStepPending = false;
    }

    virtual void OnParticleUnregistered_Internal(TArray<TTuple<Chaos::FUniqueIdx,
        Chaos::FSingleParticlePhysicsProxy*>>& UnregisteredProxies) override
    {
        FCallbackGuard Guard(Shared->Lifetime);
        if (Shared->Lifetime.Stopped.load(std::memory_order_acquire)) return;
        for (const auto& Entry : UnregisteredProxies)
            if (Entry.template Get<1>() == Proxy)
            {
                Proxy = nullptr;
                Shared->Lifetime.BodyUnregistered.store(true, std::memory_order_release);
                Commands.Fault(EFault::BodyUnavailable);
            }
    }
    SeaplanePowerplant::FState PowerplantState{};
    Kernel::FControlState ControlState{}; // solver thread only, lives for one body generation
    void FinishMetadata()
    {
        Pending.BodyGeneration = Commands.BodyGeneration;
        Pending.Epoch = Commands.Epoch;
        Pending.InputSequence = Commands.LastSequence;
        Pending.ResetAckSequence = Commands.ResetAckSequence;
        Pending.Transition = Commands.Transition;
        Pending.TransitionCount = Commands.TransitionCount;
        Pending.DiscardedOldEpoch = Commands.DiscardedOldEpoch;
        Pending.bWaitingForResume = Commands.bWaitingForResume;
        Pending.Faults = Commands.Faults;
    }
    TSharedRef<FBuffers, ESPMode::ThreadSafe> Shared;
    Chaos::FSingleParticlePhysicsProxy* Proxy = nullptr;
    FCommandConsumer Commands;
    const Kernel::FTuningSnapshot Tuning;
    const Kernel::FWaterSnapshot Water;
    const double MaximumDelta;
    const FName StatName;
    FStepOutput Pending{};
    Chaos::FVec3 AddedAcceleration{0}, AddedAngularAcceleration{0};
    uint64 CallbackSequence = 0;
    double PreviousTime = 0, PreviousDelta = 0;
    bool bHadStep = false, bStepPending = false, bForcePending = false;
};

FSeaplaneChaosAdapter::~FSeaplaneChaosAdapter()
{
    // Caller must explicitly unregister while its scene still exists. The shared buffers
    // themselves cannot be freed early because the solver callback retains ownership.
    ensureMsgf(Callback == nullptr || (Buffers && Buffers->Lifetime.Retired.load(std::memory_order_acquire)),
        TEXT("BeginRetirement_External required before facade destruction"));
    if (Buffers) Buffers->Lifetime.Stopped.store(true, std::memory_order_release);
}

bool FSeaplaneChaosAdapter::Register_External(FChaosScene& Scene, Chaos::FSingleParticlePhysicsProxy* BodyProxy,
    uint64 BodyGeneration, const Kernel::FTuningSnapshot& Tuning, const Kernel::FWaterSnapshot& Water, double MaximumDeltaSeconds, double MaximumCommandAgeSeconds)
{
    check(IsInGameThread());
    if (Callback || (Buffers && !Buffers->Lifetime.IsRetirementComplete()) || !BodyProxy || !BodyGeneration || BodyGeneration <= Generation
        || !Scene.GetSolver() || Scene.GetSolver()->IsUsingAsyncResults()
        || BodyProxy->GetSolverBase() != Scene.GetSolver()
        || !Kernel::ValidateTuning(Tuning) || !Kernel::ValidateWater(Water)
        || !FMath::IsFinite(MaximumDeltaSeconds) || MaximumDeltaSeconds <= 0
        || !FMath::IsFinite(MaximumCommandAgeSeconds) || MaximumCommandAgeSeconds <= 0) return false;
    Buffers = MakeShared<FBuffers, ESPMode::ThreadSafe>();
    RegisteredSolver = Scene.GetSolver();
    Generation = BodyGeneration; PublishedEpoch = PublishedSequence = 0;
    MaximumCommandAge = MaximumCommandAgeSeconds;
    ResetFence = {};
    Callback = Scene.GetSolver()->CreateAndRegisterSimCallbackObject_External<FSeaplaneIntegrationCallback>(
        Buffers.ToSharedRef(), BodyProxy, BodyGeneration, Tuning, Water, MaximumDeltaSeconds, MaximumCommandAgeSeconds);
    return Callback != nullptr;
}

bool FSeaplaneChaosAdapter::Publish_External(const FCommandPacket& Packet, uint64 ExternalFrame)
{
    check(IsInGameThread());
    if (!Callback || !Buffers || Buffers->Lifetime.Stopped.load(std::memory_order_acquire)) return false;
    const bool bReset = Packet.Kind == ECommandKind::Reset;
    const bool bResume = Packet.Kind == ECommandKind::ResumeNeutral;
    if (!IsPacketValid(Packet, MaximumCommandAge) || Packet.BodyGeneration != Generation || Packet.Sequence <= PublishedSequence
        || (bReset ? Packet.Epoch <= PublishedEpoch : Packet.Epoch != PublishedEpoch)
        || (bResume && !ResetFence.CanResume(Packet, ExternalFrame)))
    { Buffers->Lifetime.ProducerFaults.fetch_or(Bits(EFault::InvalidCommand), std::memory_order_release); return false; }
    if (!Buffers->Commands.Push(Packet))
    { Buffers->Lifetime.ProducerFaults.fetch_or(Bits(EFault::InputOverflow), std::memory_order_release); return false; }
    PublishedEpoch = Packet.Epoch; PublishedSequence = Packet.Sequence;
    return true;
}

bool FSeaplaneChaosAdapter::ReadAfterPhysics_External(uint64 ExternalFrame, FStepOutput& Latest)
{
    check(IsInGameThread());
    if (!Buffers || Buffers->Lifetime.Stopped.load(std::memory_order_acquire)) return false;
    bool bRead = false;
    while (Buffers->Outputs.Pop(Latest))
    {
        bRead = true;
    }
    // A full output ring must not let the previous complete record masquerade as the
    // latest callback. Read this only after the documented scene completion barrier.
    if (bRead && Latest.CallbackSequence != Buffers->CallbacksStarted.load(std::memory_order_acquire))
        Latest.Faults |= Bits(EFault::OutputOverflow);
    if (bRead) ResetFence.ObserveAfterPhysics(Latest, ExternalFrame);
    return bRead;
}

bool FSeaplaneChaosAdapter::CanApplyTransition_External(const FGameThreadTransitionToken& Token, uint64 ExternalFrame) const
{
    check(IsInGameThread());
    return Callback && Buffers && !Buffers->Lifetime.Stopped.load(std::memory_order_acquire)
        && !Buffers->Lifetime.ProducerFaults.load(std::memory_order_acquire)
        && Token.BodyGeneration == Generation && Token.Epoch == PublishedEpoch
        && ResetFence.CanApplyTransition(Token, ExternalFrame);
}
bool FSeaplaneChaosAdapter::CompleteTransition_External(const FGameThreadTransitionToken& Token, uint64 ExternalFrame)
{
    check(IsInGameThread());
    return CanApplyTransition_External(Token, ExternalFrame) && ResetFence.CompleteTransition(Token, ExternalFrame);
}

#if WITH_DEV_AUTOMATION_TESTS
int32 FSeaplaneChaosAdapter::ReadAllAfterPhysics_External(uint64 ExternalFrame, TArray<FStepOutput>& Records)
{
    check(IsInGameThread());
    Records.Reset();
    if (!Buffers || Buffers->Lifetime.Stopped.load(std::memory_order_acquire)) return 0;
    FStepOutput Output;
    while (Buffers->Outputs.Pop(Output)) Records.Add(Output);
    if (Records.Num())
    {
        if (Records.Last().CallbackSequence != Buffers->CallbacksStarted.load(std::memory_order_acquire))
            Records.Last().Faults |= Bits(EFault::OutputOverflow);
        ResetFence.ObserveAfterPhysics(Records.Last(), ExternalFrame);
    }
    return Records.Num();
}
#endif

bool FSeaplaneChaosAdapter::BeginRetirement_External(FChaosScene& Scene, FSeaplaneRetirementTicket& OutTicket)
{
    check(IsInGameThread());
    if (!Buffers) return true;
    if (OutTicket.IsPending()) return false; // Do not silently lose a caller's prior retirement observer.
    Buffers->Lifetime.Stopped.store(true, std::memory_order_release);
    if (Buffers->Lifetime.Retired.load(std::memory_order_acquire))
    {
        Callback = nullptr;
        OutTicket.Buffers = Buffers;
        return Buffers->Lifetime.CanReleaseBody();
    }
    if (!Scene.GetSolver() || Scene.GetSolver() != RegisteredSolver) return false;
    Scene.WaitPhysScenes(); // no scene write lock held here
    if (Callback)
    {
        if (!Callback->DetachBody_AssumesSceneIdle_External()) return false;
        Scene.GetSolver()->UnregisterAndFreeSimCallbackObject_External(Callback);
        Callback = nullptr;
        Buffers->Lifetime.RetirementRequested.store(true, std::memory_order_release);
    }
    OutTicket.Buffers = Buffers;
    return Buffers->Lifetime.CanReleaseBody();
}
bool FSeaplaneChaosAdapter::StopAndFence_External(FChaosScene& Scene)
{
    FSeaplaneRetirementTicket Ticket;
    return BeginRetirement_External(Scene, Ticket) && IsRetired_External();
}
bool FSeaplaneChaosAdapter::IsRetired_External() const
{
    check(IsInGameThread());
    return !Buffers || Buffers->Lifetime.IsRetirementComplete();
}
bool FSeaplaneRetirementTicket::IsPending() const
{ return Buffers && !Buffers->Lifetime.IsRetirementComplete(); }
bool FSeaplaneRetirementTicket::IsRetired() const
{ return !Buffers || Buffers->Lifetime.IsRetirementComplete(); }
bool FSeaplaneRetirementTicket::CanReleaseBody() const
{ return !Buffers || Buffers->Lifetime.CanReleaseBody(); }
