#pragma once
#include "CoreMinimal.h"
#include "Flight/SeaplaneFlightModelComponent.h"

namespace SeaplaneInstruments
{
enum EInstrument : uint8 { Airspeed, Altitude, VerticalSpeed, Heading, Sideslip, Count };

// Values and face angles match scripts/game/instruments/panel.json. These are
// current still-air / world-zero-datum instruments, not a pitot/static model.
struct FReadings
{
    double Values[Count]{};
    double AnglesDeg[Count]{};
};

inline double Sweep(double Value, double Min, double Max, double Start, double End)
{
    return FMath::Lerp(Start, End, FMath::Clamp((Value - Min) / (Max - Min), 0.0, 1.0));
}

inline bool Read(const FSeaplaneFlightTelemetry& T, FReadings& Out)
{
    const double Values[]{T.AirspeedMps, T.AltitudeM, T.VelocityWorldMps.Z, T.HeadingDeg, T.BetaDeg};
    for (double V : Values) if (!FMath::IsFinite(V)) return false;
    if (T.AirspeedMps < 0 || T.VelocityWorldMps.ContainsNaN()) return false;
    Out.Values[Airspeed] = double(T.AirspeedMps) * (3600.0 / 1852.0);
    Out.Values[Altitude] = double(T.AltitudeM) / 0.3048;
    Out.Values[VerticalSpeed] = T.VelocityWorldMps.Z * (60.0 / 0.3048);
    Out.Values[Heading] = FMath::Fmod(FMath::Fmod(double(T.HeadingDeg), 360.0) + 360.0, 360.0);
    Out.Values[Sideslip] = T.BetaDeg;
    for (double V : Out.Values) if (!FMath::IsFinite(V)) return false;
    Out.AnglesDeg[Airspeed] = Sweep(Out.Values[Airspeed], 0, 160, 225, -45);
    Out.AnglesDeg[Altitude] = Sweep(Out.Values[Altitude], 0, 6000, 225, -45);
    Out.AnglesDeg[VerticalSpeed] = Sweep(Out.Values[VerticalSpeed], -2000, 2000, 225, -45);
    Out.AnglesDeg[Heading] = 90.0 - Out.Values[Heading];
    Out.AnglesDeg[Sideslip] = Sweep(Out.Values[Sideslip], -30, 30, 160, 20);
    return true;
}

inline FQuat NeedleRotation(double FaceAngleDeg)
{
    // Source +Y is reflected on import. The UE face basis is right=+Y,
    // up=(sin30,0,cos30); this axis moves right towards up for a positive angle.
    return FQuat(FVector(FMath::Sqrt(0.75), 0, -0.5), FMath::DegreesToRadians(FaceAngleDeg));
}

enum class EPublication : uint8 { Fresh, Hold, Invalid };
struct FState
{
    SeaplaneWaterSync::FWaterClock Clock;
    FReadings Readings;
    double UnchangedSeconds = 0;
    bool bValid = false;

    EPublication Update(const FSeaplaneFlightTelemetry& T,
        const SeaplaneWaterSync::FCompletedPhysicsStep& Step, double FrameSeconds)
    {
        using namespace SeaplaneWaterSync;
        auto Invalid = [this]() { bValid = false; return EPublication::Invalid; };
        FReadings Candidate;
        const double Completed = Step.SimulationTimeSeconds + Step.DeltaSeconds;
        // ControlsReady is deliberately absent: a disarmed aircraft still has
        // instruments. No input-router state or decorative RPM proxy is read.
        if (!T.bCompletedPhysicsValid || T.bSawNonFinite || !Read(T, Candidate)
            || !FMath::IsFinite(FrameSeconds) || FrameSeconds < 0
            || !FMath::IsFinite(T.CompletedSimulationTimeSeconds)
            || !FMath::IsFinite(Completed) || FMath::Abs(Completed - T.CompletedSimulationTimeSeconds) > 1e-7
            || !Step.BodyGeneration || !Step.Epoch || !Step.CallbackSequence || Step.Faults
            || !Step.bPostIntegrateObserved || !Step.bSceneCompletionObserved
            || Step.CallbackSequence != Step.ObservedLatestCompletedSequence
            || !FMath::IsFinite(Step.DeltaSeconds) || Step.DeltaSeconds <= 0)
            return Invalid();
        const bool bSameClock = Clock.bConfigured && Clock.BodyGeneration == Step.BodyGeneration && Clock.Epoch == Step.Epoch;
        if (bSameClock && Clock.bHasCompletedStep && Clock.CallbackSequence == Step.CallbackSequence
            && Clock.CompletedSimulationTimeSeconds == Completed)
        {
            UnchangedSeconds += FrameSeconds;
            // Paused worlds do not tick this component. Sleeping bodies may hold
            // a completed sample; an awake producer that stops publishing may not.
            if (!bValid || (!T.bSleeping && UnchangedSeconds > 0.5)) return Invalid();
            return EPublication::Hold;
        }
        FWaterClock CandidateClock = Clock;
        if (!bSameClock && !CandidateClock.Begin(Step.BodyGeneration, Step.Epoch, Step.SimulationTimeSeconds)) return Invalid();
        if (CandidateClock.Advance(Step) != EClockStatus::Ok) return Invalid();
        Clock = CandidateClock; Readings = Candidate; UnchangedSeconds = 0; bValid = true;
        return EPublication::Fresh;
    }
};
}
