#if WITH_DEV_AUTOMATION_TESTS

#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/LocalPlayer.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "EnhancedInputSubsystems.h"
#include "Flight/FlightInputRouterComponent.h"
#include "Flight/SeaplaneAircraft.h"
#include "Flight/SeaplaneFlightModelComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerInput.h"
#include "GameFramework/PlayerStart.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformProcess.h"
#include "HAL/PlatformTime.h"
#include "InputKeyEventArgs.h"
#include "InputMappingContext.h"
#include "Journey/JourneyInputConfig.h"
#include "Journey/JourneyPromptPresentation.h"
#include "Journey/SeaplaneJourneyAircraft.h"
#include "Journey/SeaplaneJourneyGameMode.h"
#include "Journey/SeaplaneGangway.h"
#include "Journey/SeaplaneSeatMath.h"
#include "Journey/VRExplorerCharacter.h"
#include "KeyState.h"
#include "Misc/App.h"
#include "Misc/AutomationTest.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "MotionControllerComponent.h"
#include "PhysicsEngine/PhysicsConstraintComponent.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "UnrealClient.h"
#include "Water/FlatWaterProvider.h"
#include "Water/WaterSurfaceSubsystem.h"
#include "Widgets/SWindow.h"

namespace
{
enum class EBoardingProbe : uint8
{
    Prerequisites, InitialRelease, ResumeHeld, ResumeReleased, BoardHeld, BoardReleased,
    ConfirmHeld, ConfirmReleased, PitchHeld, PitchReleased,
    ObstructionHeld, ObstructionReleased, Raising, FocusLossRequested, FocusStopped,
    FullStow, StowHeld, UnmoorHeld, UnmoorReleased,
    TaxiEngineHeld, TaxiRunning, TaxiStopping, TaxiIdle,
    TrimUpHeld, TrimBothHeld, TrimDownHeld, TrimReleased, TrimMenuHeld,
    TrimResumeHeld, TrimResumeReleased, TrimFreshRelease, TrimRepress, TrimFinalRelease
};

UWorld* JourneyClientWorld()
{
    if (GEngine)
        for (const FWorldContext& Context : GEngine->GetWorldContexts())
            if (Context.WorldType == EWorldType::Game && Context.World()
                && Context.World()->GetNetMode() == NM_Standalone) return Context.World();
    return nullptr;
}

FViewport* JourneyViewport(UWorld* World)
{
    UGameViewportClient* Client = World ? World->GetGameViewport() : nullptr;
    return Client ? Client->Viewport : nullptr;
}

bool HasRealClientFocus(UWorld* World)
{
    const FViewport* Viewport = JourneyViewport(World);
    return FApp::CanEverRender() && Viewport && Viewport->HasFocus() && Viewport->IsForegroundWindow();
}

bool SafeRunId(const FString& Id)
{
    if (Id.IsEmpty() || Id.Len() > 80) return false;
    for (TCHAR C : Id)
        if (!FChar::IsAlnum(C) && C != '-' && C != '_') return false;
    return true;
}

bool PromptsRemainDisabled(const AVRExplorerCharacter* Explorer)
{
    const auto* Layer = Explorer ? Explorer->PromptLayer.Get() : nullptr;
    return Layer && !Layer->IsVisible() && !Layer->IsPromptVisible()
        && Layer->GetPromptText().IsEmpty() && Layer->GetTexture() == nullptr;
}

struct FBoardingProbe
{
    TWeakObjectPtr<UWorld> World;
    TWeakObjectPtr<AVRExplorerCharacter> Explorer;
    TWeakObjectPtr<ASeaplaneJourneyAircraft> Aircraft;
    TWeakObjectPtr<APlayerController> Controller;
    TWeakObjectPtr<ASeaplaneGangway> Gangway;
    TWeakObjectPtr<AActor> OwnedObstacle;
    TArray<FTransform> SavedGangwayPoses;
    FString ObstaclePath;
    uint64 ObstructionMessageSequence = 0;
    TArray<TWeakObjectPtr<USceneComponent>> Rig;
    EBoardingProbe Phase = EBoardingProbe::Prerequisites;
    FString ExpectedMap, Directory, Failure;
    double StartWall = FPlatformTime::Seconds(), PhaseWall = StartWall, FocusReadySince = -1;
    double LastFreshWall = StartWall, LastCompleted = -1;
    uint64 InitialGeneration = 0, SeatedEpoch = 0, LastSequence = 0;
    uint64 InitialReleaseFrame = 0;
    FTransform InitialViewAnchor = FTransform::Identity;
    double InitialStableWall = -1, InitialStableWorld = -1;
    bool bFHeld = false, bSHeld = false, bLeftHeld = false, bGangwayProbe = false;
    bool bTrimUpHeld = false, bTrimDownHeld = false, bMenuHeld = false;
    bool bUnmoorProbe = false, bMHeld = false, bReleaseObserved = false;
    uint64 PreReleaseEpoch = 0, ReleaseSequence = 0;
    int32 ReleasedCompletedFrames = 0;
    bool bTaxiProbe = false, bIHeld = false, bUpHeld = false, bDownHeld = false, bQHeld = false, bEHeld = false;
    TArray<FVector> TaxiPath;
    TArray<double> TaxiDistances;
    TArray<TSharedPtr<FJsonValue>> TaxiSamples;
    FBox TaxiVisualBounds{ForceInit};
    FTransform TaxiPreviousPose = FTransform::Identity;
    double TaxiProgress = 0, TaxiMaxSpeed = 0, TaxiMaxCrossTrack = 0, TaxiLastControlTime = -1;
    double TaxiThrottleTarget = 0, TaxiIdleSince = -1, TaxiStartTime = -1;

    bool IsTaxiPhase() const
    {
        return bTaxiProbe && (Phase == EBoardingProbe::TaxiEngineHeld || Phase == EBoardingProbe::TaxiRunning
            || Phase == EBoardingProbe::TaxiStopping || Phase == EBoardingProbe::TaxiIdle);
    }
    void TaxiKey(const FKey& Value, bool bPressed, bool& Held)
    {
        if (bPressed != Held) Key(Value, bPressed);
    }
    bool BeginTaxi()
    {
        const FTransform Body = Aircraft->GetCompletedPhysicsWorld();
        const FVector Berth = Body.GetLocation();
        if (FVector2D::Distance(FVector2D(Berth), FVector2D(8665.000153,-15569.999695)) > 2
            || FMath::Abs(FRotator::NormalizeAxis(Body.Rotator().Yaw - 90)) > 0.1)
        { Failure = TEXT("taxi route requires the reviewed production berth and heading"); return false; }
        // Test trajectory, in world centimetres: two 35m radius quarter turns with
        // a connecting straight shift, then align along the actual x=0 runway.
        // These points are targets for mapped keyboard inputs, never actor poses.
        constexpr double Radius = 3500;
        const FVector FirstCentre(Berth.X-Radius,Berth.Y,Berth.Z);
        for (int32 I=0; I<=18; ++I)
        {
            const double A=FMath::DegreesToRadians(I*5.0);
            TaxiPath.Add(FirstCentre+FVector(Radius*FMath::Cos(A),Radius*FMath::Sin(A),0));
        }
        const FVector SecondCentre(Radius,Berth.Y+2*Radius,Berth.Z);
        for (int32 I=0; I<=18; ++I)
        {
            const double A=FMath::DegreesToRadians(-90-I*5.0);
            TaxiPath.Add(SecondCentre+FVector(Radius*FMath::Cos(A),Radius*FMath::Sin(A),0));
        }
        TaxiPath.Add(FVector(0,-5000,Berth.Z));
        TaxiDistances.Add(0);
        for (int32 I=1; I<TaxiPath.Num(); ++I)
            TaxiDistances.Add(TaxiDistances.Last()+FVector::Dist2D(TaxiPath[I-1],TaxiPath[I]));
        TArray<UStaticMeshComponent*> Parts; Aircraft->GetComponents(Parts);
        for (auto* Part : Parts)
        {
            bool bVisual=false;
            for (FName Tag : Part->ComponentTags) bVisual |= Tag.ToString().StartsWith(TEXT("seaplane-part:"));
            if (!bVisual) continue;
            if (!Part->GetStaticMesh()) { Failure=TEXT("taxi visual part missing mesh"); return false; }
            TaxiVisualBounds += Part->GetStaticMesh()->GetBoundingBox().TransformBy(
                Part->GetComponentTransform().GetRelativeTransform(Body).ToMatrixWithScale());
        }
        if (!TaxiVisualBounds.IsValid || TaxiVisualBounds.GetSize().Y < 1000 || TaxiVisualBounds.GetSize().Y > 1100)
        { Failure=TEXT("taxi requires actual reviewed whole-aircraft bounds"); return false; }
        TaxiPreviousPose=Body; TaxiStartTime=LastCompleted; TaxiLastControlTime=LastCompleted;
        return true;
    }
    bool ObserveTaxi()
    {
        auto* Plane=Aircraft.Get(); auto* W=World.Get();
        const auto& T=Plane->FlightModel->GetTelemetry();
        const FTransform Body=Plane->GetCompletedPhysicsWorld();
        const FVector P=Body.GetLocation();
        const double Speed=Plane->PhysicsBody->GetPhysicsLinearVelocity().Size()/100.0;
        const double YawRate=Plane->PhysicsBody->GetPhysicsAngularVelocityInDegrees().Z;
        double BestDistance=TNumericLimits<double>::Max(), Progress=0;
        for (int32 I=1; I<TaxiPath.Num(); ++I)
        {
            const FVector A=TaxiPath[I-1], D=TaxiPath[I]-A;
            const double Fraction=FMath::Clamp(FVector::DotProduct(FVector(P.X-A.X,P.Y-A.Y,0),D)/D.SizeSquared2D(),0.0,1.0);
            const double Distance=FVector::Dist2D(P,A+Fraction*D);
            if (Distance<BestDistance) { BestDistance=Distance; Progress=TaxiDistances[I-1]+Fraction*(TaxiDistances[I]-TaxiDistances[I-1]); }
        }
        TaxiProgress=FMath::Max(TaxiProgress,Progress);
        TaxiMaxSpeed=FMath::Max(TaxiMaxSpeed,Speed); TaxiMaxCrossTrack=FMath::Max(TaxiMaxCrossTrack,BestDistance/100);
        FCollisionQueryParams Query(SCENE_QUERY_STAT(JourneyTaxiVisualSweep),false,Plane);
        Query.AddIgnoredActor(Explorer.Get());
        FHitResult Hit;
        const bool bBlocked=W->SweepSingleByChannel(Hit,
            TaxiPreviousPose.TransformPosition(TaxiVisualBounds.GetCenter()),Body.TransformPosition(TaxiVisualBounds.GetCenter()),
            Body.GetRotation(),ECC_PhysicsBody,FCollisionShape::MakeBox(TaxiVisualBounds.GetExtent()),Query);
        TaxiPreviousPose=Body;
        const double Dt=LastCompleted-TaxiLastControlTime;
        if (Dt>=0.1 || bBlocked)
        {
            const auto Row=MakeShared<FJsonObject>();
            Row->SetNumberField(TEXT("completed_s"),LastCompleted); Row->SetNumberField(TEXT("sequence"),static_cast<double>(LastSequence));
            Row->SetNumberField(TEXT("x_cm"),P.X); Row->SetNumberField(TEXT("y_cm"),P.Y); Row->SetNumberField(TEXT("z_cm"),P.Z);
            Row->SetNumberField(TEXT("speed_mps"),Speed); Row->SetNumberField(TEXT("heading_deg"),T.HeadingDeg);
            Row->SetNumberField(TEXT("vx_mps"),T.VelocityWorldMps.X); Row->SetNumberField(TEXT("vy_mps"),T.VelocityWorldMps.Y);
            Row->SetNumberField(TEXT("yaw_rate_dps"),YawRate); Row->SetNumberField(TEXT("wet_panels"),T.WetProbes);
            Row->SetNumberField(TEXT("throttle"),Plane->InputRouter->GetThrottle()); Row->SetNumberField(TEXT("rudder"),Plane->InputRouter->GetYaw());
            Row->SetBoolField(TEXT("engine_running"),Plane->InputRouter->IsEngineRunning());
            Row->SetNumberField(TEXT("path_progress_m"),Progress/100); Row->SetNumberField(TEXT("cross_track_m"),BestDistance/100);
            Row->SetBoolField(TEXT("visual_collision"),bBlocked); Row->SetStringField(TEXT("hit_component"),GetPathNameSafe(Hit.GetComponent()));
            TaxiSamples.Add(MakeShared<FJsonValueObject>(Row));
        }
        if (bBlocked) { Failure=TEXT("actual whole-aircraft taxi sweep blocked by ")+GetPathNameSafe(Hit.GetComponent()); return false; }
        if (Speed>8 || BestDistance>1000 || T.WetProbes==0 || T.ClampedWaterPanels || FMath::Abs(T.RollDeg)>10 || FMath::Abs(T.PitchDeg)>12
            || T.AltitudeM<-1 || T.AltitudeM>2 || !T.bControlsReady)
        { Failure=TEXT("taxi exceeded wet/stable/speed/path/control envelope"); return false; }
        if (Dt<0.1) return true;
        TaxiLastControlTime=LastCompleted;
        const double Lookahead=FMath::Min(TaxiDistances.Last(),TaxiProgress+1200);
        FVector Target=TaxiPath.Last();
        for (int32 I=1; I<TaxiPath.Num(); ++I) if (Lookahead<=TaxiDistances[I])
        { Target=FMath::Lerp(TaxiPath[I-1],TaxiPath[I],(Lookahead-TaxiDistances[I-1])/(TaxiDistances[I]-TaxiDistances[I-1])); break; }
        const bool bFinalStraight=TaxiProgress>=TaxiDistances.Last()-3500;
        // The test pilot must remove actual lateral momentum before cutting power.
        // At low speed the real rudder loses its propwash when the engine stops.
        const FVector Velocity=Plane->PhysicsBody->GetPhysicsLinearVelocity();
        const double Heading=Phase!=EBoardingProbe::TaxiRunning ? 90.0 : bFinalStraight
            ? 90.0+FMath::RadiansToDegrees(FMath::Atan2(P.X+2.5*Velocity.X,1500.0)) : (Target-P).Rotation().Yaw;
        const double Steering=FMath::FindDeltaAngleDegrees(T.HeadingDeg,Heading)-(bFinalStraight?2.5:1.5)*YawRate;
        TaxiKey(EKeys::Q,Speed>0.5 && Steering < -1,bQHeld);
        TaxiKey(EKeys::E,Speed>0.5 && Steering > 1,bEHeld);
        if (Phase==EBoardingProbe::TaxiRunning)
        {
            const double TargetSpeed=TaxiProgress>=TaxiDistances.Last()-4500 ? 2.0 : 3.5;
            TaxiThrottleTarget=FMath::Clamp(TaxiThrottleTarget+0.06*(TargetSpeed-Speed)*FMath::Min(Dt,0.25),0.0,0.4);
        }
        else TaxiThrottleTarget=0;
        const double Throttle=Plane->InputRouter->GetThrottle();
        TaxiKey(EKeys::Up,TaxiThrottleTarget>Throttle+0.01,bUpHeld);
        TaxiKey(EKeys::Down,TaxiThrottleTarget<Throttle-0.001,bDownHeld);
        return true;
    }
    float TrimAtPhase = 0;
    bool bTrimSampled = false;
    uint64 LastStoppedFrame = 0;
    int32 StoppedFrameCount = 0;
    TArray<TSharedPtr<FJsonValue>> Events;

