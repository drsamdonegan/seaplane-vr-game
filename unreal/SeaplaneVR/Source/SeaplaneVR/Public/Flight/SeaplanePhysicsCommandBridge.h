#pragma once

#include "Flight/SeaplaneFlightKernel.h"
#include <atomic>
#include <cmath>
#include <cstdint>
#include <type_traits>

// Fixed storage only. One GT producer and one solver consumer; neither thread rewinds
// the other thread's index. This is not a seqlock around concurrently copied structs.
namespace SeaplanePhysicsBridge
{
static_assert(std::atomic<std::uint32_t>::is_always_lock_free);
static_assert(std::atomic<std::uint64_t>::is_always_lock_free);
static_assert(std::atomic<bool>::is_always_lock_free);
template<class T, std::uint32_t Capacity>
class TSpscRing
{
    static_assert(std::is_trivially_copyable_v<T>);
    static_assert(Capacity > 1 && (Capacity & (Capacity - 1)) == 0);
public:
    bool CanPush() const noexcept
    { return Write.load(std::memory_order_relaxed) - Read.load(std::memory_order_acquire) < Capacity; }
    bool Push(const T& Value) noexcept
    {
        const auto W = Write.load(std::memory_order_relaxed);
        if (W - Read.load(std::memory_order_acquire) >= Capacity) return false;
        Slots[W & (Capacity - 1)] = Value;
        Write.store(W + 1, std::memory_order_release);
        return true;
    }
    bool Pop(T& Value) noexcept
    {
        const auto R = Read.load(std::memory_order_relaxed);
        if (R == Write.load(std::memory_order_acquire)) return false;
        Value = Slots[R & (Capacity - 1)];
        Read.store(R + 1, std::memory_order_release);
        return true;
    }
private:
    T Slots[Capacity]{};
    alignas(64) std::atomic<std::uint32_t> Write{0};
    alignas(64) std::atomic<std::uint32_t> Read{0};
};

enum class ECommandKind : std::uint8_t { Reset, ResumeNeutral, Continuous };
enum class EGameThreadTransition : std::uint8_t { None, MooringCapture, MooringRelease };
inline bool IsMooringTransition(EGameThreadTransition Kind) noexcept
{ return Kind == EGameThreadTransition::MooringCapture || Kind == EGameThreadTransition::MooringRelease; }
struct FGameThreadTransitionToken
{
    std::uint64_t BodyGeneration = 0, Epoch = 0, Sequence = 0;
    EGameThreadTransition Kind = EGameThreadTransition::None;
    bool IsValid() const noexcept { return BodyGeneration && Epoch && Sequence && IsMooringTransition(Kind); }
    bool Matches(const FGameThreadTransitionToken& Other) const noexcept
    { return BodyGeneration == Other.BodyGeneration && Epoch == Other.Epoch && Sequence == Other.Sequence && Kind == Other.Kind; }
};
static_assert(std::is_trivially_copyable_v<FGameThreadTransitionToken>);
enum class EFault : std::uint32_t
{
    None = 0, InvalidCommand = 1u << 0, WrongBody = 1u << 1,
    SequenceRegression = 1u << 2, EpochMismatch = 1u << 3,
    MissingResetBarrier = 1u << 4, ExpiredCommand = 1u << 5,
    InputOverflow = 1u << 6, OutputOverflow = 1u << 7,
    InvalidDelta = 1u << 8, SolverClockMismatch = 1u << 9,
    BodyUnavailable = 1u << 10, InvalidKernelOutput = 1u << 11,
    CallbackPairMismatch = 1u << 12
};
constexpr std::uint32_t Bits(EFault Value) noexcept { return static_cast<std::uint32_t>(Value); }

struct FCommandPacket
{
    std::uint64_t BodyGeneration = 0, Epoch = 0, Sequence = 0;
    // Same solver clock as GetSimTime_Internal. Never UWorld time or wall-clock time.
    double SampleSimulationTimeSeconds = 0;
    double ValidUntilSimulationTimeSeconds = 0;
    ECommandKind Kind = ECommandKind::Reset;
    // A semantic edge is carried only by a new neutral epoch. No UObject or joint
    // identity crosses this queue; completed output returns a generation-bound token.
    EGameThreadTransition TransitionKind = EGameThreadTransition::None;
    std::uint64_t TransitionSequence = 0;
    SeaplaneFlightKernel::FCommand Controls{};
};
static_assert(std::is_trivially_copyable_v<FCommandPacket>);

inline bool IsNeutral(const SeaplaneFlightKernel::FCommand& C) noexcept
{ return C.Pitch == 0 && C.Roll == 0 && C.Yaw == 0 && C.Throttle == 0 && !C.bEngine && C.PitchTrimRate == 0; }
inline bool IsPacketValid(const FCommandPacket& P, double MaximumCommandAgeSeconds = 0.25) noexcept
{
    const auto& C = P.Controls;
    return std::isfinite(MaximumCommandAgeSeconds) && MaximumCommandAgeSeconds > 0
        && P.BodyGeneration && P.Epoch && P.Sequence
        && std::isfinite(P.SampleSimulationTimeSeconds) && P.SampleSimulationTimeSeconds >= 0
        && std::isfinite(P.ValidUntilSimulationTimeSeconds)
        && P.ValidUntilSimulationTimeSeconds >= P.SampleSimulationTimeSeconds
        && P.ValidUntilSimulationTimeSeconds - P.SampleSimulationTimeSeconds <= MaximumCommandAgeSeconds
        && std::isfinite(C.Pitch) && std::abs(C.Pitch) <= 1
        && std::isfinite(C.Roll) && std::abs(C.Roll) <= 1
        && std::isfinite(C.Yaw) && std::abs(C.Yaw) <= 1
        && std::isfinite(C.Throttle) && C.Throttle >= 0 && C.Throttle <= 1
        && std::isfinite(C.PitchTrimRate) && std::abs(C.PitchTrimRate) <= 1
        && ((P.TransitionKind == EGameThreadTransition::None && P.TransitionSequence == 0)
            || (IsMooringTransition(P.TransitionKind) && P.TransitionSequence && P.Kind == ECommandKind::Reset))
        && (P.Kind == ECommandKind::Continuous
            || ((P.Kind == ECommandKind::Reset || P.Kind == ECommandKind::ResumeNeutral) && IsNeutral(C)));
}

// Solver-owned protocol state. Reset acknowledges a new epoch but cannot re-arm controls.
// ResumeNeutral must be published only after GT sees that ack in PostPhysics and reaches
// the following PrePhysics frame. This class independently rejects missing/reset-old epochs.
class FCommandConsumer
{
public:
    explicit FCommandConsumer(std::uint64_t Generation, double MaximumAgeSeconds = 0.25) noexcept
        : BodyGeneration(Generation), MaximumCommandAgeSeconds(MaximumAgeSeconds) {}
    void Fault(EFault Reason) noexcept { Faults |= Bits(Reason); bWaitingForResume = true; Latest.Controls = {}; }
    bool Consume(const FCommandPacket& P, double SimulationTimeSeconds) noexcept
    {
        if (!IsPacketValid(P, MaximumCommandAgeSeconds) || !std::isfinite(SimulationTimeSeconds) || SimulationTimeSeconds < 0
            || P.SampleSimulationTimeSeconds > SimulationTimeSeconds + 1e-6)
        { Fault(EFault::InvalidCommand); return false; }
        if (P.BodyGeneration != BodyGeneration) { Fault(EFault::WrongBody); return false; }
        if (P.Epoch < Epoch) { ++DiscardedOldEpoch; return false; }
        if (P.Sequence <= LastSequence) { Fault(EFault::SequenceRegression); return false; }
        LastSequence = P.Sequence;
        if (P.Kind == ECommandKind::Reset)
        {
            if (P.Epoch <= Epoch) { Fault(EFault::EpochMismatch); return false; }
            if (P.TransitionSequence)
            {
                if (P.TransitionSequence <= LastTransitionSequence) { Fault(EFault::SequenceRegression); return false; }
                if (SimulationTimeSeconds > P.ValidUntilSimulationTimeSeconds) { Fault(EFault::ExpiredCommand); return false; }
                LastTransitionSequence = P.TransitionSequence;
                ++TransitionCount;
                Transition = {BodyGeneration, P.Epoch, P.TransitionSequence, P.TransitionKind};
            }
            else Transition = {}; // A normal reset cancels an uncommitted transition.
            Epoch = P.Epoch; ResetAckSequence = P.Sequence;
            Faults = 0; bWaitingForResume = true; Latest = P;
            return true;
        }
        if (P.Epoch != Epoch || Epoch == 0) { Fault(EFault::EpochMismatch); return false; }
        if (P.Kind == ECommandKind::ResumeNeutral)
        {
            if (!bWaitingForResume || Faults) { Fault(EFault::MissingResetBarrier); return false; }
            bWaitingForResume = false; Latest = P;
            return true;
        }
        if (bWaitingForResume || Faults) { Fault(EFault::MissingResetBarrier); return false; }
        Latest = P;
        return true;
    }
    bool Read(double SimulationTimeSeconds, SeaplaneFlightKernel::FCommand& Out) noexcept
    {
        Out = {};
        if (!std::isfinite(SimulationTimeSeconds) || SimulationTimeSeconds < 0)
        { Fault(EFault::InvalidCommand); return false; }
        if (bWaitingForResume || Faults || Epoch == 0) return false;
        if (SimulationTimeSeconds > Latest.ValidUntilSimulationTimeSeconds)
        { Fault(EFault::ExpiredCommand); return false; }
        Out = Latest.Controls; return true;
    }
    std::uint64_t BodyGeneration = 0, Epoch = 0, LastSequence = 0, ResetAckSequence = 0;
    std::uint64_t DiscardedOldEpoch = 0;
    std::uint64_t LastTransitionSequence = 0, TransitionCount = 0;
    FGameThreadTransitionToken Transition{};
    std::uint32_t Faults = 0;
    bool bWaitingForResume = true;
private:
    double MaximumCommandAgeSeconds;
    FCommandPacket Latest{};
};

struct FStepOutput
{
    std::uint64_t BodyGeneration = 0, Epoch = 0, InputSequence = 0, ResetAckSequence = 0;
    std::uint64_t CallbackSequence = 0, DiscardedOldEpoch = 0;
    FGameThreadTransitionToken Transition{};
    std::uint64_t TransitionCount = 0;
    double SimulationTimeSeconds = 0, DeltaSeconds = 0;
    std::uint32_t Faults = 0;
    bool bWaitingForResume = true, bAppliedForce = false, bPostIntegrateObserved = false;
    bool bBodySleeping = false, bWokeForCommand = false;
    bool bOnGameThread = false, bPhysicsContextKnown = false, bInPhysicsContext = false;
    float PitchTrim = 0, EffectivePitch = 0; // actual solver setting and evaluated elevator
    SeaplanePowerplant::EStatus PowerplantStatus=SeaplanePowerplant::EStatus::Ok;
    SeaplaneFlightKernel::FOutput Kernel{};
    // Kernel state/forces were evaluated before integration. This record is not the
    // final contact-solved body pose. GT PostPhysics must read that body separately.
};
static_assert(std::is_trivially_copyable_v<FStepOutput>);

class FResetPublicationFence
{
public:
    void ObserveAfterPhysics(const FStepOutput& Output, std::uint64_t Frame) noexcept
    {
        if (!Output.bPostIntegrateObserved || Output.Faults) { bTrusted = false; return; }
        if (Output.bPostIntegrateObserved && Output.bWaitingForResume && !Output.Faults
            && Output.ResetAckSequence && Output.Epoch > Epoch)
        {
            Epoch = Output.Epoch; BodyGeneration = Output.BodyGeneration; AcknowledgedFrame = Frame;
            Transition = Output.Transition; bTransitionCompleted = false; bTrusted = true;
        }
    }
    bool CanResume(const FCommandPacket& Packet, std::uint64_t Frame) const noexcept
    { return bTrusted && Packet.BodyGeneration == BodyGeneration && Packet.Epoch == Epoch && Epoch != 0
        && Frame > AcknowledgedFrame && (Transition.Kind == EGameThreadTransition::None || bTransitionCompleted); }
    bool CanApplyTransition(const FGameThreadTransitionToken& Token, std::uint64_t Frame) const noexcept
    { return bTrusted && Token.IsValid() && Token.Matches(Transition) && !bTransitionCompleted && Frame > AcknowledgedFrame; }
    bool CompleteTransition(const FGameThreadTransitionToken& Token, std::uint64_t Frame) noexcept
    {
        if (!CanApplyTransition(Token, Frame)) return false;
        bTransitionCompleted = true;
        return true;
    }
private:
    std::uint64_t BodyGeneration = 0, Epoch = 0, AcknowledgedFrame = 0;
    FGameThreadTransitionToken Transition{};
    bool bTransitionCompleted = false, bTrusted = false;
};

struct FLifetimeState
{
    std::atomic<bool> Stopped{false}, Retired{false}, BodyUnregistered{false};
    std::atomic<bool> BodyDetached{false}, RetirementRequested{false};
    std::atomic<std::uint32_t> InFlight{0}, ProducerFaults{0};
    bool IsRetirementComplete() const noexcept
    { return Stopped.load(std::memory_order_acquire) && Retired.load(std::memory_order_acquire)
        && InFlight.load(std::memory_order_acquire) == 0; }
    // Final retirement is stronger than body detachment. A stopped callback with no
    // handle can outlive the component/body safely while Chaos drains its remove queue.
    bool CanReleaseBody() const noexcept
    { return Stopped.load(std::memory_order_acquire)
        && (Retired.load(std::memory_order_acquire)
            || (BodyDetached.load(std::memory_order_acquire) && RetirementRequested.load(std::memory_order_acquire)))
        && InFlight.load(std::memory_order_acquire) == 0; }
};
struct FBuffers
{
    TSpscRing<FCommandPacket, 16> Commands;
    TSpscRing<FStepOutput, 64> Outputs;
    FLifetimeState Lifetime;
    std::atomic<std::uint64_t> CallbacksStarted{0};
};
}
