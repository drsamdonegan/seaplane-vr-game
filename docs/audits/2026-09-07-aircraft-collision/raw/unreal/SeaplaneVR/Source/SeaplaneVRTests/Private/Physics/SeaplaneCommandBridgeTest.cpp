#if WITH_DEV_AUTOMATION_TESTS
#include "Flight/SeaplanePhysicsCommandBridge.h"
#include "Misc/AutomationTest.h"
#include <limits>

using namespace SeaplanePhysicsBridge;
namespace
{
FCommandPacket Packet(ECommandKind Kind, uint64 Epoch, uint64 Sequence)
{
    FCommandPacket P;
    P.BodyGeneration = 7; P.Epoch = Epoch; P.Sequence = Sequence; P.Kind = Kind;
    P.SampleSimulationTimeSeconds = 1; P.ValidUntilSimulationTimeSeconds = 1.2;
    return P;
}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneBridgeQueueTest, "SeaplaneVR.Physics.CommandBridge.Queue",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)
bool FSeaplaneBridgeQueueTest::RunTest(const FString& Parameters)
{
    TSpscRing<FCommandPacket, 4> Queue;
    FCommandPacket Readback;
    TestFalse(TEXT("Empty ring does not invent an input"), Queue.Pop(Readback));
    uint64 Sequence = 0;
    for (int32 Wrap = 0; Wrap < 1024; ++Wrap)
    {
        const uint64 First = Sequence + 1;
        for (int32 I = 0; I < 4; ++I)
            if (!Queue.Push(Packet(ECommandKind::Continuous, 1, ++Sequence)))
                return TestTrue(TEXT("Every available slot accepts one packet"), false);
        TestFalse(TEXT("Full ring rejects overflow without replacing unread data"), Queue.Push(Packet(ECommandKind::Reset, 2, Sequence + 1)));
        for (int32 I = 0; I < 4; ++I)
        {
            if (!Queue.Pop(Readback)) return TestTrue(TEXT("Every queued packet remains readable"), false);
            if (Readback.Sequence != First + I) return TestTrue(TEXT("FIFO survives repeated storage wraparound"), false);
        }
        if (Queue.Pop(Readback)) return TestTrue(TEXT("A consumed packet cannot be read twice"), false);
    }
    TestTrue(TEXT("Storage wraps without clearing either ownership index"), Queue.CanPush());
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneBridgeEpochTest, "SeaplaneVR.Physics.CommandBridge.Epoch",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)
bool FSeaplaneBridgeEpochTest::RunTest(const FString& Parameters)
{
    FCommandConsumer State(7);
    SeaplaneFlightKernel::FCommand Controls;
    TestTrue(TEXT("Initial reset accepted"), State.Consume(Packet(ECommandKind::Reset, 1, 1), 1));
    TestFalse(TEXT("Reset acknowledgement does not arm commands"), State.Read(1, Controls));
    TestTrue(TEXT("Reset delivers neutral controls"), IsNeutral(Controls));
    TestFalse(TEXT("Continuous command cannot bypass reset resume"), State.Consume(Packet(ECommandKind::Continuous, 1, 2), 1));
    TestTrue(TEXT("Fresh epoch recovers the fault"), State.Consume(Packet(ECommandKind::Reset, 2, 3), 1));
    TestTrue(TEXT("Explicit neutral resume accepted"), State.Consume(Packet(ECommandKind::ResumeNeutral, 2, 4), 1));
    auto Running = Packet(ECommandKind::Continuous, 2, 5);
    Running.Controls.Throttle = 0.8f; Running.Controls.bEngine = true;
    TestTrue(TEXT("New normalized controls accepted"), State.Consume(Running, 1));
    for (int32 Step = 0; Step < 4; ++Step)
    {
        TestTrue(TEXT("Held command valid for each integration boundary"), State.Read(1.01 + Step * 0.005, Controls));
        TestTrue(TEXT("Repeated substeps retain values and consumed sequence"), Controls.bEngine && Controls.Throttle == 0.8f && State.LastSequence == 5);
    }
    TestTrue(TEXT("Focus loss publishes a newer neutral epoch"), State.Consume(Packet(ECommandKind::Reset, 3, 6), 1.04));
    TestFalse(TEXT("Old queued frame is discarded after focus loss"), State.Consume(Running, 1.04));
    TestEqual(TEXT("Old epoch discard recorded"), State.DiscardedOldEpoch, uint64(1));
    TestFalse(TEXT("Old engine/throttle cannot survive reset"), State.Read(1.04, Controls));
    TestTrue(TEXT("Reset remains neutral"), IsNeutral(Controls));
    TestFalse(TEXT("Duplicate reset sequence is rejected"), State.Consume(Packet(ECommandKind::Reset, 3, 6), 1.04));
    TestTrue(TEXT("Sequence diagnostic is explicit"), (State.Faults & Bits(EFault::SequenceRegression)) != 0);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneBridgeValidityTest, "SeaplaneVR.Physics.CommandBridge.Validity",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)
