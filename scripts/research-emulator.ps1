<#
.SYNOPSIS
Start, inspect, or stop only the isolated SanguoResearch11 Android AVD.
.EXAMPLE
.\scripts\research-emulator.ps1 status
.EXAMPLE
.\scripts\research-emulator.ps1 start -Visible
#>
[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [ValidateSet('start', 'status', 'stop')]
    [string]$Action = 'status',
    [string]$DataRoot = 'E:\sanguo-you-ruhe-local',
    [string]$SdkRoot = (Join-Path $env:LOCALAPPDATA 'Android\Sdk'),
    [string]$SystemImagePath,
    [switch]$Visible
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$researchAvdName = 'SanguoResearch11'
$researchPort = 5582
$researchSerial = 'emulator-5582'
$DataRoot = [IO.Path]::GetFullPath($DataRoot)
$SdkRoot = [IO.Path]::GetFullPath($SdkRoot)
if (-not $SystemImagePath) {
    $SystemImagePath = Join-Path $DataRoot 'android-system-images\android-30\google_apis\x86_64'
}
$SystemImagePath = [IO.Path]::GetFullPath($SystemImagePath)
$researchAvdRoot = Join-Path $DataRoot 'android-avd'
$researchAvdDirectory = Join-Path $researchAvdRoot ($researchAvdName + '.avd')
$adbPath = Join-Path $SdkRoot 'platform-tools\adb.exe'
$emulatorPath = Join-Path $SdkRoot 'emulator\emulator.exe'
if (-not (Test-Path -LiteralPath $adbPath -PathType Leaf)) {
    throw "ADB not found: $adbPath"
}

function ConvertTo-WindowsArgument {
    param([string]$Value)
    # CommandLineToArgvW escaping; no shell evaluates user-supplied paths.
    return '"' + ([regex]::Replace($Value, '(\\*)"', '$1$1\"') -replace '(\\+)$', '$1$1') + '"'
}

function Invoke-ResearchAdb {
    param([string[]]$AdbArguments, [int]$TimeoutMilliseconds = 10000)
    $startInfo = New-Object System.Diagnostics.ProcessStartInfo
    $startInfo.FileName = $adbPath
    $startInfo.Arguments = (($AdbArguments | ForEach-Object { ConvertTo-WindowsArgument $_ }) -join ' ')
    $startInfo.UseShellExecute = $false
    $startInfo.CreateNoWindow = $true
    $startInfo.WindowStyle = [Diagnostics.ProcessWindowStyle]::Hidden
    $startInfo.RedirectStandardOutput = $true
    $startInfo.RedirectStandardError = $true
    $process = New-Object System.Diagnostics.Process
    $process.StartInfo = $startInfo
    try {
        $null = $process.Start()
        $stdoutTask = $process.StandardOutput.ReadToEndAsync()
        $stderrTask = $process.StandardError.ReadToEndAsync()
        if (-not $process.WaitForExit($TimeoutMilliseconds)) {
            $process.Kill()
            throw 'The ADB query timed out; no emulator was stopped.'
        }
        $stdout = $stdoutTask.GetAwaiter().GetResult()
        $stderr = $stderrTask.GetAwaiter().GetResult()
        if ($process.ExitCode -ne 0) {
            throw ("ADB query failed: " + $stderr.Trim())
        }
        return $stdout.Trim()
    }
    finally {
        $process.Dispose()
    }
}

function Get-ResearchAvdName {
    $response = Invoke-ResearchAdb @('-s', $researchSerial, 'emu', 'avd', 'name')
    $lines = @($response -split '\r?\n' | ForEach-Object { $_.Trim() } | Where-Object { $_ -and $_ -ne 'OK' })
    if ($lines.Count -ne 1 -or $lines[0] -like 'KO:*') {
        throw "Cannot identify $researchSerial; refusing to change it."
    }
    return $lines[0]
}

function Get-ResearchStatus {
    $devices = Invoke-ResearchAdb @('devices')
    $match = [regex]::Match($devices, '(?m)^emulator-5582[\t ]+([^\s]+)')
    $state = 'not-connected'
    $detectedName = $null
    $bootCompleted = $null
    $androidVersion = $null
    $abiList = $null
    $nativeBridge = $null
    if ($match.Success) {
        $state = $match.Groups[1].Value
        if ($state -eq 'device') {
            $detectedName = Get-ResearchAvdName
            if ($detectedName -eq $researchAvdName) {
                $bootCompleted = Invoke-ResearchAdb @('-s', $researchSerial, 'shell', 'getprop', 'sys.boot_completed')
                $androidVersion = Invoke-ResearchAdb @('-s', $researchSerial, 'shell', 'getprop', 'ro.build.version.release')
                $abiList = Invoke-ResearchAdb @('-s', $researchSerial, 'shell', 'getprop', 'ro.product.cpu.abilist')
                $nativeBridge = Invoke-ResearchAdb @('-s', $researchSerial, 'shell', 'getprop', 'ro.dalvik.vm.native.bridge')
            }
        }
    }
    return [pscustomobject]@{
        Action = $Action; Serial = $researchSerial; DeviceState = $state
        ExpectedAvd = $researchAvdName; DetectedAvd = $detectedName
        MatchesResearchAvd = ($detectedName -eq $researchAvdName)
        BootCompleted = $bootCompleted; AndroidVersion = $androidVersion
        AbiList = $abiList; NativeBridge = $nativeBridge
        DataRoot = $DataRoot; AvdDirectory = $researchAvdDirectory
    }
}

$status = Get-ResearchStatus
if ($Action -eq 'status') {
    $status
    return
}
if ($status.DeviceState -ne 'not-connected') {
    if (-not $status.MatchesResearchAvd) {
        throw "Port 5582 is offline, unidentified, or belongs to another AVD; refusing to change it."
    }
    # Recheck immediately before a mutation rather than trusting a stale status.
    if ((Get-ResearchAvdName) -ne $researchAvdName) {
        throw 'The emulator identity changed; refusing to change it.'
    }
    if ($Action -eq 'stop') {
        $null = Invoke-ResearchAdb @('-s', $researchSerial, 'emu', 'kill')
        # A successful kill request can precede ADB disconnection by several seconds.
        $stopWatch = [Diagnostics.Stopwatch]::StartNew()
        $disconnected = $false
        while ($stopWatch.ElapsedMilliseconds -lt 20000) {
            $remainingMilliseconds = 20000 - $stopWatch.ElapsedMilliseconds
            try {
                $devices = Invoke-ResearchAdb -AdbArguments @('devices') -TimeoutMilliseconds ([Math]::Min(2000, $remainingMilliseconds))
                if (-not [regex]::IsMatch($devices, '(?m)^emulator-5582[\t ]+([^\s]+)')) {
                    $disconnected = $true
                    break
                }
            }
            catch {
                # A transient query failure cannot establish that the device disappeared.
            }
            $remainingMilliseconds = 20000 - $stopWatch.ElapsedMilliseconds
            if ($remainingMilliseconds -gt 0) {
                Start-Sleep -Milliseconds ([Math]::Min(250, $remainingMilliseconds))
            }
        }
        $stopWatch.Stop()
        $stopResult = 'stop-still-pending'
        $stopNote = 'Stop was requested but ADB disconnection is not confirmed. Wait, then run status before start.'
        if ($disconnected) {
            $stopResult = 'stopped'
            $stopNote = 'The research serial disappeared from ADB; start can be requested again.'
        }
        [pscustomobject]@{
            Action = 'stop'; Result = $stopResult; Serial = $researchSerial; Avd = $researchAvdName
            WaitedSeconds = [Math]::Round($stopWatch.Elapsed.TotalSeconds, 2); Note = $stopNote
        }
    }
    else {
        $status | Add-Member -NotePropertyName Result -NotePropertyValue 'already-running' -PassThru
    }
    return
}
if ($Action -eq 'stop') {
    [pscustomobject]@{ Action = 'stop'; Result = 'already-stopped'; Serial = $researchSerial; Avd = $researchAvdName }
    return
}

foreach ($requiredFile in @($emulatorPath, (Join-Path $researchAvdDirectory 'config.ini'),
        (Join-Path $researchAvdRoot ($researchAvdName + '.ini')), (Join-Path $SystemImagePath 'source.properties'))) {
    if (-not (Test-Path -LiteralPath $requiredFile -PathType Leaf)) {
        throw "Research environment file not found: $requiredFile. Existing AVD files will not be recreated or overwritten."
    }
}
$configText = Get-Content -LiteralPath (Join-Path $researchAvdDirectory 'config.ini') -Encoding UTF8 -Raw
if ($configText -notmatch '(?m)^\s*AvdId\s*=\s*SanguoResearch11\s*$') {
    throw 'The isolated AVD config has an unexpected AvdId.'
}
$avdIni = Get-Content -LiteralPath (Join-Path $researchAvdRoot ($researchAvdName + '.ini')) -Encoding UTF8
$pathLines = @($avdIni | Where-Object { $_ -match '^\s*path\s*=' })
if ($pathLines.Count -ne 1) { throw 'The isolated AVD index must contain exactly one absolute path.' }
$indexedPath = [IO.Path]::GetFullPath(($pathLines[0] -split '=', 2)[1].Trim()).TrimEnd('\', '/')
if ($indexedPath -ne $researchAvdDirectory.TrimEnd('\', '/')) {
    throw 'The isolated AVD index points outside the expected research directory.'
}
$listeners = [Net.NetworkInformation.IPGlobalProperties]::GetIPGlobalProperties().GetActiveTcpListeners()
if (@($listeners | Where-Object { $_.Port -in @($researchPort, ($researchPort + 1)) }).Count -gt 0) {
    throw 'Port 5582 or 5583 is occupied without an identifiable research AVD; refusing to start.'
}

$logDirectory = Join-Path $DataRoot 'logs'
$null = New-Item -ItemType Directory -Path $logDirectory -Force
$runId = [DateTime]::UtcNow.ToString('yyyyMMdd-HHmmss-fff') + '-' + [Guid]::NewGuid().ToString('N')
$logcatPath = Join-Path $logDirectory ($researchAvdName + '-' + $runId + '.logcat.txt')
$launchLogPath = Join-Path $logDirectory ($researchAvdName + '-' + $runId + '.launch.json')
$emulatorArguments = @('-avd', $researchAvdName, '-sysdir', $SystemImagePath, '-port', "$researchPort",
    '-gpu', 'swiftshader_indirect', '-no-snapshot', '-no-audio', '-logcat-output', $logcatPath)
if (-not $Visible) { $emulatorArguments += '-no-window' }
$startInfo = New-Object System.Diagnostics.ProcessStartInfo
$startInfo.FileName = $emulatorPath
$startInfo.Arguments = (($emulatorArguments | ForEach-Object { ConvertTo-WindowsArgument $_ }) -join ' ')
$startInfo.UseShellExecute = $false
$startInfo.CreateNoWindow = -not $Visible
$startInfo.WindowStyle = [Diagnostics.ProcessWindowStyle]::Hidden
if ($Visible) { $startInfo.WindowStyle = [Diagnostics.ProcessWindowStyle]::Normal }
# Environment overrides apply only to the child, never this session or the machine.
$startInfo.EnvironmentVariables['ANDROID_AVD_HOME'] = $researchAvdRoot
$startInfo.EnvironmentVariables['ANDROID_HOME'] = $SdkRoot
$startInfo.EnvironmentVariables['ANDROID_SDK_ROOT'] = $SdkRoot
$emulatorProcess = [Diagnostics.Process]::Start($startInfo)
try {
    $launchRecord = [ordered]@{
        action = 'start'; result = 'start-requested'; avd = $researchAvdName; serial = $researchSerial
        process_id = $emulatorProcess.Id; requested_at_utc = [DateTime]::UtcNow.ToString('o')
        sdk_root = $SdkRoot; avd_root = $researchAvdRoot; system_image_path = $SystemImagePath
        visible = [bool]$Visible; arguments = $emulatorArguments; logcat_path = $logcatPath
    }
    $utf8 = New-Object Text.UTF8Encoding($false)
    [IO.File]::WriteAllText($launchLogPath, (($launchRecord | ConvertTo-Json -Depth 4) + [Environment]::NewLine), $utf8)
    [pscustomobject]@{
        Action = 'start'; Result = 'start-requested'; Serial = $researchSerial; Avd = $researchAvdName
        ProcessId = $emulatorProcess.Id; LogcatPath = $logcatPath; LaunchLogPath = $launchLogPath
        Note = 'Use status to verify boot completion and ARM translation before collecting data.'
    }
}
finally {
    $emulatorProcess.Dispose()
}
