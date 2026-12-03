# Development Log: Network Device Tracker

This log records every genuine compile error, failing test and runtime defect found while building the application. Entries are written when the problem is found, before it is fixed. Each entry gives the git commit that holds the faulty ("before") code and the commit that holds the fix ("after"). Test-cycle numbers refer to `Assignment_2/Test_Evidence/test_runs.csv` and the verbatim output in `Assignment_2/Test_Evidence/runs/`.

Process used:
1. Write unit/integration tests from the requirements for one layer.
2. Write the first implementation of that layer.
3. Build and run the tests (`_tools/run-tests.ps1`) and commit the result as it stands.
4. For each failure: record it here (symptom, cause, how it was found), fix it, re-run the tests and commit the fix.

---

## Test cycles 1-2: no defects found
- **Cycle 1** (commit `1ecacad`): the first run of the 105 Models/Validation unit tests passed. No defects in that layer.
- **Cycle 2** (commit `b818a74`): the first run of the Persistence integration tests passed, 122 tests in total.
- **Tooling note (not an application bug):** the helper script `_tools/run-tests.ps1` recorded cycle 1 as "BUILD FAILED". Its pattern expected the minimal-verbosity summary ("Passed! - Failed: 0 …"), but `dotnet test` at normal verbosity prints "Total tests / Passed / Failed". The parser was fixed and the cycle 1 row was corrected from the saved output in `runs/run_001.txt`.
- **Second tooling issue (cycle 3):** Windows PowerShell 5.1 turns native stderr lines into error records, and the script ran with `$ErrorActionPreference = 'Stop'`. So the first failing test (xUnit writes `[FAIL]` to stderr) aborted the script before it logged anything. Fixed by relaxing the error preference while `dotnet test` runs; cycle 3 was then re-run against the same commit.

---

## BUG-01: Read-only flag copied into devices.bak blocks every later save
- **Feature:** Persistence (save / update status), `TextFileDeviceRepository.SaveAll`
- **Found:** 2026-12-02, test cycle 3, commit `2e233f7` (code from `b818a74`)
- **How it was found:** While re-reading `SaveAll` after cycle 2, I noticed that `File.Copy` copies file attributes as well as content. I then wrote integration test **IT-REP-13**:
  1. save once;
  2. make devices.txt read-only and check that the save fails;
  3. make devices.txt writable again and retry the save.
- **Symptom (verbatim test output, `runs/run_003.txt`):**
  ```
  Failed NetworkDeviceTracker.Tests.Integration.TextFileDeviceRepositoryTests.SaveAll_AfterReadOnlyFailure_SucceedsOnceFileIsWritableAgain [173 ms]
   Assert.Null() Failure: Value is not null
  Expected: null
  Actual:   NetworkDeviceTracker.Persistence.DataStoreException: Could not save the devices file '...\devices.txt' - it may be read-only or in use.
  ```
- **Cause:** During the failed save, `File.Copy(devices.txt, devices.bak, overwrite: true)` ran before the failing `File.Move`, and it copied the read-only attribute onto devices.bak. On the retry, `File.Copy` tried to overwrite that read-only devices.bak and threw `UnauthorizedAccessException`. So the save still failed after the user had fixed devices.txt, and the error message pointed at the wrong file.
- **Before (commit `b818a74`):**
  ```csharp
  if (File.Exists(_filePath))
  {
      File.Copy(_filePath, BackupPath, overwrite: true);
  }
  ```

## BUG-02: Unreadable lines written to devices_rejected.txt even when the save fails
- **Feature:** Persistence (corrupt-line recovery), `TextFileDeviceRepository.SaveAll`
- **Found:** 2026-12-02, test cycle 3, commit `2e233f7`
- **How it was found:** Integration test **IT-REP-14** loads a file that contains one bad line, makes devices.txt read-only, and saves.
- **Symptom (verbatim, `runs/run_003.txt`):**
  ```
  Failed NetworkDeviceTracker.Tests.Integration.TextFileDeviceRepositoryTests.SaveAll_FailsWhileBadLinesPending_DoesNotWriteRejectedFile [10 ms]
   Assert.False() Failure
  Expected: False
  Actual:   True
  ```