    TArray<UStaticMeshComponent*> GangwayParts() const
    {
        if (!Gangway.IsValid()) return {};
        return {Gangway->CrossarmRender, Gangway->CrossarmQuery, Gangway->CrossarmVehicle,
            Gangway->BoardingStepRender, Gangway->BoardingStepQuery, Gangway->BoardingStepVehicle};
    }
    TArray<FTransform> ReadGangwayPoses() const
    {
        TArray<FTransform> Poses;
        const auto Parts = GangwayParts();
        if (Parts.Num() != 6) return Poses;
        for (int32 I = 0; I < Parts.Num(); ++I)
        {
            if (!IsValid(Parts[I]) || !Parts[I]->IsRegistered()) return {};
            Poses.Add(Parts[I]->GetComponentTransform());
            if (I % 3 != 0)
            {
                if (!Parts[I]->BodyInstance.IsValidBodyInstance()) return {};
                Poses.Add(Parts[I]->BodyInstance.GetUnrealWorldTransform(false, true));
            }
        }
        return Poses; // Six scene and four native collision transforms, deterministic order.
    }
    bool GangwayPosesMatch() const
    {
        const auto Current = ReadGangwayPoses();
        if (Current.Num() != 10 || SavedGangwayPoses.Num() != 10) return false;
        for (int32 I = 0; I < Current.Num(); ++I)
            if (!Current[I].Equals(SavedGangwayPoses[I], 0.0001)) return false;
        return true;
    }

