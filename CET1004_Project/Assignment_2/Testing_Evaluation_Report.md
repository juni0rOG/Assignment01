# Software Testing &amp; Evaluation Report

**CET1004 Assignment 2: Testing &amp; Evaluation Document**  
**Network Device Tracker (Assignment 1 application)**  

Student name: [Student Name]  
Student ID: [Student ID]  
Module: CET1004  
University of Sunderland  
December 2026  

## Contents

- [Introduction](#introduction)
- [1. Testing](#1-testing)
  - [1.1 Test strategy](#11-test-strategy)
  - [1.2 The three-stage testing process](#12-the-three-stage-testing-process)
  - [1.3 Testing run charts (execution paths)](#13-testing-run-charts-execution-paths)
  - [1.4 Regression run chart (results over time)](#14-regression-run-chart-results-over-time)
  - [1.5 Types of testing applied](#15-types-of-testing-applied)
  - [1.6 Path coverage](#16-path-coverage)
  - [1.7 Test case table](#17-test-case-table)
  - [1.8 Results summary and code coverage](#18-results-summary-and-code-coverage)
- [2. Debugging](#2-debugging)
  - [2.1 How errors were found and fixed](#21-how-errors-were-found-and-fixed)
  - [2.2 Debugging table](#22-debugging-table)
  - [2.3 Other problems found and changes made](#23-other-problems-found-and-changes-made)
- [3. Evaluation](#3-evaluation)
  - [3.1 Testing summary](#31-testing-summary)
  - [3.2 Software quality assessment](#32-software-quality-assessment)
  - [3.3 Testing and debugging review](#33-testing-and-debugging-review)
  - [3.4 Improvements and recommendations](#34-improvements-and-recommendations)
  - [3.5 Learning reflection](#35-learning-reflection)
- [References](#references)
- [Appendix A: Evidence index](#appendix-a-evidence-index)
- [Appendix B: Automated test results by test class](#appendix-b-automated-test-results-by-test-class)
- [Appendix C: Transcript of the brief's scenario (ST-01)](#appendix-c-transcript-of-the-briefs-scenario-st-01)

## Introduction

This report tests, debugs and evaluates the Network Device Tracker built for Assignment 1: a C# (.NET 8) console application that adds devices with unique 8-digit IDs, rejects duplicate IP addresses, updates device statuses in devices.txt and lists all devices. The application code tested is the submitted code, tagged v1.0-freeze in the project's git history (commit aea56b1); the final test suite is tagged v1.0-submission (commit 5accc12), which adds tests but does not change the application. Every result in this report comes from saved evidence: xUnit result files, scripted runs of the real program and the development log written while the program was built. Every 'Actual output' value in Table 8 was copied automatically from those files.

*Table 1: Summary of the test effort*

| Item | Value |
|---|---|
| Application under test | NetworkDeviceTracker 1.0.0 (application code: tag v1.0-freeze, commit aea56b1; final tests: tag v1.0-submission, commit 5accc12) |
| Environment | Windows 11 Pro, .NET SDK 8.0.428, xUnit 2.5.3, Windows PowerShell 5.1 (system tests) |
| Automated tests (stages 1 and 2) | 170 tests: 142 unit, 28 integration; final run 170/170 passed (run_010.trx) |
| System tests (stage 3) | 28 scripted runs of the real program; final run 28/28 passed (run_20261203_091709) |
| Defects found and fixed | 5 program defects (BUG-01 to BUG-05), 2 test-specification errors (TD-01, TD-02), 3 test-tool problems |

## 1. Testing

### 1.1 Test strategy

The aim of testing was to show, with repeatable evidence, that every requirement of Scenario 3 works, that invalid input and file problems are handled without crashing or losing data, and that the extra features work. Testing was effective and systematic rather than exhaustive: every execution path of every feature (Section 1.3) is covered by at least one test, and input values were chosen using boundary value analysis and equivalence partitioning rather than by trying everything (Myers, Sandler and Badgett, 2012).

- **Tests written with the code, layer by layer:** for each layer (models, persistence, services, user interface) the tests were written from the requirements before or alongside the code, then run. Every completed run was recorded as a numbered test cycle (Section 1.4).
- **Risk-based focus:** the riskiest code is the file handling (an error there can lose data) and the input validation (the program's only defence against bad data), so these received the most tests, including deliberately broken, read-only and missing files.
- **Expected results fixed in advance:** every system test and its expected output was committed to git before it was run for the first time, and the harness decides PASS/FAIL automatically. An expected result could only be changed in a separate, logged commit with a recorded reason (TD-01, TD-02).
- **Independent review (AI-assisted):** after all tests passed, the code was reviewed by four AI reviewer agents, each with one checklist (brief compliance, correctness, coding standards, OOP design). Each finding was then checked by a separate verifier that re-read the code and re-ran the program. Every confirmed defect or behaviour change (BUG-03 to BUG-05, REV-01, REV-02) first got a failing test, then a fix; code-quality items (REV-03 to REV-08) were checked by the build, dotnet format and regression. A second AI-assisted quality-assurance review of the finished evidence found untested paths, which were then tested (Section 2.3).
- **Regression:** after every fix the whole suite was run again.

Entry criteria for each cycle: the solution builds with zero warnings (warnings are treated as errors). Exit criteria for release: 100% of automated and system tests pass on the frozen commit, every path in the run charts is covered, and no known defect is open.

### 1.2 The three-stage testing process

*Table 2: Three-stage testing process*

| Stage | What is tested | How | Tests | Final result |
|---|---|---|---|---|
| 1. Unit testing | Each class on its own: Ipv4Address, Device, InputValidator, StatusSummary, DeviceIdGenerator, DeviceManager, Program.ResolveDataDirectory | xUnit tests (Microsoft, 2024). DeviceManager is isolated from the disk with an InMemoryDeviceRepository and random IDs are controlled with a FakeRandom (test doubles). | 142 | 142/142 passed |
| 2. Integration testing | Classes working together with real files: DeviceManager + TextFileDeviceRepository + ActivityLog | xUnit tests, each in its own temporary folder: restart simulation, in-place update, missing / damaged / read-only / BOM files, 10,000-device performance test. | 28 | 28/28 passed |
| 3. System testing | The complete program as a user runs it, against the requirements | Run-SystemTests.ps1 starts the real program with a fresh copy of test data and types scripted input; the transcript, exit code and data files before/after are saved and checked automatically. | 28 | 28/28 passed |

### 1.3 Testing run charts (execution paths)

A run chart was drawn for every feature showing each path the program can take. Every path ends in a numbered outcome (for example P-ADD-4) that lists the tests covering it. Each decision point is a yes/no question, so each chart has one more path than it has decisions; this matches the number of independent paths given by McCabe's cyclomatic complexity (McCabe, 1976). The charts were checked against the code; 34 of the 35 paths are executed by at least one test. The exception is P-MENU-7, the menu's defensive catch-all for unexpected errors, which no test can trigger without changing the code. P-ADD-8 (DeviceManager rejecting an add after the questions) is tested at DeviceManager level only, because it needs another program to change devices.txt at the same moment.

*Table 3: Paths per feature*

| Feature (menu option) | Decisions | Paths | Path IDs |
|---|---|---|---|
| Start-up and main menu | 7 | 8 | P-START-1, P-MENU-1 to P-MENU-7 |
| 1 Add a new device | 8 | 9 | P-ADD-1 to P-ADD-9 |
| 2 Update a device's status | 8 | 9 | P-UPD-1 to P-UPD-9 |
| 3 View all devices | 2 | 3 | P-VIEW-1 to P-VIEW-3 |
| 4 Search devices (extra) | 2 | 3 | P-SRCH-1 to P-SRCH-3 |
| 5 View activity log (extra) | 1 | 2 | P-LOG-1, P-LOG-2 |
| Persistence between runs | 0 | 1 | P-PER-1 |
| Total | 28 | 35 |  |

*The charts follow on landscape pages (Figures 1-5).*

![Run chart: start-up and main menu](Run_Charts/run_chart_main_menu.png)

*Figure 1: Run chart: start-up and main menu*

![Run chart: Add a new device](Run_Charts/run_chart_add_device.png)

*Figure 2: Run chart: Add a new device*

![Run chart: Update a device's status](Run_Charts/run_chart_update_status.png)

*Figure 3: Run chart: Update a device's status*

![Run charts: View all devices and persistence](Run_Charts/run_chart_view_persistence.png)

*Figure 4: Run charts: View all devices and persistence*

![Run charts: Search and Activity log](Run_Charts/run_chart_search_log.png)

*Figure 5: Run charts: Search and Activity log*

### 1.4 Regression run chart (results over time)

Every completed execution of the automated suite was recorded with its git commit (the aborted first attempt at cycle 3, see TOOL-02, and the separate coverage runs are not listed). The chart below is drawn from that record. It shows the suite growing layer by layer and the two cycles in which new tests exposed real problems (cycle 3: BUG-01 and BUG-02; cycle 7: BUG-04 and the REV-02 behaviour change), each followed by a passing regression cycle after the fix. Cycle 10 is the final run, with the tests added after the QA review.

![Regression run chart (from test_runs.csv)](Run_Charts/regression_run_chart.png)

*Figure 6: Regression run chart (from test_runs.csv)*

*Table 4: Test cycles (table view of the chart)*

| Cycle | Commit | Result | Passed | Failed | What was run |
|---|---|---|---|---|---|
| 1 | ce2d7ce | PASS | 105 | 0 | first run of models + validation unit tests (row corrected from run_001.txt after fixing the runner summary parser) |
| 2 | c4210be | PASS | 122 | 0 | first run of persistence integration tests |
| 3 | ebc6dcf | FAIL | 122 | 2 | new repository error-recovery tests IT-REP-13/14 against unchanged SaveAll |
| 4 | ebc6dcf+uncommitted | PASS | 124 | 0 | regression after fixing BUG-01 (read-only backup) and BUG-02 (rejected-lines ordering) |
| 5 | 71637fd | PASS | 161 | 0 | first run of services unit + integration tests |
| 6 | bb0711f | PASS | 165 | 0 | first full build including UI layer + Program unit tests |
| 7 | 4e0d51f | FAIL | 165 | 4 | code-review tests IT-REP-15 and UT-PRG-04 against unchanged code |
| 8 | aea56b1 | PASS | 169 | 0 | regression after BUG-03/04/05 fixes and review improvements |
| 9 | aea56b1 | PASS | 169 | 0 | FINAL evidence run at tag v1.0-freeze (stages 1 and 2) |
| 10 | 5accc12 | PASS | 170 | 0 | QA test additions (IT-MGR-07, stronger UT-SUM-01/IT-REP-02, logging in UT-PRG-04/IT-REP-15); app code unchanged since v1.0-freeze |

### 1.5 Types of testing applied

*Table 5: Testing types*

| Type | Purpose | Where it was applied (examples) |
|---|---|---|
| Functional | Does the feature do what the brief says? | Every P-...-1 'normal' path: ST-01, UT-MGR-02, IT-MGR-01 |
| Boundary value | Values on, just inside and just outside each limit | Octets 0/255/256, IDs of 7/8/9 digits, names of 30/31 characters, menu 0/5/6, 0 devices, ID range 10000000/99999999 |
| Equivalence partitioning | One representative from each class of invalid input | IP with 3 parts, 5 parts, letters, sign, leading zero |
| Negative / error handling | Wrong input and broken environments are handled safely | Invalid choices, read-only file, missing file, damaged lines, end of input, BOM, bad command line |
| Integration | Classes work together with real files | IT-MGR-01 to 06, IT-REP-01 to 15, IT-LOG-01 to 05 |
| System (end-to-end) | The real program meets the requirements | ST-01 to ST-25 |
| Regression | Fixed bugs stay fixed; nothing else broke | IT-REP-13/14/15, ST-23/24/25; full suite after every fix |
| Performance | Speed with a large data file | IT-PERF-01 (10,000 devices) |
| Usability (review) | Messages are clear, consistent and cancellable | Transcript review; ST-25 (consistency fix REV-01) |

Testing types applied to each feature:

*Table 6: Testing types per feature*

| Feature | Functional | Boundary | Equivalence / negative | Error handling | Integration / system | Regression |
|---|---|---|---|---|---|---|
| Start-up and menu | ST-01 | UT-VAL-04, ST-15 | ST-15, UT-PRG-04 | ST-16, ST-17, ST-22 | ST-24 | ST-24 (BUG-05) |
| Add device | ST-01, UT-MGR-02 | UT-IP-02/03, UT-VAL-02, ST-21 | ST-03, ST-04, UT-IP-04/05/07 | ST-05, ST-17, ST-26, ST-27 | IT-MGR-01, IT-MGR-04 | ST-23 (BUG-03) |
| Update status | ST-01, UT-MGR-07 | UT-VAL-01, ST-07 | ST-09, UT-MGR-10 | ST-18, IT-MGR-05, IT-MGR-07 | IT-MGR-02 | IT-REP-13 (BUG-01) |
| View all | ST-01, UT-MGR-11 | ST-12, UT-SUM-01 | UT-DEV-08 | ST-13, IT-REP-05 | ST-02 | - |
| Search | ST-19, UT-MGR-12 | ST-19 (blank) | ST-19 (no match) | - | ST-19 | - |
| Activity log | ST-20, IT-MGR-03 | IT-LOG-04 (empty), ST-28 (17 entries) | - | IT-LOG-05, ST-27 (read-only) | IT-LOG-01..03 | - |
| File persistence | IT-REP-02, ST-02 | IT-REP-01 (no file) | IT-REP-08 (duplicates) | IT-REP-06/07/09/14 | IT-PERF-01 | IT-REP-14/15 (BUG-02/04) |

### 1.6 Path coverage

34 of the 35 paths are covered by at least one passing test; the remaining one, P-MENU-7, is explained in Section 1.3. The system-test result is read from the final run.

*Table 7: Path coverage matrix*

| Path | Outcome | Covering tests | System test result |
|---|---|---|---|
| P-START-1 | Unknown or incomplete command-line option: error, exit code 1 | ST-22, UT-PRG-02, UT-PRG-04 | ST-22 Pass |
| P-MENU-1 | Valid option 1-5: run the feature, then show the menu again | ST-01, ST-24 | ST-01 Pass, ST-24 Pass |
| P-MENU-2 | Whole number outside 0-5: error, menu again | ST-15, UT-VAL-04 | ST-15 Pass |
| P-MENU-3 | Not a whole number (text, blank, decimal): error, menu again | ST-15, UT-VAL-04 | ST-15 Pass |
| P-MENU-4 | 0 = Quit: 'Goodbye!', exit code 0 | ST-01, ST-15 | ST-01 Pass, ST-15 Pass |
| P-MENU-5 | Input ends: warning, 'Goodbye!', exit code 0 | ST-16, ST-17 | ST-16 Pass, ST-17 Pass |
| P-MENU-6 | File error inside an option: error message, menu again | ST-18, ST-26, IT-MGR-05, IT-REP-09 | ST-18 Pass, ST-26 Pass |
| P-MENU-7 | Unexpected error inside an option: message, menu again (defensive catch-all) | None: no test can trigger it without changing the code | not tested |
| P-ADD-1 | Valid name and unused IP: saved as online, logged, confirmation | ST-01, ST-21, ST-23, UT-MGR-02, IT-MGR-01, IT-MGR-04 | ST-01 Pass, ST-21 Pass, ST-23 Pass |
| P-ADD-2 | Invalid name: error, asked again | ST-03, UT-VAL-02, UT-MGR-05 | ST-03 Pass |
| P-ADD-3 | Invalid IP format: error, asked again | ST-04, UT-IP-03..07, UT-MGR-05 | ST-04 Pass |
| P-ADD-4 | IP already used: error naming the device, asked again | ST-05, UT-MGR-03, UT-MGR-04, IT-MGR-06 | ST-05 Pass |
| P-ADD-5 | Blank name: cancelled, nothing saved | ST-06 | ST-06 Pass |
| P-ADD-6 | Blank IP: cancelled, nothing saved | ST-05 | ST-05 Pass |
| P-ADD-7 | Save fails (read-only devices.txt): error, nothing saved | ST-26, IT-REP-09 | ST-26 Pass |
| P-ADD-8 | DeviceManager re-check rejects (file changed by another program): error, nothing saved | UT-MGR-03, UT-MGR-06 (manager level only) | - |
| P-ADD-9 | Saved, but the activity log cannot be written: confirmation + warning | ST-27, IT-MGR-07 | ST-27 Pass |
| P-UPD-1 | Found, new status chosen: record rewritten in place, logged, confirmation | ST-01, ST-09, ST-14, UT-MGR-07, IT-MGR-02 | ST-01 Pass, ST-09 Pass, ST-14 Pass |
| P-UPD-2 | ID not exactly 8 digits: error, back to menu | ST-07, UT-VAL-01, UT-MGR-10 | ST-07 Pass |
| P-UPD-3 | ID not found: 'was not found', back to menu | ST-08, UT-MGR-08 | ST-08 Pass |
| P-UPD-4 | Status choice not 1-3: error, asked again | ST-09, UT-VAL-05 | ST-09 Pass |
| P-UPD-5 | Same status as now: 'No change was made' | ST-10, UT-MGR-09, UT-DEV-05 | ST-10 Pass |
| P-UPD-6 | Blank status: cancelled, nothing changed | ST-11 | ST-11 Pass |
| P-UPD-7 | Save fails (read-only file): error, data unchanged | ST-18, IT-MGR-05 | ST-18 Pass |
| P-UPD-8 | Blank ID: cancelled, nothing changed | ST-25 | ST-25 Pass |
| P-UPD-9 | Saved, but the activity log cannot be written: confirmation + warning | IT-MGR-07 | - |
| P-VIEW-1 | Devices stored: table sorted by IP + status summary | ST-01, ST-02, ST-21, UT-MGR-11, UT-SUM-02 | ST-01 Pass, ST-02 Pass, ST-21 Pass |
| P-VIEW-2 | No devices / no file: 'No devices recorded yet' | ST-12, UT-SUM-01, IT-REP-01 | ST-12 Pass |
| P-VIEW-3 | Damaged lines: warning, valid devices still shown | ST-13, ST-14, ST-23, IT-REP-05, IT-REP-06 | ST-13 Pass, ST-14 Pass, ST-23 Pass |
| P-SRCH-1 | Matches found: table + count | ST-19, UT-MGR-12 | ST-19 Pass |
| P-SRCH-2 | No match: warning | ST-19, UT-MGR-12 | ST-19 Pass |
| P-SRCH-3 | Blank search text: warning | ST-19 | ST-19 Pass |
| P-LOG-1 | Entries exist: the most recent (up to 15) shown, oldest first | ST-20, ST-28, IT-LOG-03 | ST-20 Pass, ST-28 Pass |
| P-LOG-2 | Log empty or missing: 'The activity log is empty' | ST-20, IT-LOG-04 | ST-20 Pass |
| P-PER-1 | Program restarted: all saved data is read back | ST-02, IT-MGR-01, IT-REP-02 | ST-02 Pass |

### 1.7 Test case table

Test IDs: UT = stage 1 unit test, IT = stage 2 integration test, ST = stage 3 system test. The 'Actual output' column is copied automatically from the evidence: for UT/IT rows it is the value the test logged in the final result file (run_010.trx); for ST rows it is the exact line(s) from the program's saved transcript in the final system test run. Random device IDs therefore appear exactly as generated in that run.

*Table 8: Test case table (55 rows covering 53 tests)*

| Test ID | Function (path) | Type | Input | Expected output | Actual output (from evidence) | Pass / Fail | Notes |
|---|---|---|---|---|---|---|---|
| UT-IP-01 | Ipv4Address.TryParse<br>(P-ADD-1) | Functional | "  172.16.5.4  " (spaces around) | Accepted; stored as "172.16.5.4" | <code>Input '  172.16.5.4  ' -&gt; ok=True, address='172.16.5.4', error=''</code> | Pass | Spaces are trimmed once. |
| UT-IP-02 | Ipv4Address.TryParse<br>(P-ADD-1) | Boundary (valid edges) | "0.0.0.0"<br>"255.255.255.255" | Both accepted | <code>Input '0.0.0.0' -&gt; ok=True, address='0.0.0.0', error=''</code><br><code>Input '255.255.255.255' -&gt; ok=True, address='255.255.255.255', error=''</code> | Pass | Lowest and highest octet values. |
| UT-IP-03 | Ipv4Address.TryParse<br>(P-ADD-3) | Boundary (just outside) | "256.1.1.1"<br>"1.1.1.256" | Rejected: part is larger than 255 | <code>Input '256.1.1.1' -&gt; ok=False, error='Part 1 of the IP address (256) is larger than 255.'</code><br><code>Input '1.1.1.256' -&gt; ok=False, error='Part 4 of the IP address (256) is larger than 255.'</code> | Pass | 256 = one above the maximum. |
| UT-IP-04 | Ipv4Address.TryParse<br>(P-ADD-3) | Equivalence (invalid class) | "192.168.1"<br>"1.2.3.4." | Rejected: must have exactly 4 numbers | <code>Input '192.168.1' -&gt; ok=False, error='An IP address must have exactly 4 numbers separated by dots, e.g. 192.168.1.10.'</code><br><code>Input '1.2.3.4.' -&gt; ok=False, error='An IP address must have exactly 4 numbers separated by dots, e.g. 192.168.1.10.'</code> | Pass | IPAddress.TryParse would accept short forms. |
| UT-IP-05 | Ipv4Address.TryParse<br>(P-ADD-3) | Negative | "192.168.+1.1"<br>"192.168. 1.1" | Rejected: part must be a whole number 0-255 | <code>Input '192.168.+1.1' -&gt; ok=False, error='Part 3 of the IP address ("+1") must be a whole number from 0 to 255.'</code><br><code>Input '192.168. 1.1' -&gt; ok=False, error='Part 3 of the IP address (" 1") must be a whole number from 0 to 255.'</code> | Pass | Sign and inner space are not digits. |
| UT-IP-07 | Ipv4Address.TryParse<br>(P-ADD-3) | Negative | "192.168.01.1" | Rejected: must not start with a zero | <code>Input '192.168.01.1' -&gt; ok=False, error='Part 3 of the IP address ("01") must not start with a zero.'</code> | Pass | Avoids octal ambiguity. |
| UT-IP-08 | Ipv4Address.ToUInt32 | Calculation | "192.168.1.10"<br>"255.255.255.255" | 3232235786<br>4294967295 | <code>Input '192.168.1.10' -&gt; 3232235786</code><br><code>Input '255.255.255.255' -&gt; 4294967295</code> | Pass | Base-256 place values. |
| UT-IP-09 | Ipv4Address.ToUInt32<br>(P-VIEW-1) | Boundary (sign bit) | 128.0.0.0 vs<br>127.255.255.255 | 128.0.0.0 has the larger value | <code>128.0.0.0 -&gt; 2147483648, 127.255.255.255 -&gt; 2147483647</code> | Pass | Would fail if an int were used. |
| UT-VAL-01 | InputValidator.IsValidDeviceId<br>(P-UPD-2) | Boundary | "1234567" (7)<br>"12345678" (8)<br>"123456789" (9) | False / True / False | <code>Id '1234567' -&gt; False</code><br><code>Id '12345678' -&gt; True</code><br><code>Id '123456789' -&gt; False</code> | Pass | On-, below- and above-boundary. |
| UT-VAL-02 | InputValidator.IsValidDeviceName<br>(P-ADD-2) | Boundary + negative | 30 chars<br>31 chars<br>"Router\|01" | True / False (too long) / False ('\|') | <code>Name 'ABCDEFGHIJABCDEFGHIJABCDEFGHIJ' -&gt; True ''</code><br><code>Name 'ABCDEFGHIJABCDEFGHIJABCDEFGHIJK' -&gt; False 'The device name must be 30 characters or fewer (you entered 31).'</code><br><code>Name 'Router&#124;01' -&gt; False 'The device name contains '&#124;'. Use only letters, digits, spaces, '-', '_' or '.'.'</code> | Pass | '\|' is the file separator. |
| UT-VAL-04 | InputValidator.TryParseMenuChoice<br>(P-MENU-2/3) | Boundary + equivalence | "0", "6", "abc", " 3 "<br>(range 0-5) | ok 0 / rejected / rejected / ok 3 | <code>Menu input '0' -&gt; ok=True, choice=0</code><br><code>Menu input '6' -&gt; ok=False, choice=0</code><br><code>Menu input 'abc' -&gt; ok=False, choice=0</code><br><code>Menu input ' 3 ' -&gt; ok=True, choice=3</code> | Pass |  |
| UT-SUM-01 | StatusSummary<br>(P-VIEW-2) | Boundary (zero) | No devices | Total 0 and 0.0% for every status (no division by zero) | <code>Total: 0 &#124; online: 0 (0.0%) &#124; offline: 0 (0.0%) &#124; maintenance: 0 (0.0%)</code> | Pass |  |
| UT-SUM-03 | StatusSummary<br>(P-VIEW-1) | Calculation | 1 online, 1 offline,<br>1 maintenance | 33.3% each, dot as decimal point | <code>Total: 3 &#124; online: 1 (33.3%) &#124; offline: 1 (33.3%) &#124; maintenance: 1 (33.3%)</code> | Pass | The three percentages add up to 99.9% (rounding). |
| UT-GEN-01 | DeviceIdGenerator<br>(P-ADD-1) | Functional (property) | 1,000 IDs from a seeded Random | All 8 digits, no repeats | <code>Generated 1000 unique IDs, e.g. 16007224</code> | Pass |  |
| UT-GEN-04 | DeviceIdGenerator<br>(P-ADD-1) | Functional | Random returns 12345678 (used) twice, then 23456789 | Returns 23456789 after 3 attempts | <code>Attempts: 3, result: 23456789</code> | Pass | FakeRandom test double. |
| UT-MGR-03 | DeviceManager.AddDevice<br>(P-ADD-4) | Functional | Add 87654321 Switch-02 with 192.168.1.1 (used by 12345678 Router-01) | Rejected, message names 12345678 (Router-01); nothing saved | <code>The IP address 192.168.1.1 is already used by device 12345678 (Router-01).</code> | Pass | InMemoryDeviceRepository. |
| UT-MGR-09 | DeviceManager.UpdateDeviceStatus<br>(P-UPD-5) | Functional | Set 11111111 (offline) to offline | "No change was made"; not saved | <code>Device 11111111 is already offline. No change was made.</code> | Pass |  |
| UT-MGR-11 | DeviceManager.GetAllDevices<br>(P-VIEW-1) | Functional | IPs 10.0.0.10, 128.0.0.1, 10.0.0.2, 127.255.255.255 | Numeric order | <code>10.0.0.2, 10.0.0.10, 127.255.255.255, 128.0.0.1</code> | Pass | Text order would put 10.0.0.10 first. |
| UT-DEV-08 | Device.TryParseRecord<br>(P-VIEW-3) | Negative | Unknown status;<br>4-digit ID | Both rejected (False) | <code>Line '12345678&#124;Router&#124;10.0.0.1&#124;broken' -&gt; ok=False</code><br><code>Line '1234&#124;Router&#124;10.0.0.1&#124;online' -&gt; ok=False</code> | Pass |  |
| UT-PRG-04 | Program.ResolveDataDirectory<br>(P-START-1) | Negative | --datadir C:\temp; --data-dir=C:\temp; extra option | ArgumentException for each | <code>Args [--datadir C:\temp] -&gt; ArgumentException: Unknown option '--datadir'. The only option is --data-dir &lt;folder&gt;.</code><br><code>Args [--data-dir C:\temp --extra] -&gt; ArgumentException: Unknown option '--extra'. The only option is --data-dir &lt;folder&gt;.</code><br><code>Args [--data-dir=C:\temp] -&gt; ArgumentException: Unknown option '--data-dir=C:\temp'. The only option is --data-dir &lt;folder&gt;.</code> | Pass | Added after review (REV-02). |
| IT-REP-02 | TextFileDeviceRepository<br>(P-PER-1) | Integration (persistence) | Save 2 devices; new repository object loads | Same 2 devices, same fields | <code># ID&#124;Name&#124;IPAddress&#124;Status  (one device per line)</code><br><code>12345678&#124;Router-01&#124;192.168.1.1&#124;online</code><br><code>87654321&#124;Switch-02&#124;192.168.1.2&#124;maintenance</code> | Pass | File content shown as actual. |
| IT-MGR-02 | DeviceManager + repository<br>(P-UPD-1) | Integration | Update 11111111 to maintenance in a 4-line file | Only line 3 changes; same order and count | <code># ID&#124;Name&#124;IPAddress&#124;Status  (one device per line)</code><br><code>33333333&#124;Printer-03&#124;10.0.0.30&#124;online</code><br><code>11111111&#124;Router-01&#124;10.0.0.1&#124;maintenance</code><br><code>22222222&#124;Switch-02&#124;10.0.0.2&#124;offline</code> | Pass | 'Updating the existing record'. |
| IT-REP-05 | TextFileDeviceRepository<br>(P-VIEW-3) | Error handling | File with 2 valid and 4 damaged lines | 2 loaded, 4 skipped; no crash | <code>Loaded 2, skipped 4</code> | Pass |  |
| IT-REP-09 | TextFileDeviceRepository<br>(P-MENU-6) | Error handling | devices.txt set read-only, then save | DataStoreException; file unchanged; no .tmp left | <code>Message: Could not save the devices file 'C:\Users\junio\AppData\Local\Temp\NetworkDeviceTracker.Tests\f02466af836f49c1aac6ff22371c26b9\devices.txt' - it may be read-only or in use.</code> | Pass |  |
| IT-REP-13 | TextFileDeviceRepository | Regression (BUG-01) | Read-only save fails; file made writable; retry | Retry succeeds | <code>Retry error: &lt;none&gt;</code> | Pass | Failed in cycle 3 before the fix. |
| IT-REP-15 | TextFileDeviceRepository | Regression (BUG-04) | devices_rejected.txt read-only; save with 1 damaged line | DataStoreException; devices.txt unchanged; line still pending | <code>Exception: DataStoreException; devices.txt unchanged: True; lines still waiting to be moved: 1</code> | Pass | Failed in cycle 7 before the fix. |
| IT-MGR-03 | DeviceManager + ActivityLog<br>(P-LOG-1) | Integration | Add a device, then set it offline | Two log lines: ADD, then UPDATE online -&gt; offline | <code>2026-12-03 09:16:56 &#124; ADD    &#124; 34382180 &#124; Router-01 192.168.1.1 online</code><br><code>2026-12-03 09:16:56 &#124; UPDATE &#124; 34382180 &#124; online -&gt; offline</code> | Pass |  |
| IT-MGR-07 | DeviceManager + ActivityLog<br>(P-ADD-9, P-UPD-9) | Error handling | activity_log.txt read-only; add, then update | Both saved; each message ends with the log warning; log unchanged | <code>Device 12345678 'Router-01' (10.0.0.1) was added with status online. (Warning: the activity log could not be updated.)</code><br><code>Device 12345678 (Router-01) status changed: online -&gt; offline. (Warning: the activity log could not be updated.)</code> | Pass | Added after the QA review. |
| IT-PERF-01 | Whole data layer | Performance | 10,000 devices | Each add/update under 2,000 ms | <code>Devices: 10000, file size: 402108 bytes</code><br><code>SaveAll: 44 ms, LoadAll: 197 ms, AddDevice: 249 ms, UpdateDeviceStatus: 274 ms</code> | Pass | Measured with Stopwatch. |
| ST-01 | Add a new device<br>(P-ADD-1) | System (functional) | 1 / Router-99 / 10.0.0.99 | New 8-digit ID shown first; confirmation with status online | <code>New device ID: 38506685</code><br><code>[OK] Device 38506685 'Router-99' (10.0.0.99) was added with status online.</code> | Pass | Brief narrative. |
| ST-01 | Update status<br>(P-UPD-1) | System (functional) | 2 / 11111111 / 3 | Confirmation; record stays on line 2 of devices.txt | <code>[OK] Device 11111111 (Gateway-01) status changed: online -&gt; maintenance.</code><br><code>devices.txt line 2: 11111111&#124;Gateway-01&#124;10.0.0.1&#124;maintenance</code> | Pass | File line checked by harness. |
| ST-01 | View all devices<br>(P-VIEW-1) | System (functional) | 3 | Table with the new device and a summary | <code>VIEW ALL DEVICES</code><br><code>38506685  Router-99                       10.0.0.99        online</code><br><code>Total: 4 &#124; online: 1 (25.0%) &#124; offline: 1 (25.0%) &#124; maintenance: 2 (50.0%)</code> | Pass | Sorted by IP address. |
| ST-02 | Persistence<br>(P-PER-1) | System (persistence) | Restart on ST-01's data; 3 | Router-99 listed and Gateway-01 still maintenance | <code>11111111  Gateway-01                      10.0.0.1         maintenance</code><br><code>38506685  Router-99                       10.0.0.99        online</code><br><code>Total: 4 &#124; online: 1 (25.0%) &#124; offline: 1 (25.0%) &#124; maintenance: 2 (50.0%)</code><br><code>devices.txt line 2: 11111111&#124;Gateway-01&#124;10.0.0.1&#124;maintenance</code> | Pass | Separate process; check strengthened (TD-02). |
| ST-03 | Add: device name<br>(P-ADD-2) | Negative + boundary | "Bad\|Name", 31-char name, then "PC-01" | Two errors, then accepted | <code>[X] The device name contains '&#124;'. Use only letters, digits, spaces, '-', '_' or '.'.</code><br><code>[X] The device name must be 30 characters or fewer (you entered 31).</code><br><code>[OK] Device 52774345 'PC-01' (10.0.0.50) was added with status online.</code> | Pass |  |
| ST-04 | Add: IP address<br>(P-ADD-3) | Negative + boundary | 10.0.0 / 10.0.0.256 / 10.0.0.01 / abc.def.ghi.jkl | A specific error for each; asked again | <code>[X] An IP address must have exactly 4 numbers separated by dots, e.g. 192.168.1.10.</code><br><code>[X] Part 4 of the IP address (256) is larger than 255.</code><br><code>[X] Part 4 of the IP address ("01") must not start with a zero.</code><br><code>[X] Part 1 of the IP address ("abc") must be a whole number from 0 to 255.</code> | Pass | Then 10.0.0.51 accepted. |
| ST-05 | Add: duplicate IP<br>(P-ADD-4, P-ADD-6) | Functional | PC-03 / 10.0.0.1 / (blank) | Error naming device 11111111 (Gateway-01); blank cancels | <code>[X] The IP address 10.0.0.1 is already used by device 11111111 (Gateway-01). Please enter a different address.</code><br><code>[!] Adding the device was cancelled. Nothing was saved.</code> | Pass | File unchanged. |
| ST-07 | Update: ID format<br>(P-UPD-2) | Negative + boundary | 1234567 (7 digits); abcdefgh | Error, back to menu (twice) | <code>[X] A device ID must be exactly 8 digits, e.g. 12345678. Returning to the menu.</code><br><code>[X] A device ID must be exactly 8 digits, e.g. 12345678. Returning to the menu.</code> | Pass |  |
| ST-08 | Update: ID not found<br>(P-UPD-3) | Functional | 99999999 | "Device 99999999 was not found", back to menu | <code>[!] Device 99999999 was not found. Returning to the menu.</code> | Pass | As the brief requires. |
| ST-09 | Update: status choice<br>(P-UPD-4) | Negative + boundary | 4, online, then 2 | Two errors, then offline saved | <code>[X] '4' is not a valid choice. Please enter 1, 2 or 3.</code><br><code>[X] 'online' is not a valid choice. Please enter 1, 2 or 3.</code><br><code>[OK] Device 11111111 (Gateway-01) status changed: online -&gt; offline.</code> | Pass |  |
| ST-10 | Update: same status<br>(P-UPD-5) | Functional | 22222222 (offline) / 2 | "already offline. No change was made" | <code>[!] Device 22222222 is already offline. No change was made.</code> | Pass | Log stays empty. |
| ST-12 | View: no data file<br>(P-VIEW-2) | Boundary (empty) | 3 with no devices.txt | "No devices recorded yet" | <code>No devices recorded yet. Choose option 1 to add one.</code> | Pass | File not created by viewing. |
| ST-13 | View: damaged line<br>(P-VIEW-3) | Error handling | 3 with one damaged line in devices.txt | Warning, valid devices still listed | <code>[!] 1 line(s) in devices.txt could not be read and were ignored. They will be moved to devices_rejected.txt the next time the file is saved.</code><br><code>11111111  Gateway-01                      10.0.0.1         online</code><br><code>Total: 2 &#124; online: 1 (50.0%) &#124; offline: 1 (50.0%) &#124; maintenance: 0 (0.0%)</code> | Pass |  |
| ST-15 | Main menu<br>(P-MENU-2, P-MENU-3) | Negative + boundary | 6, -1, abc, (blank), 1.5 | Error for each; menu shown again | <code>[X] '6' is not a valid option. Please enter a number from 0 to 5.</code><br><code>[X] '-1' is not a valid option. Please enter a number from 0 to 5.</code><br><code>[X] 'abc' is not a valid option. Please enter a number from 0 to 5.</code><br><code>[X] '' is not a valid option. Please enter a number from 0 to 5.</code><br><code>[X] '1.5' is not a valid option. Please enter a number from 0 to 5.</code> | Pass |  |
| ST-16 | Main menu: end of input<br>(P-MENU-5) | Error handling | 3, then input ends (no 0) | Closes cleanly, exit code 0 | <code>[!] No more input was received, so the application will close.</code><br><code>Goodbye!</code> | Pass | Exit code 0. |
| ST-18 | Update: read-only file<br>(P-UPD-7, P-MENU-6) | Error handling | devices.txt read-only; 2 / 11111111 / 3 | Error shown; data unchanged; menu continues | <code>[X] Could not save the devices file 'D:\Assignment\shawsat\Programing\CET1004_Project\Assignment_2\Test_Evidence\system\run_20261203_091709\ST-18\data\devices.txt' - it may be read-only or in use.</code><br><code>The operation was not completed. Please check the data file and try again.</code> | Pass |  |
| ST-19 | Search (extra)<br>(P-SRCH-1/2/3) | Functional | gate; 10.0.0.; zzz; (blank) | 1 match; 3 matches; none; warning | <code>1 device(s) found.</code><br><code>3 device(s) found.</code><br><code>[!] No devices match 'zzz'.</code><br><code>[!] No search text was entered.</code> | Pass |  |
| ST-20 | Activity log (extra)<br>(P-LOG-1/2) | Functional | 5; add Laptop-07; 5 | Empty message, then the new ADD entry | <code>The activity log is empty. Adding or updating a device creates an entry.</code><br><code>2026-12-03 09:17:21 &#124; ADD    &#124; 39718803 &#124; Laptop-07 10.0.0.70 online</code><br><code>Showing the last 1 entry.</code> | Pass |  |
| ST-21 | Add + view<br>(P-ADD-1, P-VIEW-1) | Boundary (valid edges) | 30-char name with 255.255.255.255; Zero-Host 0.0.0.0 | Both accepted; 0.0.0.0 listed first, 255.255.255.255 last | <code>[OK] Device 46257603 'ABCDEFGHIJABCDEFGHIJABCDEFGHIJ' (255.255.255.255) was added with status online.</code><br><code>[OK] Device 97913977 'Zero-Host' (0.0.0.0) was added with status online.</code><br><code>97913977  Zero-Host                       0.0.0.0          online</code><br><code>11111111  Gateway-01                      10.0.0.1         online</code><br><code>46257603  ABCDEFGHIJABCDEFGHIJABCDEFGHIJ  255.255.255.255  online</code> | Pass |  |
| ST-22 | Start-up<br>(P-START-1) | Error handling | --data-dir with no folder | Clear error; exit code 1 | <code>[X] The application could not start: --data-dir must be followed by a folder path.</code> | Pass | Exit code 1. |
| ST-23 | Add with damaged file<br>(P-ADD-1, P-VIEW-3) | Regression (BUG-03) | 1 / PC-05 / 10.0.0.60 (corrupt fixture) | Warning before the questions; line moved to devices_rejected.txt | <code>[!] 1 line(s) in devices.txt could not be read and were ignored. They will be moved to devices_rejected.txt the next time the file is saved.</code><br><code>New device ID: 75545569</code><br><code>[OK] Device 75545569 'PC-05' (10.0.0.60) was added with status online.</code> | Pass | Failed before the fix. |
| ST-24 | Main menu input<br>(P-MENU-1) | Regression (BUG-05) | BOM bytes EF BB BF + "3", then 0 | Choice 3 accepted; devices listed | <code>VIEW ALL DEVICES</code><br><code>11111111  Gateway-01                      10.0.0.1         online</code> | Pass | Failed before the fix. |
| ST-25 | Update: blank ID<br>(P-UPD-8) | Usability | 2 / (blank) | Cancelled message (not an error) | <code>[!] The update was cancelled. Nothing was changed.</code> | Pass | Added after review (REV-01). |
| ST-26 | Add: read-only file<br>(P-ADD-7, P-MENU-6) | Error handling | devices.txt read-only; 1 / PC-09 / 10.0.0.90 | Error shown; nothing saved; menu continues | <code>New device ID: 77714477</code><br><code>[X] Could not save the devices file 'D:\Assignment\shawsat\Programing\CET1004_Project\Assignment_2\Test_Evidence\system\run_20261203_091709\ST-26\data\devices.txt' - it may be read-only or in use.</code><br><code>The operation was not completed. Please check the data file and try again.</code> | Pass | Added after the QA review. |
| ST-27 | Add: read-only log<br>(P-ADD-9) | Error handling | activity_log.txt read-only; 1 / PC-10 / 10.0.0.91 | Device saved; confirmation ends with the log warning | <code>[OK] Device 78649168 'PC-10' (10.0.0.91) was added with status online. (Warning: the activity log could not be updated.)</code> | Pass | Added after the QA review. |
| ST-28 | Activity log limit<br>(P-LOG-1) | Boundary | 5 with 17 log entries | Only the newest 15 (entries 3-17) shown; 1 and 2 not shown | <code>2026-01-01 09:00:03 &#124; ADD    &#124; 90000003 &#124; Log-Entry-03 192.168.50.3 online</code><br><code>2026-01-01 09:00:17 &#124; ADD    &#124; 90000017 &#124; Log-Entry-17 192.168.50.17 online</code><br><code>Showing the last 15 entries.</code> | Pass | Harness also checks 01/02 are absent. |

### 1.8 Results summary and code coverage

All 55 rows of Table 8 passed, as did all 170 automated tests and all 28 system tests on the frozen code. Statement and branch coverage of the automated tests (stages 1 and 2) was measured with Coverlet on the same commit:

*Table 9: Code coverage (Coverlet, automated tests only)*

| Part of the program | Lines covered by stages 1-2 | Comment |
|---|---|---|
| Domain model: Ipv4Address, Device, StatusSummary, OperationResult | 71/71 (100%), 53/53 (100%), 34/34 (100%), 15/15 (100%) | Fully covered |
| Validation and ID generation: InputValidator, DeviceIdGenerator | 68/68 (100%), 16/16 (100%) | Fully covered |
| Business logic: DeviceManager | 114/120 (95%) | Uncovered: blank-search guard, GetRecentActivity and LastSkippedRecordCount; these are run by system tests ST-19, ST-20 and ST-13 instead |
| Persistence: TextFileDeviceRepository, ActivityLog | 101/118 (86%), 37/48 (77%) | Uncovered: constructor argument checks and rare I/O catch blocks (a file locked during reading, a temporary file that cannot be deleted) |
| User interface: Program.Main, ConsoleUI, MainMenu, the 5 commands | 0% by stages 1-2 (except Program.ResolveDataDirectory) | Tested by the 28 system tests instead (not measured by the coverage tool) |
| Whole program | 555/920 lines (60%), 221/316 branches (70%) |  |

## 2. Debugging

### 2.1 How errors were found and fixed

All debugging was recorded in a development log at the moment each problem was found, before it was fixed (Debugging_Evidence/Development_Log.md). The entries record the commit with the faulty code, the verbatim test output, the cause and the commit with the fix. The before/after code in Table 10 is copied word for word from those commits, and full diffs are kept in Debugging_Evidence/diffs. The process for every defect was:

1. Reproduce it with a test that fails against the unchanged code (a failing test is the proof that the bug is real).
2. Read the failing assertion or the saved transcript to locate the cause (xUnit's Expected/Actual message, the program's own [X] message, and the data files saved before and after each system test).
3. Fix the cause, not the symptom, and add a comment where the reason is not obvious.
4. Run the whole suite again (regression) and commit the fix (the fixes from the code review were committed together in aea56b1).

No step-by-step debugger (breakpoints) was needed: in every case the test output and the saved files showed where the problem was. Two kinds of problem were deliberately kept apart from program defects: mistakes in the tests themselves (TD-01, TD-02) and problems in the test tools (Table 11).

### 2.2 Debugging table

*Table 10: Debugging table*

| Error ID | Feature | Problem | Fix / Solution (before and after code) | Notes |
|---|---|---|---|---|
| BUG-01 | File persistence: saving<br>(TextFileDeviceRepository.SaveAll) | After one save failed because devices.txt was read-only, every later save also failed, even after the file was made writable again.<br>Found: while re-reading SaveAll after its first passing cycle, I noticed that File.Copy also copies file attributes; new test IT-REP-13 confirmed it (cycle 3, commit ebc6dcf).<br>Cause: the backup devices.bak became read-only and could not be overwritten. | <code>Before (commit c4210be):</code><br><code>if (File.Exists(_filePath))</code><br><code>{</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>File.Copy(_filePath, BackupPath, overwrite: true);</code><br><code>}</code><br><br><code>After (commit e0a80b3):</code><br><code>if (File.Exists(_filePath))</code><br><code>{</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>CopyToBackup();</code><br><code>}</code><br><code>...</code><br><code>private void CopyToBackup()</code><br><code>{</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>if (File.Exists(BackupPath))</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>{</code><br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<code>File.SetAttributes(BackupPath, FileAttributes.Normal);</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>}</code><br><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>File.Copy(_filePath, BackupPath, overwrite: true);</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>File.SetAttributes(BackupPath, FileAttributes.Normal);</code><br><code>}</code> | Retested: cycle 4, 124/124.<br>A file operation can have side effects beyond its main job. A test that 'fixes the problem and retries' found what a single failure test could not. |
| BUG-02 | File persistence: damaged-line recovery<br>(SaveAll) | Lines that could not be read were copied to devices_rejected.txt before the step that can fail. When the save failed they were copied anyway (and again on every retry), although devices.txt still held them.<br>Found: test IT-REP-14, written at the same time as IT-REP-13 (cycle 3). | <code>Before (commit c4210be):</code><br><code>File.WriteAllLines(tempPath, lines);</code><br><br><code>if (_skippedLines.Count &gt; 0)</code><br><code>{</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>File.AppendAllLines(RejectedLinesPath, _skippedLines);</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>_skippedLines.Clear();</code><br><code>}</code><br><br><code>if (File.Exists(_filePath))</code><br><code>{ ... }</code><br><br><code>File.Move(tempPath, _filePath, overwrite: true);</code><br><br><code>After (commit e0a80b3):</code><br><code>File.Move(tempPath, _filePath, overwrite: true);</code><br><br><code>// Only after devices.txt has been replaced successfully are the unreadable lines moved</code><br><code>// to the rejected file; if the save fails they stay in devices.txt and in the pending list.</code><br><code>if (_skippedLines.Count &gt; 0)</code><br><code>{</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>File.AppendAllLines(RejectedLinesPath, _skippedLines);</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>_skippedLines.Clear();</code><br><code>}</code> | Retested: cycle 4.<br>Steps that cannot be undone belong after the step most likely to fail. (This fix later caused BUG-04.) |
| BUG-03 | Add a new device<br>(AddDeviceCommand.Execute) | When Add was the first action, no warning about damaged lines was shown, and the damaged record was silently moved out of devices.txt on the next save.<br>Found: AI-assisted code review (all four reviewers); reproduced by system test ST-23.<br>Cause: the warning was checked before the file had been read in this command, so it used a count of 0. | <code>Before (commit 4e0d51f):</code><br><code>Ui.WriteHeading(Title);</code><br><code>WarnAboutSkippedRecords();</code><br><br><code>string id = Manager.GenerateNewDeviceId();</code><br><code>Ui.WriteLine($"New device ID: {id}");</code><br><br><code>After (commit aea56b1):</code><br><code>Ui.WriteHeading(Title);</code><br><br><code>// Generating the ID is the first read of devices.txt, so the warning about unreadable lines</code><br><code>// must come after it (see BUG-03 in the development log).</code><br><code>string id = Manager.GenerateNewDeviceId();</code><br><code>WarnAboutSkippedRecords();</code><br><code>Ui.WriteLine($"New device ID: {id}");</code> | Retested: ST-23 PASS.<br>An ordering bug that the happy-path tests never reached. The IP address on a damaged line is still not known to the duplicate check (a known limitation), but the user is now warned. |
| BUG-04 | File persistence: saving<br>(SaveAll) | If devices_rejected.txt could not be written (read-only or open in another program), a save that had already replaced devices.txt was reported as failed. The damaged lines were then left only in devices.bak (overwritten by the next save), and DeviceManager would skip the activity-log entry.<br>Found: code review; reproduced by IT-REP-15 (cycle 7).<br>Cause: introduced by the BUG-02 fix (the append came after the move but inside the same try). | <code>Before (commit 4e0d51f): the BUG-02 'After' code above.</code><br><br><code>After (commit aea56b1):</code><br><code>using (StreamWriter? rejectedWriter =</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>_skippedLines.Count &gt; 0 ? File.AppendText(RejectedLinesPath) : null)</code><br><code>{</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>if (File.Exists(_filePath))</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>{</code><br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<code>CopyToBackup();</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>}</code><br><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>File.Move(tempPath, _filePath, overwrite: true);</code><br><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>if (rejectedWriter is not null)</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>{</code><br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<code>foreach (string skippedLine in _skippedLines)</code><br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<code>{</code><br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<code>rejectedWriter.WriteLine(skippedLine);</code><br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<code>}</code><br><br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<code>_skippedLines.Clear();</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>}</code><br><code>}</code> | Retested: cycle 8, 169/169.<br>IT-REP-14 adjusted: an empty rejected file may now exist after a failed save; the test still checks that the line is not copied.<br>A fix can create a new failure path. (The 'using' line is wrapped here to fit the table.) |
| BUG-05 | Console input<br>(ConsoleUI) | When the program's input came from a file that starts with a UTF-8 byte order mark (BOM), the first answer was rejected (shown as '[BOM]3' is not a valid option), so the requested device list was never shown.<br>Found: code review; reproduced by ST-24.<br>Cause: .NET does not remove a BOM from redirected input, and Trim() does not remove it either. | <code>Before (commit 4e0d51f): ConsoleUI had no constructor, so redirected input was read as-is by:</code><br><code>public string ReadLine(string prompt)</code><br><code>{</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>Console.Write(prompt);</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>string? input = Console.ReadLine();</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>...</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>return input.Trim();</code><br><code>}</code><br><br><code>After (commit aea56b1), new constructor:</code><br><code>public ConsoleUI()</code><br><code>{</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>if (Console.IsInputRedirected)</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>{</code><br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<code>var reader = new StreamReader(</code><br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<code>Console.OpenStandardInput(), new UTF8Encoding(false), detectEncodingFromByteOrderMarks: true);</code><br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<code>Console.SetIn(reader);</code><br>&nbsp;&nbsp;&nbsp;&nbsp;<code>}</code><br><code>}</code> | Retested: ST-24 PASS.<br>The test harness was also changed to send the input file's exact bytes; previously it could add or hide a BOM itself. |
| TD-01 | System test ST-02 (test case, not program) | ST-02 failed on its first run: "output missing (in order): 'Total: 4'".<br>The transcript showed the program was correct; the expected output listed 'maintenance' after 'Router-99', but the table is sorted by IP and Router-99 (10.0.0.99) is the last row. | <code>Before (expected):</code><br><code>Router-99 ;; 10.0.0.99 ;; maintenance ;; Total: 4</code><br><br><code>After (commit 71ee61d):</code><br><code>maintenance ;; Router-99 ;; 10.0.0.99 ;; Total: 4</code> | Re-ran all system tests.<br>A failing test is not automatically a program bug; check the expectation too. |
| TD-02 | System test ST-02 (test case, not program) | The QA review noticed that ST-02's 'maintenance' check would also pass if the update from ST-01 had been lost, because the fixture already contains another device in maintenance. | <code>Before:</code><br><code>maintenance ;; Router-99 ;; 10.0.0.99 ;; Total: 4</code><br><br><code>After (commit e7c48b8):</code><br><code>Gateway-01 ;; maintenance ;; Router-99 ;; 10.0.0.99 ;;</code><br><code>Total: 4 &#124; ... &#124; maintenance: 2 (50.0%)</code><br><code>+ file check: devices.txt line 2 = 11111111&#124;Gateway-01&#124;10.0.0.1&#124;maintenance</code> | Passed in the final run.<br>A test can pass for the wrong reason; expectations must be specific enough to fail when the behaviour is wrong. |

### 2.3 Other problems found and changes made

*Table 11: Tooling problems and review improvements*

| ID | Area | Problem | Solution |
|---|---|---|---|
| TOOL-01 | Test runner script | Cycle 1 was recorded as 'BUILD FAILED' although all 105 tests passed: the script expected a different summary format. | Parser fixed; cycle 1 corrected from its saved output (runs/run_001.txt). |
| TOOL-02 | Test runner script | In Windows PowerShell 5.1 the first failing test (xUnit writes to stderr) stopped the script before it saved the results. | Error preference relaxed while dotnet test runs; cycle 3 re-run on the same commit. |
| TOOL-03 | System test harness | Input was sent as text through a StreamWriter, which could add or hide a byte order mark depending on the console. | Input files are now sent byte for byte (this exposed BUG-05). |
| REV-01 | Update (usability) | A blank device ID gave a red error while every other prompt treats blank as cancel. | Blank now cancels; ST-25 added (failed before the change). |
| REV-02 | Start-up | Unknown command-line options were silently ignored. | Rejected with a clear message and exit code 1; UT-PRG-04. |
| REV-03 to REV-08 | Code quality | Comments that contradicted the code, repeated magic numbers and strings, a hidden side effect, dead properties, inconsistent test names, long lines. | Fixed in commit aea56b1; dotnet format reports no issues. |
| QA-01 | Test coverage | The final QA review found paths with no test: an Add whose save fails, a failed activity-log write after a successful save, and the 15-entry log limit. | Tests ST-26, ST-27, ST-28 and IT-MGR-07 added (commit e7c48b8) and run in cycle 10: all passed first time, so no new defects. |
| QA-02 | Test quality | Some expected results claimed more than the tests checked (UT-SUM-01, IT-REP-02) and two tests logged nothing to quote (UT-PRG-04, IT-REP-15). | Assertions and logged output added in the same commit. |
| QA-03 | Assignment 1 documents | Four flowcharts still showed behaviour from before the review fixes, and some UML details were imprecise. | Flowcharts and UML regenerated from the final code. |

## 3. Evaluation

### 3.1 Testing summary

Every requirement of Scenario 3 was met on the final version: all 170 automated tests and all 28 system tests pass, and 34 of the 35 execution paths are covered (Section 1.3). Table 12 summarises each feature.

*Table 12: Feature results*

| Feature | Paths | Result | Defects found during testing | Observations |
|---|---|---|---|---|
| Add a new device (FR1) | 9 | All pass | BUG-03 | Generated ID shown before the questions; duplicate IPs always rejected, including with extra spaces. |
| Update status (FR2) | 9 | All pass | BUG-01, BUG-02, BUG-04 (in the save it uses) | Record stays on its line (IT-MGR-02); not-found and same-status handled. |
| View all devices (FR3) | 3 | All pass | None (TD-01 was a test error) | Numeric IP sort and summary percentages correct. |
| Menu, quit and start-up (FR4, FR5) | 8 | All pass (P-MENU-7 untested) | BUG-05 | Every invalid choice handled; closes cleanly when input ends. |
| Search (FR6, extra) | 3 | All pass | None | Case-insensitive name and partial-IP search. |
| Activity log (FR7, extra) | 2 | All pass | None | A failed log write leaves the saved change in place and warns the user (IT-MGR-07, ST-27). |
| Persistence (NFR) | 1 + error paths | All pass | BUG-01, BUG-02, BUG-04 | Data survives restarts; damaged lines are kept in devices_rejected.txt. |

Patterns and unexpected behaviour:

- **Defects clustered in error-handling code.** Four of the five defects (BUG-01, 02, 04 and 05) were in code that only runs when something goes wrong: a read-only or locked file, or unusual input bytes. No defect was found in a normal 'happy path'. This matches the decision to concentrate testing on file handling, and suggests error paths deserve the most attention in future work too.
- **A fix introduced a new defect.** BUG-04 was created by the fix for BUG-02. It was only caught because the independent review re-examined the changed code, which shows why regression testing and review after every fix matter.
- **Tests only find what they look for.** All 165 tests passed before the review, yet the review found three more real defects (BUG-03, 04, 05), each in a situation no test had been designed for.
- **Not every failure is a program bug.** One failure (TD-01) was a mistake in the expected result, one test (TD-02) checked less than it claimed, and three problems were in the test tools themselves (TOOL-01 to TOOL-03).
- **Untested paths were found by review, not by testing.** The final QA review found paths no test had run; the new tests for them all passed first time, which raised confidence without finding new defects.
- **Rounding:** with one device in each status the percentages show 33.3% each, which adds up to 99.9%. This is correct rounding to one decimal place, not an error, but a user could notice it.

### 3.2 Software quality assessment

The assessment uses four of the product quality characteristics of ISO/IEC 25010 (ISO/IEC, 2011), as summarised by Sommerville (2016).

#### Reliability

Strengths: no test, including end of input, read-only and missing files, damaged lines, a byte order mark and invalid command-line options, made the program crash or lose data. Saves go through a temporary file and replace devices.txt in one step, the previous version is kept as devices.bak, and unreadable lines are kept in devices_rejected.txt rather than deleted. Weaknesses: there is no file locking, so two copies of the program running at the same time could overwrite each other's changes (last save wins); only one backup generation is kept; IP addresses on unreadable (damaged) lines are not known to the duplicate check, although the user is warned; comment lines added to devices.txt by hand are not kept when it is next saved (they remain in devices.bak); and the 'secure' part of the client's request is only partly met, because the data is protected against corruption but not against unauthorised reading (no access control or encryption).

#### Usability

Strengths: a numbered menu, an example in every prompt, a 'leave blank to cancel' option at every data-entry question (name, IP address, device ID, status), specific error messages (for example, which part of an IP address is wrong and which device already uses an address), and messages marked [OK], [!] or [X] as well as coloured, so they are clear without colour. Weaknesses: the full menu is printed again after every action, so the screen scrolls a lot; there is no way to delete a device or correct a name or IP address; long lists are not paged; file error messages include the full file path, which is long; and only IPv4 is supported.

#### Maintainability

Strengths: a layered design with one responsibility per class (21 classes, 1 interface, 1 enum); one MenuCommand subclass per menu option, so a new option needs one new class; storage hidden behind IDeviceRepository; XML comments on every public member; zero compiler warnings (warnings are errors); no formatting issues reported by dotnet format; and 170 automated tests that make changes safe. Weaknesses: the user-interface classes have no automated unit tests (0% coverage by stages 1-2) and rely on the system tests; the Device model depends on the static InputValidator; and the reliance on exact message text in the system tests means rewording a message requires updating the tests.

#### Performance

Measured on the final version with 10,000 devices (IT-PERF-01, logged output): Devices: 10000, file size: 402108 bytes; SaveAll: 44 ms, LoadAll: 197 ms, AddDevice: 249 ms, UpdateDeviceStatus: 274 ms. Typical networks of tens or hundreds of devices are therefore handled instantly. The design reloads the whole file for every operation, which keeps the data always up to date and the code simple, but the time grows in proportion to the number of devices; for hundreds of thousands of devices a database would be needed.

### 3.3 Testing and debugging review

The strategy was effective. Re-reading SaveAll after its first passing test cycle prompted two error-recovery tests (IT-REP-13 and IT-REP-14), which failed straight away and exposed BUG-01 and BUG-02. The automated system-test harness, with expected results fixed before the first run and PASS/FAIL decided by the script, made the system tests repeatable (each full run takes seconds) and removed the temptation to accept 'nearly right' output. Saving the data files before and after each run made file-related failures easy to diagnose, and keeping a log at the time each bug was found, with the commit numbers, meant the before/after code in Table 10 could be copied exactly from git rather than reconstructed.

The main weakness was that the tests were written together with the code, so they shared the same blind spots: three defects survived 165 passing tests and were only found by the AI-assisted review, and the later QA review still found paths with no test. The user-interface code is not covered by unit tests, and the system tests check text messages, which makes them sensitive to wording changes. Colour output and the real interactive feel cannot be checked by redirected system tests, so a short manual run is still needed.

Unresolved issues: no known defect is open. The first review also left five findings marked 'uncertain'. Three were implemented anyway: rejecting unknown command-line options (REV-02), making the activity-log write a separate statement (REV-06), and documenting the TD-01 correction in the system test script. One, '#' comment lines being dropped on save, was accepted as a documented limitation. One, renaming Ui/Ip to UI/IP, was declined because it would change every diagram for little benefit. Path P-MENU-7 remains untested (Section 1.3). The known limitations by design are no file locking for simultaneous users, a single backup generation, comment lines not kept on save, IP addresses on damaged lines not protected, IPv4 only, and no access control or encryption.

### 3.4 Improvements and recommendations

- **Delete and edit:** add menu options to remove a device and to correct its name or IP address (the repository already supports rewriting the file).
- **Concurrency and storage:** open devices.txt with an exclusive lock while saving, or move to SQLite behind the existing IDeviceRepository interface; nothing else in the program would need to change.
- **Security:** require a login for changes and encrypt the data file, so the client's 'secure' requirement is fully met.
- **IPv6 and status checks:** support IPv6 addresses, and optionally 'ping' devices to suggest their status automatically.
- **Usability:** clear the screen between actions in interactive use only, page long lists, and allow sorting by name or status.
- **Testing:** run the tests automatically on every commit (continuous integration), measure coverage of the system tests as well, add unit tests for the commands by passing a text reader/writer into ConsoleUI, and ask a second person to write some of the test cases to reduce shared blind spots.

### 3.5 Learning reflection

*[DRAFT FOR THE STUDENT: this section must be rewritten in your own words before submission. The points below are prompts based on what actually happened in this project.]*

- Writing tests before or alongside the code changed how the code was written: for example, passing Random into DeviceIdGenerator so that a test can force a collision.
- Boundary values (255/256, 7/8/9 digits, 30/31 characters) were where the rules had to be most precise; writing them down as tests forced exact decisions about what is valid.
- Passing tests are not proof of no bugs: 165 passing tests did not reveal BUG-03, 04 and 05.
- A fix needs its own test, because the fix for BUG-02 created BUG-04.
- Keeping a log at the time a bug is found, with the commit and the exact error output, makes the debugging record accurate and the lessons clearer.
- Evaluation means stating weaknesses honestly (for example the lack of file locking), not only strengths.

## References

## Appendix A: Evidence index

The files below are supporting material kept with the project and available on request; the key excerpts are already included in Tables 8 and 10 and in Appendix C.

*Table 13: Evidence index*

| Evidence | Location (Assignment_2 folder) |
|---|---|
| Final automated test results (stages 1-2) | Test_Evidence/runs/run_010.trx and run_010.txt |
| All test cycles | Test_Evidence/test_runs.csv and Test_Evidence/runs/run_001 ... run_010 |
| Final system test run (stage 3) | Test_Evidence/system/run_20261203_091709/ (one folder per test: input, transcript, data before/after) |
| Earlier system test runs | Test_Evidence/system/run_20261202_164800 (TD-01), run_20261202_170754 (BUG-03/05 before fix), run_20261202_171328 (code freeze) |
| Code coverage | Test_Evidence/coverage/.../coverage.cobertura.xml |
| Development and debugging log | Debugging_Evidence/Development_Log.md |
| Before/after diffs | Debugging_Evidence/diffs/ |

*System test run information (run_info.txt):*

```text
System test run : 20261203_091709
Date            : 2026-12-03 09:17:11
OS              : Microsoft Windows NT 10.0.26300.0
.NET SDK        : 8.0.428
Git commit      : 5accc12
Program         : D:\Assignment\shawsat\Programing\CET1004_Project\Assignment_1\Source_Code\NetworkDeviceTracker\NetworkDeviceTracker\bin\Release\net8.0\NetworkDeviceTracker.dll
Program SHA-256 : CA6CF97F820E783A1EDBA9D895A765FA86CBF8AB50565578C2D51FEF204067D6
Timeout         : 10 s per test
```

## Appendix B: Automated test results by test class

*Table 14: Final automated results by class (run_010.trx)*

| Stage | Test class | Tests | Passed |
|---|---|---|---|
| Integration | ActivityLogTests | 5 | 5 |
| Integration | DeviceManagerFileTests | 8 | 8 |
| Integration | TextFileDeviceRepositoryTests | 15 | 15 |
| Unit | DeviceIdGeneratorTests | 6 | 6 |
| Unit | DeviceManagerTests | 24 | 24 |
| Unit | DeviceStatusTests | 9 | 9 |
| Unit | DeviceTests | 19 | 19 |
| Unit | InputValidatorTests | 38 | 38 |
| Unit | Ipv4AddressTests | 36 | 36 |
| Unit | ProgramTests | 7 | 7 |
| Unit | StatusSummaryTests | 3 | 3 |

## Appendix C: Transcript of the brief's scenario (ST-01)

Complete transcript of system test ST-01 from the final run, showing the brief's narrative: add a device, update a device's status, view all devices, quit. Typed input is echoed after each prompt.

```text
Test        : ST-01 - Brief narrative: add a device, update a device's status, view all, quit
Arguments   : --data-dir "D:\Assignment\shawsat\Programing\CET1004_Project\Assignment_2\Test_Evidence\system\run_20261203_091709\ST-01\data"
Exit code   : 0
Duration    : 993 ms
----------------------------------------------------------------------
Network Device Tracker
Data folder: D:\Assignment\shawsat\Programing\CET1004_Project\Assignment_2\Test_Evidence\system\run_20261203_091709\ST-01\data

======================================================================
   NETWORK DEVICE TRACKER - MAIN MENU
======================================================================
  1. Add a new device
  2. Update a device's status
  3. View all devices
  4. Search devices (extra)
  5. View activity log (extra)
  0. Quit
----------------------------------------------------------------------
Enter your choice (0-5): 1

ADD A NEW DEVICE
====================
New device ID: 38506685
Enter the device name, e.g. Router-01 (leave blank to cancel): Router-99
Enter the IP address, e.g. 192.168.1.10 (leave blank to cancel): 10.0.0.99
[OK] Device 38506685 'Router-99' (10.0.0.99) was added with status online.

======================================================================
   NETWORK DEVICE TRACKER - MAIN MENU
======================================================================
  1. Add a new device
  2. Update a device's status
  3. View all devices
  4. Search devices (extra)
  5. View activity log (extra)
  0. Quit
----------------------------------------------------------------------
Enter your choice (0-5): 2

UPDATE A DEVICE'S STATUS
========================
Enter the 8-digit device ID (leave blank to cancel): 11111111
Device found: 11111111 Gateway-01 (10.0.0.1) - online
New status:  1 = online   2 = offline   3 = maintenance
Enter 1, 2 or 3 (leave blank to cancel): 3
[OK] Device 11111111 (Gateway-01) status changed: online -> maintenance.

======================================================================
   NETWORK DEVICE TRACKER - MAIN MENU
======================================================================
  1. Add a new device
  2. Update a device's status
  3. View all devices
  4. Search devices (extra)
  5. View activity log (extra)
  0. Quit
----------------------------------------------------------------------
Enter your choice (0-5): 3

VIEW ALL DEVICES
====================
ID        Name                            IP Address       Status
----------------------------------------------------------------------
11111111  Gateway-01                      10.0.0.1         maintenance
22222222  Switch-02                       10.0.0.2         offline
33333333  Printer-03                      10.0.0.3         maintenance
38506685  Router-99                       10.0.0.99        online
----------------------------------------------------------------------
Total: 4 | online: 1 (25.0%) | offline: 1 (25.0%) | maintenance: 2 (50.0%)

======================================================================
   NETWORK DEVICE TRACKER - MAIN MENU
======================================================================
  1. Add a new device
  2. Update a device's status
  3. View all devices
  4. Search devices (extra)
  5. View activity log (extra)
  0. Quit
----------------------------------------------------------------------
Enter your choice (0-5): 0
Goodbye!
```