- **Cause:** The bad lines were appended to devices_rejected.txt (and the pending list cleared) *before* the step that could fail (replacing devices.txt). When the save failed, devices.txt still held the bad line, but it had already been "moved" to the rejected file. Every retry would copy it again, and the count of skipped lines was wrong.
- **Before (commit `b818a74`):**
  ```csharp
  File.WriteAllLines(tempPath, lines);

  if (_skippedLines.Count > 0)
  {
      File.AppendAllLines(RejectedLinesPath, _skippedLines);
      _skippedLines.Clear();
  }

  if (File.Exists(_filePath))
  {
      File.Copy(_filePath, BackupPath, overwrite: true);
  }

  File.Move(tempPath, _filePath, overwrite: true);
  ```

### Fix for BUG-01 and BUG-02 (commit `e13b1cc`, test cycle 4: 124/124 passed)
- **BUG-01 fix:** a new private method `CopyToBackup()` sets devices.bak back to normal (writable) attributes before and after `File.Copy`. A read-only devices.txt can therefore never leave a read-only backup behind.
- **BUG-02 fix:** the rejected lines are now appended only *after* `File.Move` has replaced devices.txt. If the save fails, the bad lines stay in devices.txt and in the pending list, and the rejected file is untouched.
- **After:**
  ```csharp
  File.WriteAllLines(tempPath, lines);

  if (File.Exists(_filePath))
  {
      CopyToBackup();
  }

  File.Move(tempPath, _filePath, overwrite: true);

  // Only after devices.txt has been replaced successfully are the unreadable lines moved
  // to the rejected file; if the save fails they stay in devices.txt and in the pending list.
  if (_skippedLines.Count > 0)
  {
      File.AppendAllLines(RejectedLinesPath, _skippedLines);
      _skippedLines.Clear();
  }
  ...
  private void CopyToBackup()
  {
      if (File.Exists(BackupPath))
      {
          File.SetAttributes(BackupPath, FileAttributes.Normal);
      }

      File.Copy(_filePath, BackupPath, overwrite: true);
      File.SetAttributes(BackupPath, FileAttributes.Normal);
  }
  ```
- **Full diff:** `Debugging_Evidence/diffs/BUG-01_BUG-02_SaveAll.diff`
- **Lessons (draft, for the student to rewrite in their own words):**
  1. A file operation can have side effects beyond its obvious job; `File.Copy` carries attributes across.
  2. In a multi-step save, steps that cannot be undone, such as appending to a log, belong *after* the step most likely to fail.
  3. Error-path tests that "fix the problem and retry" catch bugs that a single failure test misses.

---

## Test cycles 5-6: no defects found
- **Cycle 5** (commit `89b9c62`): the first run of the Services tests passed, 161 tests in total. DeviceIdGenerator, DeviceManager (against `InMemoryDeviceRepository`) and the DeviceManager file-integration tests all passed.
- **Performance** (IT-PERF-01, taken from the TRX file): 10,000 devices, a 402,108-byte file. SaveAll 16 ms, LoadAll 110 ms, AddDevice 115 ms, UpdateDeviceStatus 108 ms.
- **Cycle 6** (commit `258e108`): the UI layer and the Program unit tests passed, 165 tests in total.
- **Smoke run** of the built program with scripted input: view → add (duplicate IP rejected, then accepted) → update → view → invalid option → quit. Everything behaved as expected.

## TD-01: Error in a system test case's expected output (test-specification defect, not a program bug)
- **Feature:** System testing, ST-02 (data persists after a restart)
- **Found:** 2026-12-02, first system-test run `run_20261202_164800`, commit `d57c41d`. Result: 21 of 22 passed.
- **Symptom:** `ST-02 FAIL output missing (in order): 'Total: 4'`
- **Investigation:** I read `ST-02/transcript.txt`. The program was correct: all 4 devices, including Router-99 added by ST-01, were listed after the restart, and the summary read `Total: 4 | online: 1 (25.0%) | offline: 1 (25.0%) | maintenance: 2 (50.0%)`.
- **Cause:** The harness checks expected text *in order*. My expected list was `Router-99 ;; 10.0.0.99 ;; maintenance ;; Total: 4`. But the table is sorted by IP address, so Router-99 (10.0.0.99) is the **last** row and the "maintenance" rows come before it. After matching "Router-99", the next "maintenance" in the transcript was the one in the summary line, which comes *after* "Total: 4", so "Total: 4" could not be found.
- **Fix:** Corrected the expected order in `system_test_cases.csv` to `maintenance ;; Router-99 ;; 10.0.0.99 ;; Total: 4` (matching the documented IP sort order). Then re-ran **all** system tests, not just ST-02.
- **Lesson (draft):** A failing test is not automatically a program bug. The transcript showed that the program met the requirement and that the expectation was wrong. Expected results must take into account every rule that affects the output; here that was the sort order.

---