bool FSeaplaneBridgeValidityTest::RunTest(const FString& Parameters)
{
    auto P = Packet(ECommandKind::Continuous, 1, 1);
    TestTrue(TEXT("Finite normalized bounded-duration packet accepted"), IsPacketValid(P));
    P.Controls.Roll = std::numeric_limits<float>::quiet_NaN();
    TestFalse(TEXT("NaN command rejected"), IsPacketValid(P));
    P = Packet(ECommandKind::Continuous, 1, 1); P.Controls.PitchTrimRate = 1;
    TestTrue(TEXT("Trim-only continuous input is valid and wakes a sleeping body"), IsPacketValid(P) && !IsNeutral(P.Controls));
    P.Kind = ECommandKind::Reset;
    TestFalse(TEXT("A neutral reset cannot carry a trim rate"), IsPacketValid(P));
    P.Kind = ECommandKind::ResumeNeutral;
    TestFalse(TEXT("A neutral resume cannot carry a trim rate"), IsPacketValid(P));
    P.Kind = ECommandKind::Continuous; P.Controls.PitchTrimRate = 1.001f;
    TestFalse(TEXT("Out-of-range trim rate rejected"), IsPacketValid(P));
    P.Controls.PitchTrimRate = std::numeric_limits<float>::quiet_NaN();
    TestFalse(TEXT("NaN trim rate rejected by both command validators"),
        IsPacketValid(P) || SeaplaneFlightKernel::ValidateCommand(P.Controls));
    P = Packet(ECommandKind::Continuous, 1, 1); P.Controls.Throttle = 1.001f;
    TestFalse(TEXT("Out-of-range command rejected rather than silently clamped"), IsPacketValid(P));
    P = Packet(ECommandKind::Reset, 1, 1); P.Controls.bEngine = true;
    TestFalse(TEXT("Reset must explicitly neutralize the engine"), IsPacketValid(P));
    P = Packet(ECommandKind::Continuous, 1, 1); P.ValidUntilSimulationTimeSeconds = 100;
    TestFalse(TEXT("Unbounded stale command lifetime rejected"), IsPacketValid(P));
    FCommandConsumer State(7);
    TestFalse(TEXT("Future world-clock sample cannot be consumed as current solver time"), State.Consume(Packet(ECommandKind::Reset, 1, 1), 0.5));
    State.Consume(Packet(ECommandKind::Reset, 2, 2), 1);
    State.Consume(Packet(ECommandKind::ResumeNeutral, 2, 3), 1);
    SeaplaneFlightKernel::FCommand Controls;
    TestFalse(TEXT("Expired command fails closed"), State.Read(1.21, Controls));
    TestTrue(TEXT("Expired controls are neutral"), IsNeutral(Controls));
    State.Consume(Packet(ECommandKind::Reset, 3, 4), 1.21);
    State.Consume(Packet(ECommandKind::ResumeNeutral, 3, 5), 1.21);
    P = Packet(ECommandKind::Continuous, 3, 6); P.Controls.PitchTrimRate = 1;
    P.SampleSimulationTimeSeconds = 1.21; P.ValidUntilSimulationTimeSeconds = 1.4;
    TestTrue(TEXT("Trim command delivered before expiry"), State.Consume(P, 1.21) && State.Read(1.3, Controls) && Controls.PitchTrimRate==1);
    TestFalse(TEXT("Lost producer expires a held trim command"), State.Read(1.41, Controls));
    TestTrue(TEXT("Expired trim rate is zero"), Controls.PitchTrimRate==0);
    P = Packet(ECommandKind::Reset, 3, 4); P.BodyGeneration = 8;
    TestFalse(TEXT("Recreated body cannot receive the previous adapter's packet"), State.Consume(P, 1));
    TestTrue(TEXT("Body mismatch recorded"), (State.Faults & Bits(EFault::WrongBody)) != 0);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneBridgeBarrierTest, "SeaplaneVR.Physics.CommandBridge.ResetBarrier",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)
