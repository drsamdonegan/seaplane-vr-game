#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>

// Continuous mono synthesis: no recorded run loop, clocks, allocations or UObject
// access. The same renderer is exercised offline and by Unreal's audio generator.
namespace SeaplaneEngineAudio
{
struct FParameters
{
    double Rpm=0, Combustion=0, Load=0, Water=0, Air=0, Wear=.65;
};
inline double Bounded(double V,double Max=1) { return std::isfinite(V)?std::clamp(V,0.0,Max):0; }
inline FParameters FromTelemetry(bool Valid,bool Running,double Rpm,double TorqueNm,double PropLoadNm,
    double RatedTorqueNm,double WaterDragN,int WetProbes,double AirspeedMps)
{
    if(!Valid)return {};
    FParameters P;
    P.Rpm=Bounded(Rpm,3000);P.Combustion=Running?1:0;
    // Combustion torque follows throttle; aerodynamic shaft load follows inflow.
    const double Rated=std::max(1.0,Bounded(RatedTorqueNm,100000));
    P.Load=Bounded((.7*Bounded(TorqueNm,100000)+.3*Bounded(PropLoadNm,100000))/Rated);
    P.Water=WetProbes>0?std::sqrt(Bounded(WaterDragN/6000)):0;
    P.Air=Bounded(AirspeedMps/70);P.Air*=P.Air;
    return P;
}
class FDrone
{
public:
    explicit FDrone(double Rate=48000):SampleRate(std::clamp(Rate,8000.0,192000.0))
    {
        Smooth=1-std::exp(-1/(.12*SampleRate));
        LowCoefficient=1-std::exp(-2*Pi*380/SampleRate);
        HighCoefficient=1-std::exp(-2*Pi*2200/SampleRate);
        FiringSmooth=1-std::exp(-1/(.018*SampleRate));
    }
    void SetTarget(FParameters P)
    {
        Target={Bounded(P.Rpm,3000),Bounded(P.Combustion),Bounded(P.Load),Bounded(P.Water),Bounded(P.Air),Bounded(P.Wear)};
    }
    void Render(float* Out,int Count)
    {
        for(int I=0;I<Count;++I)
        {
            Current.Rpm+=Smooth*(Target.Rpm-Current.Rpm);
            Current.Combustion+=Smooth*(Target.Combustion-Current.Combustion);
            Current.Load+=Smooth*(Target.Load-Current.Load);
            Current.Water+=Smooth*(Target.Water-Current.Water);
            Current.Air+=Smooth*(Target.Air-Current.Air);
            Current.Wear+=Smooth*(Target.Wear-Current.Wear);
            // Continuous shaft phase; two blade passages and a six-firing-event
            // engine colour. This is designed sound, not a calibrated S.21 engine.
            Phase+=2*Pi*Current.Rpm/(60*SampleRate);
            // Retain two shaft revolutions for unequal four-stroke cylinder beats.
            if(Phase>=4*Pi)Phase-=4*Pi;
            const int FiringIndex=static_cast<int>(Phase*3/Pi);
            if(FiringIndex!=PreviousFiring) { FiringVariation=NextNoise();PreviousFiring=FiringIndex; }
            FiringDrift+=FiringSmooth*(FiringVariation-FiringDrift);
            const double Noise=NextNoise();
            LowNoise+=LowCoefficient*(Noise-LowNoise);
            HighNoise+=HighCoefficient*(Noise-HighNoise);
            const double RotorGain=Bounded(Current.Rpm/500);
            const double IdleCharacter=1-Bounded((Current.Rpm-600)/1000);
            const double Wear=Current.Wear*(.3+.7*IdleCharacter);
            // Worn but serviceable: unequal exhaust beats and light valve chatter,
            // never missing combustion, surging shaft speed or randomly cutting out.
            const double CylinderBeat=.60*std::sin(.5*Phase+.4)+.28*std::sin(1.5*Phase+1.1)
                +.12*std::sin(2.5*Phase+2.4);
            const double Uneven=1+Wear*(.24*CylinderBeat+.12*FiringDrift);
            const double Bed=.40*std::sin(2*Phase)+.15*std::sin(4*Phase+.17)
                +.08*std::sin(6*Phase+.7)+.035*std::sin(8*Phase);
            const double Firing=Current.Combustion*(.12+.10*Current.Load)
                *(std::sin(6*Phase+.3)+.32*std::sin(12*Phase+.8)
                    +Wear*.22*std::sin(18*Phase+1.2))*Uneven;
            const double Motor=.18*RotorGain*(.45+.55*Current.Load)*(Bed+Firing)
                +.10*RotorGain*(.25+.75*Current.Load)*LowNoise;
            // Keep the extra body in audible shaft harmonics; the slow cylinder
            // beat modulates the exhaust rather than adding infrasonic rumble.
            const double Chug=.055*RotorGain*Current.Combustion*Wear*Uneven
                *(.6*std::sin(3*Phase+.2)+.25*std::sin(5*Phase+.7)+.15*std::sin(9*Phase+.4));
            const double Rattle=.055*RotorGain*Current.Combustion*Wear
                *(.35+.65*std::pow(.5+.5*std::sin(6*Phase+.6),4))*(HighNoise-LowNoise);
            const double Hull=.16*Current.Water*LowNoise+.045*Current.Water*(HighNoise-LowNoise);
            const double Wind=.085*Current.Air*(HighNoise-LowNoise);
            // Conservative analytical gain bounds keep headroom without clipping.
            Out[I]=static_cast<float>(Motor+Chug+Rattle+Hull+Wind);
        }
    }
private:
    static constexpr double Pi=3.14159265358979323846;
    double NextNoise()
    {
        Random^=Random<<13;Random^=Random>>17;Random^=Random<<5;
        return double(Random)/2147483648.0-1;
    }
    double SampleRate,Smooth,LowCoefficient,HighCoefficient,FiringSmooth;
    double Phase=0,LowNoise=0,HighNoise=0,FiringVariation=0,FiringDrift=0;
    int PreviousFiring=-1;
    std::uint32_t Random=0x917acb23;
    FParameters Current,Target;
};
}
