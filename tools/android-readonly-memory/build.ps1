param(
    [string]$NdkRoot = 'C:\Users\DefaultUser\AppData\Local\Android\Sdk\ndk\27.1.12297006',
    [string]$AdbPath = 'C:\Users\DefaultUser\AppData\Local\Android\Sdk\platform-tools\adb.exe',
    [switch]$Deploy,
    [switch]$VerifyDeployed
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
if ($Deploy -and $VerifyDeployed) { throw 'Choose deployment or read-only deployed verification' }
$repo = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$source = Join-Path $PSScriptRoot 'reader.c'
$compiler = Join-Path $NdkRoot 'toolchains\llvm\prebuilt\windows-x86_64\bin\x86_64-linux-android30-clang.cmd'
$outputDirectory = Join-Path $repo 'outputs\android-readonly-memory'
[IO.Directory]::CreateDirectory($outputDirectory) | Out-Null
$binary = Join-Path $outputDirectory 'sanguo-readonly-memory-v1'
& $compiler '-O2' '-Wall' '-Wextra' '-Werror' '-fstack-protector-strong' '-Wl,-z,relro,-z,now' $source '-o' $binary
if ($LASTEXITCODE -ne 0) { throw 'Read-only helper compilation failed' }
$receipt = [ordered]@{
    target = 'x86_64-linux-android30'
    source_sha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $source).Hash.ToLowerInvariant()
    binary_sha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $binary).Hash.ToLowerInvariant()
    bytes = (Get-Item -LiteralPath $binary).Length
    remote_path = '/data/local/tmp/sanguo-readonly-memory-v1'
    deployed = $false
    remote_sha_matches_local = $false
}
if ($Deploy -or $VerifyDeployed) {
    $avdLines = @(& $AdbPath '-H' '127.0.0.1' '-P' '5037' '-s' 'emulator-5582' 'emu' 'avd' 'name' | ForEach-Object { $_.Trim() } | Where-Object { $_.Length -gt 0 })
    if ($LASTEXITCODE -ne 0 -or $avdLines.Count -ne 2 -or $avdLines[0].Trim() -ne 'SanguoResearch11' -or $avdLines[1].Trim() -ne 'OK') {
        throw 'Refusing deployment outside the fixed research AVD'
    }
    if ($Deploy) {
        & $AdbPath '-H' '127.0.0.1' '-P' '5037' '-s' 'emulator-5582' 'push' $binary '/data/local/tmp/sanguo-readonly-memory-v1'
        if ($LASTEXITCODE -ne 0) { throw 'Read-only helper push failed' }
        & $AdbPath '-H' '127.0.0.1' '-P' '5037' '-s' 'emulator-5582' 'shell' 'chmod' '700' '/data/local/tmp/sanguo-readonly-memory-v1'
        if ($LASTEXITCODE -ne 0) { throw 'Read-only helper chmod failed' }
    }
    $hashLines = @(& $AdbPath '-H' '127.0.0.1' '-P' '5037' '-s' 'emulator-5582' 'shell' 'sha256sum' '/data/local/tmp/sanguo-readonly-memory-v1' | ForEach-Object { $_.Trim() } | Where-Object { $_.Length -gt 0 })
    if ($LASTEXITCODE -ne 0 -or $hashLines.Count -ne 1) { throw 'Remote helper hash readback failed' }
    $hashMatch = [regex]::Match($hashLines[0], '^([0-9a-fA-F]{64})[ \t]+/data/local/tmp/sanguo-readonly-memory-v1$')
    if (-not $hashMatch.Success -or $hashMatch.Groups[1].Value.ToLowerInvariant() -ne $receipt.binary_sha256) {
        throw 'Remote helper hash or filename differs from the local binary'
    }
    $receipt.remote_sha_matches_local = $true
    $receipt.deployed = [bool]$Deploy
}
$encoded = New-Object System.Text.UTF8Encoding($false)
[IO.File]::WriteAllText((Join-Path $outputDirectory 'build-latest.json'), (($receipt | ConvertTo-Json) + "`n"), $encoded)
$receipt | ConvertTo-Json -Compress
