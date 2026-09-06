from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'unreal/SeaplaneVR/Source'
def edit(rel,old,new):
 p=BASE/rel;s=p.read_bytes().decode('utf-8')
 if old.replace('\n','\r\n') in s: old=old.replace('\n','\r\n');new=new.replace('\n','\r\n')
 assert s.count(old)==1,(rel,old[:100],s.count(old))
 p.write_bytes(s.replace(old,new).encode())
edit('SeaplaneVR/Private/Journey/VRExplorerCharacter.cpp','&&Aircraft.IsValid()&&Aircraft->FlightModel','&&IsValid(Aircraft)&&Aircraft->FlightModel')
edit('SeaplaneVR/Public/Flight/SeaplanePowerplant.h','double RotationSense=1; // physical angular vector about body +X','double RotationSense=-1; // physical -X: matches the authored blade leading-edge direction')
edit('SeaplaneVR/Public/Flight/SeaplanePowerplant.h','// neutral-epoch/recovery initialization belongs to the caller and must be logged.','// recovery initialization belongs to the caller. Neutral epochs retain shaft state.')
edit('SeaplaneVR/Private/Journey/SeaplaneAircraftPresentationComponent.cpp','PropPhaseRad=T.PropellerPhaseRad*D->PowerplantDesign.RotationSense;','PropPhaseRad=-T.PropellerPhaseRad*D->PowerplantDesign.RotationSense; // helper uses physical -X')
edit('SeaplaneVR/Public/Flight/SeaplanePhysicsCommandBridge.h','    SeaplaneFlightKernel::FOutput Kernel{};','    SeaplanePowerplant::EStatus PowerplantStatus=SeaplanePowerplant::EStatus::Ok;\n    SeaplaneFlightKernel::FOutput Kernel{};')
edit('SeaplaneVR/Private/Flight/SeaplaneChaosAdapter.cpp','{ Commands.Fault(EFault::InvalidKernelOutput); Pending.Kernel = {}; FinishMetadata(); return; }','{ Pending.PowerplantStatus=Powerplant.Status; Commands.Fault(EFault::InvalidKernelOutput); Pending.Kernel = {}; FinishMetadata(); return; }')
edit('SeaplaneVR/Private/Flight/SeaplaneFlightRuntime.cpp','TEXT("FLIGHT_COMPLETION_REJECTED complete=%d faults=%u generation=%llu epoch=%llu callback=%llu"),\n            bComplete, Step.Faults, Step.BodyGeneration, Step.Epoch, Step.CallbackSequence);','TEXT("FLIGHT_COMPLETION_REJECTED complete=%d faults=%u generation=%llu epoch=%llu callback=%llu powerplant_status=%u"),\n            bComplete, Step.Faults, Step.BodyGeneration, Step.Epoch, Step.CallbackSequence, uint32(Step.PowerplantStatus));')
rel='SeaplaneVRTests/Private/Physics/SeaplaneFlightRuntimeTest.cpp'
edit(rel,'#include "Flight/SeaplaneFlightSnapshots.h"','#include "Flight/SeaplaneFlightSnapshots.h"\n#include "SeaplanePowerplantTest.h"')
edit(rel,'bool FSeaplaneFlightRuntimeTest::RunTest(const FString&)\n{','bool FSeaplaneFlightRuntimeTest::RunTest(const FString&)\n{\n    if (!TestSeaplanePowerplant(*this)) return false;')
edit(rel,'Data->MassKg=1000; Data->ThrustMaxN=1000; Data->ThrustFalloff=0;','Data->MassKg=1000; Data->PropellerStationM=FVector::ZeroVector; // isolate forward impulse from pitch offset')
# Force-kernel tests supply an explicit wrench fixture; never imply an instantaneous running engine.
edit(rel,'    Kernel::FOutput NeutralForce, TrimForce;','    const SeaplanePowerplant::FOutput StoppedProp;\n    SeaplanePowerplant::FOutput LoadedProp; LoadedProp.AppliedThrustN=250;\n    Kernel::FOutput NeutralForce, TrimForce;')
for cmd in ['{}','Applied']:
 edit(rel,f'Kernel::Evaluate(DryState,{cmd},Tuning',f'Kernel::Evaluate(DryState,{cmd},StoppedProp,Tuning')
