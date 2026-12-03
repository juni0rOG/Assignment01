# Runs the xUnit test suite once and records the cycle in Assignment_2/Test_Evidence/test_runs.csv.
# Every run (including failing builds) is kept verbatim in Test_Evidence/runs/run_NNN.txt.
param(
    [Parameter(Mandatory = $true)][string]$Note,
    [string]$Filter = ''
)

$ErrorActionPreference = 'Stop'
$solutionDir = 'd:\Assignment\shawsat\Programing\CET1004_Project\Assignment_1\Source_Code\NetworkDeviceTracker'
$evidenceDir = 'd:\Assignment\shawsat\Programing\CET1004_Project\Assignment_2\Test_Evidence'
$runsDir = Join-Path $evidenceDir 'runs'
$csvPath = Join-Path $evidenceDir 'test_runs.csv'
New-Item -ItemType Directory -Force -Path $runsDir | Out-Null

if (-not (Test-Path $csvPath)) {
    'Cycle,Timestamp,Commit,Result,Passed,Failed,Total,BuildErrors,Note' | Out-File -FilePath $csvPath -Encoding utf8
}
$cycle = (Import-Csv $csvPath | Measure-Object).Count + 1
$runName = 'run_{0:D3}' -f $cycle
$logPath = Join-Path $runsDir "$runName.txt"

Push-Location $solutionDir
try {
    $commit = (git rev-parse --short HEAD).Trim()
    $dirty = if ((git status --porcelain -- .) -ne $null) { '+uncommitted' } else { '' }
    $testArgs = @('test', 'NetworkDeviceTracker.sln', '--logger', "trx;LogFileName=$runName.trx",
              '--logger', 'console;verbosity=normal', '--results-directory', $runsDir)
    if ($Filter -ne '') { $testArgs += @('--filter', $Filter) }
    # Windows PowerShell 5.1 turns native stderr lines into error records; with 'Stop' they would
    # abort the script, so errors are relaxed while dotnet runs.
    $ErrorActionPreference = 'Continue'
    $output = & dotnet @testArgs 2>&1 | ForEach-Object { "$_" }
    $exitCode = $LASTEXITCODE
    $ErrorActionPreference = 'Stop'
}
finally {
    Pop-Location
}

$header = @(
    "Test cycle : $cycle",
    "Timestamp  : $((Get-Date).ToString('yyyy-MM-dd HH:mm:ss'))",
    "Commit     : $commit$dirty",
    "SDK        : $(dotnet --version)",
    "Note       : $Note",
    "Exit code  : $exitCode",
    ('-' * 70)
)
($header + $output) | Out-File -FilePath $logPath -Encoding utf8

# Parse the summary block printed by 'dotnet test' at normal verbosity:
#   Test Run Successful. | Test Run Failed.
#   Total tests: N / Passed: N / Failed: N
$passed = 0; $failed = 0; $total = 0; $result = 'BUILD FAILED'
foreach ($line in $output) {
    if ($line -match '^\s*Total tests:\s+(\d+)') { $total = [int]$Matches[1] }
    elseif ($line -match '^\s*Passed:\s+(\d+)\s*$') { $passed = [int]$Matches[1] }
    elseif ($line -match '^\s*Failed:\s+(\d+)\s*$') { $failed = [int]$Matches[1] }
}
if ($output -match '^Test Run Successful\.') { $result = 'PASS' }
elseif ($output -match '^Test Run Failed\.') { $result = 'FAIL' }
$buildErrors = ($output | Where-Object { $_ -match ': error [A-Z]+\d+' } | Sort-Object -Unique | Measure-Object).Count

$safeNote = $Note -replace '"', "'"
"$cycle,$((Get-Date).ToString('yyyy-MM-dd HH:mm:ss')),$commit$dirty,$result,$passed,$failed,$total,$buildErrors,""$safeNote""" |
    Out-File -FilePath $csvPath -Encoding utf8 -Append

Write-Output "Cycle $cycle -> $result (passed $passed, failed $failed, total $total, build errors $buildErrors). Log: $logPath"
# Show failing tests and compiler errors so they can be logged in the development log.
$output | Where-Object { $_ -match '^\s+Failed |error [A-Z]+\d+|Assert\.|Expected:|Actual:' } | Select-Object -First 60