bool FSeaplaneBridgeBarrierTest::RunTest(const FString& Parameters)
{
    FResetPublicationFence Fence;
    const auto Resume = Packet(ECommandKind::ResumeNeutral, 2, 5);
    TestFalse(TEXT("No resume before physics acknowledgement"), Fence.CanResume(Resume, 100));
    FStepOutput Output;
    Output.BodyGeneration = 7;
    Output.Epoch = 2; Output.ResetAckSequence = 4; Output.bWaitingForResume = true;
    Fence.ObserveAfterPhysics(Output, 100);
    TestFalse(TEXT("Pre-integration output is not completion evidence"), Fence.CanResume(Resume, 101));
    Output.bPostIntegrateObserved = true; Output.Faults = Bits(EFault::OutputOverflow);
    Fence.ObserveAfterPhysics(Output, 100);
    TestFalse(TEXT("Faulted readback cannot arm input"), Fence.CanResume(Resume, 101));
    Output.Faults = 0; Fence.ObserveAfterPhysics(Output, 100);
    TestFalse(TEXT("Same-frame resume rejected"), Fence.CanResume(Resume, 100));
    TestTrue(TEXT("Following frame may publish neutral resume"), Fence.CanResume(Resume, 101));
    TestFalse(TEXT("Different epoch does not inherit acknowledgement"), Fence.CanResume(Packet(ECommandKind::ResumeNeutral, 3, 6), 101));
    // The semantic edge is consumed once, while every completed substep repeats
    // its token. Repetition is observation, never a second game-thread operation.
    FCommandConsumer Consumer(7);
    uint64 Sequence=0;
    for (uint64 Event=1;Event<=100;++Event)
    {
        auto Edge=Packet(ECommandKind::Reset,Event,++Sequence);
        Edge.TransitionKind=Event%2 ? EGameThreadTransition::MooringCapture : EGameThreadTransition::MooringRelease;
        Edge.TransitionSequence=Event;
        TestTrue(TEXT("Neutral semantic edge consumed once"),Consumer.Consume(Edge,1));
        FResetPublicationFence SemanticFence;
        FStepOutput Ack;
        Ack.BodyGeneration=7;Ack.Epoch=Event;Ack.ResetAckSequence=Edge.Sequence;
        Ack.Transition=Consumer.Transition;Ack.TransitionCount=Consumer.TransitionCount;
        Ack.bWaitingForResume=true;Ack.bPostIntegrateObserved=true;
        SemanticFence.ObserveAfterPhysics(Ack,200);
        for (int Step=0;Step<8;++Step)
        {
            SeaplaneFlightKernel::FCommand Neutral;
            TestFalse(TEXT("Semantic reset holds controls neutral across substeps"),Consumer.Read(1+.005*Step,Neutral));
            TestTrue(TEXT("Substeps neither replay nor increment transition events"),
                IsNeutral(Neutral)&&Consumer.TransitionCount==Event&&Consumer.Transition.Matches(Ack.Transition));
        }
        const auto Rearm=Packet(ECommandKind::ResumeNeutral,Event,++Sequence);
        TestFalse(TEXT("A solver acknowledgement cannot resume before scene application"),SemanticFence.CanResume(Rearm,201));
        TestFalse(TEXT("Capture cannot apply in acknowledgement frame"),SemanticFence.CompleteTransition(Ack.Transition,200));
        auto Wrong=Ack.Transition;++Wrong.BodyGeneration;
        TestFalse(TEXT("Another body cannot use this transition token"),SemanticFence.CanApplyTransition(Wrong,201));
        Wrong=Ack.Transition;++Wrong.Epoch;
        TestFalse(TEXT("Another epoch cannot use this transition token"),SemanticFence.CanApplyTransition(Wrong,201));
        Wrong=Ack.Transition;Wrong.Kind=EGameThreadTransition::None;
        TestFalse(TEXT("Mismatched operation cannot use this token"),SemanticFence.CanApplyTransition(Wrong,201));
        TestTrue(TEXT("Next frame may complete exactly the acknowledged transition"),SemanticFence.CompleteTransition(Ack.Transition,201));
        TestFalse(TEXT("One completed semantic operation cannot apply twice"),SemanticFence.CompleteTransition(Ack.Transition,202));
        TestTrue(TEXT("Only explicit completion permits neutral resume"),SemanticFence.CanResume(Rearm,201)&&Consumer.Consume(Rearm,1));
    }
    auto Invalid=Packet(ECommandKind::Continuous,101,++Sequence);
    Invalid.TransitionKind=EGameThreadTransition::MooringCapture;Invalid.TransitionSequence=101;
    TestFalse(TEXT("Semantic edge cannot hide in continuous controls"),IsPacketValid(Invalid));
    Invalid.Kind=ECommandKind::Reset;Invalid.TransitionSequence=0;
    TestFalse(TEXT("Semantic edge requires a monotonic identity"),IsPacketValid(Invalid));
    Invalid.TransitionKind=EGameThreadTransition::None;Invalid.TransitionSequence=101;
    TestFalse(TEXT("Ordinary packets cannot smuggle a transition identity"),IsPacketValid(Invalid));
    Invalid.TransitionKind=EGameThreadTransition::MooringCapture;
    TestFalse(TEXT("Expired semantic request cannot be acknowledged later"),Consumer.Consume(Invalid,1.21));
    TestEqual(TEXT("Expired edge does not increment actual event count"),Consumer.TransitionCount,uint64(100));
    TestTrue(TEXT("New ordinary reset cancels pending semantic state"),Consumer.Consume(Packet(ECommandKind::Reset,102,++Sequence),1));
    TestTrue(TEXT("Cancellation clears token without inventing another event"),!Consumer.Transition.IsValid()&&Consumer.TransitionCount==100);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneBridgeRetirementTest, "SeaplaneVR.Physics.CommandBridge.Retirement",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)
