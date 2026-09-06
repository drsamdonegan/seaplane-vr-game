#pragma once

#include "CoreMinimal.h"
#include "Flight/SeaplaneAircraftDataAsset.h"

// Test-only feedback driver copied from reviewed candidate 47c98dc. It writes ordinary
// router commands only. The client test supplies completed physics samples/time and forces
// engine-off approach; it never writes transforms, velocities, forces or plant telemetry.
namespace SeaplaneChaosJourneyPilot
{
enum class EPhase : uint8 { Settle, Takeoff, Climb, Circuit, Approach, Rollout, Complete };

struct FSample
{
    float Speed = 0, Altitude = 0, VerticalSpeed = 0;
    float Pitch = 0, PitchRate = 0, Roll = 0, RollRate = 0, Heading = 0, Beta = 0;
    int32 WetPanels = 0;
};

struct FConfig
{
    float SettleSeconds = 3.0f;
    float CruiseAltitudeM = 120.0f;
    float CruiseSpeedMps = 50.0f;
    float ApproachSpeedMps = 38.0f;
    float CircuitBankDeg = 25.0f;
    float CircuitDegrees = 360.0f;
    float ClimbMps = 5.0f;
    float DescentMps = 3.0f;
    float PitchKp = 0.045f;
    float PitchKi = 0.012f;
    float PitchKd = 0.035f;
    float RollKp = 0.04f;
    float RollKd = 0.035f;
    float SpeedKp = 0.03f;
    float VerticalKp = 0.7f;
};

struct FCommand
{
    float Pitch = 0, Roll = 0, Yaw = 0, Throttle = 0;
    bool bEngine = false;
    bool bValid = true;
    float TargetPitch = 0, TargetVerticalSpeed = 0, TargetRoll = 0;
};

struct FState
{
    EPhase Phase = EPhase::Settle;
    float Elapsed = 0, PitchIntegral = 0, StartHeading = 0, PreviousHeading = 0, CircuitProgress = 0;
    FConfig Config;
    bool bFailed = false;

    void Reset(float Heading)
    {
        Phase = EPhase::Settle;
        Elapsed = PitchIntegral = CircuitProgress = 0;
        StartHeading = PreviousHeading = Heading;
        bFailed = false;
    }