p=BASE/rel;s=p.read_bytes().decode();s=s.replace('Kernel::Evaluate(RestState,WashCommand,','Kernel::Evaluate(RestState,WashCommand,LoadedProp,')
for dest in ['WashOff','WashIdle']:
 s=s.replace(f'LoadedProp,Tuning,DryWater,0,.01,{dest}',f'StoppedProp,Tuning,DryWater,0,.01,{dest}')
s=s.replace('Engine off gives no static rudder authority','A stopped unloaded prop gives no static rudder authority')
p.write_bytes(s.encode())
edit(rel,'    const double ExpectedDelta=(Running.CompletedSimulationTimeSeconds-InitialCompleted)*100.0;\n    TestTrue(TEXT("Actual component has exactly one 1000N force path on 1000kg"),\n        FMath::Abs((Body->GetPhysicsLinearVelocity().X-V0)-ExpectedDelta)<0.001);','''    TestTrue(TEXT("Start command primes before cranking; no instantaneous full-thrust shortcut"),
        Running.EngineMode==int32(SeaplanePowerplant::EMode::Prime) && Running.EngineRpm==0
        && Running.ThrustN==0 && FMath::Abs(Body->GetPhysicsLinearVelocity().X-V0)<.001
        && Flight->HasPropellerHazard());''')
edit(rel,'    const double InitialCompleted=Flight->GetTelemetry().CompletedSimulationTimeSeconds;','    TestFalse(TEXT("Completed initially stopped shaft is safe"),Flight->HasPropellerHazard());')
edit(rel,'    TestTrue(TEXT("Fresh command wakes a real sleeping body and accelerates"),\n        Flight->GetTelemetry().bCompletedPhysicsValid && !Flight->GetTelemetry().bSleeping\n        && Body->GetPhysicsLinearVelocity().X>1.0);','''    TestTrue(TEXT("Fresh command wakes a real sleeping body before startup"),
        Flight->GetTelemetry().bCompletedPhysicsValid && !Flight->GetTelemetry().bSleeping
        && Flight->GetTelemetry().EngineMode==int32(SeaplanePowerplant::EMode::Prime));
    for(int I=0;I<480;++I) Tick();
    const double RunningRpm=Flight->GetTelemetry().EngineRpm;
    TestTrue(TEXT("Actual solver starts, develops shaft speed, thrust and forward motion"),
        Flight->GetTelemetry().bCompletedPhysicsValid && RunningRpm>1000
        && Flight->GetTelemetry().EngineMode==int32(SeaplanePowerplant::EMode::Run)
        && Flight->GetTelemetry().ThrustN>1000 && Body->GetPhysicsLinearVelocity().X>100);
    Flight->RequestNeutralReset(); Tick();
    TestTrue(TEXT("Neutral epoch cuts drive but retains hazardous shaft momentum and coast loads"),
        !Flight->GetTelemetry().bControlsReady && !Router->IsEngineRunning()
        && Flight->GetTelemetry().EngineMode==int32(SeaplanePowerplant::EMode::Stop)
        && Flight->GetTelemetry().EngineTorqueNm==0 && Flight->GetTelemetry().EngineRpm>RunningRpm*.9
        && Flight->HasPropellerHazard());
    Tick();''')