bool FSeaplaneBridgeRetirementTest::RunTest(const FString& Parameters)
{
    FLifetimeState Life;
    TestFalse(TEXT("Active callback does not permit body release"), Life.CanReleaseBody());
    Life.Stopped.store(true);
    TestFalse(TEXT("Stop flag / unregister request alone is insufficient"), Life.CanReleaseBody());
    Life.RetirementRequested.store(true);
    TestFalse(TEXT("Queued removal alone does not detach the body"), Life.CanReleaseBody());
    Life.BodyDetached.store(true); Life.InFlight.store(1);
    TestFalse(TEXT("Detached body still waits existing callback completion"), Life.CanReleaseBody());
    Life.InFlight.store(0);
    TestTrue(TEXT("Stopped detached callback with queued removal permits body release"), Life.CanReleaseBody());
    TestFalse(TEXT("Body detachment is not final callback retirement"), Life.IsRetirementComplete());
    Life.Retired.store(true); Life.InFlight.store(1);
    TestFalse(TEXT("Retirement acknowledgement with an in-flight callback is insufficient"), Life.CanReleaseBody());
    TestFalse(TEXT("Retirement proof also requires zero in-flight"), Life.IsRetirementComplete());
    Life.InFlight.store(0);
    TestTrue(TEXT("Stopped + solver retirement ack + zero in-flight permits release"), Life.CanReleaseBody());
    TestTrue(TEXT("Solver destruction acknowledgement completes retirement"), Life.IsRetirementComplete());
    return true; // Pure protocol test; does not claim the actual solver retired a callback.
}
#endif