    void Record(const FString& Event)
    {
        const auto Row = MakeShared<FJsonObject>();
        Row->SetStringField(TEXT("event"), Event);
        Row->SetNumberField(TEXT("wall_elapsed_s"), FPlatformTime::Seconds() - StartWall);
        Row->SetNumberField(TEXT("phase"), static_cast<int32>(Phase));
        Row->SetNumberField(TEXT("game_frame"), static_cast<double>(GFrameCounter));
        if (Controller.IsValid() && Controller->PlayerInput && Explorer.IsValid() && Explorer->InputConfig)
        {
            const FKeyState* FState = Controller->PlayerInput->GetKeyState(EKeys::F);
            Row->SetBoolField(TEXT("f_raw_state_known"), FState != nullptr);
            if (FState)
            {
                Row->SetBoolField(TEXT("f_raw_down"), FState->bDown);
                Row->SetBoolField(TEXT("f_raw_just_flushed"), FState->bWasJustFlushed);
                Row->SetStringField(TEXT("f_raw_value"), FState->RawValue.ToString());
            }
            Row->SetBoolField(TEXT("mapped_use_right_sources_released"), Explorer->InputConfig->AreBoundKeysReleased(
                Controller->PlayerInput, EJourneyAction::UseRight, Explorer->GripReleaseThreshold));
            if (bGangwayProbe)
            {
                const FKeyState* MouseState = Controller->PlayerInput->GetKeyState(EKeys::LeftMouseButton);
                Row->SetBoolField(TEXT("left_mouse_raw_state_known"), MouseState != nullptr);
                if (MouseState)
                {
                    Row->SetBoolField(TEXT("left_mouse_raw_down"), MouseState->bDown);
                    Row->SetBoolField(TEXT("left_mouse_raw_just_flushed"), MouseState->bWasJustFlushed);
                    Row->SetStringField(TEXT("left_mouse_raw_value"), MouseState->RawValue.ToString());
                }
                Row->SetBoolField(TEXT("mapped_use_left_sources_released"), Explorer->InputConfig->AreBoundKeysReleased(
                    Controller->PlayerInput, EJourneyAction::UseLeft, Explorer->GripReleaseThreshold));
            }
            Row->SetNumberField(TEXT("initial_release_frame"), static_cast<double>(InitialReleaseFrame));
            // Observations of the real HMD-relative transform and elapsed times,
            // not a read or modification of the explorer's private stability state.
            Row->SetNumberField(TEXT("observed_initial_view_stable_wall_s"), InitialStableWall < 0 ? 0 : FPlatformTime::Seconds() - InitialStableWall);
            Row->SetNumberField(TEXT("observed_initial_view_stable_world_s"), InitialStableWorld < 0 || !World.IsValid() ? 0 : World->GetTimeSeconds() - InitialStableWorld);
        }
        if (Explorer.IsValid())
        {
            Row->SetNumberField(TEXT("state"), static_cast<int32>(Explorer->GetJourneyState()));
            Row->SetStringField(TEXT("prompt"), Explorer->PromptLayer ? Explorer->PromptLayer->GetPromptText() : TEXT(""));
            Row->SetBoolField(TEXT("prompts_disabled"), PromptsRemainDisabled(Explorer.Get()));
            Row->SetStringField(TEXT("journey_diagnostic"), Explorer->GetLastJourneyMessage());
            Row->SetNumberField(TEXT("journey_diagnostic_sequence"), static_cast<double>(Explorer->GetJourneyMessageSequence()));
            Row->SetStringField(TEXT("head_world"), Explorer->HMD->GetComponentTransform().ToHumanReadableString());
            if (const auto* Move = Explorer->GetCharacterMovement())
            {
                Row->SetNumberField(TEXT("movement_mode"), static_cast<int32>(Move->MovementMode));
                Row->SetNumberField(TEXT("custom_movement_mode"), Move->CustomMovementMode);
                Row->SetBoolField(TEXT("movement_tick_enabled"), Move->IsComponentTickEnabled());
                Row->SetBoolField(TEXT("movement_active"), Move->IsActive());
                Row->SetBoolField(TEXT("moving_on_ground"), Move->IsMovingOnGround());
                Row->SetBoolField(TEXT("floor_walkable"), Move->CurrentFloor.IsWalkableFloor());
                Row->SetBoolField(TEXT("floor_blocking"), Move->CurrentFloor.bBlockingHit);
                Row->SetBoolField(TEXT("floor_start_penetrating"), Move->CurrentFloor.HitResult.bStartPenetrating);
                Row->SetNumberField(TEXT("floor_distance_cm"), Move->CurrentFloor.FloorDist);
                Row->SetStringField(TEXT("floor_component"), GetPathNameSafe(Move->CurrentFloor.HitResult.GetComponent()));
            }
            const auto* LP = Controller.IsValid() ? Controller->GetLocalPlayer() : nullptr;
            const auto* Sub = LP ? LP->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>() : nullptr;
            Row->SetBoolField(TEXT("mapping_subsystem_present"), Sub != nullptr);
            TArray<TSharedPtr<FJsonValue>> Contexts;
            if (Sub && Explorer->InputConfig)
                for (uint8 I = 0; I < static_cast<uint8>(EJourneyContext::Count); ++I)
                {
                    const auto Id = static_cast<EJourneyContext>(I);
                    const auto Item = MakeShared<FJsonObject>();
                    int32 Priority = 0;
                    Item->SetNumberField(TEXT("context_id"), I);
                    Item->SetStringField(TEXT("asset"), GetPathNameSafe(Explorer->InputConfig->Context(Id)));
                    Item->SetBoolField(TEXT("present"), Sub->HasMappingContext(Explorer->InputConfig->Context(Id), Priority));
                    Item->SetNumberField(TEXT("priority"), Priority);
                    Contexts.Add(MakeShared<FJsonValueObject>(Item));
                }
            Row->SetArrayField(TEXT("actual_mapping_contexts"), Contexts);
        }
        if (Aircraft.IsValid())
        {
            const auto Step = Aircraft->FlightModel->GetCompletedPhysicsStep();
            Row->SetNumberField(TEXT("body_generation"), static_cast<double>(Step.BodyGeneration));
            Row->SetNumberField(TEXT("epoch"), static_cast<double>(Step.Epoch));
            Row->SetNumberField(TEXT("completed_sequence"), static_cast<double>(Step.CallbackSequence));
            Row->SetNumberField(TEXT("completed_s"), Step.SimulationTimeSeconds + Step.DeltaSeconds);
            Row->SetNumberField(TEXT("trim_rate"), Aircraft->InputRouter->GetPitchTrimRate());
            Row->SetNumberField(TEXT("pitch_trim"), Aircraft->FlightModel->GetTelemetry().PitchTrim);
            Row->SetNumberField(TEXT("effective_pitch"), Aircraft->FlightModel->GetTelemetry().EffectivePitch);
        }
        if (bGangwayProbe)
        {
            Row->SetBoolField(TEXT("actual_client_focus"), HasRealClientFocus(World.Get()));
            Row->SetNumberField(TEXT("gangway_state"), Gangway.IsValid() ? static_cast<int32>(Gangway->GetGangwayState()) : -1);
            Row->SetNumberField(TEXT("distinct_stopped_frames"), StoppedFrameCount);
            Row->SetStringField(TEXT("gangway_message"), Gangway.IsValid() ? Gangway->GetGangwayMessage() : TEXT("missing"));
            if (bUnmoorProbe && Aircraft.IsValid())
            {
                Row->SetNumberField(TEXT("pre_release_epoch"), static_cast<double>(PreReleaseEpoch));
                Row->SetNumberField(TEXT("release_sequence"), static_cast<double>(ReleaseSequence));
                Row->SetNumberField(TEXT("released_completed_frames"), ReleasedCompletedFrames);
                Row->SetBoolField(TEXT("controls_ready"), Aircraft->FlightModel->GetTelemetry().bControlsReady);
                Row->SetBoolField(TEXT("engine_running"), Aircraft->InputRouter->IsEngineRunning());
                Row->SetNumberField(TEXT("throttle"), Aircraft->InputRouter->GetThrottle());
                Row->SetBoolField(TEXT("m_raw_down"), Controller.IsValid() && Controller->IsInputKeyDown(EKeys::M));
                Row->SetBoolField(TEXT("fixture_release_observed"), bReleaseObserved);
            }
            Row->SetBoolField(TEXT("mooring_constraint_valid"), Aircraft.IsValid()
                && Aircraft->DockFixture->ConstraintInstance.IsValidConstraintInstance() && !Aircraft->DockFixture->IsBroken());
            TArray<TSharedPtr<FJsonValue>> Poses;
            for (const auto& Pose : ReadGangwayPoses())
            {
                const auto Item = MakeShared<FJsonObject>();
                const FVector P = Pose.GetLocation(); const FQuat Q = Pose.GetRotation();
                TArray<TSharedPtr<FJsonValue>> Location, Rotation;
                for (double V : {P.X, P.Y, P.Z}) Location.Add(MakeShared<FJsonValueNumber>(V));
                for (double V : {Q.X, Q.Y, Q.Z, Q.W}) Rotation.Add(MakeShared<FJsonValueNumber>(V));
                Item->SetArrayField(TEXT("location_cm"), Location); Item->SetArrayField(TEXT("rotation_xyzw"), Rotation);
                Poses.Add(MakeShared<FJsonValueObject>(Item));
            }
            Row->SetArrayField(TEXT("six_scene_four_native_poses"), Poses);
        }
        if (bTaxiProbe && Aircraft.IsValid())
        {
            Row->SetNumberField(TEXT("taxi_progress_m"),TaxiProgress/100);
            Row->SetNumberField(TEXT("taxi_max_speed_mps"),TaxiMaxSpeed);
            Row->SetNumberField(TEXT("taxi_max_cross_track_m"),TaxiMaxCrossTrack);
            Row->SetNumberField(TEXT("speed_mps"),Aircraft->PhysicsBody->GetPhysicsLinearVelocity().Size()/100);
            Row->SetNumberField(TEXT("heading_deg"),Aircraft->FlightModel->GetTelemetry().HeadingDeg);
            Row->SetNumberField(TEXT("aircraft_x_cm"),Aircraft->GetCompletedPhysicsWorld().GetLocation().X);
        }
        Events.Add(MakeShared<FJsonValueObject>(Row));
    }

    void Key(const FKey& Key, bool bPressed)
    {
        if (!Controller.IsValid()) return;
        // Simulated keyboard event enters the ordinary PlayerController/Enhanced Input
        // path. This never calls RequestBoard/Confirm/HandleAction or edits input values.
        const bool bHandled = Controller->InputKey(FInputKeyEventArgs::CreateSimulated(
            Key, bPressed ? IE_Pressed : IE_Released, bPressed ? 1.0f : 0.0f,
            -1, INPUTDEVICEID_NONE, false, JourneyViewport(World.Get())));
        if (Key == EKeys::M) bMHeld = bPressed;
        if (Key == EKeys::I) bIHeld = bPressed;
        if (Key == EKeys::Up) bUpHeld = bPressed;
        if (Key == EKeys::Down) bDownHeld = bPressed;
        if (Key == EKeys::Q) bQHeld = bPressed;
        if (Key == EKeys::E) bEHeld = bPressed;
        if (Key == EKeys::F) bFHeld = bPressed;
        if (Key == EKeys::S) bSHeld = bPressed;
        if (Key == EKeys::LeftMouseButton) bLeftHeld = bPressed;
        if (Key == EKeys::PageUp) bTrimUpHeld = bPressed;
        if (Key == EKeys::PageDown) bTrimDownHeld = bPressed;
        if (Key == EKeys::Escape) bMenuHeld = bPressed;
        Record(FString::Printf(TEXT("key=%s event=%s handled=%d"), *Key.ToString(),
            bPressed ? TEXT("pressed") : TEXT("released"), bHandled));
    }

    void Advance(EBoardingProbe Next, const FString& Event)
    {
        Phase = Next; PhaseWall = FPlatformTime::Seconds(); Record(Event);
    }

