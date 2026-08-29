#!/usr/bin/env python3
"""Engine-independent structural validation for the UE project scaffold."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parents[1]

REQUIRED_MODULES = {
    "SeaplaneVR": ("Runtime", "Default"),
    "SeaplaneVROpenXRDiagnostics": ("Runtime", "PostConfigInit"),
    "SeaplaneVRTests": ("DeveloperTool", "Default"),
}
ENABLED_PLUGINS = {
    "OpenXR", "EnhancedInput", "PythonScriptPlugin",
    "ModelContextProtocol", "AllToolsets", "Niagara", "Water", "PCG",
    "SeaplaneVRGauntlet",
}
FORBIDDEN_PLUGINS = {
    "SteamVR", "OculusVR", "WindowsMixedReality",
    "OpenXREyeTracker", "OpenXRHandTracking",
}
REQUIRED_MAPS = {
    "L_Boot", "L_VRTemplateBaseline", "L_VRDiagnostics",
    "L_IslandTraversal", "L_FlightTest", "L_WaterTest",
    "L_IntegratedTest", "L_Island",
}
REQUIRED_FILES = {
    "SeaplaneVR.uproject",
    "Config/DefaultEngine.ini",
    "Config/DefaultGame.ini",
    "Config/DefaultInput.ini",
    "Config/DefaultScalability.ini",
    "Source/SeaplaneVR.Target.cs",
    "Source/SeaplaneVREditor.Target.cs",
    "Source/SeaplaneVR/SeaplaneVR.Build.cs",
    "Source/SeaplaneVR/Private/SeaplaneVR.cpp",
    "Source/SeaplaneVR/Public/SeaplaneVR.h",
    "Source/SeaplaneVROpenXRDiagnostics/SeaplaneVROpenXRDiagnostics.Build.cs",
    "Source/SeaplaneVROpenXRDiagnostics/Private/SeaplaneVROpenXRDiagnostics.cpp",
    "Source/SeaplaneVROpenXRDiagnostics/Public/SeaplaneOpenXRDiagnostics.h",
    "Source/SeaplaneVRTests/SeaplaneVRTests.Build.cs",
    "Source/SeaplaneVRTests/Private/SeaplaneVRTests.cpp",
    "Source/SeaplaneVRTests/Public/Physics/SeaplaneChaosRegressionProbe.h",
    "Source/SeaplaneVRTests/Private/Physics/SeaplaneChaosRegressionProbe.cpp",
    "Source/SeaplaneVRTests/Private/Physics/SeaplaneChaosRegressionTest.cpp",
    "Plugins/SeaplaneVRGauntlet/SeaplaneVRGauntlet.uplugin",
    "BuildScripts/Common.ps1",
    "BuildScripts/AuditEngineAPI.ps1",
    "BuildScripts/InitializeProjectAssets.ps1",
    "BuildScripts/InitializeProjectAssets.py",
    "BuildScripts/BuildEditor.ps1",
    "BuildScripts/RunTests.ps1",
    "BuildScripts/RunPackagedTests.ps1",
    "BuildScripts/PackageWin64.ps1",
    "BuildScripts/LaunchVRDiagnostics.ps1",
    "BuildScripts/ProveG1.ps1",
    "BuildScripts/ScanUnrealLog.py",
}
REQUIRED_DIRECTORIES = {
    "Content/SeaplaneVR/Core", "Content/SeaplaneVR/XR",
    "Content/SeaplaneVR/Input", "Content/SeaplaneVR/Interaction",
    "Content/SeaplaneVR/Aircraft", "Content/SeaplaneVR/Environment",
    "Content/SeaplaneVR/Water", "Content/SeaplaneVR/Audio",
    "Content/SeaplaneVR/VFX", "Content/SeaplaneVR/UI",
    "Content/SeaplaneVR/Maps", "Content/SeaplaneVR/Tests",
    "Content/Generated/Island", "Content/Generated/Aircraft",
    "Source/SeaplaneVR/Public/Core", "Source/SeaplaneVR/Public/XR",
    "Source/SeaplaneVR/Public/Interaction", "Source/SeaplaneVR/Public/Flight",
    "Source/SeaplaneVR/Public/Water", "Source/SeaplaneVR/Public/Objectives",
    "Source/SeaplaneVR/Public/Recovery",
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--require-binary-assets", action="store_true")
    parser.add_argument("--artifact-dir", type=Path)
    args = parser.parse_args()
    errors: list[str] = []
    warnings: list[str] = []

    descriptor = json.loads((PROJECT / "SeaplaneVR.uproject").read_text())
    if descriptor.get("EngineAssociation") != "5.8":
        errors.append("EngineAssociation must remain candidate 5.8 until G2")
    modules = {module["Name"]: module for module in descriptor.get("Modules", [])}
    for name, (kind, phase) in REQUIRED_MODULES.items():
        module = modules.get(name)
        if module is None:
            errors.append(f"missing module {name}")
        elif (module.get("Type"), module.get("LoadingPhase")) != (kind, phase):
            errors.append(f"module contract mismatch: {name}")

    plugins = {plugin["Name"]: plugin for plugin in descriptor.get("Plugins", [])}
    for name in ENABLED_PLUGINS:
        if not plugins.get(name, {}).get("Enabled", False):
            errors.append(f"required plugin is not enabled: {name}")
    for name in FORBIDDEN_PLUGINS:
        if plugins.get(name, {}).get("Enabled", True):
            errors.append(f"conflicting/vendor plugin must be explicitly disabled: {name}")

    for relative in sorted(REQUIRED_FILES):
        if not (PROJECT / relative).is_file():
            errors.append(f"missing scaffold file: {relative}")
    for relative in sorted(REQUIRED_DIRECTORIES):
        if not (PROJECT / relative).is_dir():
            errors.append(f"missing architecture directory: {relative}")

    target = (PROJECT / "Source/SeaplaneVR.Target.cs").read_text()
    if "UnrealTargetConfiguration.Shipping" in target:
        errors.append("game target must not add test modules to Shipping")
    if "SeaplaneVRTests" not in target or "bBuildDeveloperTools" not in target:
        errors.append("Development/Test target guard for SeaplaneVRTests is missing")
    tests = (PROJECT / "Source/SeaplaneVRTests/Private/SeaplaneVRTests.cpp").read_text()
    tests_build = (PROJECT / "Source/SeaplaneVRTests/SeaplaneVRTests.Build.cs").read_text()
    if '"FunctionalTesting"' not in tests_build:
        errors.append("SeaplaneVRTests must depend on the UE FunctionalTesting module")
    if "#if WITH_DEV_AUTOMATION_TESTS" not in tests:
        errors.append("automation implementation is not compiled behind WITH_DEV_AUTOMATION_TESTS")
    if "WorldToMeters" not in tests or "LoadPackage" not in tests:
        errors.append("required map packages are not tested for WorldToMeters=100")

    chaos_probe = (PROJECT / (
        "Source/SeaplaneVRTests/Private/Physics/"
        "SeaplaneChaosRegressionProbe.cpp")).read_text()
    chaos_test = (PROJECT / (
        "Source/SeaplaneVRTests/Private/Physics/"
        "SeaplaneChaosRegressionTest.cpp")).read_text()
    for contract in {
        "AddCustomPhysics", "BindRaw", "ExecuteWrite",
        "SetMassSpaceInertiaTensor_AssumesLocked", "RecreatePhysicsState",
        "BreakConstraint", "GetInFlightCount",
    }:
        if contract not in chaos_probe:
            errors.append(f"Chaos regression probe is missing: {contract}")
    if "SeaplaneVR.Smoke.ChaosLifetime" not in chaos_test:
        errors.append("Chaos lifetime regression is not part of packaged Smoke tests")

    diagnostics_header = (PROJECT / (
        "Source/SeaplaneVROpenXRDiagnostics/Public/"
        "SeaplaneOpenXRDiagnostics.h")).read_text()
    diagnostics_source = (PROJECT / (
        "Source/SeaplaneVROpenXRDiagnostics/Private/"
        "SeaplaneVROpenXRDiagnostics.cpp")).read_text()
    for field in {
        "RuntimeName", "SystemName", "SupportedExtensions",
        "LeftInteractionProfile", "RightInteractionProfile",
        "LeftRecommendedWidth", "RightRecommendedWidth",
    }:
        if field not in diagnostics_header:
            errors.append(f"OpenXR diagnostic snapshot is missing: {field}")
    for api in {
        "xrGetCurrentInteractionProfile", "xrPathToString",
        "xrEnumerateInstanceExtensionProperties",
        "xrEnumerateViewConfigurationViews",
    }:
        if api not in diagnostics_source:
            errors.append(f"early OpenXR probe is missing: {api}")

    engine_ini = (PROJECT / "Config/DefaultEngine.ini").read_text()
    required_ini = {
        "r.ForwardShading=True", "r.DefaultFeature.AntiAliasing=3",
        "vr.InstancedStereo=True", "r.RayTracing=False",
        "r.DynamicGlobalIlluminationMethod=0", "bSubstepping=True",
        "bTickPhysicsAsync=False", "MaxSubsteps=4",
    }
    for setting in required_ini:
        if setting not in engine_ini:
            errors.append(f"missing deterministic baseline setting: {setting}")
    game_ini = (PROJECT / "Config/DefaultGame.ini").read_text()
    if "bStartInVR=True" not in game_ini:
        errors.append("packaged builds are not configured to start in VR")

    scripts = list((PROJECT / "BuildScripts").glob("*.ps1"))
    for script in scripts:
        source = script.read_text()
        if re.search(r"\$(HOME|home|CODEX_HOME)\b", source):
            errors.append(f"build script repurposes a protected environment name: {script.name}")
        if (script.name not in {"Common.ps1", "LaunchVRDiagnostics.ps1"}
                and "Common.ps1" not in source):
            warnings.append(f"PowerShell wrapper does not share engine validation: {script.name}")

    launcher = (PROJECT / "BuildScripts/LaunchVRDiagnostics.ps1").read_text()
    for contract in {
        "WaitForExit", "TimeoutSeconds", "ExitCode", "AutoExit",
        "VR_DIAGNOSTICS_EXITED_CLEANLY",
    }:
        if contract not in launcher:
            errors.append(f"packaged launch acceptance is missing: {contract}")
    g1_runner = (PROJECT / "BuildScripts/ProveG1.ps1").read_text()
    for marker in {
        "--require-binary-assets", "RunPackagedTests.ps1",
        "LaunchVRDiagnostics.ps1", "chaos_regression_packaged_passed = $true",
        "ScanUnrealLog.py",
    }:
        if marker not in g1_runner:
            errors.append(f"G1 proof runner is missing acceptance contract: {marker}")

    map_dir = PROJECT / "Content/SeaplaneVR/Maps"
    existing_maps = {path.stem for path in map_dir.glob("*.umap")}
    missing_maps = sorted(REQUIRED_MAPS - existing_maps)
    if missing_maps:
        message = "binary maps await the Windows editor bootstrap: " + ", ".join(missing_maps)
        (errors if args.require_binary_assets else warnings).append(message)

    if args.artifact_dir:
        manifest_path = args.artifact_dir.resolve() / "manifest.json"
        if not manifest_path.is_file():
            errors.append(f"runtime artifact manifest missing: {manifest_path}")
        else:
            manifest = json.loads(manifest_path.read_text())
            if manifest.get("camera_specific_content") is not False:
                errors.append("runtime artifact contains camera-specific content")

    report = {
        "project": str(PROJECT),
        "engine_candidate": descriptor.get("EngineAssociation"),
        "errors": errors,
        "warnings": warnings,
        "binary_assets_required": args.require_binary_assets,
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    if errors:
        return 1
    print("UNREAL_SCAFFOLD_VALID")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
