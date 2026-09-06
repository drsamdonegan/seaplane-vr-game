from pathlib import Path
p=Path('unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/JourneyClientBoardingTest.cpp')
s=p.read_text()
def replace(a,b):
    global s
    assert s.count(a)==1,(a[:90],s.count(a))
    s=s.replace(a,b)
replace('TrimUpHeld, TrimBothHeld, TrimDownHeld, TrimReleased, TrimMenuHeld,','FullStow, StowHeld, UnmoorHeld, UnmoorReleased,\n    TrimUpHeld, TrimBothHeld, TrimDownHeld, TrimReleased, TrimMenuHeld,')
replace('bool bTrimUpHeld = false, bTrimDownHeld = false, bMenuHeld = false;', 'bool bTrimUpHeld = false, bTrimDownHeld = false, bMenuHeld = false;\n    bool bUnmoorProbe = false, bMHeld = false, bReleaseObserved = false;\n    uint64 PreReleaseEpoch = 0, ReleaseSequence = 0;\n    int32 ReleasedCompletedFrames = 0;')
replace('if (Key == EKeys::F) bFHeld = bPressed;', 'if (Key == EKeys::M) bMHeld = bPressed;\n        if (Key == EKeys::F) bFHeld = bPressed;')
replace('if (bFHeld) Key(EKeys::F, false);','if (bMHeld) Key(EKeys::M, false);\n        if (bFHeld) Key(EKeys::F, false);')
replace('if (!Failure.IsEmpty()) Test->AddError(Failure);','if (!Failure.IsEmpty()) { Record(TEXT("FAIL_native_observation")); Test->AddError(Failure); }')
replace('bGangwayProbe ? TEXT("SeaplaneVR.Journey.ClientGangway") : TEXT("SeaplaneVR.Journey.ClientBoarding")','bUnmoorProbe ? TEXT("SeaplaneVR.Journey.ClientUnmoor") : bGangwayProbe ? TEXT("SeaplaneVR.Journey.ClientGangway") : TEXT("SeaplaneVR.Journey.ClientBoarding")')
replace('bGangwayProbe ? TEXT("JOURNEY_GANGWAY_COMPLETE") : TEXT("JOURNEY_CLIENT_COMPLETE")','bUnmoorProbe ? TEXT("JOURNEY_UNMOOR_COMPLETE") : bGangwayProbe ? TEXT("JOURNEY_GANGWAY_COMPLETE") : TEXT("JOURNEY_CLIENT_COMPLETE")')
replace('Row->SetNumberField(TEXT("distinct_stopped_frames"), StoppedFrameCount);','''Row->SetNumberField(TEXT("distinct_stopped_frames"), StoppedFrameCount);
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
            }''')
replace('State.Record(TEXT("actual_six_part_BOARD_mechanism_and_mapping_ready"));','''State.Record(TEXT("actual_six_part_BOARD_mechanism_and_mapping_ready"));
        if (State.bUnmoorProbe)
        {
            int32 MoorMappings = 0;
            for (const auto& Mapping : Explorer->InputConfig->Context(EJourneyContext::DesktopFlight)->GetMappings())
                if (Mapping.Key == EKeys::M && Mapping.Action == Explorer->InputConfig->Action(EJourneyAction::MoorToggle)) ++MoorMappings;
            if (MoorMappings != 1 || PC->IsInputKeyDown(EKeys::M))
            { State.Failure = TEXT("one canonical released desktop M mooring mapping required"); return false; }
        }''')
replace('if (State->bGangwayProbe) State->Key(EKeys::LeftMouseButton, false);','if (State->bGangwayProbe) State->Key(EKeys::LeftMouseButton, false);\n        if (State->bUnmoorProbe) State->Key(EKeys::M, false);')
replace('''    if (Aircraft->InputRouter->IsEngineRunning() || FMath::Abs(Aircraft->InputRouter->GetThrottle()) > 0.001f
        || !Aircraft->DockFixture->ConstraintInstance.IsValidConstraintInstance() || Aircraft->DockFixture->IsBroken())
        return Fail(TEXT("boarding-only probe must remain engine-off, zero throttle and physically moored"));''','''    const bool bUnmoorPhase = State->bUnmoorProbe && (State->Phase == EBoardingProbe::UnmoorHeld || State->Phase == EBoardingProbe::UnmoorReleased);
    const bool bMoored = Aircraft->DockFixture->ConstraintInstance.IsValidConstraintInstance() && !Aircraft->DockFixture->IsBroken();
    if (Aircraft->InputRouter->IsEngineRunning() || FMath::Abs(Aircraft->InputRouter->GetThrottle()) > 0.001f
        || (!bUnmoorPhase && !bMoored))
        return Fail(TEXT("probe must remain engine-off, zero throttle and moored until the explicit unmoor phase"));''')
replace('''            State->SavedGangwayPoses = State->ReadGangwayPoses();
            auto* Obstacle = World->SpawnActor<AActor>();''','''            State->SavedGangwayPoses = State->ReadGangwayPoses();
            if (State->bUnmoorProbe)
            {
                State->Key(EKeys::LeftMouseButton, true);
                State->Advance(EBoardingProbe::FullStow, TEXT("fresh_mapped_full_stow_press"));
                break;
            }
            auto* Obstacle = World->SpawnActor<AActor>();''')
replace('''    case EBoardingProbe::TrimUpHeld:
''','''    case EBoardingProbe::FullStow:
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
        if (!State->bReleaseObserved && Since > 1.0) return Fail(TEXT("mapped M did not release the actual fixture constraint: ") + Explorer->PromptLayer->GetPromptText());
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
            return State->Finish(Test, true);
        }
        break;
    }
    case EBoardingProbe::TrimUpHeld:
''')
idx=s.rfind('\n#endif')
assert idx>0
template=s[s.index('IMPLEMENT_SIMPLE_AUTOMATION_TEST(FJourneyClientGangwayTest'):idx]
new=template.replace('FJourneyClientGangwayTest','FJourneyClientUnmoorTest').replace('ClientGangway','ClientUnmoor').replace('State->bGangwayProbe = true;','State->bGangwayProbe = true; State->bUnmoorProbe = true;').replace('owns one minimization, never restores focus','full STOW and fixed fixture release scope only').replace('gangway client needs','unmoor client needs')
s=s[:idx]+new+s[idx:]
p.write_text(s,encoding='utf-8',newline='')
