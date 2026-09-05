"""Small host-only structural checks for the isolated P1.I source spike.

This does not compile C++, execute the Unreal automation test or certify runtime behavior.
It checks scope preservation and high-risk ownership/contract regressions in source text.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

BASE = "259744d040dcb7f12b0ea7742f9ca8dabb9751ed"
SOURCE = "unreal/SeaplaneVR/Source/SeaplaneVR"
ACTION_NAMES = ["Move", "Turn", "TeleportAim", "TeleportCommit", "Jump", "GrabLeft", "GrabRight",
                "UseLeft", "UseRight", "Menu", "Recenter", "FlightPitchRoll", "FlightYaw", "Throttle",
                "TrimUp", "TrimDown", "QuickStart", "MoorToggle", "ExitVehicle", "Reset"]
CONTEXT_NAMES = ["VR_Global", "VR_OnFoot", "VR_Cockpit", "DesktopFlight", "UI", "Debug"]


def source_checks(contents: dict[str, str]) -> dict[str, bool]:
    aircraft = contents["SeaplaneJourneyAircraft.cpp"]
    header = contents["SeaplaneJourneyAircraft.h"]
    explorer = contents["VRExplorerCharacter.cpp"]
    inputs = contents["JourneyInputConfig.cpp"]
    maths = contents["SeaplaneSeatMath.h"]
    mode = contents["SeaplaneJourneyGameMode.cpp"]
    # Strip comments for prohibited calls; explanatory prose may name legacy APIs.
    code = re.sub(r"//[^\n]*|/\*.*?\*/", "", explorer, flags=re.S)
    return {
        "canonical_20_semantic_action_names": re.findall(r'TEXT\("IA_(\w+)"\)', inputs) == ACTION_NAMES,
        "canonical_6_context_names": re.findall(r'TEXT\("IMC_(\w+)"\)', inputs) == CONTEXT_NAMES,
        "grip_and_use_axis1d": all(f"case EJourneyAction::{name}:" in inputs.split("return EInputActionValueType::Axis1D;")[0]
                                 .split("return EInputActionValueType::Axis2D;")[-1]
                                 for name in ("GrabLeft", "GrabRight", "UseLeft", "UseRight")),
        "reset_hold_required": "IsA<UInputTriggerHold>()" in inputs,
        "independent_actor": "ASeaplaneJourneyAircraft : public AActor" in header,
        "no_aircraft_tracking_or_input_bindings": all(word not in aircraft for word in
            ("UCameraComponent", "UMotionControllerComponent", "BindAction(", "AddMappingContext(", "USeaplaneScriptedPilot")),
        "one_camera_four_controller_sources": explorer.count("CreateDefaultSubobject<UCameraComponent>") == 1
            and all(f'TEXT("{name}"), TEXT("{name}")' in explorer for name in ("LeftGrip", "RightGrip", "LeftAim", "RightAim")),
        "no_aircraft_attachment_or_global_hmd_reset": not re.search(r"\b(?:AttachToActor|AttachToComponent|ResetOrientationAndPosition)\s*\(", code),
        "no_camera_pose_writes": not re.search(r"HMD->Set(?:Relative|World|Component)(?:Location|Rotation|Transform)", code),
        "postphysics_dependency": "PrimaryComponentTick.TickGroup = TG_PostPhysics" in explorer
            and "SeatFollow->AddTickPrerequisiteActor(Aircraft)" in explorer,
        "canceled_input_explicitly_zeroed": "&AVRExplorerCharacter::HandleReleasedAction" in explorer and "Neutral.Reset();" in explorer,
        "old_epoch_rejected": "Frame.Epoch != ControlEpoch" in aircraft and "Frame.Sequence <= LastSequence" in aircraft,
        "separate_query_collision_required": "ECollisionEnabled::QueryOnly" in aircraft and "Setup->AggGeom.GetElementCount() == 0" in aircraft,
        "real_fixture_validity_required": aircraft.count("ConstraintInstance.IsValidConstraintInstance()") >= 2,
        "legacy_world_refused": "TActorIterator<ASeaplaneAircraft>" in mode and "JOURNEY_BOOT_REFUSED" in mode,
        "composition_order_explicit": "return Local * Parent;" in maths,
        "sitting_confirmation_explicit": "State != EExplorerState::SeatedCalibrating" in explorer
            and "SeatCalibration = Head; bSeatCalibrated = true;" in explorer and "StableSeconds < 0.5f" in explorer,
        "axis1d_release_uses_raw_keys": "Key->RawValue.Size() > Threshold" in inputs and "Key->bWasJustFlushed" in inputs
            and "bAnalogReleaseRequired[Index]" in explorer and "PollAnalogReleaseGuards();" in explorer,
        "recenter_retains_old_calibration_during_fade": "bSeatCalibrated = false" not in explorer.split("case EJourneyAction::Recenter:")[1].split("default:")[0],
        "reference_reset_uses_frozen_world_pose": "ReferenceHeadWorld = LastWorldHead;" in explorer
            and "PreserveHeadAcrossReferenceReset(ReferenceHeadWorld, Head)" in explorer,
        "traversal_collider_auto_weld_disabled": "TraversalCollision->BodyInstance.bAutoWeld = false;" in aircraft,
        "possession_applies_startup_fade": "if (HasActorBegunPlay()) Suspend(" in explorer.split("void AVRExplorerCharacter::SetupPlayerInputComponent")[1].split("void AVRExplorerCharacter::RemoveBindings")[0]
            and "FadeTo(1);" in explorer.split("void AVRExplorerCharacter::SetupPlayerInputComponent")[1].split("void AVRExplorerCharacter::RemoveBindings")[0],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    paths = sorted((root / SOURCE / "Public/Journey").glob("*.h")) + sorted((root / SOURCE / "Private/Journey").glob("*.cpp"))
    contents = {path.name: path.read_text(encoding="utf-8") for path in paths}
    checks = source_checks(contents)
    preserved = [f"{SOURCE}/Private/Flight/SeaplaneAircraft.cpp", f"{SOURCE}/Public/Flight/SeaplaneAircraft.h",
                 f"{SOURCE}/Private/Flight/SeaplaneFlightModelComponent.cpp", f"{SOURCE}/Public/Flight/FlightInputRouterComponent.h",
                 f"{SOURCE}/Private/Water/SeaplaneHydrodynamicsComponent.cpp", f"{SOURCE}/Private/Core/SeaplaneFlightGameMode.cpp",
                 "unreal/SeaplaneVR/Config/DefaultEngine.ini", "scripts/game/required_tests.json"]
    hashes = {}
    for relative in preserved:
        actual = (root / relative).read_bytes()
        expected = subprocess.run(["git", "-C", str(root), "show", f"{BASE}:{relative}"], check=True, capture_output=True).stdout
        # Repository blobs normalize text to LF; equality is exact after that normalization.
        checks[f"preserved:{relative}"] = actual.replace(b"\r\n", b"\n") == expected.replace(b"\r\n", b"\n")
        hashes[relative] = hashlib.sha256(actual).hexdigest()
    mutations = {
        "missing_aim_rig": ("VRExplorerCharacter.cpp", 'TEXT("RightAim"), TEXT("RightAim")', 'TEXT("RightHand"), TEXT("RightHand")', "one_camera_four_controller_sources"),
        "wrong_unreal_composition": ("SeaplaneSeatMath.h", "return Local * Parent;", "return Parent * Local;", "composition_order_explicit"),
        "stale_epoch_accepted": ("SeaplaneJourneyAircraft.cpp", "Frame.Epoch != ControlEpoch", "false", "old_epoch_rejected"),
        "canceled_value_not_zeroed": ("VRExplorerCharacter.cpp", "Neutral.Reset();", "", "canceled_input_explicitly_zeroed"),
        "semantic_action_renamed": ("JourneyInputConfig.cpp", 'TEXT("IA_UseRight")', 'TEXT("IA_Board")', "canonical_20_semantic_action_names"),
        "processed_zero_mistaken_for_release": ("JourneyInputConfig.cpp", "Key->RawValue.Size() > Threshold", "Key->Value.Size() > Threshold", "axis1d_release_uses_raw_keys"),
        "collider_auto_weld_enabled": ("SeaplaneJourneyAircraft.cpp", "TraversalCollision->BodyInstance.bAutoWeld = false;", "TraversalCollision->BodyInstance.bAutoWeld = true;", "traversal_collider_auto_weld_disabled"),
        "input_rebind_without_resume": ("VRExplorerCharacter.cpp", "if (HasActorBegunPlay()) Suspend(", "if (false) Suspend(", "possession_applies_startup_fade"),
    }
    for name, (file, old, new, check) in mutations.items():
        fixture = dict(contents)
        assert old in fixture[file], name
        fixture[file] = fixture[file].replace(old, new)
        checks[f"negative:{name}"] = not source_checks(fixture)[check]
    bound_paths = paths + [Path(__file__).resolve(), root / "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/SeaplaneSeatMathTest.cpp"]
    for path in bound_paths:
        hashes[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    report = {"scope": "SOURCE_CHECKS_ONLY", "base_commit": BASE,
              "status": "PASS" if all(checks.values()) else "FAIL", "checks": checks,
              "passed": sum(checks.values()), "total": len(checks), "file_sha256": hashes,
              "limitations": ["No C++/UHT compilation", "No Unreal automation executed", "No asset/map changes",
                              "No device mappings or headset proof", "No product or journey gate promoted"]}
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "passed": report["passed"], "total": report["total"],
                      "failed": [name for name, passed in checks.items() if not passed], "scope": report["scope"]}))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
