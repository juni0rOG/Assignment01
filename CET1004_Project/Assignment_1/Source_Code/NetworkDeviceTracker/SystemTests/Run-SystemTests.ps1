<#
.SYNOPSIS
    Stage 3 (system) tests for the Network Device Tracker.

.DESCRIPTION
    For every row in system_test_cases.csv this script:
      1. copies a fixture data folder (or the data left by an earlier test, for "@ST-xx" fixtures);
      2. runs the real program with the scripted input file inputs\<TestId>.txt as its keyboard input;
      3. saves the full transcript plus the data files before and after the run;
      4. decides PASS or FAIL automatically by checking the expected output (in order), the file
         checks and the exit code.
    The expected results were written and committed before the tests were first run, and the
    results produced here are never edited by hand. Any later correction to an expected result is
    made in a separate commit and recorded in the development log (for example TD-01).

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File .\SystemTests\Run-SystemTests.ps1
#>
param(
    [string]$EvidenceDir = (Join-Path $PSScriptRoot 'results'),
    [string]$Configuration = 'Release',
    [int]$TimeoutSeconds = 10,
    [switch]$NoBuild
)

$ErrorActionPreference = 'Stop'
$solutionDir = Split-Path $PSScriptRoot -Parent
$projectDir = Join-Path $solutionDir 'NetworkDeviceTracker'
$outputDir = Join-Path $projectDir "bin\$Configuration\net8.0"
$exePath = Join-Path $outputDir 'NetworkDeviceTracker.exe'
$dllPath = Join-Path $outputDir 'NetworkDeviceTracker.dll'
$separator = ' ;; '

if (-not $NoBuild) {
    $ErrorActionPreference = 'Continue'
    & dotnet build (Join-Path $projectDir 'NetworkDeviceTracker.csproj') -c $Configuration --nologo -v q | Out-Host
    $buildExit = $LASTEXITCODE
    $ErrorActionPreference = 'Stop'
    if ($buildExit -ne 0) { throw "Build failed (exit code $buildExit)." }
}
if (-not (Test-Path $exePath)) { throw "Program not found: $exePath" }

$runStamp = (Get-Date).ToString('yyyyMMdd_HHmmss')
$runDir = Join-Path $EvidenceDir "run_$runStamp"
New-Item -ItemType Directory -Force -Path $runDir | Out-Null

# Record exactly what was tested.
Push-Location $solutionDir
try {
    $ErrorActionPreference = 'Continue'
    $commit = (& git rev-parse --short HEAD 2>$null)
    $dirty = if ((& git status --porcelain 2>$null) -ne $null) { ' (with uncommitted changes)' } else { '' }
    $sdk = (& dotnet --version)
    $ErrorActionPreference = 'Stop'
}
finally { Pop-Location }
$hash = (Get-FileHash -Algorithm SHA256 -Path $dllPath).Hash
@(
    "System test run : $runStamp",
    "Date            : $((Get-Date).ToString('yyyy-MM-dd HH:mm:ss'))",
    "OS              : $([Environment]::OSVersion.VersionString)",
    ".NET SDK        : $sdk",
    "Git commit      : $commit$dirty",
    "Program         : $dllPath",
    "Program SHA-256 : $hash",
    "Timeout         : $TimeoutSeconds s per test"
) | Out-File -FilePath (Join-Path $runDir 'run_info.txt') -Encoding utf8

function Get-NonEmptyLineCount([string]$path) {
    if (-not (Test-Path $path)) { return 0 }
    return @(Get-Content -LiteralPath $path | Where-Object { $_.Trim() -ne '' }).Count
}

function Read-FileOrNull([string]$path) {
    if (Test-Path $path) { return [IO.File]::ReadAllText($path) }
    return $null
}

$cases = Import-Csv -Path (Join-Path $PSScriptRoot 'system_test_cases.csv')
$results = @()