    FCommand Update(float Dt, const FSample& S, const USeaplaneAircraftDataAsset& D)
    {
        FCommand C;
        if (!FMath::IsFinite(Dt) || Dt <= 0 || Dt > 0.25f
            || !FMath::IsFinite(S.Speed) || !FMath::IsFinite(S.Altitude) || !FMath::IsFinite(S.VerticalSpeed)
            || !FMath::IsFinite(S.Pitch) || !FMath::IsFinite(S.PitchRate) || !FMath::IsFinite(S.Roll)
            || !FMath::IsFinite(S.RollRate) || !FMath::IsFinite(S.Heading) || !FMath::IsFinite(S.Beta))
        {
            bFailed = true; C.bValid = false;
            return C;
        }
        Elapsed += Dt;
        if (Phase == EPhase::Circuit)
            CircuitProgress += FMath::FindDeltaAngleDegrees(PreviousHeading, S.Heading);
        PreviousHeading = S.Heading;
        if (Phase == EPhase::Settle && Elapsed >= Config.SettleSeconds) Phase = EPhase::Takeoff;
        if (Phase == EPhase::Takeoff && S.Altitude > 3 && S.WetPanels == 0) Phase = EPhase::Climb;
        if (Phase == EPhase::Climb && S.Altitude >= Config.CruiseAltitudeM - 10 && S.Speed >= 45)
        {
            Phase = EPhase::Circuit;
            CircuitProgress = 0;
        }
        if (Phase == EPhase::Circuit && CircuitProgress >= Config.CircuitDegrees) Phase = EPhase::Approach;
        if (Phase == EPhase::Approach && S.Altitude < 1.2f && S.WetPanels > 0) Phase = EPhase::Rollout;
        if (Phase == EPhase::Rollout && S.WetPanels > 0 && S.Speed < 2) Phase = EPhase::Complete;
        if (Phase == EPhase::Settle || Phase == EPhase::Complete)
        {
            PitchIntegral = 0;
            return C;
        }

        C.bEngine = Phase != EPhase::Rollout;
        C.TargetRoll = Phase == EPhase::Circuit ? Config.CircuitBankDeg : 0;
        const bool bApproach = Phase == EPhase::Approach;
        const float TargetSpeed = bApproach ? Config.ApproachSpeedMps : Config.CruiseSpeedMps;
        const float V = FMath::Max(S.Speed, 20.0f);
        const float QS = 0.5f * D.AirDensity * V * V * D.WingAreaM2;
        const float Load = 1.0f / FMath::Max(0.5f, FMath::Cos(FMath::DegreesToRadians(C.TargetRoll)));
        const float SupportCL = D.MassKg * 9.81f * Load / FMath::Max(QS, 1.0f);
        const float SupportAlpha = FMath::Clamp(FMath::RadiansToDegrees(
            (SupportCL - D.CL0) / FMath::Max(D.CLAlphaPerRad, 0.1f)), 0.0f, 10.0f);
        if (Phase == EPhase::Takeoff)
        {
            C.Throttle = 1;
            C.TargetPitch = S.Speed < 28 ? 6.0f : 8.5f;
        }
        else if (Phase == EPhase::Rollout)
        {
            C.TargetPitch = 6;
            C.Throttle = 0;
        }
        else
        {
            C.TargetVerticalSpeed = bApproach
                ? -FMath::Clamp(0.15f * (S.Altitude - 0.5f), 0.35f, Config.DescentMps)
                : FMath::Clamp(0.2f * (Config.CruiseAltitudeM - S.Altitude), -Config.DescentMps, Config.ClimbMps);
            // Exchange height for speed before an underspeed climb becomes a stall.
            if (!bApproach) C.TargetVerticalSpeed += FMath::Clamp(0.3f * (S.Speed - TargetSpeed), -4.0f, 2.0f);
            C.TargetPitch = FMath::Clamp(SupportAlpha + FMath::RadiansToDegrees(FMath::Atan2(C.TargetVerticalSpeed, V))
                + Config.VerticalKp * (C.TargetVerticalSpeed - S.VerticalSpeed), -5.0f, 14.0f);
            const float Drag = QS * (D.CD0 + D.InducedK * SupportCL * SupportCL);
            const float RequiredThrust = Drag + D.MassKg * 9.81f * C.TargetVerticalSpeed / V;
            const float AvailableThrust = D.ThrustMaxN * FMath::Max(0.1f,
                1.0f - D.ThrustFalloff * FMath::Clamp(V / FMath::Max(D.ThrustVRefMps, 1.0f), 0.0f, 1.0f));
            C.Throttle = FMath::Clamp(RequiredThrust / FMath::Max(AvailableThrust, 1.0f)
                + Config.SpeedKp * (TargetSpeed - S.Speed), 0.0f, 1.0f);
        }
        const float Error = C.TargetPitch - S.Pitch;
        const float Raw = Config.PitchKp * Error - Config.PitchKd * S.PitchRate + PitchIntegral;
        // Conditional integration prevents a saturated actuator accumulating more error.
        if (FMath::Abs(Raw) < 1 || Raw * Error < 0)
            PitchIntegral = FMath::Clamp(PitchIntegral + Config.PitchKi * Error * Dt, -0.7f, 0.7f);
        C.Pitch = FMath::Clamp(Config.PitchKp * Error - Config.PitchKd * S.PitchRate + PitchIntegral, -1.0f, 1.0f);
        C.Roll = FMath::Clamp(Config.RollKp * (C.TargetRoll - S.Roll) - Config.RollKd * S.RollRate, -1.0f, 1.0f);
        C.Yaw = Phase == EPhase::Circuit ? FMath::Clamp(0.04f * S.Beta, -0.3f, 0.3f)
            : FMath::Clamp(0.03f * FMath::FindDeltaAngleDegrees(S.Heading, StartHeading), -0.3f, 0.3f);
        return C;
    }
};
}