    bool Finish(FAutomationTestBase* Test, bool bPass)
    {
        for (const FKey& Value : {EKeys::I,EKeys::Up,EKeys::Down,EKeys::Q,EKeys::E})
            if (bTaxiProbe && Controller.IsValid() && Controller->IsInputKeyDown(Value)) Key(Value,false);
        if (bMHeld) Key(EKeys::M, false);
        if (bFHeld) Key(EKeys::F, false);
        if (bSHeld) Key(EKeys::S, false);
        if (bLeftHeld) Key(EKeys::LeftMouseButton, false);
        if (bTrimUpHeld) Key(EKeys::PageUp, false);
        if (bTrimDownHeld) Key(EKeys::PageDown, false);
        if (bMenuHeld) Key(EKeys::Escape, false);
        if (OwnedObstacle.IsValid()) OwnedObstacle->Destroy();
        if (!Failure.IsEmpty()) { Record(TEXT("FAIL_native_observation")); Test->AddError(Failure); }
        const auto Result = MakeShared<FJsonObject>();
        Result->SetStringField(TEXT("test"), bTaxiProbe ? TEXT("SeaplaneVR.Journey.ClientTaxi") : bUnmoorProbe ? TEXT("SeaplaneVR.Journey.ClientUnmoor") : bGangwayProbe ? TEXT("SeaplaneVR.Journey.ClientGangway") : TEXT("SeaplaneVR.Journey.ClientBoarding"));
        Result->SetStringField(TEXT("result"), bPass && Failure.IsEmpty() ? TEXT("PASS") : TEXT("FAIL"));
        Result->SetStringField(TEXT("failure"), Failure);
        Result->SetStringField(TEXT("map"), ExpectedMap);
        Result->SetNumberField(TEXT("pid"), FPlatformProcess::GetCurrentProcessId());
        Result->SetNumberField(TEXT("wall_elapsed_s"), FPlatformTime::Seconds() - StartWall);
        Result->SetBoolField(TEXT("whole_game_acceptance"), false);
        Result->SetBoolField(TEXT("physical_keyboard_or_psvr2_proof"), false);
        Result->SetBoolField(TEXT("prompt_pixel_or_headset_legibility_proof"), false);
        Result->SetBoolField(TEXT("shore_navigation_or_moor_exit_loop_proof"), false);
        Result->SetArrayField(TEXT("events"), Events);
        if (bTaxiProbe) Result->SetArrayField(TEXT("taxi_samples"),TaxiSamples);
        FString Json;
        const TSharedRef<TJsonWriter<>> Writer = TJsonWriterFactory<>::Create(&Json);
        if (!FJsonSerializer::Serialize(Result, Writer)
            || !FFileHelper::SaveStringToFile(Json, *(Directory / TEXT("result.json")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
            Test->AddError(TEXT("could not save client boarding evidence"));
        Test->AddInfo(FString::Printf(TEXT("%s result=%s evidence=%s"),
            bTaxiProbe ? TEXT("JOURNEY_TAXI_COMPLETE") : bUnmoorProbe ? TEXT("JOURNEY_UNMOOR_COMPLETE") : bGangwayProbe ? TEXT("JOURNEY_GANGWAY_COMPLETE") : TEXT("JOURNEY_CLIENT_COMPLETE"),
            bPass && Failure.IsEmpty() ? TEXT("PASS") : TEXT("FAIL"), *Directory));
        return true;
    }
};

bool ContextsMatch(const AVRExplorerCharacter* Explorer, bool bFoot, bool bSeated)
{
    const auto* PC = Cast<APlayerController>(Explorer->GetController());
    const auto* LP = PC ? PC->GetLocalPlayer() : nullptr;
    const auto* Sub = LP ? LP->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>() : nullptr;
    if (!Sub || !Explorer->InputConfig) return false;
    for (uint8 I = 0; I < static_cast<uint8>(EJourneyContext::Count); ++I)
    {
        const auto Id = static_cast<EJourneyContext>(I);
        const bool bExpected = Id == EJourneyContext::VRGlobal || (bFoot && Id == EJourneyContext::VROnFoot)
            || (bSeated && (Id == EJourneyContext::VRCockpit || Id == EJourneyContext::DesktopFlight))
            || (!bFoot && !bSeated && Id == EJourneyContext::UI);
        int32 Priority = 0;
        const bool bPresent = Sub->HasMappingContext(Explorer->InputConfig->Context(Id), Priority);
        const int32 ExpectedPriority = Id == EJourneyContext::VRGlobal ? 100 : Id == EJourneyContext::UI ? 200
            : Id == EJourneyContext::DesktopFlight ? 5 : 10;
        if (bPresent != bExpected || (bPresent && Priority != ExpectedPriority)) return false;
    }
    return true;
}

bool InitializeProbe(FBoardingProbe& State)
{
    auto* World = State.World.Get();
    if (!World || World->GetOutermost()->GetName() != State.ExpectedMap
        || !Cast<ASeaplaneJourneyGameMode>(World->GetAuthGameMode()))
    { State.Failure = TEXT("explicit authored fixture map and production JourneyGameMode required"); return false; }
    const auto* Water = World->GetSubsystem<UWaterSurfaceSubsystem>();
    const auto* Flat = Water ? Cast<UFlatWaterProvider>(Water->GetActiveProviderObject()) : nullptr;
    if (!Flat || Flat->SeaLevelCm != 0.0f)
    { State.Failure = TEXT("fixture requires its own actual active flat water provider at zero centimetres"); return false; }
    State.Record(TEXT("active_flat_water_provider_zero_cm_verified"));
    int32 ExplorerCount = 0, AircraftCount = 0, StartCount = 0, ModelCount = 0;
    APlayerStart* Start = nullptr;
    for (TActorIterator<AActor> It(World); It; ++It)
    {
        if (Cast<ASeaplaneAircraft>(*It)) { State.Failure = TEXT("legacy aircraft pawn forbidden in journey fixture"); return false; }
        if (auto* Explorer = Cast<AVRExplorerCharacter>(*It)) { ++ExplorerCount; State.Explorer = Explorer; }
        if (auto* Aircraft = Cast<ASeaplaneJourneyAircraft>(*It)) { ++AircraftCount; State.Aircraft = Aircraft; }
        if (auto* Candidate = Cast<APlayerStart>(*It)) { ++StartCount; Start = Candidate; }
        TArray<USeaplaneFlightModelComponent*> Models; It->GetComponents(Models); ModelCount += Models.Num();
    }
    if (ExplorerCount != 1 || AircraftCount != 1 || ModelCount != 1 || StartCount != 1
        || !Start || !Start->ActorHasTag(TEXT("JourneyClientStart")))
    { State.Failure = TEXT("fixture needs one explorer, independent aircraft, flight model and tagged JourneyClientStart; nothing is spawned by this test"); return false; }
    auto* Explorer = State.Explorer.Get(); auto* Aircraft = State.Aircraft.Get();
    State.Controller = Cast<APlayerController>(Explorer->GetController());
    auto* PC = State.Controller.Get(); FString Reason;
    if (!PC || !PC->IsLocalController() || PC->GetPawn() != Explorer || !PC->PlayerInput || !PC->PlayerCameraManager
        || !Explorer->IsFlatDevelopmentMode() || !Explorer->bEnableDesktopFlightFallback
        || !Explorer->InputConfig || !Explorer->InputConfig->Validate(Reason))
    { State.Failure = TEXT("one possessed flat explorer with canonical 20-action/6-context assets required: ") + Reason; return false; }
    if (!Aircraft->IsSetupReady(Reason) || !Aircraft->CanTransition(Reason))
    { State.Failure = TEXT("authored data/traversal/anchors/fixed berth not ready: ") + Reason; return false; }
    if (State.bGangwayProbe)
    {
        int32 Count = 0;
        for (TActorIterator<ASeaplaneGangway> It(World); It; ++It) { ++Count; State.Gangway = *It; }
        if (Count != 1 || !State.Gangway.IsValid() || Aircraft->Gangway != State.Gangway.Get()
            || State.Gangway->Aircraft != Aircraft || !State.Gangway->IsBoardPoseReady(Reason)
            || State.ReadGangwayPoses().Num() != 10)
        { State.Failure = TEXT("gangway fixture needs one actual six-part BOARD mechanism and bidirectional aircraft binding: ") + Reason; return false; }
        int32 LeftMappings = 0;
        for (const auto& Mapping : Explorer->InputConfig->Context(EJourneyContext::VRGlobal)->GetMappings())
            if (Mapping.Key == EKeys::LeftMouseButton && Mapping.Action == Explorer->InputConfig->Action(EJourneyAction::UseLeft)) ++LeftMappings;
        if (LeftMappings != 1 || PC->IsInputKeyDown(EKeys::LeftMouseButton))
        { State.Failure = TEXT("canonical single LeftMouseButton->UseLeft mapping and released button required"); return false; }
        State.Record(TEXT("actual_six_part_BOARD_mechanism_and_mapping_ready"));
        if (State.bUnmoorProbe)
        {
            int32 MoorMappings = 0;
            for (const auto& Mapping : Explorer->InputConfig->Context(EJourneyContext::DesktopFlight)->GetMappings())
                if (Mapping.Key == EKeys::M && Mapping.Action == Explorer->InputConfig->Action(EJourneyAction::MoorToggle)) ++MoorMappings;
            if (MoorMappings != 1 || PC->IsInputKeyDown(EKeys::M))
            { State.Failure = TEXT("one canonical released desktop M mooring mapping required"); return false; }
        }
    }
    if (FVector::Dist(Explorer->GetActorLocation(), Aircraft->ApproachWorld(Explorer->GetCapsuleComponent()->GetScaledCapsuleHalfHeight())) > Explorer->ApproachReachCm
        || FVector::Dist(Start->GetActorLocation(), Aircraft->ApproachWorld(Explorer->GetCapsuleComponent()->GetScaledCapsuleHalfHeight())) > Explorer->ApproachReachCm)
    { State.Failure = TEXT("dedicated fixture start must be near the authored approach; no teleport or production shore shortcut is permitted"); return false; }
    TArray<UMotionControllerComponent*> Hands; Explorer->GetComponents(Hands);
    TArray<UCameraComponent*> Cameras; Explorer->GetComponents(Cameras);
    if (Hands.Num() != 4 || Cameras.Num() != 1 || Cameras[0] != Explorer->HMD || !Explorer->VROrigin || !Explorer->SeatFollow
        || !Explorer->PromptLayer || Explorer->PromptLayer->GetAttachParent() != Explorer->HMD
        || !Cast<AJourneyPromptHUD>(PC->GetHUD()))
    { State.Failure = TEXT("native prompt HUD/layer and one persistent HMD/Grip/Aim rig required"); return false; }
    State.Rig = {Explorer->VROrigin.Get(), Explorer->HMD.Get(), Explorer->LeftGrip.Get(), Explorer->RightGrip.Get(), Explorer->LeftAim.Get(), Explorer->RightAim.Get()};
    if (Explorer->GetJourneyState() != EExplorerState::Suspended || !ContextsMatch(Explorer, false, false)
        || !Explorer->PromptLayer->IsDesktopPrompt() || !PromptsRemainDisabled(Explorer)
        || PC->PlayerCameraManager->FadeAmount < 0.99f)
    { State.Failure = TEXT("fresh client must start suspended with full fade, disabled prompts and UI input contexts"); return false; }
    int32 FMappings = 0;
    for (const FEnhancedActionKeyMapping& Mapping : Explorer->InputConfig->Context(EJourneyContext::VRGlobal)->GetMappings())
        if (Mapping.Key == EKeys::F && Mapping.Action == Explorer->InputConfig->Action(EJourneyAction::UseRight)) ++FMappings;
    if (FMappings != 1 || PC->IsInputKeyDown(EKeys::F) || PC->IsInputKeyDown(EKeys::S))
    { State.Failure = TEXT("canonical single F->UseRight mapping and initially released F/S keys required"); return false; }
    const auto Step = Aircraft->FlightModel->GetCompletedPhysicsStep();
    State.InitialGeneration = Step.BodyGeneration;
    if (!State.InitialGeneration || !Aircraft->FlightModel->GetTelemetry().bCompletedPhysicsValid)
    { State.Failure = TEXT("fixture has no valid completed aircraft physics publication"); return false; }
    State.Record(TEXT("authored_fixture_and_disabled_prompt_logic_ready; pixels_unverified"));
    return true;
}
}

DEFINE_LATENT_AUTOMATION_COMMAND_TWO_PARAMETER(FRunJourneyClientBoarding, FAutomationTestBase*, Test, TSharedRef<FBoardingProbe>, State);
bool FRunJourneyClientBoarding::Update()
{
    const double Now = FPlatformTime::Seconds();
    auto Fail = [&](const FString& Reason) { State->Failure = Reason; return State->Finish(Test, false); };
    if (Now - State->StartWall > (State->bTaxiProbe ? 150.0 : State->bGangwayProbe ? 60.0 : 45.0)) return Fail(TEXT("bounded client journey watchdog expired"));
    if (State->Phase == EBoardingProbe::Prerequisites)
    {
        UWorld* World = JourneyClientWorld();
        if (!World || !World->HasBegunPlay() || !HasRealClientFocus(World))
        {
            State->FocusReadySince = -1;
            if (Now - State->StartWall > 20.0) return Fail(TEXT("PREREQUISITE: rendered standalone fixture window must actually be foreground and focused; this test never synthesizes focus"));
            return false;
        }
        if (State->FocusReadySince < 0) State->FocusReadySince = Now;
        if (Now - State->FocusReadySince < 0.75) return false; // Permit the real stable-view/release guards to settle.
        State->World = World;
        if (!InitializeProbe(*State)) return State->Finish(Test, false);
        // !IsInputKeyDown also holds for an absent key state. Establish a real
        // public release event before asking the runtime's raw-release barrier
        // to accept a new press; never write KeyState or bypass the action route.
        State->Key(EKeys::F, false);
        State->Key(EKeys::PageUp, false); State->Key(EKeys::PageDown, false);
        if (State->bGangwayProbe) State->Key(EKeys::LeftMouseButton, false);
        if (State->bUnmoorProbe) State->Key(EKeys::M, false);
        if (State->bTaxiProbe)
            for (const FKey& Value : {EKeys::I,EKeys::Up,EKeys::Down,EKeys::Q,EKeys::E}) State->Key(Value,false);
        State->InitialReleaseFrame = GFrameCounter;
        State->InitialViewAnchor = State->Explorer->HMD->GetRelativeTransform();
        State->InitialStableWall = Now;
        State->InitialStableWorld = World->GetTimeSeconds();
        State->Advance(EBoardingProbe::InitialRelease, TEXT("initial_F_release_wait_for_processed_raw_release_and_stable_view"));
        return false;
    }
    auto* World = State->World.Get(); auto* Explorer = State->Explorer.Get();
    auto* Aircraft = State->Aircraft.Get(); auto* PC = State->Controller.Get();
    const bool bFocusProbe = State->bGangwayProbe && (State->Phase == EBoardingProbe::FocusLossRequested || State->Phase == EBoardingProbe::FocusStopped);
    if (!World || World->IsPaused() || !Explorer || !Aircraft || !PC || PC->GetPawn() != Explorer || (!bFocusProbe && !HasRealClientFocus(World)))
        return Fail(TEXT("world/pawn ownership or actual client focus lost; no retry or focus override"));
    if (!PromptsRemainDisabled(Explorer))
        return Fail(TEXT("journey prompt text, layer visibility or texture returned during the mapped-input journey"));
    const auto* Water = World->GetSubsystem<UWaterSurfaceSubsystem>();
    const auto* Flat = Water ? Cast<UFlatWaterProvider>(Water->GetActiveProviderObject()) : nullptr;
    if (!Flat || Flat->SeaLevelCm != 0.0f)
        return Fail(TEXT("fixture active flat water provider or sea level changed"));
    const TArray<USceneComponent*> CurrentRig = {Explorer->VROrigin, Explorer->HMD, Explorer->LeftGrip, Explorer->RightGrip, Explorer->LeftAim, Explorer->RightAim};
    for (int32 I = 0; I < CurrentRig.Num(); ++I)
        if (!State->Rig[I].IsValid() || State->Rig[I].Get() != CurrentRig[I]) return Fail(TEXT("persistent rig identity changed"));
    const auto Step = Aircraft->FlightModel->GetCompletedPhysicsStep();
    const auto& Telemetry = Aircraft->FlightModel->GetTelemetry();
    if (!Telemetry.bCompletedPhysicsValid || Step.BodyGeneration != State->InitialGeneration || Step.Faults
        || !Step.bPostIntegrateObserved || !Step.bSceneCompletionObserved
        || Step.ObservedLatestCompletedSequence != Step.CallbackSequence || !Step.CallbackSequence)
        return Fail(TEXT("fixture physics publication lost/recreated/faulted"));
    const double Completed = Step.SimulationTimeSeconds + Step.DeltaSeconds;
    if (!FMath::IsFinite(Completed) || Step.CallbackSequence < State->LastSequence)
        return Fail(TEXT("fixture completed physics clock/sequence regressed"));
    if (Step.CallbackSequence != State->LastSequence)
    {
        if (Completed <= State->LastCompleted) return Fail(TEXT("new fixture callback did not advance completed solver time"));
        State->LastSequence = Step.CallbackSequence; State->LastCompleted = Completed; State->LastFreshWall = Now;
    }
    else if (!bFocusProbe && Now - State->LastFreshWall > 0.5) return Fail(TEXT("fixture stopped publishing fresh completed physics"));
    // Minimized client throttling is not a flight-clock/performance proof. The
    // focus phase still checks monotonic available publications and real actor ticks.
    const bool bTaxiPhase = State->IsTaxiPhase();
    const bool bUnmoorPhase = State->bUnmoorProbe && (State->Phase == EBoardingProbe::UnmoorHeld || State->Phase == EBoardingProbe::UnmoorReleased);
    const bool bMoored = Aircraft->DockFixture->ConstraintInstance.IsValidConstraintInstance() && !Aircraft->DockFixture->IsBroken();
    if ((!bTaxiPhase && (Aircraft->InputRouter->IsEngineRunning() || FMath::Abs(Aircraft->InputRouter->GetThrottle()) > 0.001f))
        || (!bUnmoorPhase && !bTaxiPhase && !bMoored) || (bTaxiPhase && bMoored))
        return Fail(TEXT("probe must remain engine-off, zero throttle and moored until the explicit unmoor phase"));
    if (bUnmoorPhase && (FMath::Abs(Aircraft->InputRouter->GetPitch()) > 0.001f
        || FMath::Abs(Aircraft->InputRouter->GetRoll()) > 0.001f || FMath::Abs(Aircraft->InputRouter->GetYaw()) > 0.001f
        || FMath::Abs(Aircraft->InputRouter->GetPitchTrimRate()) > 0.001f))
        return Fail(TEXT("unmoor must preserve neutral flight axes and trim rate"));
    const auto Journey = Explorer->GetJourneyState();
    const double Since = Now - State->PhaseWall;
    switch (State->Phase)
    {
    case EBoardingProbe::InitialRelease:
    {
        if (Journey != EExplorerState::Suspended || !ContextsMatch(Explorer, false, false))
            return Fail(TEXT("initial F release must not resume or change contexts"));
        const FTransform Head = Explorer->HMD->GetRelativeTransform();
        if (!SeaplaneSeatMath::IsRigid(Head)) return Fail(TEXT("initial released view is not a finite rigid pose"));
        if (FVector::Dist(Head.GetLocation(), State->InitialViewAnchor.GetLocation()) > 2.0f
            || FMath::RadiansToDegrees(Head.GetRotation().AngularDistance(State->InitialViewAnchor.GetRotation())) > 2.0f)
        {
            State->InitialViewAnchor = Head;
            State->InitialStableWall = Now;
            State->InitialStableWorld = World->GetTimeSeconds();
            State->Record(TEXT("initial_view_motion_restarts_observed_stability_interval"));
        }
        if (Since > 5.0)
        {
            State->Record(TEXT("initial_release_timeout_with_raw_mapping_and_observed_stability_evidence"));
            return Fail(TEXT("initial public F release did not yield a stable released mapping"));
        }
        if (GFrameCounter <= State->InitialReleaseFrame || Now - State->InitialStableWall < 0.75
            || World->GetTimeSeconds() - State->InitialStableWorld < 0.75) break;
        const FKeyState* ReleasedF = PC->PlayerInput->GetKeyState(EKeys::F);
        if (!ReleasedF || ReleasedF->bWasJustFlushed || ReleasedF->bDown || ReleasedF->RawValue.ContainsNaN()
            || ReleasedF->RawValue.Size() > Explorer->GripReleaseThreshold
            || !Explorer->InputConfig->AreBoundKeysReleased(PC->PlayerInput, EJourneyAction::UseRight, Explorer->GripReleaseThreshold))
            break;
        if (State->bGangwayProbe && !Explorer->InputConfig->AreBoundKeysReleased(
            PC->PlayerInput, EJourneyAction::UseLeft, Explorer->GripReleaseThreshold)) break;
        State->Record(TEXT("initial_raw_release_and_observed_stability_verified_before_new_press"));
        State->Key(EKeys::F, true);
        State->Advance(EBoardingProbe::ResumeHeld, TEXT("resume_press_hold"));
        break;
    }
    case EBoardingProbe::ResumeHeld:
        if (Journey != EExplorerState::Suspended && Journey != EExplorerState::OnFoot && Journey != EExplorerState::Approaching)
            return Fail(TEXT("held resume F chained into boarding without a new press"));
        if (Since >= 1.0)
        {
            // Capture each unchanged acceptance predicate before Finish releases F.
            // A resumed state alone does not prove restored movement or contexts.
            const bool bApproaching = Journey == EExplorerState::Approaching;
            const bool bContexts = ContextsMatch(Explorer, true, false);
            const bool bGround = Explorer->GetCharacterMovement()->IsMovingOnGround();
            const bool bFDown = PC->IsInputKeyDown(EKeys::F);
            State->Record(TEXT("resume_held_acceptance_predicates_before_cleanup"));
            const auto Row = State->Events.Last()->AsObject();
            Row->SetBoolField(TEXT("resume_requires_approaching"), bApproaching);
            Row->SetBoolField(TEXT("resume_requires_foot_contexts"), bContexts);
            Row->SetBoolField(TEXT("resume_requires_grounded"), bGround);
            Row->SetBoolField(TEXT("resume_requires_F_down"), bFDown);
            if (!bApproaching) return Fail(TEXT("mapped F resume did not reach Approaching"));
            if (!bContexts) return Fail(TEXT("mapped F resumed but actual on-foot context membership/priority differs"));
            if (!bGround) return Fail(TEXT("mapped F resumed but CharacterMovement is not moving on ground"));
            if (!bFDown) return Fail(TEXT("mapped F resumed but the held raw F is not down"));
            State->Key(EKeys::F, false); State->Advance(EBoardingProbe::ResumeReleased, TEXT("resume_release"));
        }
        break;
    case EBoardingProbe::ResumeReleased:
        if (Journey != EExplorerState::Approaching) return Fail(TEXT("approach lost while waiting for F release"));
        if (Since >= 0.7)
        {
            if (PC->IsInputKeyDown(EKeys::F)) return Fail(TEXT("F release was not processed"));
            State->Key(EKeys::F, true); State->Advance(EBoardingProbe::BoardHeld, TEXT("board_new_press_hold"));
        }
        break;
    case EBoardingProbe::BoardHeld:
        if (Journey == EExplorerState::Seated) return Fail(TEXT("held boarding F auto-confirmed the seated calibration"));
        if (Since >= 1.0)
        {
            if (Journey != EExplorerState::SeatedCalibrating || !ContextsMatch(Explorer, false, false)
                || !PC->IsInputKeyDown(EKeys::F)
                || !PromptsRemainDisabled(Explorer)
                || PC->PlayerCameraManager->FadeAmount < 0.99f
                || Explorer->GetCapsuleComponent()->GetCollisionEnabled() != ECollisionEnabled::NoCollision
                || Explorer->GetCharacterMovement()->IsComponentTickEnabled())
                return Fail(TEXT("mapped boarding did not reach faded calibration with disabled foot capsule/movement and disabled prompts"));
            State->Key(EKeys::F, false); State->Advance(EBoardingProbe::BoardReleased, TEXT("calibration_requires_release"));
        }
        break;
    case EBoardingProbe::BoardReleased:
        if (Journey != EExplorerState::SeatedCalibrating) return Fail(TEXT("seat calibration advanced without a new confirm press"));
        if (Since >= 0.7)
        {
            if (PC->IsInputKeyDown(EKeys::F)) return Fail(TEXT("calibration F release was not processed"));
            State->Key(EKeys::F, true); State->Advance(EBoardingProbe::ConfirmHeld, TEXT("seat_confirm_new_press"));
        }
        break;
    case EBoardingProbe::ConfirmHeld:
        if (Since >= 0.5)
        {
            if (Journey != EExplorerState::Seated) return Fail(TEXT("fresh mapped F did not confirm seated calibration"));
            State->Key(EKeys::F, false); State->Advance(EBoardingProbe::ConfirmReleased, TEXT("seat_confirm_release"));
        }
        break;
    case EBoardingProbe::ConfirmReleased:
        if (Journey != EExplorerState::Seated) return Fail(TEXT("seat ownership/state lost after calibration"));
        if (Since >= 0.8)
        {
            if (!ContextsMatch(Explorer, false, true) || !Telemetry.bControlsReady || PC->PlayerCameraManager->FadeAmount > 0.01f)
                return Fail(TEXT("seated contexts, completed neutral reset or fade release not ready"));
            const FVector Adjust(FMath::Clamp(Explorer->SeatAdjustmentCm.X, -15.0, 15.0),
                FMath::Clamp(Explorer->SeatAdjustmentCm.Y, -10.0, 10.0), FMath::Clamp(Explorer->SeatAdjustmentCm.Z, -15.0, 15.0));
            const FTransform Body = Aircraft->GetCompletedPhysicsWorld();
            const FVector ExpectedEye = Body.TransformPosition(Aircraft->SeatEyeInPhysics.GetLocation() + Adjust);
            const FQuat ExpectedRotation = Body.GetRotation() * Aircraft->SeatEyeInPhysics.GetRotation();
            if (FVector::Dist(ExpectedEye, Explorer->HMD->GetComponentLocation()) > 1.0f
                || FMath::RadiansToDegrees(ExpectedRotation.AngularDistance(Explorer->HMD->GetComponentQuat())) > 0.5f
                || Explorer->GetAttachParentActor())
                return Fail(TEXT("actual unparented persistent camera differs from reviewed completed seat eye by more than1cm/0.5deg"));
            State->SeatedEpoch = Step.Epoch;
            State->Key(EKeys::S, true); State->Advance(EBoardingProbe::PitchHeld, TEXT("mapped_seated_S_pitch_probe_engine_off"));
        }
        break;
    case EBoardingProbe::PitchHeld:
        if (Journey != EExplorerState::Seated || Step.Epoch != State->SeatedEpoch) return Fail(TEXT("seated control epoch changed"));
        if (Since >= 0.25)
        {
            if (Aircraft->InputRouter->GetPitch() < 0.5f) return Fail(TEXT("mapped seated S did not reach sole aircraft control router"));
            State->Key(EKeys::S, false); State->Advance(EBoardingProbe::PitchReleased, TEXT("mapped_pitch_release"));
        }
        break;
    case EBoardingProbe::PitchReleased:
        if (Since >= 0.25)
        {
            if (Journey != EExplorerState::Seated || Step.Epoch != State->SeatedEpoch
                || FMath::Abs(Aircraft->InputRouter->GetPitch()) > 0.001f || PC->IsInputKeyDown(EKeys::S))
                return Fail(TEXT("mapped seated pitch did not return to neutral on key release"));
            if (!State->bGangwayProbe)
            {
                State->Record(TEXT("mapped_boarding_calibration_and_neutral_control_release_passed"));
                State->TrimAtPhase = Telemetry.PitchTrim;
                State->Key(EKeys::PageUp, true);
                State->Advance(EBoardingProbe::TrimUpHeld, TEXT("mapped_trim_up_hold"));
                break;
            }
            FString Reason;
            if (!State->Gangway.IsValid() || !State->Gangway->IsBoardPoseReady(Reason) || !Explorer->IsGangwayOperatorReady())
                return Fail(TEXT("actual gangway/operator not ready after mapped boarding: ") + Reason);
            State->SavedGangwayPoses = State->ReadGangwayPoses();
            if (State->bUnmoorProbe)
            {
                State->Key(EKeys::LeftMouseButton, true);
                State->Advance(EBoardingProbe::FullStow, TEXT("fresh_mapped_full_stow_press"));
                break;
            }
            auto* Obstacle = World->SpawnActor<AActor>();
            if (!Obstacle) return Fail(TEXT("could not create owned gangway obstruction control"));
            State->OwnedObstacle = Obstacle;
            auto* Box = NewObject<UBoxComponent>(Obstacle, TEXT("GangwayObstructionControl"));
            Obstacle->SetRootComponent(Box); Obstacle->AddInstanceComponent(Box);
            Box->SetBoxExtent(FVector(12, 12, 12)); Box->SetMobility(EComponentMobility::Movable);
            Box->SetCollisionEnabled(ECollisionEnabled::QueryOnly); Box->SetCollisionObjectType(ECC_WorldDynamic);
            Box->SetCollisionResponseToAllChannels(ECR_Block); Box->SetGenerateOverlapEvents(false);
            Box->SetSimulatePhysics(false); Box->SetHiddenInGame(true);
            const auto* Crossarm = State->Gangway->CrossarmRender.Get();
            const FVector Position = Crossarm->GetComponentTransform().TransformPosition(Crossarm->GetStaticMesh()->GetBoundingBox().GetCenter());
            Obstacle->SetActorLocation(Position); Box->RegisterComponent();
            if (!Box->IsPhysicsStateCreated() || !Box->BodyInstance.IsValidBodyInstance())
                return Fail(TEXT("owned obstruction lacks actual query collision"));
            State->ObstaclePath = Box->GetPathName();
            State->ObstructionMessageSequence = Explorer->GetJourneyMessageSequence();
            State->Key(EKeys::LeftMouseButton, true);
            State->Advance(EBoardingProbe::ObstructionHeld, TEXT("actual_query_obstruction_inserted_raise_press"));
        }
        break;
    case EBoardingProbe::FullStow:
    {
        if (Journey != EExplorerState::Seated || !State->Gangway.IsValid()) return Fail(TEXT("full stow lost seat/mechanism"));
        const auto GangwayState = State->Gangway->GetGangwayState();
        if (GangwayState == ESeaplaneGangwayState::Fault || GangwayState == ESeaplaneGangwayState::Blocked)
            return Fail(TEXT("full stow stopped: ") + State->Gangway->GetGangwayMessage());
        if (Since > 7.0) return Fail(TEXT("full stow did not complete within seven seconds"));
        if (GangwayState != ESeaplaneGangwayState::Stowed) break;
        FString Reason;
        if (!State->Gangway->IsStowedAndClear(Reason)) return Fail(TEXT("actual STOW is not clear: ") + Reason);
        const auto Poses = State->ReadGangwayPoses();
        if (Poses.Num() != 10 || State->SavedGangwayPoses.Num() != 10) return Fail(TEXT("full STOW lost actual scene/native poses"));
        for (int32 I = 0; I < Poses.Num(); ++I)
            if (!SeaplaneSeatMath::IsRigid(Poses[I])
                || FMath::Abs(Poses[I].GetRotation().GetNormalized().AngularDistance(State->SavedGangwayPoses[I].GetRotation().GetNormalized()) - UE_HALF_PI) > 1e-4
                || FVector::Dist(Poses[I].GetLocation(), Poses[0].GetLocation()) > 0.02
                || Poses[I].GetRotation().GetNormalized().AngularDistance(Poses[0].GetRotation().GetNormalized()) > 1e-4)
                return Fail(TEXT("full STOW requires all six scene/four native bodies at the actual ninety-degree pose"));
        State->SavedGangwayPoses = Poses;
        State->Advance(EBoardingProbe::StowHeld, TEXT("actual_ninety_degree_STOW_all_ten_poses_clear_and_moored"));
        break;
    }
    case EBoardingProbe::StowHeld:
        if (Journey != EExplorerState::Seated || State->Gangway->GetGangwayState() != ESeaplaneGangwayState::Stowed
            || !State->GangwayPosesMatch() || !PC->IsInputKeyDown(EKeys::LeftMouseButton))
            return Fail(TEXT("held raise retriggered or changed stowed poses"));
        if (Since >= 0.5)
        {
            if (!Telemetry.bControlsReady || !Explorer->InputConfig->AreBoundKeysReleased(PC->PlayerInput, EJourneyAction::MoorToggle, Explorer->GripReleaseThreshold))
                return Fail(TEXT("completed controls and actual mapped moor release required before fresh M"));
            State->Key(EKeys::LeftMouseButton, false);
            State->PreReleaseEpoch = Step.Epoch;
            State->Key(EKeys::M, true);
            State->Advance(EBoardingProbe::UnmoorHeld, TEXT("fresh_mapped_M_release_press_after_full_STOW"));
        }
        break;
    case EBoardingProbe::UnmoorHeld:
    case EBoardingProbe::UnmoorReleased:
    {
        FString Reason;
        if (Journey != EExplorerState::Seated || !ContextsMatch(Explorer, false, true)
            || !State->Gangway->IsStowedAndClear(Reason) || !State->GangwayPosesMatch())
            return Fail(TEXT("unmoor lost seated contexts or actual stowed clear poses: ") + Reason);
        if (!bMoored && !State->bReleaseObserved)
        {
            State->bReleaseObserved = true; State->ReleaseSequence = Step.CallbackSequence;
            State->Record(TEXT("actual_fixture_constraint_released_observed"));
        }
        if (State->bReleaseObserved && bMoored) return Fail(TEXT("held or released M recaptured without a new press"));
        if (!State->bReleaseObserved && Since > 1.0) return Fail(TEXT("mapped M did not release the actual fixture constraint: ") + Explorer->GetLastJourneyMessage());
        if (State->bReleaseObserved && Step.CallbackSequence > State->ReleaseSequence)
        {
            ++State->ReleasedCompletedFrames; State->ReleaseSequence = Step.CallbackSequence;
        }
        if (State->Phase == EBoardingProbe::UnmoorHeld && Since >= 0.8 && State->bReleaseObserved)
        {
            if (!PC->IsInputKeyDown(EKeys::M) || !Telemetry.bControlsReady || Step.Epoch <= State->PreReleaseEpoch
                || State->ReleasedCompletedFrames < 3 || FMath::Abs(Aircraft->InputRouter->GetPitch()) > 0.001f)
                return Fail(TEXT("released fixture lacks held M, advancing solver and acknowledged neutral reset"));
            State->Record(TEXT("held_M_no_recapture_new_epoch_completed_neutral_reset"));
            State->Key(EKeys::M, false);
            State->Advance(EBoardingProbe::UnmoorReleased, TEXT("mapped_M_release_after_observed_unmoor"));
        }
        else if (State->Phase == EBoardingProbe::UnmoorReleased && Since >= 0.5)
        {
            if (PC->IsInputKeyDown(EKeys::M) || !Telemetry.bControlsReady || Step.Epoch <= State->PreReleaseEpoch
                || !Aircraft->PhysicsBody->IsSimulatingPhysics() || State->ReleasedCompletedFrames < 6)
                return Fail(TEXT("released M failed to preserve free simulating body and completed neutral controls"));
            State->Record(TEXT("PASS_full_STOW_mapped_fixture_unmoor_hold_release_and_neutral_physics"));
            if (State->bTaxiProbe)
            {
                if (!State->BeginTaxi()) return Fail(State->Failure);
                State->Key(EKeys::I,true);
                State->Advance(EBoardingProbe::TaxiEngineHeld,TEXT("mapped_I_engine_start_after_unmoor"));
                break;
            }
            return State->Finish(Test, true);
        }
        break;
    }
    case EBoardingProbe::TaxiEngineHeld:
        if (Journey!=EExplorerState::Seated || !ContextsMatch(Explorer,false,true)) return Fail(TEXT("taxi engine start lost seated owner"));
        if (Since>=0.3)
        {
            if (!Aircraft->InputRouter->IsEngineRunning() || Aircraft->InputRouter->GetThrottle()!=0)
                return Fail(TEXT("mapped I did not start the engine at retained idle throttle"));
            State->Key(EKeys::I,false);
            State->Advance(EBoardingProbe::TaxiRunning,TEXT("actual_engine_running_mapped_throttle_and_rudder_taxi_begin"));
        }
        break;
    case EBoardingProbe::TaxiRunning:
    case EBoardingProbe::TaxiStopping:
    case EBoardingProbe::TaxiIdle:
    {
        FString Reason;
        if (Journey!=EExplorerState::Seated || !ContextsMatch(Explorer,false,true)
            || !State->Gangway->IsStowedAndClear(Reason) || !State->GangwayPosesMatch())
            return Fail(TEXT("powered taxi lost seated contexts or actual stationary STOW: ")+Reason);
        if (!State->ObserveTaxi()) return Fail(State->Failure);
        if (State->Phase==EBoardingProbe::TaxiRunning)
        {
            if (!Aircraft->InputRouter->IsEngineRunning()) return Fail(TEXT("engine stopped during mapped taxi"));
            const FVector P=Aircraft->GetCompletedPhysicsWorld().GetLocation();
            const FVector V=Aircraft->PhysicsBody->GetPhysicsLinearVelocity();
            const double YawRate=Aircraft->PhysicsBody->GetPhysicsAngularVelocityInDegrees().Z;
            if (State->TaxiProgress >= State->TaxiDistances.Last()-1500
                && FMath::Abs(P.X)<75 && V.Size()<240 && V.Y>80
                && FMath::Abs(V.X)<5 && FMath::Abs(YawRate)<0.7
                && FMath::Abs(FRotator::NormalizeAxis(Telemetry.HeadingDeg-90))<2)
            {
                State->TaxiKey(EKeys::Up,false,State->bUpHeld);
                State->Key(EKeys::I,true);
                State->Advance(EBoardingProbe::TaxiStopping,TEXT("runway_aligned_route_reached_mapped_engine_stop"));
            }
        }
        else if (State->Phase==EBoardingProbe::TaxiStopping)
        {
            if (Since>=0.3 && State->bIHeld) State->Key(EKeys::I,false);
            if (Since>=0.6 && Aircraft->InputRouter->IsEngineRunning()) return Fail(TEXT("mapped I failed to stop taxi engine"));
            const FVector P=Aircraft->GetCompletedPhysicsWorld().GetLocation();
            if (Since>=0.6 && Aircraft->PhysicsBody->GetPhysicsLinearVelocity().Size()<50
                && Aircraft->InputRouter->GetThrottle()<=0.001f && !State->bDownHeld && !State->bQHeld && !State->bEHeld)
            {
                if (FMath::Abs(P.X)>200 || P.Y<-8500 || P.Y>-3000
                    || FMath::Abs(FRotator::NormalizeAxis(Telemetry.HeadingDeg-90))>5)
                    return Fail(TEXT("taxi stopped outside the centreline/heading staging window"));
                State->TaxiIdleSince=Completed;
                State->Advance(EBoardingProbe::TaxiIdle,TEXT("actual_engine_off_zero_throttle_runway_water_stop"));
            }
        }
        else
        {
            if (Aircraft->InputRouter->IsEngineRunning() || Aircraft->InputRouter->GetThrottle()>0.001f
                || Aircraft->InputRouter->GetYaw()!=0 || Aircraft->PhysicsBody->GetPhysicsLinearVelocity().Size()>50)
                return Fail(TEXT("runway idle failed to retain stopped neutral controls"));
            if (Completed-State->TaxiIdleSince>=2)
            {
                if (State->TaxiProgress<10000 || State->TaxiSamples.Num()<100 || State->TaxiMaxSpeed<1)
                    return Fail(TEXT("taxi has insufficient actual travel, speed or completed samples"));
                State->Record(TEXT("PASS_mapped_powered_taxi_berth_turn_runway_alignment_engine_off_water_stop"));
                return State->Finish(Test,true);
            }
        }
        break;
    }
    case EBoardingProbe::TrimUpHeld:
        if (Since >= 0.6)
        {
            if (Journey != EExplorerState::Seated || Aircraft->InputRouter->GetPitchTrimRate()!=1
                || Telemetry.PitchTrim<State->TrimAtPhase+0.005f || FMath::Abs(Telemetry.EffectivePitch-Telemetry.PitchTrim)>1e-5)
                return Fail(TEXT("mapped PageUp did not change the solver elevator bias"));
            State->Key(EKeys::PageDown,true); State->bTrimSampled=false;
            State->Advance(EBoardingProbe::TrimBothHeld,TEXT("both_mapped_trim_buttons_held"));
        }
        break;
    case EBoardingProbe::TrimBothHeld:
        if (Since>=0.15 && !State->bTrimSampled)
        { State->TrimAtPhase=Telemetry.PitchTrim; State->bTrimSampled=true; }
        if (Since>=0.4)
        {
            if (Aircraft->InputRouter->GetPitchTrimRate()!=0 || FMath::Abs(Telemetry.PitchTrim-State->TrimAtPhase)>1e-6)
                return Fail(TEXT("opposing mapped trim buttons did not cancel and hold trim"));
            State->Key(EKeys::PageUp,false);
            State->Advance(EBoardingProbe::TrimDownHeld,TEXT("mapped_trim_down_hold"));
        }
        break;
    case EBoardingProbe::TrimDownHeld:
        if (Since>=0.6)
        {
            if (Aircraft->InputRouter->GetPitchTrimRate()!=-1 || Telemetry.PitchTrim>State->TrimAtPhase-0.005f)
                return Fail(TEXT("mapped PageDown did not decrease solver trim"));
            State->Key(EKeys::PageDown,false); State->bTrimSampled=false;
            State->Advance(EBoardingProbe::TrimReleased,TEXT("mapped_trim_release"));
        }
        break;
    case EBoardingProbe::TrimReleased:
    case EBoardingProbe::TrimFinalRelease:
        if (Since>=0.15 && !State->bTrimSampled)
        { State->TrimAtPhase=Telemetry.PitchTrim; State->bTrimSampled=true; }
        if (Since>=0.4)
        {
            if (Aircraft->InputRouter->GetPitchTrimRate()!=0 || FMath::Abs(Telemetry.PitchTrim-State->TrimAtPhase)>1e-6)
                return Fail(TEXT("released mapped trim drifted"));
            if (State->Phase==EBoardingProbe::TrimFinalRelease)
            {
                State->Record(TEXT("PASS_mapped_boarding_trim_both_directions_cancel_hold_context_reset_and_rearm"));
                return State->Finish(Test,true);
            }
            State->Key(EKeys::PageUp,true); State->Key(EKeys::Escape,true); State->bTrimSampled=false;
            State->Advance(EBoardingProbe::TrimMenuHeld,TEXT("mapped_menu_with_trim_held"));
        }
        break;
    case EBoardingProbe::TrimMenuHeld:
        if (Since>=0.2 && !State->bTrimSampled)
        { State->TrimAtPhase=Telemetry.PitchTrim; State->bTrimSampled=true; State->Key(EKeys::Escape,false); }
        if (Since>=0.85)
        {
            if (Journey!=EExplorerState::Suspended || Aircraft->InputRouter->GetPitchTrimRate()!=0
                || FMath::Abs(Telemetry.PitchTrim-State->TrimAtPhase)>1e-6 || !PC->IsInputKeyDown(EKeys::PageUp))
                return Fail(TEXT("menu did not stop held trim and preserve setting"));
            State->Key(EKeys::F,true);
            State->Advance(EBoardingProbe::TrimResumeHeld,TEXT("mapped_resume_with_trim_still_physically_held"));
        }
        break;
    case EBoardingProbe::TrimResumeHeld:
        if (Since>=0.3)
        {
            State->Key(EKeys::F,false);
            State->Advance(EBoardingProbe::TrimResumeReleased,TEXT("resume_confirm_released_trim_still_held"));
        }
        break;
    case EBoardingProbe::TrimResumeReleased:
        if (Since>=0.4)
        {
            if (Journey!=EExplorerState::Seated || Aircraft->InputRouter->GetPitchTrimRate()!=0
                || FMath::Abs(Telemetry.PitchTrim-State->TrimAtPhase)>1e-6 || !PC->IsInputKeyDown(EKeys::PageUp))
                return Fail(TEXT("held trim bypassed the resume release barrier or resume failed"));
            State->Key(EKeys::PageUp,false);
            State->Advance(EBoardingProbe::TrimFreshRelease,TEXT("actual_mapped_trim_key_release_after_resume"));
        }
        break;
    case EBoardingProbe::TrimFreshRelease:
        if (Since>=0.6)
        {
            State->Key(EKeys::PageUp,true);
            State->Advance(EBoardingProbe::TrimRepress,TEXT("new_mapped_trim_press_after_release"));
        }
        break;
    case EBoardingProbe::TrimRepress:
        if (Since>=0.6)
        {
            if (Aircraft->InputRouter->GetPitchTrimRate()!=1 || Telemetry.PitchTrim<State->TrimAtPhase+0.005f)
                return Fail(TEXT("new trim press did not rearm after actual key release"));
            State->Key(EKeys::PageUp,false); State->bTrimSampled=false;
            State->Advance(EBoardingProbe::TrimFinalRelease,TEXT("final_trim_release"));
        }
        break;
    case EBoardingProbe::ObstructionHeld:
        if (Journey != EExplorerState::Seated || !State->Gangway.IsValid()
            || State->Gangway->GetGangwayState() != ESeaplaneGangwayState::Board || !State->GangwayPosesMatch())
            return Fail(TEXT("obstructed raise changed state/pose or seat ownership"));
        if (Since >= 0.4)
        {
            if (Explorer->GetJourneyMessageSequence() <= State->ObstructionMessageSequence
                || !Explorer->GetLastJourneyMessage().Contains(State->ObstaclePath))
                return Fail(TEXT("mapped raise did not report the actual inserted obstruction; no no-op pass"));
            State->Key(EKeys::LeftMouseButton, false);
            State->OwnedObstacle->Destroy(); State->OwnedObstacle.Reset();
            State->Advance(EBoardingProbe::ObstructionReleased, TEXT("obstruction_refusal_verified_owned_control_removed"));
        }
        break;
    case EBoardingProbe::ObstructionReleased:
        if (Journey != EExplorerState::Seated || !State->GangwayPosesMatch()) return Fail(TEXT("gangway moved without a new raise press"));
        if (Since >= 0.6)
        {
            if (PC->IsInputKeyDown(EKeys::LeftMouseButton)) return Fail(TEXT("UseLeft release not processed"));
            State->Key(EKeys::LeftMouseButton, true);
            State->Advance(EBoardingProbe::Raising, TEXT("fresh_mapped_raise_press_after_clearance"));
        }
        break;
    case EBoardingProbe::Raising:
        if (Journey != EExplorerState::Seated || !State->Gangway.IsValid()) return Fail(TEXT("seat/mechanism lost before focus probe"));
        if (Since >= 0.5)
        {
            if (State->Gangway->GetGangwayState() != ESeaplaneGangwayState::MovingToStow || State->GangwayPosesMatch())
                return Fail(TEXT("fresh mapped raise did not physically move the clear gangway"));
            const auto Poses = State->ReadGangwayPoses();
            if (Poses.Num() != 10) return Fail(TEXT("moving gangway lost a scene/native collision pose"));
            // Every part must rotate and all four real collision bodies must agree;
            // changing only a render component cannot satisfy the positive control.
            for (int32 I = 0; I < Poses.Num(); ++I)
                if (Poses[I].GetRotation().GetNormalized().AngularDistance(State->SavedGangwayPoses[I].GetRotation().GetNormalized()) < 0.01
                    || FVector::Dist(Poses[I].GetLocation(), Poses[0].GetLocation()) > 0.02
                    || Poses[I].GetRotation().GetNormalized().AngularDistance(Poses[0].GetRotation().GetNormalized()) > 1e-4
                    || !Poses[I].GetScale3D().Equals(FVector::OneVector, 1e-6))
                    return Fail(TEXT("not all six parts/four native bodies followed the physical raise"));
            auto Window = World->GetGameViewport()->GetWindow();
            if (!Window.IsValid()) return Fail(TEXT("actual standalone window unavailable for own-window focus control"));
            State->Key(EKeys::LeftMouseButton, false);
            State->Advance(EBoardingProbe::FocusLossRequested, TEXT("actual_own_window_minimize_requested_no_focus_forgery_or_restore"));
            Window->Minimize(); // Explicitly scoped to this test's own actual game window.
        }
        break;
    case EBoardingProbe::FocusLossRequested:
        if (Since > 5.0) return Fail(TEXT("actual window focus loss and stopped mechanism were not observed"));
        if (!HasRealClientFocus(World) && Journey == EExplorerState::Suspended && State->Gangway.IsValid()
            && State->Gangway->GetGangwayState() == ESeaplaneGangwayState::Blocked)
        {
            State->SavedGangwayPoses = State->ReadGangwayPoses();
            if (State->SavedGangwayPoses.Num() != 10) return Fail(TEXT("focus stop lost native/scene pose evidence"));
            State->LastStoppedFrame = GFrameCounter; State->StoppedFrameCount = 0;
            State->Advance(EBoardingProbe::FocusStopped, TEXT("actual_focus_loss_suspended_owner_stopped_mechanism_observed"));
        }
        break;
    case EBoardingProbe::FocusStopped:
        if (HasRealClientFocus(World) || Journey != EExplorerState::Suspended || !State->Gangway.IsValid()
            || State->Gangway->GetGangwayState() != ESeaplaneGangwayState::Blocked || !State->GangwayPosesMatch())
            return Fail(TEXT("six scene/four native poses or focus/stop state changed after actual focus loss"));
        if (GFrameCounter != State->LastStoppedFrame) { State->LastStoppedFrame = GFrameCounter; ++State->StoppedFrameCount; }
        if (Since >= 1.5 && State->StoppedFrameCount >= 3)
        {
            State->Record(TEXT("PASS_real_obstruction_refusal_raise_and_actual_focus_stop_moored; window_not_restored"));
            return State->Finish(Test, true);
        }
        break;
    default: return Fail(TEXT("invalid boarding probe phase"));
    }
    return false;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FJourneyClientBoardingTest, "SeaplaneVR.Journey.ClientBoarding",
    EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)
bool FJourneyClientBoardingTest::RunTest(const FString&)
{
    const auto State = MakeShared<FBoardingProbe>();
    FString RunId;
    if (!FParse::Param(FCommandLine::Get(), TEXT("flat")) || FParse::Param(FCommandLine::Get(), TEXT("NullRHI"))
        || !FParse::Value(FCommandLine::Get(), TEXT("SeaplaneJourneyFixtureMap="), State->ExpectedMap)
        || !State->ExpectedMap.StartsWith(TEXT("/Game/"))
        || !FParse::Value(FCommandLine::Get(), TEXT("SeaplaneJourneyRunId="), RunId) || !SafeRunId(RunId))
    { AddError(TEXT("requires explicit -flat rendered client, fixture package path and new safe journey run ID")); return false; }
    State->Directory = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("Automation/JourneyClientBoarding") / RunId);
    if (IFileManager::Get().DirectoryExists(*State->Directory) || !IFileManager::Get().MakeDirectory(*State->Directory, true))
    { AddError(TEXT("journey client needs a new writable evidence directory")); return false; }
    ADD_LATENT_AUTOMATION_COMMAND(FRunJourneyClientBoarding(this, State));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FJourneyClientGangwayTest, "SeaplaneVR.Journey.ClientGangway",
    EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)
bool FJourneyClientGangwayTest::RunTest(const FString&)
{
    const auto State = MakeShared<FBoardingProbe>(); State->bGangwayProbe = true;
    FString RunId;
    if (!FParse::Param(FCommandLine::Get(), TEXT("flat")) || FParse::Param(FCommandLine::Get(), TEXT("NullRHI"))
        || !FParse::Value(FCommandLine::Get(), TEXT("SeaplaneJourneyFixtureMap="), State->ExpectedMap)
        || !State->ExpectedMap.StartsWith(TEXT("/Game/"))
        || !FParse::Value(FCommandLine::Get(), TEXT("SeaplaneJourneyRunId="), RunId) || !SafeRunId(RunId))
    { AddError(TEXT("requires rendered -flat actual gangway fixture and fresh safe run ID; owns one minimization, never restores focus")); return false; }
    State->Directory = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("Automation/JourneyClientGangway") / RunId);
    if (IFileManager::Get().DirectoryExists(*State->Directory) || !IFileManager::Get().MakeDirectory(*State->Directory, true))
    { AddError(TEXT("gangway client needs a new writable evidence directory")); return false; }
    ADD_LATENT_AUTOMATION_COMMAND(FRunJourneyClientBoarding(this, State));
    return true;
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FJourneyClientUnmoorTest, "SeaplaneVR.Journey.ClientUnmoor",
    EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)
bool FJourneyClientUnmoorTest::RunTest(const FString&)
{
    const auto State = MakeShared<FBoardingProbe>(); State->bGangwayProbe = true; State->bUnmoorProbe = true;
    FString RunId;
    if (!FParse::Param(FCommandLine::Get(), TEXT("flat")) || FParse::Param(FCommandLine::Get(), TEXT("NullRHI"))
        || !FParse::Value(FCommandLine::Get(), TEXT("SeaplaneJourneyFixtureMap="), State->ExpectedMap)
        || !State->ExpectedMap.StartsWith(TEXT("/Game/"))
        || !FParse::Value(FCommandLine::Get(), TEXT("SeaplaneJourneyRunId="), RunId) || !SafeRunId(RunId))
    { AddError(TEXT("requires rendered -flat actual gangway fixture and fresh safe run ID; full STOW and fixed fixture release scope only")); return false; }
    State->Directory = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("Automation/JourneyClientUnmoor") / RunId);
    if (IFileManager::Get().DirectoryExists(*State->Directory) || !IFileManager::Get().MakeDirectory(*State->Directory, true))
    { AddError(TEXT("unmoor client needs a new writable evidence directory")); return false; }
    ADD_LATENT_AUTOMATION_COMMAND(FRunJourneyClientBoarding(this, State));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FJourneyClientTaxiTest, "SeaplaneVR.Journey.ClientTaxi",
    EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)