foreach ($case in $cases) {
    $id = $case.TestId
    $caseDir = Join-Path $runDir $id
    $dataDir = Join-Path $caseDir 'data'
    $beforeDir = Join-Path $caseDir 'before'
    New-Item -ItemType Directory -Force -Path $dataDir, $beforeDir | Out-Null

    # 1. Prepare the data folder.
    if ($case.Fixture.StartsWith('@')) {
        $source = Join-Path (Join-Path $runDir $case.Fixture.Substring(1)) 'data'
    } else {
        $source = Join-Path (Join-Path $PSScriptRoot 'fixtures') $case.Fixture
    }
    foreach ($name in 'devices.txt', 'activity_log.txt') {
        $file = Join-Path $source $name
        if (Test-Path $file) {
            Copy-Item $file (Join-Path $dataDir $name)
            Copy-Item $file (Join-Path $beforeDir $name)
        }
    }
    if ($case.Setup -eq 'readonly') {
        Set-ItemProperty -Path (Join-Path $dataDir 'devices.txt') -Name IsReadOnly -Value $true
    }
    if ($case.Setup -eq 'readonly-log') {
        $logFile = Join-Path $dataDir 'activity_log.txt'
        if (-not (Test-Path $logFile)) { New-Item -ItemType File -Path $logFile | Out-Null }
        Set-ItemProperty -Path $logFile -Name IsReadOnly -Value $true
    }

    # 2. Run the program with the scripted input.
    $inputPath = Join-Path (Join-Path $PSScriptRoot 'inputs') "$id.txt"
    Copy-Item $inputPath (Join-Path $caseDir 'input.txt')
    # The input file is sent byte for byte (including any byte order mark), exactly as a
    # redirected file would be, so no encoding is added or removed by this script.
    $inputBytes = [IO.File]::ReadAllBytes($inputPath)
    $arguments = if ($case.Args -ne '') { $case.Args } else { "--data-dir `"$dataDir`"" }

    $startInfo = New-Object System.Diagnostics.ProcessStartInfo
    $startInfo.FileName = $exePath
    $startInfo.Arguments = $arguments
    $startInfo.UseShellExecute = $false
    $startInfo.RedirectStandardInput = $true
    $startInfo.RedirectStandardOutput = $true
    $startInfo.RedirectStandardError = $true
    $startInfo.StandardOutputEncoding = [Text.Encoding]::UTF8
    $startInfo.StandardErrorEncoding = [Text.Encoding]::UTF8

    $timer = [Diagnostics.Stopwatch]::StartNew()
    $process = [Diagnostics.Process]::Start($startInfo)
    $stdoutTask = $process.StandardOutput.ReadToEndAsync()
    $stderrTask = $process.StandardError.ReadToEndAsync()
    try {
        # Write to the underlying stream (not the StreamWriter) so no encoding preamble is added.
        $stdin = $process.StandardInput.BaseStream
        $stdin.Write($inputBytes, 0, $inputBytes.Length)
        $stdin.Flush()
        $stdin.Close()
    } catch [System.IO.IOException] {
        # The program may exit before reading its input (e.g. a start-up error).
    }
    $timedOut = -not $process.WaitForExit($TimeoutSeconds * 1000)
    if ($timedOut) { $process.Kill(); $process.WaitForExit() }
    $timer.Stop()
    $exitCode = if ($timedOut) { 'TIMEOUT' } else { $process.ExitCode }
    $transcript = $stdoutTask.Result
    $stderr = $stderrTask.Result
    if ($stderr) { $transcript += "`r`n[stderr]`r`n" + $stderr }

    @(
        "Test        : $id - $($case.Description)",
        "Arguments   : $arguments",
        "Exit code   : $exitCode",
        "Duration    : $($timer.ElapsedMilliseconds) ms",
        ('-' * 70)
    ) + $transcript | Out-File -FilePath (Join-Path $caseDir 'transcript.txt') -Encoding utf8

    Get-ChildItem $dataDir -File | ForEach-Object { $_.IsReadOnly = $false }

    # 3. Check the results.
    $failures = @()

    $position = 0
    foreach ($item in ($case.ExpectedOutput -split [regex]::Escape($separator))) {
        $expected = $item.Trim()
        if ($expected -eq '') { continue }
        if ($expected.StartsWith('NOT ')) {
            # "NOT <text>": the text must not appear anywhere in the output.
            $forbidden = $expected.Substring(4)
            if ($transcript.Contains($forbidden)) { $failures += "output should not contain: '$forbidden'" }
            continue
        }
        $index = $transcript.IndexOf($expected, $position, [StringComparison]::Ordinal)
        if ($index -lt 0) {
            $failures += "output missing (in order): '$expected'"
        } else {
            $position = $index + $expected.Length
        }
    }

    foreach ($item in ($case.FileChecks -split [regex]::Escape($separator))) {
        $check = $item.Trim()
        if ($check -eq '') { continue }
        if ($check -match '^(\S+) (contains|lacks) (.+)$') {
            $content = Read-FileOrNull (Join-Path $dataDir $Matches[1])
            $found = ($content -ne $null) -and $content.Contains($Matches[3])
            if ($Matches[2] -eq 'contains' -and -not $found) { $failures += "file check failed: $check" }
            if ($Matches[2] -eq 'lacks' -and $found) { $failures += "file check failed: $check" }
        } elseif ($check -match '^(\S+) lines (\d+)$') {
            $count = Get-NonEmptyLineCount (Join-Path $dataDir $Matches[1])
            if ($count -ne [int]$Matches[2]) { $failures += "file check failed: $check (actual $count)" }
        } elseif ($check -match '^(\S+) line (\d+) = (.+)$') {
            $lines = @(Get-Content -LiteralPath (Join-Path $dataDir $Matches[1]))
            $lineNumber = [int]$Matches[2]
            $actualLine = if ($lines.Count -ge $lineNumber) { $lines[$lineNumber - 1] } else { '<none>' }
            if ($actualLine -ne $Matches[3]) { $failures += "file check failed: $check (actual '$actualLine')" }
        } elseif ($check -match '^(\S+) unchanged$') {
            $before = Read-FileOrNull (Join-Path $beforeDir $Matches[1])
            $after = Read-FileOrNull (Join-Path $dataDir $Matches[1])
            if ($before -ne $after) { $failures += "file check failed: $check" }
        } elseif ($check -match '^(\S+) missing$') {
            if (Test-Path (Join-Path $dataDir $Matches[1])) { $failures += "file check failed: $check" }
        } else {
            $failures += "unknown file check: $check"
        }
    }

    if ("$exitCode" -ne $case.ExpectedExitCode) {
        $failures += "exit code $exitCode (expected $($case.ExpectedExitCode))"
    }

    $result = if ($failures.Count -eq 0) { 'PASS' } else { 'FAIL' }
    $results += [pscustomobject]@{
        TestId       = $id
        PathIds      = $case.PathIds
        Result       = $result
        ExitCode     = $exitCode
        DurationMs   = $timer.ElapsedMilliseconds
        FailedChecks = ($failures -join ' | ')
    }
    Write-Output ("{0}  {1}  {2}" -f $id, $result, ($failures -join ' | '))
}

$results | Export-Csv -Path (Join-Path $runDir 'system_test_results.csv') -NoTypeInformation -Encoding UTF8
$passed = @($results | Where-Object { $_.Result -eq 'PASS' }).Count
Write-Output ('-' * 70)
Write-Output "System tests: $passed of $($results.Count) passed. Evidence: $runDir"
