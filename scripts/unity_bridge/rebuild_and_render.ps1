# Rebuild the level from current tunables and render both framings.
#
# ORDER IS LOAD-BEARING. build_level.py creates a NEW level, so anything added to the level by
# a later step -- the sky dome, fourteen thousand foliage instances -- is destroyed if it runs
# first. That cost one render cycle to notice: the level came back with exactly the ten actors
# build_level places and nothing else.
param([int]$TimeoutSec = 2400)
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$ue   = "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
$proj = "C:\Users\User\Desktop\seaplane-vr-game\unreal\SeaplaneVR\SeaplaneVR.uproject"

# Generate the authored textures (pure PIL/numpy, no editor) then import them BEFORE any
# material script runs -- make_materials.py and make_water_simple.py sample them by asset path,
# and a material built against a missing texture fails soft and silently, which is exactly the
# class of bug this project has 82 recorded traps about. Generation is skipped when the
# manifest is already current, so the common case costs seconds.
Write-Output "--- gen_textures.py (offline)"
& python (Join-Path $here 'gen_textures.py')
Write-Output "--- import_textures.py"
& powershell -ExecutionPolicy Bypass -File (Join-Path $here 'run_ue.ps1') -Script import_textures.py -TimeoutSec 1200 | Out-Null

foreach ($s in @('build_level.py','make_sky.py','make_materials.py','fix_plateau_material.py','add_bounce_and_canopy.py','make_two_sided.py','make_water_simple.py','place_foliage.py','place_seaplane.py','place_camp.py')) {
  Write-Output "--- $s"
  & powershell -ExecutionPolicy Bypass -File (Join-Path $here 'run_ue.ps1') -Script $s -TimeoutSec 1200 | Out-Null
}
Get-ChildItem "C:\Users\User\Desktop\seaplane-vr-game\renders\unity_bridge" -Filter *.png -ErrorAction SilentlyContinue | Remove-Item -Force
$scr = Join-Path $here 'render_shots.py'
$p = Start-Process -FilePath $ue -ArgumentList @($proj, "-ExecCmds=`"py $scr`"", '-nosplash') -PassThru
if (-not $p.WaitForExit($TimeoutSec*1000)) { try{$p.Kill()}catch{}; Write-Output 'TIMEOUT' }
Write-Output "rendered"