bool FJourneyClientTaxiTest::RunTest(const FString&)
{
    const auto State=MakeShared<FBoardingProbe>();
    State->bGangwayProbe=true; State->bUnmoorProbe=true; State->bTaxiProbe=true;
    FString RunId;
    if (!FParse::Param(FCommandLine::Get(),TEXT("flat")) || FParse::Param(FCommandLine::Get(),TEXT("NullRHI"))
        || !FParse::Value(FCommandLine::Get(),TEXT("SeaplaneJourneyFixtureMap="),State->ExpectedMap)
        || State->ExpectedMap!=TEXT("/Game/SeaplaneVR/Maps/L_JourneyGangwayFixture")
        || !FParse::Value(FCommandLine::Get(),TEXT("SeaplaneJourneyRunId="),RunId) || !SafeRunId(RunId))
    { AddError(TEXT("requires rendered populated gangway fixture, flat mapped controls and fresh run ID")); return false; }
    State->Directory=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Automation/JourneyClientTaxi")/RunId);
    if (IFileManager::Get().DirectoryExists(*State->Directory) || !IFileManager::Get().MakeDirectory(*State->Directory,true))
    { AddError(TEXT("taxi client requires fresh evidence directory")); return false; }
    ADD_LATENT_AUTOMATION_COMMAND(FRunJourneyClientBoarding(this,State));
    return true;
}

#endif
