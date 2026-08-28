param([string]$EngineRoot = "")

. (Join-Path $PSScriptRoot "Common.ps1")
$ResolvedEngine = Resolve-SeaplaneEngineRoot -EngineRoot $EngineRoot
$OpenXRHeader = Join-Path $ResolvedEngine "Engine\Plugins\Runtime\OpenXR\Source\OpenXRHMD\Public\IOpenXRExtensionPlugin.h"
$OpenXRCoreHeader = Join-Path $ResolvedEngine "Engine\Plugins\Runtime\OpenXR\Source\OpenXRHMD\Public\OpenXRCore.h"
$BodyHeader = Join-Path $ResolvedEngine "Engine\Source\Runtime\Engine\Classes\PhysicsEngine\BodyInstance.h"
$ChaosInterfaceHeader = Join-Path $ResolvedEngine "Engine\Source\Runtime\Engine\Public\Physics\Experimental\PhysInterface_Chaos.h"
$ChaosEngineHeader = Join-Path $ResolvedEngine "Engine\Source\Runtime\PhysicsCore\Public\Chaos\ChaosEngineInterface.h"
foreach ($Header in @(
    $OpenXRHeader, $OpenXRCoreHeader, $BodyHeader,
    $ChaosInterfaceHeader, $ChaosEngineHeader
)) {
    if (-not (Test-Path -LiteralPath $Header -PathType Leaf)) {
        throw "Required engine API header not found: $Header"
    }
}

$OpenXR = Get-Content -LiteralPath $OpenXRHeader -Raw
foreach ($Signature in @(
    "RegisterOpenXRExtensionModularFeature",
    "UnregisterOpenXRExtensionModularFeature",
    "PostCreateInstance",
    "PostGetSystem",
    "OnCreateSession",
    "PostCreateSession",
    "OnEvent",
    "PostSyncActions",
    "OnDestroySession"
)) {
    if (-not $OpenXR.Contains($Signature)) {
        throw "UE candidate OpenXR extension API is missing $Signature"
    }
}
if ($OpenXR.Contains("OnDestroyInstance")) {
    Write-Warning "The selected patch now exposes OnDestroyInstance; review teardown but keep OnDestroySession/module invalidation."
}

$OpenXRCore = Get-Content -LiteralPath $OpenXRCoreHeader -Raw
foreach ($Function in @(
    "xrEnumerateInstanceExtensionProperties",
    "xrGetInstanceProperties",
    "xrGetSystemProperties",
    "xrEnumerateViewConfigurationViews",
    "xrGetInstanceProcAddr"
)) {
    if (-not $OpenXRCore.Contains($Function)) {
        throw "UE candidate OpenXR core API is missing $Function"
    }
}

$Body = Get-Content -LiteralPath $BodyHeader -Raw
if (-not $Body.Contains("AddCustomPhysics")) {
    throw "UE candidate FBodyInstance API is missing AddCustomPhysics"
}
$ChaosApi = (Get-Content -LiteralPath $ChaosInterfaceHeader -Raw) +
    (Get-Content -LiteralPath $ChaosEngineHeader -Raw)
foreach ($Function in @(
    "ExecuteWrite",
    "SetMass_AssumesLocked",
    "SetMassSpaceInertiaTensor_AssumesLocked",
    "SetComLocalPose_AssumesLocked",
    "SetInertiaConditioningEnabled_AssumesLocked",
    "GetMass_AssumesLocked",
    "GetLocalInertiaTensor_AssumesLocked",
    "GetComTransformLocal_AssumesLocked",
    "IsInertiaConditioningEnabled_AssumesLocked"
)) {
    if (-not $ChaosApi.Contains($Function)) {
        throw "UE candidate synchronous Chaos API is missing $Function"
    }
}
Write-Host "ENGINE_API_AUDIT_DONE $ResolvedEngine"
