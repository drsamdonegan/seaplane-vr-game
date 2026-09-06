#pragma once

#include "CoreMinimal.h"
#include "Flight/SeaplanePhysicsCommandBridge.h"

class FChaosScene;
namespace Chaos { class FSingleParticlePhysicsProxy; class FPhysicsSolverBase; }
class FSeaplaneIntegrationCallback;

// A non-UObject observer/owner. It retains no body, scene, UObject or raw callback.
// Dropping the ticket while retirement is pending is safe: Chaos's callback holds
// another shared storage reference until its own destructor acknowledges retirement.
class SEAPLANEVR_API FSeaplaneRetirementTicket
{
public:
    bool IsPending() const;
    bool IsRetired() const;
    bool CanReleaseBody() const;
private:
    friend class FSeaplaneChaosAdapter;
    TSharedPtr<SeaplanePhysicsBridge::FBuffers, ESPMode::ThreadSafe> Buffers;
};

// Synchronous production component adapter, also exercised by isolated solver tests.
// One instance, one body generation, one GT producer. Frozen kernel values have no
// UObjects; the solver callback owns a shared buffer lifetime and is freed by Chaos.
class SEAPLANEVR_API FSeaplaneChaosAdapter
{
public:
    FSeaplaneChaosAdapter() = default;
    ~FSeaplaneChaosAdapter();
    FSeaplaneChaosAdapter(const FSeaplaneChaosAdapter&) = delete;
    FSeaplaneChaosAdapter& operator=(const FSeaplaneChaosAdapter&) = delete;
    bool Register_External(FChaosScene& Scene, Chaos::FSingleParticlePhysicsProxy* BodyProxy,
        uint64 BodyGeneration, const SeaplaneFlightKernel::FTuningSnapshot& Tuning,
        const SeaplaneFlightKernel::FWaterSnapshot& Water, double MaximumDeltaSeconds, double MaximumCommandAgeSeconds);
    bool Publish_External(const SeaplanePhysicsBridge::FCommandPacket& Packet, uint64 ExternalFrame);
    // Call after the scene completion barrier in TG_PostPhysics. Consuming the reset ack
    // records this frame; ResumeNeutral is refused until a strictly later external frame.
    bool ReadAfterPhysics_External(uint64 ExternalFrame, SeaplanePhysicsBridge::FStepOutput& Latest);
    // Only the next game-thread physics boundary may apply the acknowledged operation.
    // Validate live ownership/clearance/fade there, perform the scene write, then complete.
    // Completion enables neutral resume; it does not itself mutate any scene object.
    bool CanApplyTransition_External(const SeaplanePhysicsBridge::FGameThreadTransitionToken& Token, uint64 ExternalFrame) const;
    bool CompleteTransition_External(const SeaplanePhysicsBridge::FGameThreadTransitionToken& Token, uint64 ExternalFrame);
#if WITH_DEV_AUTOMATION_TESTS
    // GT-only evidence drain: preserve each callback record for the execution spike.
    // Allocates only into the caller's external array, never on the solver thread.
    int32 ReadAllAfterPhysics_External(uint64 ExternalFrame, TArray<SeaplanePhysicsBridge::FStepOutput>& Records);
#endif
    // Call while the synchronous scene and body are valid, outside scene locks/GC.
    // Stop publication, wait existing tasks, detach the internal body pointer, then
    // queue solver-owned unregister. Success means the component/body may finish
    // destruction; the ticket separately reports final callback retirement. No future
    // frame is waited here and no caller manually advances or deletes the solver.
    bool BeginRetirement_External(FChaosScene& Scene, FSeaplaneRetirementTicket& OutTicket);
    // Convenience final-status check; false may mean retirement remains queued even
    // after successful body detachment. EndPlay should use BeginRetirement + its ticket.
    bool StopAndFence_External(FChaosScene& Scene);
    bool IsRetired_External() const;
private:
    FSeaplaneIntegrationCallback* Callback = nullptr; // borrowed until unregister request
    Chaos::FPhysicsSolverBase* RegisteredSolver = nullptr; // identity only; scene owns lifetime
    TSharedPtr<SeaplanePhysicsBridge::FBuffers, ESPMode::ThreadSafe> Buffers;
    uint64 Generation = 0, PublishedEpoch = 0, PublishedSequence = 0;
    double MaximumCommandAge = 0;
    SeaplanePhysicsBridge::FResetPublicationFence ResetFence;
};