## Independent code review (2026-12-02)
After 165 unit/integration tests and 22 system tests had passed, I ran an independent review. Four read-only reviewers each took one lens: brief compliance, correctness/edge cases, coding standards, and OOP design. Each reviewer's findings went to an adversarial verifier, which tried to refute them by reading the code and re-running the program.
- **Result:** 24 findings: 15 confirmed, 5 uncertain, 4 refuted.
- **Confirmed defects:**
  - BUG-03, found independently by all four reviewers;
  - BUG-04;
  - BUG-05.
- **Review improvements:** REV-01 to REV-08, listed below.
- **Declined findings:**
  - Renaming `Ui`/`Ip` to `UI`/`IP` (.NET acronym casing) would ripple through every file, diagram and test name for little benefit, and the approved design uses the current names.
  - Comment lines (`#`) being dropped on save is documented behaviour. It is recorded as a known limitation; the previous version stays in devices.bak.
- **Refuted findings:** 4, e.g. "Models and Validation depend on each other". The verifier showed the dependency runs one way only.

Before changing any code, I wrote tests for every confirmed item (commit `7d39e0a`) and ran them against the unchanged code:
- **Test cycle 7:** 4 of 169 tests failed (IT-REP-15 and three UT-PRG-04 cases).
- **System test run `run_20261202_170754`:** 22 of 25 passed. ST-23, ST-24 and ST-25 failed.

## BUG-03: Add checks for damaged lines before reading the file, so they are moved out of devices.txt with no warning
- **Feature:** Add device, `AddDeviceCommand.Execute`
- **Found by:** code review (all four lenses), reproduced by system test **ST-23** (corrupt fixture, then add PC-05)
- **Symptom (run_20261202_170754/ST-23/transcript.txt):** no `[!] 1 line(s) in devices.txt could not be read` warning appeared. The transcript went straight from `New device ID: 66524286` to `[OK] Device 66524286 'PC-05' (10.0.0.60) was added with status online.` Afterwards, `this line was damaged` had been moved to devices_rejected.txt without the user being told.
- **Cause:** `WarnAboutSkippedRecords()` was called *before* `Manager.GenerateNewDeviceId()`, which is the command's first read of devices.txt. The skipped-line count therefore came from the previous command (0 at start-up), not from the current file. The other three commands warn *after* loading, so only Add had this ordering. The duplicate-IP check also cannot see a device on a damaged line, so the user should at least be told such lines exist.
- **Before (commit `7d39e0a`):**
  ```csharp
  Ui.WriteHeading(Title);
  WarnAboutSkippedRecords();

  string id = Manager.GenerateNewDeviceId();
  Ui.WriteLine($"New device ID: {id}");
  ```

## BUG-04: A save that succeeded is reported as failed (and damaged lines lost) when devices_rejected.txt cannot be written
- **Feature:** Persistence, `TextFileDeviceRepository.SaveAll`. This bug was introduced by the BUG-02 fix.
- **Found by:** code review (correctness lens), reproduced by integration test **IT-REP-15** (devices_rejected.txt made read-only)
- **Symptom (runs/run_007.txt):**
  ```
  Failed ...TextFileDeviceRepositoryTests.SaveAll_RejectedFileReadOnly_StopsBeforeReplacingDevicesFile [25 ms]
   Assert.Equal() Failure: Strings differ
  Expected: "12345678|Router-01|10.0.0.1|online\r\nthis "···
  Actual:   "# ID|Name|IPAddress|Status  (one device p"···
  ```
  The save threw `DataStoreException` ("Could not save the devices file"), yet devices.txt *had* already been replaced and the damaged line removed.
- **Cause:** The BUG-02 fix moved the append to devices_rejected.txt to after `File.Move`, but it stayed inside the same `try`. When that append failed:
  - devices.txt was already rewritten;
  - the user was told the save failed;
  - DeviceManager skipped the activity-log entry;
  - the damaged line survived only in devices.bak, which the next save overwrites.
- **Before (commit `7d39e0a`):**
  ```csharp
  File.Move(tempPath, _filePath, overwrite: true);

  if (_skippedLines.Count > 0)
  {
      File.AppendAllLines(RejectedLinesPath, _skippedLines);
      _skippedLines.Clear();
  }
  ```

