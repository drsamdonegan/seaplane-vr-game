from pathlib import Path
import re,json
ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/'unreal/SeaplaneVR/Source'
def edit(rel,old,new):
 p=SRC/rel;s=p.read_bytes().decode()
 if old.replace('\n','\r\n') in s:old=old.replace('\n','\r\n');new=new.replace('\n','\r\n')
 assert s.count(old)==1,(rel,old[:70],s.count(old))
 p.write_bytes(s.replace(old,new).encode())
rel='SeaplaneVR/Private/Flight/SeaplaneFlightKernel.cpp'
p=SRC/rel;s=p.read_bytes().decode();a,b=s.split('bool Evaluate(',1)
b=b.replace('const SeaplanePowerplant::FOutput& P,','const SeaplanePowerplant::FOutput& Powerplant,')
x,y=b.split('    if (Water.Kind==EWaterKind::Flat)',1)
x=re.sub(r'\bP\b','Powerplant',x)
y,z=y.split('    // Physical cross products',1);z=re.sub(r'\bP\b','Powerplant',z)
p.write_bytes((a+'bool Evaluate('+x+'    if (Water.Kind==EWaterKind::Flat)'+y+'    // Physical cross products'+z).encode())
edit('SeaplaneVR/Public/Journey/SeaplaneAircraftPresentationComponent.h','    UPROPERTY(EditAnywhere, Category="Presentation|Propeller") double VisualIdleFraction = 0.3;','    // Retained serialized legacy settings; ignored by solver-driven presentation.\n    UPROPERTY(EditAnywhere, Category="Presentation|Propeller") double VisualIdleFraction = 0.3;')
edit('SeaplaneVR/Public/Journey/SeaplaneAircraftPresentationComponent.h','    // No RPM sensor/engine model exists yet. This value MUST NOT satisfy an RPM gate.','    // Completed solver RPM mirror. The separate authored tachometer is still INOP.')
edit('SeaplaneVR/Private/Journey/SeaplaneAircraftPresentationComponent.cpp','''    const double Values[]{StickTravelCm, ThrottleTravelCm, StickHeightCm, VisualIdleFraction,
        VisualSpoolUpSeconds, VisualSpoolDownSeconds};''','    const double Values[]{StickTravelCm, ThrottleTravelCm, StickHeightCm};')
edit('SeaplaneVR/Private/Journey/SeaplaneAircraftPresentationComponent.cpp','''        && StickHeightCm > FMath::Sqrt(2.0) * StickTravelCm
        && VisualIdleFraction >= 0 && VisualIdleFraction <= 1
        && VisualSpoolUpSeconds > 0 && VisualSpoolDownSeconds > 0;''','        && StickHeightCm > FMath::Sqrt(2.0) * StickTravelCm;')
rel='SeaplaneVRTests/Private/Physics/SeaplaneChaosAdapterSpikeTest.cpp'
edit(rel,'    return !HasAnyErrors();\n}\n#endif','''    // Independent actual-axis powerplant check. Warm only far enough to crank;
    // then measure a free body at rest with a known live COM offset. This is a
    // test fixture pose reset, not a production assist or a flight acceptance.
    FAdapterWorld EngineProbe(*this);
    if(!EngineProbe.bReady) return false;
    EngineProbe.Tuning.PropellerStationM={-1.05,0,1.95};
    EngineProbe.Body->SetCenterOfMass(FVector(10,0,20));
    if(!EngineProbe.Arm()) return false;
    for(int32 I=0;I<60;++I)
    {
        if(!EngineProbe.Publish(ECommandKind::Continuous,true)) return false;
        EngineProbe.Tick(1.f/60.f);
    }
    EngineProbe.Body->SetWorldLocationAndRotation(FVector::ZeroVector,FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
    EngineProbe.Body->SetPhysicsLinearVelocity(FVector::ZeroVector);
    EngineProbe.Body->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
    const FVector EngineInertia=EngineProbe.Body->GetInertiaTensor();
    if(!EngineProbe.Publish(ECommandKind::Continuous,true)) return false;
    EngineProbe.Tick(Dt);
    if(!TestEqual(TEXT("One native engine torque measurement step"),EngineProbe.Records.Num(),1)) return false;
    const auto& E=EngineProbe.Records.Last(); const auto& S=E.Kernel.RigidState; const auto& Plant=E.Kernel.Powerplant;
    const FQuat EQ(S.RotationBodyToWorld.X,S.RotationBodyToWorld.Y,S.RotationBodyToWorld.Z,S.RotationBodyToWorld.W);
    const FVector EC(S.CenterOfMassWorldM.X,S.CenterOfMassWorldM.Y,S.CenterOfMassWorldM.Z);
    const FVector EX(S.PositionWorldM.X,S.PositionWorldM.Y,S.PositionWorldM.Z);
    const FVector EV(S.LinearVelocityWorldMps.X,S.LinearVelocityWorldMps.Y,S.LinearVelocityWorldMps.Z);
    const FVector EW(S.AngularVelocityWorldRadps.X,S.AngularVelocityWorldRadps.Y,S.AngularVelocityWorldRadps.Z);
    TestTrue(TEXT("Engine axis fixture measures zero initial motion and actual COM"),
        EV.IsNearlyZero(1e-8)&&EW.IsNearlyZero(1e-8)&&(EC-EX).Equals(EQ.RotateVector(FVector(.1,0,.2)),1e-6));
    const FVector PropArm=FVector(-1.05,0,1.95)-EQ.UnrotateVector(EC-EX);
    const FVector EngineMoment=FVector::CrossProduct(PropArm,FVector(Plant.AppliedThrustN,0,0))
        +FVector(Plant.MountReactionNm,0,0);
    const FVector PredictedW=EQ.RotateVector(EngineMoment*10000./EngineInertia)*double(Dt);
    const FVector ActualW=EngineProbe.Body->GetPhysicsAngularVelocityInRadians();
    const FVector PredictedV=EQ.RotateVector(FVector(Plant.AppliedThrustN*100./TestMassKg*double(Dt),0,0));
    TestTrue(TEXT("Actual Chaos engine thrust and reaction match measured mass/inertia impulse"),
        !E.Faults&&E.bAppliedForce&&Plant.Rpm>100&&Plant.AppliedThrustN>10
        &&EngineProbe.Body->GetPhysicsLinearVelocity().Equals(PredictedV,1e-6)&&ActualW.Equals(PredictedW,1e-6));
    TestTrue(TEXT("Elevated positive thrust physically pitches nose down; negative-X rotor reacts positive X"),
        EngineMoment.Y>0&&ActualW.Y>0&&EngineMoment.X>0&&ActualW.X>0);
    AddInfo(FString::Printf(TEXT("POWERPLANT_NATIVE_IMPULSE rpm=%.6f thrust_n=%.6f arm_z_m=%.6f torque_x_nm=%.6f torque_y_nm=%.6f actual_wx=%.9f actual_wy=%.9f"),
        Plant.Rpm,Plant.AppliedThrustN,PropArm.Z,EngineMoment.X,EngineMoment.Y,ActualW.X,ActualW.Y));
    return !HasAnyErrors();
}
#endif''')
print('Added native powerplant axis response and removed obsolete presentation validation/shadow warning')
