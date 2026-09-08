#if WITH_DEV_AUTOMATION_TESTS
#include "Journey/VRExplorerCharacter.h"
#include "Journey/SeaplaneJourneyAircraft.h"
#include "Journey/SeaplaneCockpitControlMath.h"
#include "Journey/JourneyInputConfig.h"
#include "Journey/JourneyPromptPresentation.h"
#include "MotionControllerComponent.h"
#include "Components/BoxComponent.h"
#include "Flight/SeaplaneAircraftBodyComponent.h"
#include "Flight/SeaplaneAircraftDataAsset.h"
#include "Flight/SeaplaneFlightModelComponent.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "Misc/AutomationTest.h"
#include "Physics/Experimental/PhysScene_Chaos.h"
#include "PhysicsEngine/PhysicsSettings.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneSenseFlightControlsTest,"SeaplaneVR.Journey.Sense.HandsDrivePhysics",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSeaplaneSenseFlightControlsTest::RunTest(const FString&)
{
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).CreatePhysicsScene(true)
        .ShouldSimulatePhysics(true).CreateNavigation(false).CreateAISystem(false).CreateFXSystem(false).SetTransactional(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    auto* E=World->SpawnActor<AVRExplorerCharacter>();
    auto* A=World->SpawnActor<ASeaplaneJourneyAircraft>();
    auto* D=LoadObject<USeaplaneAircraftDataAsset>(nullptr,TEXT("/Game/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.DA_JourneyFixtureAircraft"));
    auto* Body=CastChecked<USeaplaneAircraftBodyComponent>(A->PhysicsBody);
    FString Error;
    if (!TestNotNull(TEXT("Saved production flight data"),D)) return false;
    A->Data=D;
    TestTrue(TEXT("Saved production hull"),Body->ConfigureCollisionGeometry(D->PhysicsCollisionMesh,D->HullHalfExtentM*100,Error));
    Body->SetWorldLocation(FVector(0,0,10000));
    Body->SetMassOverrideInKg(NAME_None,D->MassKg,true);
    // Isolate command response from falling and water contact in this short test.
    // The separate full Chaos journey test covers buoyancy, takeoff and landing.
    Body->SetEnableGravity(false);
    A->FlightModel->Configure(Body,D,A->InputRouter,A->Hydrodynamics);
    A->ThrottleGripInPhysics=FTransform(FVector(120,-45,55));
    A->StickGripInPhysics=FTransform(FVector(130,17,75));
    A->CockpitControls->Initialize();
    E->Aircraft=A;E->State=EExplorerState::Seated;E->bFlatDevelopment=false;
    E->InputEpoch=A->ClaimControls(E);
    for(bool& Guard:E->bAnalogReleaseRequired)Guard=false;
    FVector Left=A->ThrottleGripInPhysics.GetLocation(),Right=A->StickGripInPhysics.GetLocation();
    const FQuat WristRest=FRotator(-35,20,13).Quaternion();
    FQuat Wrist=WristRest;
    const auto Pose=[&]()
    {
        const FTransform P=Body->GetComponentTransform();
        E->LeftGrip->SetWorldLocation(P.TransformPosition(Left));
        E->RightGrip->SetWorldLocationAndRotation(P.TransformPosition(Right),P.GetRotation()*Wrist);
    };
    const auto Input=[&](float Dt=1.f/90){Pose();E->UpdateControls(Dt);};
    const auto SettleHand=[&](){for(int I=0;I<35;++I)Input();};
    const auto Step=[&]()
    {
        constexpr float Dt=1.f/90;
        Input(Dt);A->FlightModel->TickComponent(Dt,LEVELTICK_All,nullptr);
        const FVector Gravity=FVector::ZeroVector;const auto* Settings=GetDefault<UPhysicsSettings>();
        auto* Scene=World->GetPhysicsScene();
        Scene->SetUpForFrame(&Gravity,Dt,0,Dt,Settings->MaxSubstepDeltaTime,Settings->MaxSubsteps,true);
        Scene->StartFrame();Scene->WaitPhysScenes();Scene->EndFrame();A->FlightModel->PublishAfterPhysics();
    };
    Step();Step();Step();
    Left.X-=30;Right.X-=30;Input();
    E->HandleAction(FInputActionValue(.9f),EJourneyAction::GrabLeft);
    E->HandleAction(FInputActionValue(.9f),EJourneyAction::GrabRight);Input();
    TestFalse(TEXT("No grab outside the actual handle reach"),E->bGrabbed[0]||E->bGrabbed[1]);
    Left.X+=30;Right.X+=30;Input();
    TestTrue(TEXT("Holding L1/R1 while reaching acquires both controls"),E->bGrabbed[0]&&E->bGrabbed[1]);
    TestTrue(TEXT("Arbitrary wrist angle at acquisition gives neutral pitch/roll"),
        FMath::IsNearlyZero(A->InputRouter->GetPitch())&&FMath::IsNearlyZero(A->InputRouter->GetRoll()));
    Wrist=FRotator(12.5,0,0).Quaternion()*WristRest;Input();
    TestTrue(TEXT("Sudden wrist motion is softened on its first frame"),A->InputRouter->GetPitch()>0&&A->InputRouter->GetPitch()<.1f);
    SettleHand();
    TestTrue(TEXT("Half wrist travel gives progressive nose-up elevator"),A->InputRouter->GetPitch()>.25f&&A->InputRouter->GetPitch()<.35f);
    Wrist=FQuat(FVector::ForwardVector,FMath::DegreesToRadians(-12.5))*WristRest;SettleHand();
    TestTrue(TEXT("Wrist tilt right gives a progressive right bank"),A->InputRouter->GetRoll()>.25f&&A->InputRouter->GetRoll()<.35f);
    Wrist=WristRest;Right.X-=6;SettleHand();
    TestTrue(TEXT("Half translated stick travel is less sensitive than the previous 50 percent command"),A->InputRouter->GetPitch()>.25f&&A->InputRouter->GetPitch()<.32f);
    Right.X-=6;SettleHand();
    TestTrue(TEXT("Full travel retains full takeoff elevator authority"),A->InputRouter->GetPitch()>.99f);
    Right.X+=6;
    Right.X+=6;Input();
    Left.X+=9;Input();
    TestTrue(TEXT("Moving the held lever halfway commands 50 percent power"),FMath::IsNearlyEqual(A->InputRouter->GetThrottle(),.5f));
    E->HandleAction(FInputActionValue(1.f),EJourneyAction::Throttle);Input(.5f);
    TestTrue(TEXT("Left thumbstick cannot add power while gripping the throttle"),FMath::IsNearlyEqual(A->InputRouter->GetThrottle(),.5f));
    E->HandleReleasedAction(FInputActionValue(0.f),EJourneyAction::Throttle);Input();
    TestTrue(TEXT("Thumbstick release cannot change held lever power"),FMath::IsNearlyEqual(A->InputRouter->GetThrottle(),.5f));
    Left.X+=4.5;Input();
    E->HandleReleasedAction(FInputActionValue(0.f),EJourneyAction::GrabLeft);
    E->HandleReleasedAction(FInputActionValue(0.f),EJourneyAction::GrabRight);Input();
    TestTrue(TEXT("Releasing the lever retains power"),FMath::IsNearlyEqual(A->InputRouter->GetThrottle(),.75f));
    TestTrue(TEXT("Release neutralizes physical pitch and roll"),FMath::IsNearlyZero(A->InputRouter->GetPitch())&&FMath::IsNearlyZero(A->InputRouter->GetRoll()));
    E->HandleAction(FInputActionValue(true),EJourneyAction::QuickStart);
    TestFalse(TEXT("Face-button engine shortcut is disabled"),A->InputRouter->IsEngineRunning());
    const auto AimAt=[&](int32 Hand,const FVector& Target)
    {
        const FTransform P=Body->GetComponentTransform();
        const FVector From(110,Hand==0?-15:15,82);
        auto* Aim=Hand==0?E->LeftAim.Get():E->RightAim.Get();
        Aim->SetWorldTransform(FTransform((P.TransformPosition(Target)-P.TransformPosition(From)).Rotation(),P.TransformPosition(From)));
    };
    Left=FVector(110,-15,82);Right=FVector(110,15,82);Input();
    AimAt(1,FVector(148,-28,57));FHitResult Selection;
    const auto Ignition=E->PickCockpitControl(1,Selection);
    TestTrue(TEXT("Right controller ray selects the physical ignition"),Ignition==ECockpitControl::Engine);
    TestTrue(TEXT("The selected physical ignition starts the engine command"),E->ActivateCockpitControl(Ignition,1));
    for(int I=0;I<720;++I)Step();
    const auto Running=A->FlightModel->GetTelemetry();
    TestTrue(TEXT("Physical ignition and retained throttle start the real shaft and accelerate the body"),
        Running.bControlsReady&&Running.EngineRpm>1000&&Running.ThrustN>100&&Running.AirspeedMps>2);
    E->bSeatCalibrated=true;
    const auto PreviousSeat=E->SeatCalibration,PreviousOrigin=E->VROrigin->GetRelativeTransform();
    const uint64 PreviousEpoch=E->InputEpoch;
    const float PreviousThrottle=A->InputRouter->GetThrottle();
    const uint64 PreviousMessageSequence=E->GetJourneyMessageSequence();
    TestFalse(TEXT("Seat adjustment cannot enter calibration without a safe dock transition"),E->ApplySeatRecenter(FTransform(FVector(0,0,160))));
    TestTrue(TEXT("Rejected seat adjustment publishes a fresh diagnostic without restoring the panel"),
        E->GetJourneyMessageSequence()==PreviousMessageSequence+1&&E->GetLastJourneyMessage().Contains(TEXT("mooring"))
        &&!E->PromptLayer->IsVisible()&&!E->PromptLayer->IsPromptVisible()&&E->PromptLayer->GetPromptText().IsEmpty());
    TestTrue(TEXT("Rejected seat adjustment stays seated and preserves the visible tracking basis"),
        E->State==EExplorerState::Seated&&E->SeatCalibration.Equals(PreviousSeat)&&E->VROrigin->GetRelativeTransform().Equals(PreviousOrigin));
    TestTrue(TEXT("Rejected adjustment cannot shut down flight or invalidate controls"),
        E->InputEpoch==PreviousEpoch&&A->InputRouter->IsEngineRunning()&&A->InputRouter->GetThrottle()==PreviousThrottle);
    E->PromptLayer->ShowTutorial(TEXT("Flight guide old overlay"));E->UpdateInteractionGuide(.3f);
    TestFalse(TEXT("Cockpit immediately removes the tutorial overlay"),E->PromptLayer->GetPromptText().Contains(TEXT("Flight guide")));
    Left=A->CockpitControls->GripInPhysics(ECockpitControl::Rudder).GetLocation();Input();
    E->HandleAction(FInputActionValue(.9f),EJourneyAction::GrabLeft);Input();
    TestTrue(TEXT("The dedicated rudder lever can be grabbed beside the seat"),E->HandControl[0]==ECockpitControl::Rudder);
    Left.Y+=10;Input();
    const double Heading=Body->GetComponentRotation().Yaw;
    for(int I=0;I<90;++I)Step();
    TestTrue(TEXT("Moving the grabbed rudder lever changes actual body heading under power"),
        FMath::FindDeltaAngleDegrees(Heading,double(Body->GetComponentRotation().Yaw))>.1);
    E->HandleReleasedAction(FInputActionValue(0.f),EJourneyAction::GrabLeft);Input();
    TestEqual(TEXT("Rudder centres when its handle is released"),A->InputRouter->GetYaw(),0.f);
    Left=FVector(110,-15,82);Right=FVector(110,15,82);Input();
    AimAt(1,FVector(125,38,66));
    TestTrue(TEXT("Pointing at the trim rocker selects trim up"),E->PickCockpitControl(1,Selection)==ECockpitControl::TrimUp);
    E->bActionDown[uint8(EJourneyAction::UseRight)]=true;
    E->ActivateCockpitControl(E->PickCockpitControl(1,Selection),1);Input();
    TestTrue(TEXT("Holding trigger on the cockpit trim rocker commands trim"),A->InputRouter->GetPitchTrimRate()>0);
    E->HandleReleasedAction(FInputActionValue(0.f),EJourneyAction::UseRight);Input();
    TestEqual(TEXT("Releasing the pointing trigger stops trim"),A->InputRouter->GetPitchTrimRate(),0.f);
    AimAt(0,FVector(125,38,54));
    E->bActionDown[uint8(EJourneyAction::UseLeft)]=true;
    E->ActivateCockpitControl(E->PickCockpitControl(0,Selection),0);Input();
    TestTrue(TEXT("Left pointing trigger can hold trim down"),A->InputRouter->GetPitchTrimRate()<0);
    AimAt(0,FVector(148,-28,57));Input();
    TestEqual(TEXT("Moving the pointer off the trim rocker stops trim"),A->InputRouter->GetPitchTrimRate(),0.f);
    E->ClearControls();
    TestTrue(TEXT("Focus/control reset still removes thrust command and steering"),
        !A->InputRouter->IsEngineRunning()&&A->InputRouter->GetThrottle()==0&&A->InputRouter->GetYaw()==0);
    // ClearControls invalidates the epoch; do not submit again during shutdown.
    TestTrue(TEXT("Managed solver detaches"),A->FlightModel->RetirePhysics());
    E->Aircraft=nullptr;E->Destroy();A->Destroy();GEngine->DestroyWorldContext(World);World->DestroyWorld(false);World->ReleasePhysicsScene();
    return !HasAnyErrors();
}
#endif
