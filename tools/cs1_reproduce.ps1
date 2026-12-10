param([Parameter(Mandatory=$true)][string]$Destination)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$linuxRoot = (wsl -d Ubuntu-24.04 -- wslpath -a (Get-Location).Path).Trim()
if ($LASTEXITCODE -ne 0) { throw "WSL path conversion failed" }
if (Test-Path -LiteralPath $Destination) { throw 'Choose a new test destination; existing evidence will not be overwritten.' }
function Check-Exit { if ($LASTEXITCODE -ne 0) { throw "Previous command failed: $LASTEXITCODE" } }
if (-not (Test-Path output/cs1-stage4/baseline)) {
    python tools/cs1_prepare.py
    Check-Exit
}
wsl -d Ubuntu-24.04 -- bash "$linuxRoot/tools/cs1_deps.sh"
Check-Exit
wsl -d Ubuntu-24.04 -- bash "$linuxRoot/tools/cs1_build.sh"
Check-Exit
wsl -d Ubuntu-24.04 -- bash "$linuxRoot/tools/cs1_policy_build.sh"
Check-Exit
wsl -d Ubuntu-24.04 -- bash "$linuxRoot/tools/cs1_loader_build.sh"
Check-Exit
tools/emulator/fm1-emu.exe --bin output/cs1-stage4/policy-probe/probe.bin --entry 0x02000000 --steps 2000 --dump 0x01c70000 9 > output/cs1-stage4/policy-probe/run.log
Check-Exit
foreach ($mode in @('persistence','admission','staging','loader')) {
    python tools/cs1_virtual_suite.py $mode --destination $Destination
    Check-Exit
}
Write-Host "Virtual suite complete. Compare new summaries with evidence/cs1; full raw laboratory acceptance is not bundled."
