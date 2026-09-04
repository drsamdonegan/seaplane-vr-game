# audit_level.ps1 -- exclusive full-renderer, read-only P0.D1/P0.F1 transaction.
param(
    [string]$EvidencePath = "",
    [int]$TimeoutSec = 1200
)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = (Resolve-Path (Join-Path $here "..\..")).Path
$config = Get-Content -LiteralPath (Join-Path $here "env.json") -Raw | ConvertFrom-Json
$editor = Join-Path $config.ue "Binaries\Win64\UnrealEditor.exe"
$pythonScript = Join-Path $here "audit_level.py"
$checker = Join-Path $here "level_audit_check.py"
$auditBridgeHeader = Join-Path $gameRoot "unreal\SeaplaneVR\Source\SeaplaneVRTests\Public\Audit\SeaplaneAuditLibrary.h"
$auditBridgeSource = Join-Path $gameRoot "unreal\SeaplaneVR\Source\SeaplaneVRTests\Private\Audit\SeaplaneAuditLibrary.cpp"
$testModuleBinary = Join-Path $gameRoot "unreal\SeaplaneVR\Binaries\Win64\UnrealEditor-SeaplaneVRTests.dll"
$wrapper = $MyInvocation.MyCommand.Path
$gateRunner = Join-Path $here "run_gates.ps1"
$environmentFile = Join-Path $here "env.json"
$content = Join-Path $gameRoot "unreal\SeaplaneVR\Content"
$mapFile = Join-Path $content "SeaplaneVR\Maps\L_Island.umap"
$baselineFile = Join-Path $content "SeaplaneVR\Maps\L_VRTemplateBaseline.umap"
$expectedProject = Join-Path $gameRoot "unreal\SeaplaneVR\SeaplaneVR.uproject"
$gates = Join-Path $gameRoot "gates"
$logs = Join-Path $here "logs"
if (-not $EvidencePath) { $EvidencePath = Join-Path $gates "level_audit.json" }
$EvidencePath = [System.IO.Path]::GetFullPath($EvidencePath)
$gatesFull = [System.IO.Path]::GetFullPath($gates).TrimEnd('\')
$evidenceName = [System.IO.Path]::GetFileName($EvidencePath)
if ([System.IO.Path]::GetFullPath((Split-Path -Parent $EvidencePath)).TrimEnd('\') -ine $gatesFull -or
    $evidenceName -inotmatch '^level_audit(?:-[A-Za-z0-9][A-Za-z0-9_.-]*)?\.json$' -or
    $evidenceName -ieq "level_audit.attempt.json") {
    throw "EvidencePath must be level_audit.json or a level_audit-*.json direct child of $gatesFull"
}
if ($TimeoutSec -lt 60 -or $TimeoutSec -gt 3600) { throw "TimeoutSec must be between 60 and 3600" }
New-Item -ItemType Directory -Force -Path $gates,$logs | Out-Null

foreach ($required in @($editor,$config.proj,$pythonScript,$checker,$auditBridgeHeader,$auditBridgeSource,$testModuleBinary,$wrapper,$gateRunner,$environmentFile,$content,$mapFile,$baselineFile,$expectedProject)) {
    if (-not (Test-Path -LiteralPath $required)) { throw "required audit input is missing: $required" }
}
if ([System.IO.Path]::GetFullPath($config.proj) -ine [System.IO.Path]::GetFullPath($expectedProject)) {
    throw "env.json project does not resolve to this workspace: $($config.proj)"
}

function File-Fingerprint([string]$Path) {
    $item = Get-Item -LiteralPath $Path
    return [ordered]@{
        path = $item.FullName
        bytes = [int64]$item.Length
        mtime_utc_ns = [int64](($item.LastWriteTimeUtc.Ticks - 621355968000000000L) * 100L)
        sha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $item.FullName).Hash
    }
}

function Write-AtomicJson([string]$Path, $Value) {
    $temporary = "$Path.tmp.$([Guid]::NewGuid().ToString('N'))"
    try {
        $json = $Value | ConvertTo-Json -Depth 12
        $encoding = New-Object System.Text.UTF8Encoding($false)
        [System.IO.File]::WriteAllText($temporary, $json + [Environment]::NewLine, $encoding)
        Move-Item -LiteralPath $temporary -Destination $Path -Force
    } finally {
        if (Test-Path -LiteralPath $temporary -PathType Leaf) {
            Remove-Item -LiteralPath $temporary -Force
        }
    }
}

function Write-FailureEvidence([string]$Path, [string]$Nonce, [string]$Stage, [string]$Message, [string]$StartedUtc) {
    $integrityNames = @(
        "raw_schema_exact", "raw_check_inventory_exact", "raw_integrity_pass",
        "section_check_inventories_exact", "section_statuses_recomputed",
        "material_table_well_formed", "hism_table_well_formed", "inventory_counts_match",
        "full_renderer_d3d11_sm5", "renderer_log_confirms_d3d11_sm5", "engine_version_5_8",
        "process_exit_zero", "fresh_outputs", "exact_pass_marker", "no_log_errors",
        "content_packages_unchanged", "all_project_assets_resolved",
        "all_project_assets_match_snapshot", "harness_current"
    )
    $surfaceNames = @(
        "all_render_materials_resolved", "all_render_materials_nondefault",
        "all_used_statistics_available", "all_pixel_instruction_counts_positive",
        "all_sampler_counts_nonnegative", "all_required_surface_roles_present",
        "all_material_packages_clean"
    )
    $foliageNames = @(
        "hism_components_present", "hism_instances_present", "all_hism_meshes_resolved",
        "all_hism_components_nonempty", "all_hism_materials_resolved",
        "all_hism_collision_disabled", "all_hism_render_eligible",
        "all_hism_usage_serialized", "all_hism_packages_clean", "all_hism_lods_present",
        "all_hism_cull_values_valid"
    )
    $integrity = [ordered]@{}; foreach ($name in $integrityNames) { $integrity[$name] = $false }
    $surfaces = [ordered]@{}; foreach ($name in $surfaceNames) { $surfaces[$name] = $false }
    $foliage = [ordered]@{}; foreach ($name in $foliageNames) { $foliage[$name] = $false }
    Write-AtomicJson $Path ([ordered]@{
        schema_version = 2; composite = $true; result = "FAIL"; ok = $false
        started_utc = $StartedUtc; completed_utc = [DateTime]::UtcNow.ToString("o")
        checks = $integrity
        sections = [ordered]@{
            surfaces = [ordered]@{ status = "FAIL"; checks = $surfaces }
            foliage = [ordered]@{ status = "FAIL"; checks = $foliage }
        }
        inventory = [ordered]@{}
        evidence = [ordered]@{}
        harness = [ordered]@{}
        asset_files = @()
        content_snapshot = [ordered]@{ roots = @(); file_count = 0; unchanged = $false }
        failure = [ordered]@{ nonce = $Nonce; stage = $Stage; message = $Message }
    })
}

function New-KillOnCloseJob {
    if (-not ("SeaplaneLevelAuditJob" -as [type])) {
        Add-Type -TypeDefinition @'
using System;
using System.ComponentModel;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Threading;

public sealed class SeaplaneLevelAuditJob : IDisposable
{
    private const uint JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE = 0x00002000;
    private const int JobObjectBasicAccountingInformation = 1;
    private const int JobObjectExtendedLimitInformation = 9;
    private IntPtr handle;

    [StructLayout(LayoutKind.Sequential)]
    private struct JOBOBJECT_BASIC_LIMIT_INFORMATION
    {
        public long PerProcessUserTimeLimit;
        public long PerJobUserTimeLimit;
        public uint LimitFlags;
        public UIntPtr MinimumWorkingSetSize;
        public UIntPtr MaximumWorkingSetSize;
        public uint ActiveProcessLimit;
        public UIntPtr Affinity;
        public uint PriorityClass;
        public uint SchedulingClass;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct IO_COUNTERS
    {
        public ulong ReadOperationCount;
        public ulong WriteOperationCount;
        public ulong OtherOperationCount;
        public ulong ReadTransferCount;
        public ulong WriteTransferCount;
        public ulong OtherTransferCount;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct JOBOBJECT_EXTENDED_LIMIT_INFORMATION
    {
        public JOBOBJECT_BASIC_LIMIT_INFORMATION BasicLimitInformation;
        public IO_COUNTERS IoInfo;
        public UIntPtr ProcessMemoryLimit;
        public UIntPtr JobMemoryLimit;
        public UIntPtr PeakProcessMemoryUsed;
        public UIntPtr PeakJobMemoryUsed;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct JOBOBJECT_BASIC_ACCOUNTING_INFORMATION
    {
        public long TotalUserTime;
        public long TotalKernelTime;
        public long ThisPeriodTotalUserTime;
        public long ThisPeriodTotalKernelTime;
        public uint TotalPageFaultCount;
        public uint TotalProcesses;
        public uint ActiveProcesses;
        public uint TotalTerminatedProcesses;
    }

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern IntPtr CreateJobObject(IntPtr jobAttributes, string name);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool SetInformationJobObject(
        IntPtr job, int infoClass, ref JOBOBJECT_EXTENDED_LIMIT_INFORMATION info, uint length);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool QueryInformationJobObject(
        IntPtr job, int infoClass, out JOBOBJECT_BASIC_ACCOUNTING_INFORMATION info,
        uint length, IntPtr returnLength);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool AssignProcessToJobObject(IntPtr job, IntPtr process);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool TerminateJobObject(IntPtr job, uint exitCode);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool CloseHandle(IntPtr handle);

    public SeaplaneLevelAuditJob()
    {
        handle = CreateJobObject(IntPtr.Zero, null);
        if (handle == IntPtr.Zero)
            throw new Win32Exception(Marshal.GetLastWin32Error(), "CreateJobObject failed");
        var limits = new JOBOBJECT_EXTENDED_LIMIT_INFORMATION();
        limits.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
        if (!SetInformationJobObject(handle, JobObjectExtendedLimitInformation, ref limits,
            (uint)Marshal.SizeOf(typeof(JOBOBJECT_EXTENDED_LIMIT_INFORMATION))))
        {
            int error = Marshal.GetLastWin32Error();
            Dispose();
            throw new Win32Exception(error, "SetInformationJobObject failed");
        }
    }

    public void Assign(Process process)
    {
        if (process == null) throw new ArgumentNullException("process");
        if (!AssignProcessToJobObject(handle, process.Handle))
            throw new Win32Exception(Marshal.GetLastWin32Error(), "AssignProcessToJobObject failed");
    }

    public void Shutdown(uint exitCode, int timeoutMilliseconds)
    {
        if (handle == IntPtr.Zero) return;
        if (!TerminateJobObject(handle, exitCode))
            throw new Win32Exception(Marshal.GetLastWin32Error(), "TerminateJobObject failed");
        var deadline = DateTime.UtcNow.AddMilliseconds(timeoutMilliseconds);
        while (DateTime.UtcNow <= deadline)
        {
            JOBOBJECT_BASIC_ACCOUNTING_INFORMATION accounting;
            if (!QueryInformationJobObject(handle, JobObjectBasicAccountingInformation, out accounting,
                (uint)Marshal.SizeOf(typeof(JOBOBJECT_BASIC_ACCOUNTING_INFORMATION)), IntPtr.Zero))
                throw new Win32Exception(Marshal.GetLastWin32Error(), "QueryInformationJobObject failed");
            if (accounting.ActiveProcesses == 0) return;
            Thread.Sleep(25);
        }
        throw new TimeoutException("owned Windows job still has active processes after termination");
    }

    public void Dispose()
    {
        IntPtr owned = handle;
        handle = IntPtr.Zero;
        if (owned != IntPtr.Zero) CloseHandle(owned);
        GC.SuppressFinalize(this);
    }

    ~SeaplaneLevelAuditJob() { Dispose(); }
}
'@
    }
    return [SeaplaneLevelAuditJob]::new()
}

function Stop-OwnedJob($OwnedJob, $OwnedProcess, [bool]$Assigned) {
    if ($null -ne $OwnedJob) {
        try { if ($Assigned) { $OwnedJob.Shutdown(1, 30000) } }
        finally { $OwnedJob.Dispose() }
        if ($Assigned) { return }
    }
    # Assignment happens before the ready token is created, so an unassigned
    # helper cannot have launched Unreal or any descendant workers.
    if ($null -ne $OwnedProcess) {
        try {
            if (-not $OwnedProcess.HasExited) {
                $OwnedProcess.Kill()
                if (-not $OwnedProcess.WaitForExit(30000)) {
                    throw "could not terminate unassigned audit launcher PID $($OwnedProcess.Id)"
                }
            }
        } catch {
            if (-not $OwnedProcess.HasExited) { throw }
        }
    }
}

$pathBytes = [System.Text.Encoding]::UTF8.GetBytes(([System.IO.Path]::GetFullPath($expectedProject)).ToLowerInvariant())
$hashAlgorithm = [System.Security.Cryptography.SHA256]::Create()
try { $mutexSuffix = ([BitConverter]::ToString($hashAlgorithm.ComputeHash($pathBytes))).Replace("-", "").Substring(0, 20) }
finally { $hashAlgorithm.Dispose() }
$mutex = New-Object System.Threading.Mutex($false, "Local\SeaplaneVR_LevelAudit_$mutexSuffix")
$mutexAcquired = $false
$process = $null
$ownedJob = $null
$jobAssigned = $false
$failure = $null
$stage = "mutex"
$nonce = [Guid]::NewGuid().ToString("D")
$started = [DateTime]::UtcNow
$startedText = $started.ToString("o")
$attemptPath = Join-Path $gates "level_audit.attempt.json"
$runDir = Join-Path (Join-Path $gates ".level-audit") $nonce
$rawPath = Join-Path $runDir "raw.json"
$snapshotPath = Join-Path $runDir "pre_snapshot.json"
$harnessManifestPath = Join-Path $runDir "pre_harness.json"

try {
    try { $mutexAcquired = $mutex.WaitOne(0) }
    catch [System.Threading.AbandonedMutexException] { $mutexAcquired = $true }
    if (-not $mutexAcquired) { throw "another level audit owns the project-scoped mutex" }

    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $runDir) | Out-Null
    New-Item -ItemType Directory -Path $runDir | Out-Null
    Write-AtomicJson $attemptPath ([ordered]@{
        schema_version = 1; nonce = $nonce; status = "RUNNING"; stage = "preflight"
        started_utc = $startedText; evidence = $EvidencePath; run_directory = $runDir
    })
    Remove-Item -LiteralPath $EvidencePath -Force -ErrorAction SilentlyContinue

    $stage = "exclusive preflight"
    if (@(Get-Process | Where-Object { $_.ProcessName -like "UnrealEditor*" }).Count -gt 0) {
        throw "UnrealEditor already running; level audit requires exclusive project ownership"
    }

    $harnessPaths = [ordered]@{
        audit_python = $pythonScript
        checker = $checker
        audit_bridge_header = $auditBridgeHeader
        audit_bridge_source = $auditBridgeSource
        test_module = $testModuleBinary
        wrapper = $wrapper
        gate_runner = $gateRunner
        environment = $environmentFile
        project = $config.proj
        editor = $editor
    }
    $harnessRows = [ordered]@{}
    foreach ($name in $harnessPaths.Keys) { $harnessRows[$name] = File-Fingerprint $harnessPaths[$name] }
    Write-AtomicJson $harnessManifestPath ([ordered]@{
        schema_version = 1; nonce = $nonce; created_utc = [DateTime]::UtcNow.ToString("o"); files = $harnessRows
    })

    $stage = "checker self-test"
    & $config.python $checker self-test
    if ($LASTEXITCODE -ne 0) { throw "level audit checker self-test failed" }

    $stage = "content snapshot"
    & $config.python $checker snapshot --content $content --out $snapshotPath
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $snapshotPath -PathType Leaf)) {
        throw "could not create the pre-launch content snapshot"
    }

    foreach ($name in $harnessPaths.Keys) {
        if ((Get-FileHash -Algorithm SHA256 -LiteralPath $harnessPaths[$name]).Hash -ine $harnessRows[$name].sha256) {
            throw "audit harness changed after prelaunch fingerprint: $name"
        }
    }
    if (@(Get-Process | Where-Object { $_.ProcessName -like "UnrealEditor*" }).Count -gt 0) {
        throw "UnrealEditor appeared after snapshot; refusing a non-exclusive launch"
    }

    $mapHashBefore = (Get-FileHash -Algorithm SHA256 -LiteralPath $mapFile).Hash
    $stamp = Get-Date -Format "yyyyMMdd-HHmmssfff"
    $engineLog = Join-Path $logs "level-audit-$stamp.engine.log"
    $stdoutLog = Join-Path $logs "level-audit-$stamp.stdout.log"
    $stderrLog = Join-Path $logs "level-audit-$stamp.stderr.log"
    $env:SEAPLANE_LEVEL_AUDIT_RAW = $rawPath
    $env:SEAPLANE_LEVEL_AUDIT_NONCE = $nonce
    $arguments = @(
        "`"$($config.proj)`"",
        "/Game/SeaplaneVR/Maps/L_VRTemplateBaseline",
        "-ExecCmds=`"py $pythonScript`"",
        "-d3d11", "-sm5", "-nohmd", "-RenderOffscreen",
        "-DisablePlugins=AllToolsets,ModelContextProtocol",
        "-unattended", "-nosound", "-NoLoadingScreen", "-NoScreenMessages", "-nosplash", "-nop4",
        "-stdout", "-FullStdOutLogOutput", "-FORCELOGFLUSH", "-abslog=`"$engineLog`""
    )
    $launcherPath = Join-Path $runDir "launch_editor.ps1"
    $launcherPayloadPath = Join-Path $runDir "launch_editor.json"
    $readyPath = Join-Path $runDir "launch.ready"
    $launcherText = @'
param(
    [Parameter(Mandatory = $true)][string]$ReadyPath,
    [Parameter(Mandatory = $true)][string]$PayloadPath
)
$ErrorActionPreference = "Stop"
try {
    while (-not [System.IO.File]::Exists($ReadyPath)) { Start-Sleep -Milliseconds 25 }
    $payload = Get-Content -LiteralPath $PayloadPath -Raw | ConvertFrom-Json
    [string]$editorPath = $payload.editor
    [string[]]$editorArguments = @($payload.arguments | ForEach-Object { [string]$_ })
    $editorProcess = Start-Process -FilePath $editorPath -ArgumentList $editorArguments `
        -PassThru -Wait -NoNewWindow
    $editorProcess.Refresh()
    $nativeExitCode = if ($null -eq $editorProcess.ExitCode) { -1 } else { [int]$editorProcess.ExitCode }
    $editorProcess.Dispose()
    exit [int]$nativeExitCode
} catch {
    [Console]::Error.WriteLine("audit launcher failed: " + $_.Exception.Message)
    exit 87
}
'@
    $utf8 = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::WriteAllText($launcherPath, $launcherText + [Environment]::NewLine, $utf8)
    Write-AtomicJson $launcherPayloadPath ([ordered]@{ editor = $editor; arguments = $arguments })
    $powershellExe = Join-Path $env:SystemRoot "System32\WindowsPowerShell\v1.0\powershell.exe"
    $launcherArguments = @(
        "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$launcherPath`"",
        "-ReadyPath", "`"$readyPath`"", "-PayloadPath", "`"$launcherPayloadPath`""
    )

    $stage = "editor launch"
    Write-Output "> full-renderer read-only LEVEL.audit (D3D11/SM5)"
    $ownedJob = New-KillOnCloseJob
    $process = Start-Process -FilePath $powershellExe -ArgumentList $launcherArguments -PassThru -WindowStyle Hidden `
        -RedirectStandardOutput $stdoutLog -RedirectStandardError $stderrLog
    $ownedJob.Assign($process)
    $jobAssigned = $true
    [System.IO.File]::WriteAllText($readyPath, $nonce + [Environment]::NewLine, $utf8)
    $stage = "editor audit"
    if (-not $process.WaitForExit($TimeoutSec * 1000)) {
        throw "TIMEOUT after $TimeoutSec seconds; inspect $engineLog"
    }
    $process.WaitForExit()
    $process.Refresh()
    $exitCode = if ($null -eq $process.ExitCode) { -1 } else { [int]$process.ExitCode }
    # The launcher waits for Unreal. Terminating the still-open job here removes
    # any owned ShaderCompileWorker/CrashReportClient process before validation.
    $ownedJob.Shutdown(0, 30000)
    $ownedJob.Dispose()
    $ownedJob = $null
    $jobAssigned = $false

    if (-not (Test-Path -LiteralPath $rawPath -PathType Leaf) -or
        (Get-Item -LiteralPath $rawPath).LastWriteTimeUtc -lt $started.AddSeconds(-2)) {
        throw "Unreal did not write fresh raw evidence: $rawPath"
    }
    if (-not (Test-Path -LiteralPath $engineLog -PathType Leaf)) {
        throw "Unreal did not write the absolute engine log: $engineLog"
    }
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $mapFile).Hash -ne $mapHashBefore) {
        throw "read-only audit changed L_Island on disk"
    }
    foreach ($name in $harnessPaths.Keys) {
        if ((Get-FileHash -Algorithm SHA256 -LiteralPath $harnessPaths[$name]).Hash -ine $harnessRows[$name].sha256) {
            throw "audit harness changed while the editor was running: $name"
        }
    }

    $stage = "evidence finalize"
    & $config.python $checker finalize `
        --raw $rawPath --snapshot $snapshotPath --expected-hashes $harnessManifestPath `
        --content $content --map $mapFile --baseline $baselineFile `
        --log $engineLog --log $stdoutLog --log $stderrLog `
        --script $pythonScript --checker $checker --wrapper $wrapper --gate-runner $gateRunner `
        --audit-bridge-header $auditBridgeHeader --audit-bridge-source $auditBridgeSource `
        --test-module $testModuleBinary `
        --env $environmentFile --project $config.proj --editor $editor --nonce $nonce `
        --started-utc $startedText --exit-code $exitCode --out $EvidencePath
    $checkerExit = $LASTEXITCODE
    if ($checkerExit -ne 0) {
        throw "level audit composite is red; inspect $EvidencePath and $engineLog"
    }
    $result = Get-Content -LiteralPath $EvidencePath -Raw | ConvertFrom-Json
    if (-not ($result.ok -is [System.Boolean]) -or -not $result.ok -or $result.result -cne "PASS") {
        throw "checker returned success without a composite PASS"
    }
    Write-AtomicJson $attemptPath ([ordered]@{
        schema_version = 1; nonce = $nonce; status = "PASS"; stage = "complete"
        started_utc = $startedText; completed_utc = [DateTime]::UtcNow.ToString("o")
        evidence = (File-Fingerprint $EvidencePath); run_directory = $runDir
    })
    Write-Output "LEVEL_AUDIT_DONE surfaces=$($result.sections.surfaces.status) foliage=$($result.sections.foliage.status) materials=$($result.inventory.used_material_interfaces) hism=$($result.inventory.hism_components) instances=$($result.inventory.hism_instances) evidence=$EvidencePath"
} catch {
    $failure = $_.Exception
    if ($mutexAcquired) {
        try { Stop-OwnedJob $ownedJob $process $jobAssigned; $ownedJob = $null; $jobAssigned = $false }
        catch { $failure = [System.Exception]::new("$($failure.Message); cleanup failed: $($_.Exception.Message)", $failure) }
        $preserveCheckerFailure = $false
        if (Test-Path -LiteralPath $EvidencePath -PathType Leaf) {
            try {
                $existing = Get-Content -LiteralPath $EvidencePath -Raw | ConvertFrom-Json
                $preserveCheckerFailure = $existing.schema_version -eq 2 -and
                    ($existing.composite -is [System.Boolean]) -and $existing.composite -and
                    ($existing.ok -is [System.Boolean]) -and -not $existing.ok -and $existing.result -ceq "FAIL"
            } catch { $preserveCheckerFailure = $false }
        }
        if (-not $preserveCheckerFailure) {
            Write-FailureEvidence $EvidencePath $nonce $stage $failure.Message $startedText
        }
        Write-AtomicJson $attemptPath ([ordered]@{
            schema_version = 1; nonce = $nonce; status = "FAIL"; stage = $stage
            started_utc = $startedText; completed_utc = [DateTime]::UtcNow.ToString("o")
            evidence = $EvidencePath; run_directory = $runDir; error = $failure.Message
        })
    }
} finally {
    Remove-Item Env:SEAPLANE_LEVEL_AUDIT_RAW -ErrorAction SilentlyContinue
    Remove-Item Env:SEAPLANE_LEVEL_AUDIT_NONCE -ErrorAction SilentlyContinue
    if ($null -ne $process) { $process.Dispose() }
    if ($null -ne $ownedJob) { $ownedJob.Dispose() }
    if ($mutexAcquired) { $mutex.ReleaseMutex() }
    $mutex.Dispose()
}

if ($null -ne $failure) { throw $failure }