## BUG-05: A byte order mark at the start of redirected input makes the first menu choice invalid
- **Feature:** Console input, `ConsoleUI.ReadLine`
- **Found by:** code review (correctness lens), reproduced by system test **ST-24**, whose input file starts with the UTF-8 BOM bytes EF BB BF
- **Symptom (run_20261202_170754/ST-24/transcript.txt):** `[X] '﻿3' is not a valid option. Please enter a number from 0 to 5.`. The invisible BOM character stayed attached to the first answer, so every later line of the script went to the wrong prompt.
- **Cause:** .NET does not remove a byte order mark from redirected standard input, and `string.Trim()` does not treat U+FEFF as whitespace. Some Windows tools add a BOM when they save or pipe text as UTF-8. One example is Windows PowerShell 5.1 with the console set to UTF-8, which is what `Process.StandardInput` uses.
- **Related test-harness change:** until now, `Run-SystemTests.ps1` wrote the input as text through a `StreamWriter`. Depending on the console encoding, that could itself add or hide a BOM. The harness now writes the input file's exact bytes to the program's standard input, so the tests control precisely what the program receives.

## Review improvements (not defects, behaviour clarified)
- **REV-01** (usability, ST-25 failed before the change): leaving the device ID blank in Update gave a red `[X] … must be exactly 8 digits` error. Every other prompt treats blank as "cancel". Now blank cancels with `The update was cancelled. Nothing was changed.`, and the prompt says so.
- **REV-02** (UT-PRG-04 failed before the change): unknown command-line options such as `--datadir` or `--data-dir=X` were silently ignored, so a mistyped test option would use the real Data folder. Unknown options now stop the program with a clear message and exit code 1.
- **REV-03:** four comments contradicted the code:
  - the skipped-lines list holds time-stamped descriptions, not raw text;
  - the skipped count is reset after a successful save;
  - the device ID comment was wrong;
  - the "add one subclass" comment missed the array in Program.
- **REV-04:** magic numbers that repeated existing constants were replaced by the named constants: table widths, 255, the menu input length, and the 8-digit ID message.
- **REV-05:** repeated strings now come from one shared constant or helper each: the timestamp format, the ADD/UPDATE action names, the duplicate-IP message and the cancel message.
- **REV-06:** the activity-log write in DeviceManager is now its own statement, no longer hidden inside a return expression. Two unused `FilePath` properties were removed.
- **REV-07:** test-suite consistency:
  - DeviceStatus tests moved to their own class;
  - out-of-pattern test names renamed;
  - a shared `TestData` helper replaces four copies;
  - all test classes sealed;
  - IT-REP-12 put back in order;
  - UT-PRG-03 now checks the exact fallback path.
- **REV-08:** long lines wrapped at about 120 characters, and the empty `catch` blocks given explanatory comments.

### Fixes for BUG-03, BUG-04, BUG-05 and REV-01 to REV-08 (commit `00af193`)
**Regression results:**
- test cycle 8: **169/169 passed**;
- system test run `run_20261202_171242`: **25/25 passed** (ST-23, ST-24 and ST-25 now pass);
- `dotnet format --verify-no-changes`: exit code 0.

**BUG-03 after** (`Debugging_Evidence/diffs/BUG-03_AddDeviceCommand.diff`):
```csharp
Ui.WriteHeading(Title);

// Generating the ID is the first read of devices.txt, so the warning about unreadable lines
// must come after it (see BUG-03 in the development log).
string id = Manager.GenerateNewDeviceId();
WarnAboutSkippedRecords();
Ui.WriteLine($"New device ID: {id}");
```

**BUG-04 after** (`diffs/BUG-04_SaveAll.diff`). The rejected-lines file is opened *before* devices.txt is replaced, and written *after*:
```csharp
using (StreamWriter? rejectedWriter = _skippedLines.Count > 0 ? File.AppendText(RejectedLinesPath) : null)
{
    if (File.Exists(_filePath))
    {
        CopyToBackup();
    }

    File.Move(tempPath, _filePath, overwrite: true);

    if (rejectedWriter is not null)
    {
        foreach (string skippedLine in _skippedLines)
        {
            rejectedWriter.WriteLine(skippedLine);
        }

        _skippedLines.Clear();
    }
}
```
**Knock-on change to test IT-REP-14:** the rejected file is now opened before the replace, so after a failed save an *empty* devices_rejected.txt can exist. IT-REP-14 still checks the original intent, that the damaged line is not copied on a failed save. It now asserts the file does not *contain* the line, rather than that the file does not exist.

**BUG-05 after** (`diffs/BUG-05_ConsoleUI.diff`):
```csharp
public ConsoleUI()
{
    if (Console.IsInputRedirected)
    {
        var reader = new StreamReader(
            Console.OpenStandardInput(), new UTF8Encoding(false), detectEncodingFromByteOrderMarks: true);
        Console.SetIn(reader);
    }
}
```

