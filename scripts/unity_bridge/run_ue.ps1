param([Parameter(Mandatory=$true)][string]$Script,
      [int]$TimeoutSec = 900,
      [switch]$NullRHI,
      [string[]]$Extra = @())
$ue   = "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
$proj = "C:\Users\User\Desktop\seaplane-vr-game\unreal\SeaplaneVR\SeaplaneVR.uproject"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$path = if (Test-Path $Script) { (Resolve-Path $Script).Path } else { Join-Path $here $Script }
$args = @($proj,'-run=pythonscript',"-script=$path",'-unattended','-nosplash','-stdout','-FORCELOGFLUSH') + $Extra
if ($NullRHI) { $args += '-NullRHI' }
$logDir = Join-Path $here 'logs'
if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Path $logDir -Force | Out-Null }
$log = Join-Path $logDir ((Split-Path $path -Leaf) + '.log')
$p = Start-Process -FilePath $ue -ArgumentList $args -PassThru -NoNewWindow -RedirectStandardOutput $log -RedirectStandardError "$log.err"
if (-not $p.WaitForExit($TimeoutSec * 1000)) { try { $p.Kill() } catch {}; Write-Output "TIMEOUT after ${TimeoutSec}s" }
Write-Output "exit=$($p.ExitCode)  log=$log"
# The exit code is not trusted; the script's own result file is the evidence.
$bad = Select-String -Path $log -Pattern 'LogPython: Error|Traceback \(most recent' -ErrorAction SilentlyContinue
if ($bad) { Write-Output "--- python errors ---"; $bad | Select-Object -First 25 | ForEach-Object { $_.Line } }
