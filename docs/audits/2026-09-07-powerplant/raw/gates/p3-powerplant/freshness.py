from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[2];SRC=ROOT/'unreal/SeaplaneVR/Source'
def edit(rel,old,new):
 p=SRC/rel;s=p.read_bytes().decode()
 if old.replace('\n','\r\n') in s:old=old.replace('\n','\r\n');new=new.replace('\n','\r\n')
 assert s.count(old)==1,(rel,old[:80],s.count(old))
 p.write_bytes(s.replace(old,new).encode())
for name in ['editor.stdout.log','editor.stderr.log']:
 shutil.copyfile(ROOT/'scripts/game/logs/editor_tests'/name,ROOT/'gates/p3-powerplant'/('editor-suite-1-'+name))
edit('SeaplaneVR/Public/Flight/SeaplaneFlightModelComponent.h','''    bool HasPropellerHazard() const
    {
        using Mode=SeaplanePowerplant::EMode;
        return !Telemetry.bCompletedPhysicsValid || Telemetry.bSawNonFinite
            || !FMath::IsFinite(Telemetry.EngineRpm) || Telemetry.EngineRpm>5
            || Telemetry.EngineMode==int32(Mode::Prime) || Telemetry.EngineMode==int32(Mode::Crank)
            || Telemetry.EngineMode==int32(Mode::Run);
    }''','    bool HasPropellerHazard() const;')
edit('SeaplaneVR/Private/Flight/SeaplaneFlightRuntime.cpp','void USeaplaneFlightModelComponent::PublishAfterPhysics()','''bool USeaplaneFlightModelComponent::HasPropellerHazard() const
{
    check(IsInGameThread());
    using Mode=SeaplanePowerplant::EMode;
    const auto* Scene=GetWorld()?GetWorld()->GetPhysicsScene():nullptr;
    // A retained zero-RPM record cannot authorize access after physics advanced
    // without publication. A paused solver may retain its exact completed state.
    return !Scene || !Scene->GetSolver() || !Telemetry.bCompletedPhysicsValid || Telemetry.bSawNonFinite
        || !FMath::IsFinite(Telemetry.CompletedSimulationTimeSeconds)
        || FMath::Abs(Scene->GetSolver()->GetSolverTime()-Telemetry.CompletedSimulationTimeSeconds)>1e-5
        || !FMath::IsFinite(Telemetry.EngineRpm) || Telemetry.EngineRpm<0 || Telemetry.EngineRpm>5
        || Telemetry.EngineMode<int32(Mode::Off) || Telemetry.EngineMode>int32(Mode::Stop)
        || Telemetry.EngineMode==int32(Mode::Prime) || Telemetry.EngineMode==int32(Mode::Crank)
        || Telemetry.EngineMode==int32(Mode::Run);
}

void USeaplaneFlightModelComponent::PublishAfterPhysics()''')
edit('SeaplaneVRTests/Private/Physics/SeaplaneFlightRuntimeTest.cpp','    TestFalse(TEXT("Completed initially stopped shaft is safe"),Flight->HasPropellerHazard());','''    TestFalse(TEXT("Completed initially stopped shaft is safe"),Flight->HasPropellerHazard());
    // Advance the real solver while deliberately withholding its GT publication.
    // Retained telemetry still says zero RPM; access must fail closed on its age.
    const FVector StallGravity=FVector::ZeroVector;
    Scene->SetUpForFrame(&StallGravity,1.f/60.f,0,1.f/60.f,Settings->MaxSubstepDeltaTime,Settings->MaxSubsteps,true);
    Scene->StartFrame();Scene->WaitPhysScenes();Scene->EndFrame();
    TestTrue(TEXT("Stalled zero-RPM publication cannot authorize propeller access"),
        Flight->GetTelemetry().bCompletedPhysicsValid&&Flight->GetTelemetry().EngineRpm==0&&Flight->HasPropellerHazard());
    Flight->PublishAfterPhysics();
    TestFalse(TEXT("Fresh stopped-shaft publication restores access eligibility"),Flight->HasPropellerHazard());''')
print('Fail-closed freshness check and actual producer-stall regression added')