**Lessons (draft, for the student to rewrite in their own words):**
1. BUG-04 was introduced by the fix for BUG-02. A fix can create a new failure path, so every fix needs its own error-path test.
2. Four independent reviewers found BUG-03. Reading the code with a "when is this value set?" question finds ordering bugs that the happy-path tests never reach.
3. BUG-05 showed that a test harness can hide a problem as well as find one. Making the harness send the exact bytes was what exposed it.

### Additions to earlier entries
- **TD-01:** the fix is commit `649f86d` (expected output corrected). It was followed by system test run `run_20261202_164831` (22/22 passed).
- **BUG-05 before:** commit `7d39e0a`, where ConsoleUI had no constructor and `ReadLine` read redirected input unchanged.
- **Outcome of the five 'uncertain' review findings:**
  - CR-3 (`#` comment lines dropped on save): accepted as a documented limitation.
  - CR-5 (unknown command-line options): implemented as REV-02.
  - CS-7 (log write hidden in a return expression): implemented as part of REV-06.
  - CS-9 (`Ui`/`Ip` acronym casing): declined, since it would change every file and diagram for little benefit.
  - CS-13 (harness header did not mention TD-01): implemented, and the header now says corrections are separate logged commits.

## Code freeze (2026-12-02)
- Tag `v1.0-freeze` on commit `00af193`.
- Final evidence at that point: test cycle 9 (169/169) and system run `run_20261202_171328` (25/25).

---

## Final quality-assurance review (2026-12-02 to 2026-12-03)
An AI-assisted QA review (five checkers: requirements, UML, pseudocode, evidence integrity, rubric) read the finished documents against the code and evidence. Its findings covered both the documents and the tests.
- **Documents:**
  - four Assignment 1 flowcharts still showed behaviour from before the review fixes;
  - some UML details were imprecise;
  - the class count was wrong (21, not 22);
  - some report statements overclaimed.

  All were corrected and the documents regenerated.
- **Tests (QA-01, QA-02):**
  - Three paths had no test: an Add whose save fails, a failed activity-log write after a successful save, and the 15-entry log limit.
  - UT-SUM-01 and IT-REP-02 asserted less than the report claimed.
  - UT-PRG-04 and IT-REP-15 logged nothing to quote.

## TD-02: ST-02 could pass even if the persisted status had been lost (test-specification defect)
- **Feature:** System testing, ST-02 (persistence after a restart)
- **Found by:** the QA review.
- **Problem:** after TD-01, ST-02 checked `maintenance ;; Router-99 ;; 10.0.0.99 ;; Total: 4`. The standard fixture already contains Printer-03 in maintenance, so the 'maintenance' check would pass even if Gateway-01's update from ST-01 had not been saved.
- **Fix (commit `37f761f`):** ST-02 now requires `Gateway-01 ;; maintenance ;; Router-99 ;; 10.0.0.99 ;; Total: 4 | online: 1 (25.0%) | offline: 1 (25.0%) | maintenance: 2 (50.0%)` and checks that line 2 of devices.txt reads `11111111|Gateway-01|10.0.0.1|maintenance`.
- **Result:** passed in the final run.

## QA test additions (commits `37f761f` and `578dc9e`; application code unchanged)
- **Commit `37f761f`, committed before execution:**
  - New: IT-MGR-07, ST-26 (Add with read-only devices.txt), ST-27 (Add with read-only activity_log.txt) and ST-28 (17 log entries, only the newest 15 shown).
  - Stronger assertions in UT-SUM-01 and IT-REP-02.
  - Logged output added to UT-PRG-04 and IT-REP-15.
  - Harness: a `readonly-log` setup and `NOT <text>` output checks.
- **Commit `578dc9e`:** a line-ending fix for system_test_cases.csv (python had doubled the carriage returns on the four new lines). Whitespace only, also made before execution.
- **Test cycle 10:** 170/170 passed.
- **System run `run_20261203_091709`:** 28/28 passed.
- **New defects:** none. The paths that had never run before (the failed log write and the Add save failure) behaved exactly as designed.
- **App code unchanged:** `git diff v1.0-freeze v1.0-submission -- NetworkDeviceTracker/` is empty.
- **Tags:** `v1.0-submission` on `578dc9e` marks the final test suite; the application code is still the code tagged `v1.0-freeze`.
- **Coverage on the final commit:** 555/920 lines (60.3%), 221/316 branches (69.9%). The log-warning line in DeviceManager is now covered.
