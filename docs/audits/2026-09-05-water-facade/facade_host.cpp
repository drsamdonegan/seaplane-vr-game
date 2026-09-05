#include "Water/SeaplaneWaterClock.h"
#include "Water/WaveMPCV1.generated.h"
#include <cmath>
#include <iomanip>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
namespace C=SeaplaneWaterSync;
namespace W=SeaplaneWaterWaves;
static int Checks=0;
static void Require(bool V) { ++Checks; if (!V) throw std::runtime_error("facade host control "+std::to_string(Checks)); }
int main()
{
    try
    {
        C::FWaterClock Clock;C::FCompletedPhysicsStep Step;
        Require(Clock.Advance(Step)==C::EClockStatus::NotConfigured);
        Require(!Clock.Begin(0,1,50) && !Clock.Begin(1,0,50));
        Require(!Clock.Begin(1,1,std::numeric_limits<double>::quiet_NaN()));
        Require(Clock.Begin(7,2,50));Require(!Clock.bHasCompletedStep && Clock.CompletedSimulationTimeSeconds==50);
        Step.BodyGeneration=7;Step.Epoch=2;Step.CallbackSequence=Step.ObservedLatestCompletedSequence=1;
        Step.SimulationTimeSeconds=50;Step.DeltaSeconds=.01;
        Require(Clock.Advance(Step)==C::EClockStatus::IncompleteStep);
        Step.bPostIntegrateObserved=true;Require(Clock.Advance(Step)==C::EClockStatus::IncompleteStep);
        Step.bSceneCompletionObserved=true;Step.Faults=1;Require(Clock.Advance(Step)==C::EClockStatus::PhysicsFault);
        Step.Faults=0;Step.ObservedLatestCompletedSequence=2;Require(Clock.Advance(Step)==C::EClockStatus::IncompleteStep);
        Step.ObservedLatestCompletedSequence=1;Require(Clock.Advance(Step)==C::EClockStatus::Ok);
        Require(Clock.CompletedSimulationTimeSeconds==50.01 && Clock.CallbackSequence==1);
        Require(Clock.Advance(Step)==C::EClockStatus::StaleStep);
        Step.CallbackSequence=Step.ObservedLatestCompletedSequence=2;
        Require(Clock.Advance(Step)==C::EClockStatus::OverlappingStep);
        Step.SimulationTimeSeconds=50.01;Step.DeltaSeconds=-.1;Require(Clock.Advance(Step)==C::EClockStatus::InvalidTime);
        Step.DeltaSeconds=.005;Require(Clock.Advance(Step)==C::EClockStatus::Ok);
        Require(std::abs(Clock.CompletedSimulationTimeSeconds-50.015)<1e-10); // Consumed solver dt, including dilation.
        const double Paused=Clock.CompletedSimulationTimeSeconds;Require(Clock.CompletedSimulationTimeSeconds==Paused);
        Step.CallbackSequence=Step.ObservedLatestCompletedSequence=5;Step.SimulationTimeSeconds=50.04;
        Require(Clock.Advance(Step)==C::EClockStatus::Ok); // Latest fenced output may skip GT-consumed records.
        Step.BodyGeneration=8;Require(Clock.Advance(Step)==C::EClockStatus::InvalidIdentity);
        Require(Clock.Begin(8,3,0));Step.Epoch=3;Step.CallbackSequence=Step.ObservedLatestCompletedSequence=1;Step.SimulationTimeSeconds=0;
        Require(Clock.Advance(Step)==C::EClockStatus::Ok && Clock.CompletedSimulationTimeSeconds==.005);
        auto Source=W::SeaplaneWaveDefaults();Source.TimeOriginSeconds=50;
        W::FWaveMPCPacket Packet;
        Require(W::BuildWaveV1Packet(Source,32,64,50.125,Packet));
        Require(W::WaveV1VectorCount==34 && Packet.Vectors[0].X==0 && Packet.Vectors[0].Y==0
            && Packet.Vectors[0].Z==3 && Packet.Vectors[0].W==1);
        for (unsigned I=0;I<8;++I)
        {
            const auto& P=Packet.Vectors[6+I/2];const float Low=I%2==0 ? P.X:P.Z;const float High=I%2==0 ? P.Y:P.W;
            const std::uint32_t Word=static_cast<std::uint32_t>(Low) | (static_cast<std::uint32_t>(High)<<16);
            Require(Word==Source.SchemaDigest[I]);
        }
        for (unsigned I=19;I<34;++I)
        {
            const auto& P=Packet.Vectors[I];Require(P.X==0 && P.Y==0 && P.Z==0 && P.W==0);
        }
        auto Bad=Source;Bad.WaveCount=9;const float Saved=Packet.Vectors[0].Z;
        Require(!W::BuildWaveV1Packet(Bad,0,0,0,Packet) && Packet.Vectors[0].Z==Saved);
        Require(!W::BuildWaveV1Packet(Source,0,0,std::numeric_limits<double>::infinity(),Packet));
        std::cout << "controls " << Checks << '\n' << std::setprecision(9);
        for (const auto& P:Packet.Vectors) std::cout << P.X << ' ' << P.Y << ' ' << P.Z << ' ' << P.W << '\n';
        return 0;
    }
    catch (const std::exception& E) { std::cerr << E.what() << '\n'; return 1; }
}