rel='SeaplaneVRTests/Private/Physics/SeaplaneChaosAdapterSpikeTest.cpp'
edit(rel,'constexpr double TestMassKg = 1000.0, TestThrustN = 1000.0;','constexpr double TestMassKg = 1000.0;')
edit(rel,'        TEXT("Source/SeaplaneVR/Public/Flight/SeaplaneFlightKernel.h"),','        TEXT("Source/SeaplaneVR/Public/Flight/SeaplanePowerplant.h"),\n        TEXT("Source/SeaplaneVR/Private/Flight/SeaplanePowerplant.cpp"),\n        TEXT("Source/SeaplaneVR/Public/Flight/SeaplaneFlightKernel.h"),')
edit(rel,'        Tuning.MassKg = TestMassKg; Tuning.ThrustMaxN = TestThrustN; Tuning.ThrustFalloff = 0;','        Tuning.MassKg = TestMassKg; Tuning.PropellerStationM={}; // pure forward impulse, free roll reaction')
edit(rel,'Isolated constant-thrust tuning is valid','Isolated powerplant tuning is valid')
edit(rel,'    for (int32 I = 0; I < 12 && !Test.HasAnyErrors(); ++I)','    bool bObservedCrank=false, bObservedThrust=false;\n    for (int32 I = 0; I < 360 && !Test.HasAnyErrors(); ++I)')
edit(rel,'            Test.TestTrue(TEXT("Pure SI wrench is exactly the configured forward thrust"),\n                FMath::IsNearlyEqual(Output.Kernel.ForceWorldN.X, TestThrustN, 0.001)\n                && FMath::Abs(Output.Kernel.ForceWorldN.Y) < 0.001 && FMath::Abs(Output.Kernel.ForceWorldN.Z) < 0.001);','''            Test.TestTrue(TEXT("Pure SI wrench contains the solved interval propeller load exactly once"),
                FMath::IsNearlyEqual(Output.Kernel.ForceWorldN.X, Output.Kernel.Powerplant.AppliedThrustN, 0.001)
                && FMath::Abs(Output.Kernel.ForceWorldN.Y) < 0.001 && FMath::Abs(Output.Kernel.ForceWorldN.Z) < 0.001);
            bObservedCrank|=Output.Kernel.Powerplant.Mode==SeaplanePowerplant::EMode::Crank;
            bObservedThrust|=Output.Kernel.ThrustN>100;
            // Independent body impulse from every applied SI load. Use requested
            // interval/split; count/time assertions detect missing or duplicate callbacks.
            ExpectedVelocityX += 100.0*Output.Kernel.Powerplant.AppliedThrustN/TestMassKg*AcceptedDt/ExpectedSteps;
            ExpectedPositionX += ExpectedVelocityX*AcceptedDt/ExpectedSteps;''')
edit(rel,'            Step->SetNumberField(TEXT("force_x_n"), Output.Kernel.ForceWorldN.X);','''            Step->SetNumberField(TEXT("force_x_n"), Output.Kernel.ForceWorldN.X);
            Step->SetNumberField(TEXT("shaft_rpm"),Output.Kernel.Powerplant.Rpm);
            Step->SetNumberField(TEXT("engine_mode"),int32(Output.Kernel.Powerplant.Mode));''')
edit(rel,'''        // Independent semi-implicit integration of the configured force, using the
        // requested/capped interval rather than trusting a callback's own delta.
        for (int32 Step = 0; Step < ExpectedSteps; ++Step)
        {
            ExpectedVelocityX += 100.0 * TestThrustN / TestMassKg * AcceptedDt / ExpectedSteps;
            ExpectedPositionX += ExpectedVelocityX * AcceptedDt / ExpectedSteps;
        }''','        // Native body readback below is independent of the force producer.')
edit(rel,'        const double ExpectedVx = InitialVelocity.X + 100.0 * TestThrustN / TestMassKg * ExpectedTime;','        const double ExpectedVx = ExpectedVelocityX;')
edit(rel,'    Case->SetArrayField(TEXT("frames"), Frames);','    Test.TestTrue(TEXT("Timing fixture actually cranked and produced nonzero impulse"),bObservedCrank&&bObservedThrust);\n    Case->SetArrayField(TEXT("frames"), Frames);')
edit(rel,'        Probe.Tick(1.0f / 60.0f);\n        Test.TestTrue(TEXT("Recreated body consumes the new generation and moves under force"),','''        for(int32 StartFrame=0;StartFrame<90;++StartFrame)
        {
            if(!Probe.Publish(ECommandKind::Continuous,true)) break;
            Probe.Tick(1.0f/60.0f);
        }
        Test.TestTrue(TEXT("Recreated body consumes the new generation, starts and moves under force"),''')
print('Test migration source complete')
