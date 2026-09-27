#if WITH_DEV_AUTOMATION_TESTS
#include "Audio/SeaplaneEngineDrone.h"
#include "Flight/SeaplanePowerplant.h"
#include "Misc/AutomationTest.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "HAL/FileManager.h"
#include <limits>

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneEngineDroneTest,"SeaplaneVR.Audio.ContinuousEngine",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneEngineDroneTest::RunTest(const FString&)
{
    using namespace SeaplaneEngineAudio;
    constexpr int Rate=48000;
    FDrone Drone;TArray<float> Audio;Audio.SetNumZeroed(Rate*12);
    const auto Cruise=FromTelemetry(true,true,1800,1700,1800,2262,0,0,40);
    Drone.SetTarget(Cruise);Drone.Render(Audio.GetData(),Audio.Num());
    bool Finite=true;double Peak=0,MaxStep=0,MinRms=1,MaxRms=0,RepeatError=0;
    for(int I=0;I<Audio.Num();++I)
    {
        Finite&=std::isfinite(Audio[I]);Peak=FMath::Max(Peak,FMath::Abs(double(Audio[I])));
        if(I)MaxStep=FMath::Max(MaxStep,FMath::Abs(double(Audio[I]-Audio[I-1])));
        if(I>Rate*5)RepeatError+=FMath::Square(double(Audio[I]-Audio[I-int(Rate*3.65)]));
    }
    for(int S=2;S<12;++S)
    {
        double Sum=0;for(int I=S*Rate;I<(S+1)*Rate;++I)Sum+=Audio[I]*Audio[I];
        const double Rms=std::sqrt(Sum/Rate);MinRms=FMath::Min(MinRms,Rms);MaxRms=FMath::Max(MaxRms,Rms);
    }
    TestTrue(TEXT("Continuous drone has conservative headroom and no clipping"),Finite&&Peak<.8&&Peak>.02);
    TestTrue(TEXT("No loop seam or parameter-step click"),MaxStep<.06);
    TestTrue(TEXT("Steady cruise has an even envelope without a recurring swell"),MaxRms/MinRms<1.1);
    TestTrue(TEXT("Cruise has no identical 3.65-second recorded motif"),RepeatError>1);
    // Chunk boundaries must not reset oscillators, noise state or smoothing.
    FDrone Chunked;Chunked.SetTarget(Cruise);TArray<float> Blocks;Blocks.SetNumUninitialized(Audio.Num());
    for(int I=0;I<Blocks.Num();I+=257)Chunked.Render(Blocks.GetData()+I,FMath::Min(257,Blocks.Num()-I));
    TestTrue(TEXT("Callback size cannot introduce a repeating boundary"),FMemory::Memcmp(Audio.GetData(),Blocks.GetData(),Audio.Num()*sizeof(float))==0);
    const auto Idle=FromTelemetry(true,true,600,100,100,2262,0,0,0);
    const auto Loaded=FromTelemetry(true,true,600,2000,2000,2262,0,0,0);
    TestTrue(TEXT("Throttle/torque changes timbre without an invented RPM change"),Loaded.Rpm==Idle.Rpm&&Loaded.Load>Idle.Load+.7);
    const auto Wet=FromTelemetry(true,true,1800,1700,1800,2262,4500,5,25);
    const auto Dry=FromTelemetry(true,true,1800,1700,1800,2262,4500,0,25);
    TestTrue(TEXT("Water drag is a separate layer, not a forced engine pitch drop"),Wet.Water>.8&&Dry.Water==0&&Wet.Rpm==Dry.Rpm&&Wet.Load==Dry.Load);
    // Maximum values and invalid input must remain bounded, then decay to silence.
    Drone.SetTarget({3000,1,1,1,1});Drone.Render(Audio.GetData(),Rate);
    Drone.SetTarget({std::numeric_limits<double>::quiet_NaN(),0,0,0,0});Drone.Render(Audio.GetData(),Rate*4);
    double Tail=0;for(int I=Rate*3;I<Rate*4;++I)Tail=FMath::Max(Tail,FMath::Abs(double(Audio[I])));
    TestTrue(TEXT("Stopped/invalid telemetry fades smoothly to silence"),Tail<1.e-6);
    // Wear adds combustion character without hiding idle behind wind/water or
    // simulating a failing engine. Inspect short windows, not just one-second RMS.
    auto Rms=[](const float* Samples,int Count)
    {
        double Sum=0;for(int I=0;I<Count;++I)Sum+=Samples[I]*Samples[I];
        return std::sqrt(Sum/Count);
    };
    FDrone Worn;Worn.SetTarget(Idle);Worn.Render(Audio.GetData(),Rate*4);
    const double IdleRms=Rms(Audio.GetData()+Rate*2,Rate*2);
    double MinIdle=1,MaxIdle=0;
    for(int I=Rate;I<Rate*4;I+=Rate/10)
    {
        const double Level=Rms(Audio.GetData()+I,Rate/10);
        MinIdle=FMath::Min(MinIdle,Level);MaxIdle=FMath::Max(MaxIdle,Level);
    }
    TestTrue(TEXT("Worn idle stays audible with no chuff dropouts or pumping"),MinIdle>.01&&MaxIdle/MinIdle<1.35);
    Worn.SetTarget(Loaded);Worn.Render(Audio.GetData(),Rate*3);
    TestTrue(TEXT("Opening throttle increases audible load even before RPM rises"),Rms(Audio.GetData()+Rate*2,Rate)>IdleRms*1.5);
    FParameters CleanIdle=Idle;CleanIdle.Wear=0;
    FDrone Clean;Clean.SetTarget(CleanIdle);Clean.Render(Blocks.GetData(),Rate*4);
    FDrone WearCompare;WearCompare.SetTarget(Idle);WearCompare.Render(Audio.GetData(),Rate*4);
    double CharacterDifference=0;
    for(int I=Rate*2;I<Rate*4;++I)CharacterDifference+=FMath::Square(double(Audio[I]-Blocks[I]));
    TestTrue(TEXT("Wear produces audible mechanical character at identical RPM/load"),std::sqrt(CharacterDifference/(Rate*2))>.003);
    // Abrupt control inputs are smoothed by the production renderer at common
    // mixer rates. Engine-off glide retains airflow; a stopped aircraft is quiet.
    for(int SampleRate:{32000,44100,48000,96000})
    {
        FDrone Transitions(SampleRate);TArray<float> Buffer;Buffer.SetNumUninitialized(SampleRate);
        float Previous=0;double TransitionPeak=0,TransitionStep=0;
        const FParameters Targets[]{Idle,{3000,1,1,1,1},Cruise,Idle,{650,0,0,0,.3},{}};
        for(const auto& P:Targets)
        {
            Transitions.SetTarget(P);Transitions.Render(Buffer.GetData(),Buffer.Num());
            for(float V:Buffer)
            {
                TransitionPeak=FMath::Max(TransitionPeak,FMath::Abs(double(V)));
                TransitionStep=FMath::Max(TransitionStep,FMath::Abs(double(V-Previous)));Previous=V;
            }
        }
        TestTrue(FString::Printf(TEXT("Throttle/stop transitions are finite and unclipped at %d Hz"),SampleRate),
            std::isfinite(TransitionPeak)&&TransitionPeak<.8&&TransitionStep<.16);
    }
    // Listening artifact uses the production renderer: idle, water acceleration,
    // cruise, throttle reduction, engine-off glide, final stop (five seconds each).
    FDrone Preview;TArray<uint8> Wav;constexpr int Frames=Rate*30;
    const auto U16=[&](uint16 V){Wav.Add(uint8(V));Wav.Add(uint8(V>>8));};
    const auto U32=[&](uint32 V){for(int I=0;I<4;++I)Wav.Add(uint8(V>>(I*8)));};
    const auto Tag=[&](const ANSICHAR* S){for(int I=0;I<4;++I)Wav.Add(uint8(S[I]));};
    Tag("RIFF");U32(36+Frames*2);Tag("WAVE");Tag("fmt ");U32(16);U16(1);U16(1);U32(Rate);U32(Rate*2);U16(2);U16(16);Tag("data");U32(Frames*2);
    const FParameters Stages[]{Idle,Wet,Cruise,FromTelemetry(true,true,1200,500,700,2262,0,0,32),{650,0,0,0,.3},{}};
    for(const auto& P:Stages)
    {
        Preview.SetTarget(P);Preview.Render(Audio.GetData(),Rate*5);
        for(int I=0;I<Rate*5;++I)U16(static_cast<uint16>(static_cast<int16>(FMath::Clamp(Audio[I]*32767,-32767.f,32767.f))));
    }
    const FString Folder=FPaths::ProjectSavedDir()/TEXT("Automation/EngineDrone");IFileManager::Get().MakeDirectory(*Folder,true);
    TestTrue(TEXT("Production synth listening preview exported"),FFileHelper::SaveArrayToFile(Wav,*(Folder/TEXT("engine-transitions.wav"))));
    AddInfo(FString::Printf(TEXT("Steady engine RMS %.5f..%.5f, peak %.5f, max adjacent step %.5f; preview %s"),MinRms,MaxRms,Peak,MaxStep,*Folder));
    return !HasAnyErrors();
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneEngineResponseTest,"SeaplaneVR.Audio.EngineThrottleResponse",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneEngineResponseTest::RunTest(const FString&)
{
    // Exercise the real powerplant at a fixed inflow, isolating throttle response
    // from aircraft flight dynamics. Also produce a listening file from its RPM.
    using namespace SeaplaneEngineAudio;
    SeaplanePowerplant::FTuning Design;SeaplanePowerplant::FState State;
    SeaplanePowerplant::FOutput Engine;
    FDrone Drone;constexpr int Rate=48000,Block=400,Seconds=40;
    TArray<float> Samples;Samples.SetNumUninitialized(Block);
    TArray<uint8> Wav;
    const auto U16=[&](uint16 V){Wav.Add(uint8(V));Wav.Add(uint8(V>>8));};
    const auto U32=[&](uint32 V){for(int I=0;I<4;++I)Wav.Add(uint8(V>>(I*8)));};
    const auto Tag=[&](const ANSICHAR* S){for(int I=0;I<4;++I)Wav.Add(uint8(S[I]));};
    Tag("RIFF");U32(36+Rate*Seconds*2);Tag("WAVE");Tag("fmt ");U32(16);U16(1);U16(1);U32(Rate);U32(Rate*2);U16(2);U16(16);Tag("data");U32(Rate*Seconds*2);
    double IdleRpm=0,FullRpm=0,ReturnRpm=0,IdleEnergy=0,FullEnergy=0,ReturnEnergy=0;
    const double RatedTorque=Design.BrakePowerW/(Design.RatedRpm*2*PI/60);
    for(int Frame=0;Frame<Seconds*120;++Frame)
    {
        const double Time=Frame/120.0;
        // 0..10 start/idle, 10..16 open throttle, 16..23 hold, 23..29 close,
        // 29..35 idle again, 35..40 ignition off and coast to silence.
        const double Throttle=Time<10?0:Time<16?(Time-10)/6:Time<23?1:Time<29?1-(Time-23)/6:0;
        if(!SeaplanePowerplant::Advance(Design,1.225,0,Time<35,Throttle,1.0/120,State,Engine))
        {AddError(TEXT("Powerplant rejected audio throttle fixture"));return false;}
        Drone.SetTarget(FromTelemetry(true,Engine.Mode==SeaplanePowerplant::EMode::Run,
            Engine.Rpm,Engine.EngineTorqueNm,Engine.Propeller.AirTorqueNm,RatedTorque,0,0,0));
        Drone.Render(Samples.GetData(),Block);
        double Energy=0;
        for(float V:Samples){Energy+=V*V;U16(static_cast<uint16>(static_cast<int16>(FMath::Clamp(V*32767,-32767.f,32767.f))));}
        if(Time>=8&&Time<10){IdleRpm=Engine.Rpm;IdleEnergy+=Energy;}
        if(Time>=21&&Time<23){FullRpm=Engine.Rpm;FullEnergy+=Energy;}
        if(Time>=33&&Time<35){ReturnRpm=Engine.Rpm;ReturnEnergy+=Energy;}
    }
    TestTrue(TEXT("Zero throttle settles at physical idle"),FMath::Abs(IdleRpm-Design.IdleRpm)<20);
    TestTrue(TEXT("Throttle raises physical RPM and audible output"),FullRpm>IdleRpm*2&&FullEnergy>IdleEnergy*2);
    TestTrue(TEXT("Closing throttle returns to consistent idle pitch and level"),FMath::Abs(ReturnRpm-IdleRpm)<20&&FMath::Abs(ReturnEnergy/IdleEnergy-1)<.12);
    const FString Folder=FPaths::ProjectSavedDir()/TEXT("Automation/EngineDrone");IFileManager::Get().MakeDirectory(*Folder,true);
    TestTrue(TEXT("Real powerplant idle/throttle preview exported"),FFileHelper::SaveArrayToFile(Wav,*(Folder/TEXT("engine-idle-throttle.wav"))));
    AddInfo(FString::Printf(TEXT("Idle %.2f RPM; full %.2f RPM; returned idle %.2f RPM; full/idle RMS %.3f"),IdleRpm,FullRpm,ReturnRpm,std::sqrt(FullEnergy/IdleEnergy)));
    return !HasAnyErrors();
}
#endif
