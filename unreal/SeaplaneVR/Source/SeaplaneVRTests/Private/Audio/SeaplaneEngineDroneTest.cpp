#if WITH_DEV_AUTOMATION_TESTS
#include "Audio/SeaplaneEngineDrone.h"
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
#endif
