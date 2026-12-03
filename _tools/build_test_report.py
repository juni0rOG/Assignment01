"""Builds the CET1004 Assignment 2 Testing & Evaluation Report (DOCX + PDF).
All 'Actual output' cells and results are read from the saved evidence by evidence.py."""
from __future__ import annotations

import os

from docx.shared import Cm

from convert import heading_pages, page_count, to_pdf
from docgen import ReportBuilder
from evidence import FINAL_SYSTEM_RUN, SystemEvidence, UnitEvidence, coverage_summary, test_runs
from run_charts import PATHS

A2 = r"d:\Assignment\shawsat\Programing\CET1004_Project\Assignment_2"
CHARTS = os.path.join(A2, "Run_Charts")
OUT_DOCX = os.path.join(A2, "Testing_Evaluation_Report.docx")

U = UnitEvidence()
S = SystemEvidence()
COV = coverage_summary()
RUNS = test_runs()


def unit_count(stage: str) -> int:
    return sum(1 for r in U.results if f".{stage}." in r["name"])


N_UNIT, N_INT = unit_count("Unit"), unit_count("Integration")
N_AUTO = len(U.results)
N_SYS = len(S.results)
N_SYS_PASS = sum(1 for r in S.results.values() if r["Result"] == "PASS")
PERF = "; ".join(U.actual("LoadSaveAddAndUpdate_TenThousandDevices_CompleteQuickly")[0].splitlines())
N_PATHS = len(PATHS)
UNTESTED_PATHS = [p for p, (_, tests) in PATHS.items() if tests[0].startswith("None")]


def ut(test_id, method, data, function, ttype, inp, expected, notes=""):
    actual, result = U.actual(method, data)
    return [test_id, function, ttype, inp, expected, actual, result, notes]


def st(test_id, phrases, function, ttype, inp, expected, notes="", extra=None):
    actual = S.lines(test_id, phrases)
    if extra:
        actual += "\n" + extra
    return [test_id, function, ttype, inp, expected, actual, S.result(test_id), notes]


def test_case_rows() -> list[list[str]]:
    rows = [
        # ---------------- Stage 1: unit tests
        ut("UT-IP-01", "TryParse_ValidAddress_ReturnsTrueAndNormalisedText", ['input: "  172.16.5.4  "'],
           "Ipv4Address.TryParse\n(P-ADD-1)", "Functional", "\"  172.16.5.4  \" (spaces around)",
           "Accepted; stored as \"172.16.5.4\"", "Spaces are trimmed once."),
        ut("UT-IP-02", "TryParse_OctetBoundaryValues_AreAccepted", ['input: "0.0.0.0"', 'input: "255.255.255.255"'],
           "Ipv4Address.TryParse\n(P-ADD-1)", "Boundary (valid edges)", "\"0.0.0.0\"\n\"255.255.255.255\"",
           "Both accepted", "Lowest and highest octet values."),
        ut("UT-IP-03", "TryParse_OctetOutOfRange_IsRejected", ['input: "256.1.1.1"', 'input: "1.1.1.256"'],
           "Ipv4Address.TryParse\n(P-ADD-3)", "Boundary (just outside)", "\"256.1.1.1\"\n\"1.1.1.256\"",
           "Rejected: part is larger than 255", "256 = one above the maximum."),
        ut("UT-IP-04", "TryParse_WrongNumberOfParts_IsRejected", ['input: "192.168.1")', 'input: "1.2.3.4.")'],
           "Ipv4Address.TryParse\n(P-ADD-3)", "Equivalence (invalid class)", "\"192.168.1\"\n\"1.2.3.4.\"",
           "Rejected: must have exactly 4 numbers", "IPAddress.TryParse would accept short forms."),
        ut("UT-IP-05", "TryParse_NonDigitCharacters_AreRejected", ['input: "192.168.+1.1"', 'input: "192.168. 1.1"'],
           "Ipv4Address.TryParse\n(P-ADD-3)", "Negative", "\"192.168.+1.1\"\n\"192.168. 1.1\"",
           "Rejected: part must be a whole number 0-255", "Sign and inner space are not digits."),
        ut("UT-IP-07", "TryParse_LeadingZeros_AreRejected", ['input: "192.168.01.1"'],
           "Ipv4Address.TryParse\n(P-ADD-3)", "Negative", "\"192.168.01.1\"", "Rejected: must not start with a zero",
           "Avoids octal ambiguity."),
        ut("UT-IP-08", "ToUInt32_CalculatesNumericValue", ['input: "192.168.1.10"', 'input: "255.255.255.255"'],
           "Ipv4Address.ToUInt32", "Calculation", "\"192.168.1.10\"\n\"255.255.255.255\"",
           "3232235786\n4294967295", "Base-256 place values."),
        ut("UT-IP-09", "ToUInt32_AddressAbove128_SortsAfterLowerAddress", None, "Ipv4Address.ToUInt32\n(P-VIEW-1)",
           "Boundary (sign bit)", "128.0.0.0 vs\n127.255.255.255", "128.0.0.0 has the larger value",
           "Would fail if an int were used."),
        ut("UT-VAL-01", "IsValidDeviceId_ChecksExactlyEightAsciiDigits",
           ['id: "1234567", ', 'id: "12345678", ', 'id: "123456789", '],
           "InputValidator.IsValidDeviceId\n(P-UPD-2)", "Boundary", "\"1234567\" (7)\n\"12345678\" (8)\n\"123456789\" (9)",
           "False / True / False", "On-, below- and above-boundary."),
        ut("UT-VAL-02", "IsValidDeviceName_EnforcesLengthAndCharacters",
           ['name: "ABCDEFGHIJABCDEFGHIJABCDEFGHIJ", ', 'name: "ABCDEFGHIJABCDEFGHIJABCDEFGHIJK"', 'name: "Router|01"'],
           "InputValidator.IsValidDeviceName\n(P-ADD-2)", "Boundary + negative", "30 chars\n31 chars\n\"Router|01\"",
           "True / False (too long) / False ('|')", "'|' is the file separator."),
        ut("UT-VAL-04", "TryParseMenuChoice_AcceptsOnlyNumbersInRange",
           ['input: "0"', 'input: "6"', 'input: "abc"', 'input: " 3 "'],
           "InputValidator.TryParseMenuChoice\n(P-MENU-2/3)", "Boundary + equivalence", "\"0\", \"6\", \"abc\", \" 3 \"\n(range 0-5)",
           "ok 0 / rejected / rejected / ok 3", ""),
        ut("UT-SUM-01", "Constructor_NoDevices_AllCountsAndPercentagesAreZero", None, "StatusSummary\n(P-VIEW-2)",
           "Boundary (zero)", "No devices", "Total 0 and 0.0% for every status (no division by zero)", ""),
        ut("UT-SUM-03", "ToDisplayText_OneOfEach_ShowsOneDecimalPlaceInvariantCulture", None, "StatusSummary\n(P-VIEW-1)",
           "Calculation", "1 online, 1 offline,\n1 maintenance", "33.3% each, dot as decimal point",
           "The three percentages add up to 99.9% (rounding)."),
        ut("UT-GEN-01", "GenerateUniqueId_RealRandom_AlwaysReturnsEightDigitIdsInRange", None, "DeviceIdGenerator\n(P-ADD-1)",
           "Functional (property)", "1,000 IDs from a seeded Random", "All 8 digits, no repeats", ""),
        ut("UT-GEN-04", "GenerateUniqueId_Collision_TriesAgainUntilUnused", None, "DeviceIdGenerator\n(P-ADD-1)",
           "Functional", "Random returns 12345678 (used) twice, then 23456789", "Returns 23456789 after 3 attempts",
           "FakeRandom test double."),
        ut("UT-MGR-03", "AddDevice_DuplicateIp_IsRejectedAndNamesTheExistingDevice", None, "DeviceManager.AddDevice\n(P-ADD-4)",
           "Functional", "Add 87654321 Switch-02 with 192.168.1.1 (used by 12345678 Router-01)",
           "Rejected, message names 12345678 (Router-01); nothing saved", "InMemoryDeviceRepository."),
        ut("UT-MGR-09", "UpdateDeviceStatus_SameStatus_ReportsNoChangeWithoutSaving", None,
           "DeviceManager.UpdateDeviceStatus\n(P-UPD-5)", "Functional", "Set 11111111 (offline) to offline",
           "\"No change was made\"; not saved", ""),
        ut("UT-MGR-11", "GetAllDevices_SortsByNumericIpNotText", None, "DeviceManager.GetAllDevices\n(P-VIEW-1)",
           "Functional", "IPs 10.0.0.10, 128.0.0.1, 10.0.0.2, 127.255.255.255", "Numeric order",
           "Text order would put 10.0.0.10 first."),
        ut("UT-DEV-08", "TryParseRecord_MalformedLine_ReturnsFalse",
           ['line: "12345678|Router|10.0.0.1|broken"', 'line: "1234|Router|10.0.0.1|online"'],
           "Device.TryParseRecord\n(P-VIEW-3)", "Negative", "Unknown status;\n4-digit ID", "Both rejected (False)", ""),
        ut("UT-PRG-04", "ResolveDataDirectory_UnknownOption_Throws", None, "Program.ResolveDataDirectory\n(P-START-1)",
           "Negative", "--datadir C:\\temp; --data-dir=C:\\temp; extra option", "ArgumentException for each",
           "Added after review (REV-02)."),
        # ---------------- Stage 2: integration tests
        ut("IT-REP-02", "SaveAll_ThenLoadAllWithNewInstance_ReturnsSameDevices", None,
           "TextFileDeviceRepository\n(P-PER-1)", "Integration (persistence)", "Save 2 devices; new repository object loads",
           "Same 2 devices, same fields", "File content shown as actual."),
        ut("IT-MGR-02", "UpdateDeviceStatus_RewritesOnlyTheMatchingLineInPlace", None,
           "DeviceManager + repository\n(P-UPD-1)", "Integration", "Update 11111111 to maintenance in a 4-line file",
           "Only line 3 changes; same order and count", "'Updating the existing record'."),
        ut("IT-REP-05", "LoadAll_MalformedLines_AreSkippedAndCounted", None, "TextFileDeviceRepository\n(P-VIEW-3)",
           "Error handling", "File with 2 valid and 4 damaged lines", "2 loaded, 4 skipped; no crash", ""),
        ut("IT-REP-09", "SaveAll_ReadOnlyFile_ThrowsDataStoreExceptionAndLeavesFileUnchanged", None,
           "TextFileDeviceRepository\n(P-MENU-6)", "Error handling", "devices.txt set read-only, then save",
           "DataStoreException; file unchanged; no .tmp left", ""),
        ut("IT-REP-13", "SaveAll_AfterReadOnlyFailure_SucceedsOnceFileIsWritableAgain", None,
           "TextFileDeviceRepository", "Regression (BUG-01)", "Read-only save fails; file made writable; retry",
           "Retry succeeds", "Failed in cycle 3 before the fix."),
        ut("IT-REP-15", "SaveAll_RejectedFileReadOnly_StopsBeforeReplacingDevicesFile", None,
           "TextFileDeviceRepository", "Regression (BUG-04)", "devices_rejected.txt read-only; save with 1 damaged line",
           "DataStoreException; devices.txt unchanged; line still pending", "Failed in cycle 7 before the fix."),
        ut("IT-MGR-03", "AddDeviceAndUpdateDeviceStatus_AreRecordedInActivityLog", None, "DeviceManager + ActivityLog\n(P-LOG-1)",
           "Integration", "Add a device, then set it offline", "Two log lines: ADD, then UPDATE online -> offline", ""),
        ut("IT-MGR-07", "AddAndUpdate_ActivityLogReadOnly_ChangesAreSavedWithWarning", None,
           "DeviceManager + ActivityLog\n(P-ADD-9, P-UPD-9)", "Error handling", "activity_log.txt read-only; add, then update",
           "Both saved; each message ends with the log warning; log unchanged", "Added after the QA review."),
        ut("IT-PERF-01", "LoadSaveAddAndUpdate_TenThousandDevices_CompleteQuickly", None, "Whole data layer",
           "Performance", "10,000 devices", "Each add/update under 2,000 ms", "Measured with Stopwatch."),
        # ---------------- Stage 3: system tests (real program, scripted keyboard input)
        st("ST-01", ["New device ID:", "was added with status online."], "Add a new device\n(P-ADD-1)", "System (functional)",
           "1 / Router-99 / 10.0.0.99", "New 8-digit ID shown first; confirmation with status online", "Brief narrative."),
        st("ST-01", ["status changed: online -> maintenance."], "Update status\n(P-UPD-1)", "System (functional)",
           "2 / 11111111 / 3", "Confirmation; record stays on line 2 of devices.txt", "File line checked by harness.",
           extra="devices.txt line 2: " + S.file_line("ST-01", "devices.txt", 2)),
        st("ST-01", ["VIEW ALL DEVICES", "Router-99", "Total: 4"], "View all devices\n(P-VIEW-1)", "System (functional)",
           "3", "Table with the new device and a summary", "Sorted by IP address."),
        st("ST-02", ["Gateway-01", "Router-99", "maintenance: 2 (50.0%)"], "Persistence\n(P-PER-1)",
           "System (persistence)", "Restart on ST-01's data; 3",
           "Router-99 listed and Gateway-01 still maintenance", "Separate process; check strengthened (TD-02).",
           extra="devices.txt line 2: " + S.file_line("ST-02", "devices.txt", 2)),
        st("ST-03", ["The device name contains '|'", "30 characters or fewer", "was added"], "Add: device name\n(P-ADD-2)",
           "Negative + boundary", "\"Bad|Name\", 31-char name, then \"PC-01\"", "Two errors, then accepted", ""),
        st("ST-04", ["exactly 4 numbers", "larger than 255", "must not start with a zero", "whole number from 0 to 255"],
           "Add: IP address\n(P-ADD-3)", "Negative + boundary", "10.0.0 / 10.0.0.256 / 10.0.0.01 / abc.def.ghi.jkl",
           "A specific error for each; asked again", "Then 10.0.0.51 accepted."),
        st("ST-05", ["already used by device", "cancelled"], "Add: duplicate IP\n(P-ADD-4, P-ADD-6)", "Functional",
           "PC-03 / 10.0.0.1 / (blank)", "Error naming device 11111111 (Gateway-01); blank cancels", "File unchanged."),
        st("ST-07", ["exactly 8 digits", "exactly 8 digits"], "Update: ID format\n(P-UPD-2)", "Negative + boundary",
           "1234567 (7 digits); abcdefgh", "Error, back to menu (twice)", ""),
        st("ST-08", ["was not found"], "Update: ID not found\n(P-UPD-3)", "Functional", "99999999",
           "\"Device 99999999 was not found\", back to menu", "As the brief requires."),
        st("ST-09", ["'4' is not a valid choice", "'online' is not a valid choice", "status changed: online -> offline"],
           "Update: status choice\n(P-UPD-4)", "Negative + boundary", "4, online, then 2", "Two errors, then offline saved", ""),
        st("ST-10", ["No change was made"], "Update: same status\n(P-UPD-5)", "Functional", "22222222 (offline) / 2",
           "\"already offline. No change was made\"", "Log stays empty."),
        st("ST-12", ["No devices recorded yet"], "View: no data file\n(P-VIEW-2)", "Boundary (empty)",
           "3 with no devices.txt", "\"No devices recorded yet\"", "File not created by viewing."),
        st("ST-13", ["could not be read", "Gateway-01", "Total: 2"], "View: damaged line\n(P-VIEW-3)", "Error handling",
           "3 with one damaged line in devices.txt", "Warning, valid devices still listed", ""),
        st("ST-15", ["'6' is not a valid option", "'-1' is not a valid option", "'abc' is not a valid option",
                     "'' is not a valid option",
                     "'1.5' is not a valid option"], "Main menu\n(P-MENU-2, P-MENU-3)", "Negative + boundary",
           "6, -1, abc, (blank), 1.5", "Error for each; menu shown again", ""),
        st("ST-16", ["No more input was received", "Goodbye!"], "Main menu: end of input\n(P-MENU-5)", "Error handling",
           "3, then input ends (no 0)", "Closes cleanly, exit code 0", f"Exit code {S.exit_code('ST-16')}."),
        st("ST-18", ["Could not save the devices file", "operation was not completed"], "Update: read-only file\n(P-UPD-7, P-MENU-6)",
           "Error handling", "devices.txt read-only; 2 / 11111111 / 3", "Error shown; data unchanged; menu continues", ""),
        st("ST-19", ["1 device(s) found.", "3 device(s) found.", "No devices match 'zzz'", "No search text was entered"],
           "Search (extra)\n(P-SRCH-1/2/3)", "Functional", "gate; 10.0.0.; zzz; (blank)", "1 match; 3 matches; none; warning", ""),
        st("ST-20", ["The activity log is empty", "| ADD    |", "Showing the last 1 entry."], "Activity log (extra)\n(P-LOG-1/2)",
           "Functional", "5; add Laptop-07; 5", "Empty message, then the new ADD entry", ""),
        st("ST-21", ["(255.255.255.255) was added", "(0.0.0.0) was added", "Zero-Host", "Gateway-01", "ABCDEFGHIJ"],
           "Add + view\n(P-ADD-1, P-VIEW-1)", "Boundary (valid edges)", "30-char name with 255.255.255.255; Zero-Host 0.0.0.0",
           "Both accepted; 0.0.0.0 listed first, 255.255.255.255 last", ""),
        st("ST-22", ["could not start"], "Start-up\n(P-START-1)", "Error handling", "--data-dir with no folder",
           "Clear error; exit code 1", f"Exit code {S.exit_code('ST-22')}."),
        st("ST-23", ["could not be read", "New device ID:", "was added"], "Add with damaged file\n(P-ADD-1, P-VIEW-3)",
           "Regression (BUG-03)", "1 / PC-05 / 10.0.0.60 (corrupt fixture)", "Warning before the questions; line moved to devices_rejected.txt",
           "Failed before the fix."),
        st("ST-24", ["VIEW ALL DEVICES", "Gateway-01"], "Main menu input\n(P-MENU-1)", "Regression (BUG-05)",
           "BOM bytes EF BB BF + \"3\", then 0", "Choice 3 accepted; devices listed", "Failed before the fix."),
        st("ST-25", ["The update was cancelled"], "Update: blank ID\n(P-UPD-8)", "Usability", "2 / (blank)",
           "Cancelled message (not an error)", "Added after review (REV-01)."),
        st("ST-26", ["New device ID:", "Could not save the devices file", "operation was not completed"],
           "Add: read-only file\n(P-ADD-7, P-MENU-6)", "Error handling", "devices.txt read-only; 1 / PC-09 / 10.0.0.90",
           "Error shown; nothing saved; menu continues", "Added after the QA review."),
        st("ST-27", ["(Warning: the activity log could not be updated.)"], "Add: read-only log\n(P-ADD-9)",
           "Error handling", "activity_log.txt read-only; 1 / PC-10 / 10.0.0.91",
           "Device saved; confirmation ends with the log warning", "Added after the QA review."),
        st("ST-28", ["Log-Entry-03", "Log-Entry-17", "Showing the last 15 entries."], "Activity log limit\n(P-LOG-1)",
           "Boundary", "5 with 17 log entries", "Only the newest 15 (entries 3-17) shown; 1 and 2 not shown",
           "Harness also checks 01/02 are absent."),
    ]
    return rows


def build(page_numbers=None) -> ReportBuilder:
    r = ReportBuilder("CET1004 Assignment 2 - Testing & Evaluation Report - Network Device Tracker")
    r.cover("Software Testing & Evaluation Report",
            "CET1004 Assignment 2: Testing & Evaluation Document\nNetwork Device Tracker (Assignment 1 application)",
            ["", "Student name: [Student Name]", "Student ID: [Student ID]", "Module: CET1004",
             "University of Sunderland", "December 2026"])
    r.contents_placeholder()

    r.heading("Introduction")
    r.para("This report tests, debugs and evaluates the Network Device Tracker built for Assignment 1: a C# (.NET 8) "
           "console application that adds devices with unique 8-digit IDs, rejects duplicate IP addresses, updates "
           "device statuses in devices.txt and lists all devices. The application code tested is the submitted "
           "code, tagged v1.0-freeze in the project's git history (commit 00af193); the final test suite is tagged "
           "v1.0-submission (commit 578dc9e), which adds tests but does not change the application. Every result in "
           "this report comes from saved evidence: xUnit result files, scripted runs of the real program and the "
           "development log written while the program was built. Every 'Actual output' value in Table 8 was "
           "copied automatically from those files.")
    r.table(["Item", "Value"], [
        ["Application under test", "NetworkDeviceTracker 1.0.0 (application code: tag v1.0-freeze, commit 00af193; "
                                   "final tests: tag v1.0-submission, commit 578dc9e)"],
        ["Environment", "Windows 11 Pro, .NET SDK 8.0.428, xUnit 2.5.3, Windows PowerShell 5.1 (system tests)"],
        ["Automated tests (stages 1 and 2)", f"{N_AUTO} tests: {N_UNIT} unit, {N_INT} integration; final run "
                                             f"{U.counters['passed']}/{U.counters['total']} passed (run_010.trx)"],
        ["System tests (stage 3)", f"{N_SYS} scripted runs of the real program; final run {N_SYS_PASS}/{N_SYS} passed "
                                   f"({os.path.basename(FINAL_SYSTEM_RUN)})"],
        ["Defects found and fixed", "5 program defects (BUG-01 to BUG-05), 2 test-specification errors (TD-01, "
                                    "TD-02), 3 test-tool problems"],
    ], [5.0, 11.6], caption="Summary of the test effort", font_size=9)

    # ===================================================================================== 1
    r.heading("1. Testing")
    r.heading("1.1 Test strategy", 2)
    r.para("The aim of testing was to show, with repeatable evidence, that every requirement of Scenario 3 works, "
           "that invalid input and file problems are handled without crashing or losing data, and that the extra "
           "features work. Testing was effective and systematic rather than exhaustive: every execution path of "
           "every feature (Section 1.3) is covered by at least one test, and input values were chosen using "
           "boundary value analysis and equivalence partitioning rather than by trying everything (Myers, Sandler "
           "and Badgett, 2012).")
    r.bullets([
        "**Tests written with the code, layer by layer:** for each layer (models, persistence, services, user "
        "interface) the tests were written from the requirements before or alongside the code, then run. Every "
        "completed run was recorded as a numbered test cycle (Section 1.4).",
        "**Risk-based focus:** the riskiest code is the file handling (an error there can lose data) and the "
        "input validation (the program's only defence against bad data), so these received the most tests, "
        "including deliberately broken, read-only and missing files.",
        "**Expected results fixed in advance:** every system test and its expected output was committed to git "
        "before it was run for the first time, and the harness decides PASS/FAIL automatically. An expected "
        "result could only be changed in a separate, logged commit with a recorded reason (TD-01, TD-02).",
        "**Independent review (AI-assisted):** after all tests passed, the code was reviewed by four AI reviewer "
        "agents, each with one checklist (brief compliance, correctness, coding standards, OOP design). Each "
        "finding was then checked by a separate verifier that re-read the code and re-ran the program. Every "
        "confirmed defect or behaviour change (BUG-03 to BUG-05, REV-01, REV-02) first got a failing test, then a "
        "fix; code-quality items (REV-03 to REV-08) were checked by the build, dotnet format and regression. A "
        "second AI-assisted quality-assurance review of the finished evidence found untested paths, which were "
        "then tested (Section 2.3).",
        "**Regression:** after every fix the whole suite was run again.",
    ])
    r.para("Entry criteria for each cycle: the solution builds with zero warnings (warnings are treated as "
           "errors). Exit criteria for release: 100% of automated and system tests pass on the frozen commit, every "
           "path in the run charts is covered, and no known defect is open.", italic=False)

    r.heading("1.2 The three-stage testing process", 2)
    r.table(["Stage", "What is tested", "How", "Tests", "Final result"], [
        ["1. Unit testing", "Each class on its own: Ipv4Address, Device, InputValidator, StatusSummary, "
                            "DeviceIdGenerator, DeviceManager, Program.ResolveDataDirectory",
         "xUnit tests (Microsoft, 2024). DeviceManager is isolated from the disk with an InMemoryDeviceRepository and random IDs "
         "are controlled with a FakeRandom (test doubles).", str(N_UNIT), f"{N_UNIT}/{N_UNIT} passed"],
        ["2. Integration testing", "Classes working together with real files: DeviceManager + "
                                   "TextFileDeviceRepository + ActivityLog",
         "xUnit tests, each in its own temporary folder: restart simulation, in-place update, missing / damaged / "
         "read-only / BOM files, 10,000-device performance test.", str(N_INT), f"{N_INT}/{N_INT} passed"],
        ["3. System testing", "The complete program as a user runs it, against the requirements",
         "Run-SystemTests.ps1 starts the real program with a fresh copy of test data and types scripted input; "
         "the transcript, exit code and data files before/after are saved and checked automatically.",
         str(N_SYS), f"{N_SYS_PASS}/{N_SYS} passed"],
    ], [2.6, 4.0, 6.8, 1.2, 2.0], caption="Three-stage testing process", font_size=8.5)

    r.heading("1.3 Testing run charts (execution paths)", 2)
    r.para("A run chart was drawn for every feature showing each path the program can take. Every path ends in a "
           "numbered outcome (for example P-ADD-4) that lists the tests covering it. Each decision point is a "
           "yes/no question, so each chart has one more path than it has decisions; this matches the number of "
           "independent paths given by McCabe's cyclomatic complexity (McCabe, 1976). The charts were checked "
           f"against the code; {N_PATHS - len(UNTESTED_PATHS)} of the {N_PATHS} paths are executed by at least one "
           "test. The exception is P-MENU-7, the menu's defensive catch-all for unexpected errors, which no test can "
           "trigger without changing the code. P-ADD-8 (DeviceManager rejecting an add after the questions) is "
           "tested at DeviceManager level only, because it needs another program to change devices.txt at the same "
           "moment.")
    r.table(["Feature (menu option)", "Decisions", "Paths", "Path IDs"], [
        ["Start-up and main menu", "7", "8", "P-START-1, P-MENU-1 to P-MENU-7"],
        ["1 Add a new device", "8", "9", "P-ADD-1 to P-ADD-9"],
        ["2 Update a device's status", "8", "9", "P-UPD-1 to P-UPD-9"],
        ["3 View all devices", "2", "3", "P-VIEW-1 to P-VIEW-3"],
        ["4 Search devices (extra)", "2", "3", "P-SRCH-1 to P-SRCH-3"],
        ["5 View activity log (extra)", "1", "2", "P-LOG-1, P-LOG-2"],
        ["Persistence between runs", "0", "1", "P-PER-1"],
        ["Total", "28", str(N_PATHS), ""],
    ], [5.2, 2.0, 1.6, 7.8], caption="Paths per feature", font_size=9)
    r.para("The charts follow on landscape pages (Figures 1-5).", italic=True)
    r.landscape_section()
    for image, caption in [("run_chart_main_menu.png", "Run chart: start-up and main menu"),
                           ("run_chart_add_device.png", "Run chart: Add a new device"),
                           ("run_chart_update_status.png", "Run chart: Update a device's status"),
                           ("run_chart_view_persistence.png", "Run charts: View all devices and persistence"),
                           ("run_chart_search_log.png", "Run charts: Search and Activity log")]:
        r.figure(os.path.join(CHARTS, image), caption, width_in=10.0, max_height_in=6.35,
                 new_page=image != "run_chart_main_menu.png")
    r.portrait_section()

    r.heading("1.4 Regression run chart (results over time)", 2)
    r.para("Every completed execution of the automated suite was recorded with its git commit (the aborted first "
           "attempt at cycle 3, see TOOL-02, and the separate coverage runs are not listed). The chart below is "
           "drawn from that record. It shows the suite growing layer by layer and the two cycles in which new tests "
           "exposed real problems (cycle 3: BUG-01 and BUG-02; cycle 7: BUG-04 and the REV-02 behaviour change), "
           "each followed by a passing regression cycle after the fix. Cycle 10 is the final run, with the tests "
           "added after the QA review.")
    r.figure(os.path.join(CHARTS, "regression_run_chart.png"), "Regression run chart (from test_runs.csv)",
             width_in=6.4)
    r.table(["Cycle", "Commit", "Result", "Passed", "Failed", "What was run"],
            [[x["Cycle"], x["Commit"], x["Result"], x["Passed"], x["Failed"], x["Note"].replace("Cycle: ", "")]
             for x in RUNS],
            [1.2, 2.6, 1.4, 1.4, 1.4, 8.6], caption="Test cycles (table view of the chart)", font_size=8)

    r.heading("1.5 Types of testing applied", 2)
    r.table(["Type", "Purpose", "Where it was applied (examples)"], [
        ["Functional", "Does the feature do what the brief says?", "Every P-...-1 'normal' path: ST-01, UT-MGR-02, "
                                                                   "IT-MGR-01"],
        ["Boundary value", "Values on, just inside and just outside each limit", "Octets 0/255/256, IDs of 7/8/9 "
                                                                                 "digits, names of 30/31 characters, "
                                                                                 "menu 0/5/6, 0 devices, ID range "
                                                                                 "10000000/99999999"],
        ["Equivalence partitioning", "One representative from each class of invalid input", "IP with 3 parts, 5 "
                                                                                              "parts, letters, "
                                                                                              "sign, leading zero"],
        ["Negative / error handling", "Wrong input and broken environments are handled safely",
         "Invalid choices, read-only file, missing file, damaged lines, end of input, BOM, bad command line"],
        ["Integration", "Classes work together with real files", "IT-MGR-01 to 06, IT-REP-01 to 15, IT-LOG-01 to 05"],
        ["System (end-to-end)", "The real program meets the requirements", "ST-01 to ST-25"],
        ["Regression", "Fixed bugs stay fixed; nothing else broke", "IT-REP-13/14/15, ST-23/24/25; full suite after "
                                                                    "every fix"],
        ["Performance", "Speed with a large data file", "IT-PERF-01 (10,000 devices)"],
        ["Usability (review)", "Messages are clear, consistent and cancellable", "Transcript review; ST-25 "
                                                                                 "(consistency fix REV-01)"],
    ], [3.4, 5.0, 8.2], caption="Testing types", font_size=8.5)
    r.para("Testing types applied to each feature:")
    r.table(["Feature", "Functional", "Boundary", "Equivalence / negative", "Error handling", "Integration / system",
             "Regression"], [
        ["Start-up and menu", "ST-01", "UT-VAL-04, ST-15", "ST-15, UT-PRG-04", "ST-16, ST-17, ST-22", "ST-24",
         "ST-24 (BUG-05)"],
        ["Add device", "ST-01, UT-MGR-02", "UT-IP-02/03, UT-VAL-02, ST-21", "ST-03, ST-04, UT-IP-04/05/07",
         "ST-05, ST-17, ST-26, ST-27", "IT-MGR-01, IT-MGR-04", "ST-23 (BUG-03)"],
        ["Update status", "ST-01, UT-MGR-07", "UT-VAL-01, ST-07", "ST-09, UT-MGR-10", "ST-18, IT-MGR-05, IT-MGR-07",
         "IT-MGR-02", "IT-REP-13 (BUG-01)"],
        ["View all", "ST-01, UT-MGR-11", "ST-12, UT-SUM-01", "UT-DEV-08", "ST-13, IT-REP-05", "ST-02", "-"],
        ["Search", "ST-19, UT-MGR-12", "ST-19 (blank)", "ST-19 (no match)", "-", "ST-19", "-"],
        ["Activity log", "ST-20, IT-MGR-03", "IT-LOG-04 (empty), ST-28 (17 entries)", "-",
         "IT-LOG-05, ST-27 (read-only)", "IT-LOG-01..03", "-"],
        ["File persistence", "IT-REP-02, ST-02", "IT-REP-01 (no file)", "IT-REP-08 (duplicates)",
         "IT-REP-06/07/09/14", "IT-PERF-01", "IT-REP-14/15 (BUG-02/04)"],
    ], [2.6, 2.3, 2.6, 2.6, 2.4, 2.1, 2.0], caption="Testing types per feature", font_size=7.5)

    r.heading("1.6 Path coverage", 2)
    r.para(f"{N_PATHS - len(UNTESTED_PATHS)} of the {N_PATHS} paths are covered by at least one passing test; "
           "the remaining one, P-MENU-7, is explained in Section 1.3. The system-test result is read from the final "
           "run.")
    cov_rows = []
    for path_id, (outcome, tests) in PATHS.items():
        st_ids = [t for t in tests if t.startswith("ST-")]
        st_res = ", ".join(f"{t} {S.result(t)}" for t in st_ids) if st_ids else ("not tested" if
                                                                                   tests[0].startswith("None") else "-")
        cov_rows.append([path_id, outcome, ", ".join(tests), st_res])
    r.table(["Path", "Outcome", "Covering tests", "System test result"], cov_rows, [1.9, 6.3, 5.0, 3.4],
            caption="Path coverage matrix", font_size=7.5)

    # Test case table in landscape
    r.landscape_section()
    r.heading("1.7 Test case table", 2)
    r.para("Test IDs: UT = stage 1 unit test, IT = stage 2 integration test, ST = stage 3 system test. The "
           "'Actual output' column is copied automatically from the evidence: for UT/IT rows it is the value the "
           "test logged in the final result file (run_010.trx); for ST rows it is the exact line(s) from the "
           "program's saved transcript in the final system test run. Random device IDs therefore appear exactly as "
           "generated in that run.", size=9)
    rows = test_case_rows()
    r.table(["Test ID", "Function (path)", "Type", "Input", "Expected output", "Actual output (from evidence)",
             "Pass / Fail", "Notes"], rows, [1.55, 3.0, 1.9, 3.6, 4.0, 7.45, 1.25, 3.35],
            caption=f"Test case table ({len(rows)} rows covering {len({row[0] for row in rows})} tests)",
            font_size=7, code_columns=(5,))
    r.portrait_section()

    r.heading("1.8 Results summary and code coverage", 2)
    passed_rows = sum(1 for row in rows if row[6] == "Pass")
    r.para(f"All {len(rows)} rows of Table 8 passed, as did all {N_AUTO} automated tests and all {N_SYS} system "
           f"tests on the frozen code. Statement and branch coverage of the automated tests (stages 1 and 2) was "
           f"measured with Coverlet on the same commit:")
    pc = COV["per_class"]

    def pct(name):
        c, t = pc[name]
        return f"{c}/{t} ({100 * c / t:.0f}%)"

    r.table(["Part of the program", "Lines covered by stages 1-2", "Comment"], [
        ["Domain model: Ipv4Address, Device, StatusSummary, OperationResult", ", ".join(
            pct(n) for n in ["Ipv4Address", "Device", "StatusSummary", "OperationResult"]), "Fully covered"],
        ["Validation and ID generation: InputValidator, DeviceIdGenerator",
         f"{pct('InputValidator')}, {pct('DeviceIdGenerator')}", "Fully covered"],
        ["Business logic: DeviceManager", pct("DeviceManager"),
         "Uncovered: blank-search guard, GetRecentActivity and LastSkippedRecordCount; these are run by system "
         "tests ST-19, ST-20 and ST-13 instead"],
        ["Persistence: TextFileDeviceRepository, ActivityLog", f"{pct('TextFileDeviceRepository')}, {pct('ActivityLog')}",
         "Uncovered: constructor argument checks and rare I/O catch blocks (a file locked during reading, a temporary "
         "file that cannot be deleted)"],
        ["User interface: Program.Main, ConsoleUI, MainMenu, the 5 commands", "0% by stages 1-2 (except "
                                                                              "Program.ResolveDataDirectory)",
         f"Tested by the {N_SYS} system tests instead (not measured by the coverage tool)"],
        ["Whole program", f"{COV['lines'][0]}/{COV['lines'][1]} lines ({COV['line_rate']:.0%}), "
                          f"{COV['branches'][0]}/{COV['branches'][1]} branches ({COV['branch_rate']:.0%})", ""],
    ], [6.0, 5.4, 5.2], caption="Code coverage (Coverlet, automated tests only)", font_size=8.5)

    # ===================================================================================== 2
    r.heading("2. Debugging")
    r.heading("2.1 How errors were found and fixed", 2)
    r.para("All debugging was recorded in a development log at the moment each problem was found, before it was "
           "fixed (Debugging_Evidence/Development_Log.md). The entries record the commit with the faulty code, the "
           "verbatim test output, the cause and the commit with the fix. The before/after code in Table 10 is copied "
           "word for word from those commits, and full diffs are kept in Debugging_Evidence/diffs. The process for "
           "every defect was:")
    r.numbered([
        "Reproduce it with a test that fails against the unchanged code (a failing test is the proof that the bug "
        "is real).",
        "Read the failing assertion or the saved transcript to locate the cause (xUnit's Expected/Actual message, "
        "the program's own [X] message, and the data files saved before and after each system test).",
        "Fix the cause, not the symptom, and add a comment where the reason is not obvious.",
        "Run the whole suite again (regression) and commit the fix (the fixes from the code review were "
        "committed together in 00af193).",
    ])
    r.para("No step-by-step debugger (breakpoints) was needed: in every case the test output and the saved files "
           "showed where the problem was. Two kinds of problem were deliberately kept apart from program defects: "
           "mistakes in the tests themselves (TD-01, TD-02) and problems in the test tools (Table 11).")

    r.landscape_section()
    r.heading("2.2 Debugging table", 2)
    bug_rows = [
        ["BUG-01", "File persistence: saving\n(TextFileDeviceRepository.SaveAll)",
         "After one save failed because devices.txt was read-only, every later save also failed, even after the "
         "file was made writable again.\nFound: while re-reading SaveAll after its first passing cycle, I noticed "
         "that File.Copy also copies file attributes; new test IT-REP-13 confirmed it (cycle 3, commit 2e233f7).\n"
         "Cause: the backup devices.bak became read-only and could not be overwritten.",
         "Before (commit b818a74):\nif (File.Exists(_filePath))\n{\n    File.Copy(_filePath, BackupPath, overwrite: true);\n}"
         "\n\nAfter (commit e13b1cc):\nif (File.Exists(_filePath))\n{\n    CopyToBackup();\n}\n...\n"
         "private void CopyToBackup()\n{\n    if (File.Exists(BackupPath))\n    {\n"
         "        File.SetAttributes(BackupPath, FileAttributes.Normal);\n    }\n\n"
         "    File.Copy(_filePath, BackupPath, overwrite: true);\n"
         "    File.SetAttributes(BackupPath, FileAttributes.Normal);\n}",
         "Retested: cycle 4, 124/124.\nA file operation can have side effects beyond its main job. A test that "
         "'fixes the problem and retries' found what a single failure test could not."],
        ["BUG-02", "File persistence: damaged-line recovery\n(SaveAll)",
         "Lines that could not be read were copied to devices_rejected.txt before the step that can fail. When the "
         "save failed they were copied anyway (and again on every retry), although devices.txt still held them.\n"
         "Found: test IT-REP-14, written at the same time as IT-REP-13 (cycle 3).",
         "Before (commit b818a74):\nFile.WriteAllLines(tempPath, lines);\n\nif (_skippedLines.Count > 0)\n{\n"
         "    File.AppendAllLines(RejectedLinesPath, _skippedLines);\n    _skippedLines.Clear();\n}\n\n"
         "if (File.Exists(_filePath))\n{ ... }\n\nFile.Move(tempPath, _filePath, overwrite: true);\n\n"
         "After (commit e13b1cc):\nFile.Move(tempPath, _filePath, overwrite: true);\n\n"
         "// Only after devices.txt has been replaced successfully are the unreadable lines moved\n"
         "// to the rejected file; if the save fails they stay in devices.txt and in the pending list.\n"
         "if (_skippedLines.Count > 0)\n{\n    File.AppendAllLines(RejectedLinesPath, _skippedLines);\n"
         "    _skippedLines.Clear();\n}",
         "Retested: cycle 4.\nSteps that cannot be undone belong after the step most likely to fail. (This fix later "
         "caused BUG-04.)"],
        ["BUG-03", "Add a new device\n(AddDeviceCommand.Execute)",
         "When Add was the first action, no warning about damaged lines was shown, and the damaged record was "
         "silently moved out of devices.txt on the next save.\nFound: AI-assisted code review (all four reviewers); "
         "reproduced by system test ST-23.\nCause: the warning was checked before the file had been read in this "
         "command, so it used a count of 0.",
         "Before (commit 7d39e0a):\nUi.WriteHeading(Title);\nWarnAboutSkippedRecords();\n\n"
         "string id = Manager.GenerateNewDeviceId();\nUi.WriteLine($\"New device ID: {id}\");\n\n"
         "After (commit 00af193):\nUi.WriteHeading(Title);\n\n"
         "// Generating the ID is the first read of devices.txt, so the warning about unreadable lines\n"
         "// must come after it (see BUG-03 in the development log).\n"
         "string id = Manager.GenerateNewDeviceId();\nWarnAboutSkippedRecords();\n"
         "Ui.WriteLine($\"New device ID: {id}\");",
         "Retested: ST-23 PASS.\nAn ordering bug that the happy-path tests never reached. The IP address on a "
         "damaged line is still not known to the duplicate check (a known limitation), but the user is now warned."],
        ["BUG-04", "File persistence: saving\n(SaveAll)",
         "If devices_rejected.txt could not be written (read-only or open in another program), a save that had "
         "already replaced devices.txt was reported as failed. The damaged lines were then left only in "
         "devices.bak (overwritten by the next save), and DeviceManager would skip the activity-log entry.\n"
         "Found: code review; reproduced by IT-REP-15 (cycle 7).\nCause: introduced by the BUG-02 fix (the append "
         "came after the move but inside the same try).",
         "Before (commit 7d39e0a): the BUG-02 'After' code above.\n\nAfter (commit 00af193):\n"
         "using (StreamWriter? rejectedWriter =\n    _skippedLines.Count > 0 ? File.AppendText(RejectedLinesPath) : null)\n"
         "{\n    if (File.Exists(_filePath))\n    {\n        CopyToBackup();\n    }\n\n"
         "    File.Move(tempPath, _filePath, overwrite: true);\n\n    if (rejectedWriter is not null)\n    {\n"
         "        foreach (string skippedLine in _skippedLines)\n        {\n"
         "            rejectedWriter.WriteLine(skippedLine);\n        }\n\n        _skippedLines.Clear();\n    }\n}",
         "Retested: cycle 8, 169/169.\nIT-REP-14 adjusted: an empty rejected file may now exist after a failed "
         "save; the test still checks that the line is not copied.\nA fix can create a new failure path. (The "
         "'using' line is wrapped here to fit the table.)"],
        ["BUG-05", "Console input\n(ConsoleUI)",
         "When the program's input came from a file that starts with a UTF-8 byte order mark (BOM), the first "
         "answer was rejected (shown as '[BOM]3' is not a valid option), so the requested device list was never "
         "shown.\nFound: code review; reproduced by ST-24.\nCause: .NET does not remove a BOM from redirected "
         "input, and Trim() does not remove it either.",
         "Before (commit 7d39e0a): ConsoleUI had no constructor, so redirected input was read as-is by:\n"
         "public string ReadLine(string prompt)\n{\n    Console.Write(prompt);\n"
         "    string? input = Console.ReadLine();\n    ...\n    return input.Trim();\n}\n\n"
         "After (commit 00af193), new constructor:\npublic ConsoleUI()\n{\n    if (Console.IsInputRedirected)\n    {\n"
         "        var reader = new StreamReader(\n            Console.OpenStandardInput(), new UTF8Encoding(false), "
         "detectEncodingFromByteOrderMarks: true);\n        Console.SetIn(reader);\n    }\n}",
         "Retested: ST-24 PASS.\nThe test harness was also changed to send the input file's exact bytes; "
         "previously it could add or hide a BOM itself."],
        ["TD-01", "System test ST-02 (test case, not program)",
         "ST-02 failed on its first run: \"output missing (in order): 'Total: 4'\".\nThe transcript showed the "
         "program was correct; the expected output listed 'maintenance' after 'Router-99', but the table is sorted "
         "by IP and Router-99 (10.0.0.99) is the last row.",
         "Before (expected):\nRouter-99 ;; 10.0.0.99 ;; maintenance ;; Total: 4\n\nAfter (commit 649f86d):\n"
         "maintenance ;; Router-99 ;; 10.0.0.99 ;; Total: 4",
         "Re-ran all system tests.\nA failing test is not automatically a program bug; check the expectation too."],
        ["TD-02", "System test ST-02 (test case, not program)",
         "The QA review noticed that ST-02's 'maintenance' check would also pass if the update from ST-01 had been "
         "lost, because the fixture already contains another device in maintenance.",
         "Before:\nmaintenance ;; Router-99 ;; 10.0.0.99 ;; Total: 4\n\nAfter (commit 37f761f):\n"
         "Gateway-01 ;; maintenance ;; Router-99 ;; 10.0.0.99 ;;\nTotal: 4 | ... | maintenance: 2 (50.0%)\n"
         "+ file check: devices.txt line 2 = 11111111|Gateway-01|10.0.0.1|maintenance",
         "Passed in the final run.\nA test can pass for the wrong reason; expectations must be specific enough to "
         "fail when the behaviour is wrong."],
    ]
    r.table(["Error ID", "Feature", "Problem", "Fix / Solution (before and after code)", "Notes"], bug_rows,
            [1.5, 3.0, 7.0, 9.4, 5.2], caption="Debugging table", font_size=7.5, code_columns=(3,))

    r.heading("2.3 Other problems found and changes made", 2)
    r.table(["ID", "Area", "Problem", "Solution"], [
        ["TOOL-01", "Test runner script", "Cycle 1 was recorded as 'BUILD FAILED' although all 105 tests passed: the "
                                          "script expected a different summary format.",
         "Parser fixed; cycle 1 corrected from its saved output (runs/run_001.txt)."],
        ["TOOL-02", "Test runner script", "In Windows PowerShell 5.1 the first failing test (xUnit writes to stderr) "
                                          "stopped the script before it saved the results.",
         "Error preference relaxed while dotnet test runs; cycle 3 re-run on the same commit."],
        ["TOOL-03", "System test harness", "Input was sent as text through a StreamWriter, which could add or hide a "
                                           "byte order mark depending on the console.",
         "Input files are now sent byte for byte (this exposed BUG-05)."],
        ["REV-01", "Update (usability)", "A blank device ID gave a red error while every other prompt treats blank as "
                                         "cancel.", "Blank now cancels; ST-25 added (failed before the change)."],
        ["REV-02", "Start-up", "Unknown command-line options were silently ignored.", "Rejected with a clear message "
                                                                                       "and exit code 1; UT-PRG-04."],
        ["REV-03 to REV-08", "Code quality", "Comments that contradicted the code, repeated magic numbers and strings, "
                                             "a hidden side effect, dead properties, inconsistent test names, long "
                                             "lines.", "Fixed in commit 00af193; dotnet format reports no issues."],
        ["QA-01", "Test coverage", "The final QA review found paths with no test: an Add whose save fails, a "
                                   "failed activity-log write after a successful save, and the 15-entry log limit.",
         "Tests ST-26, ST-27, ST-28 and IT-MGR-07 added (commit 37f761f) and run in cycle 10: all passed first "
         "time, so no new defects."],
        ["QA-02", "Test quality", "Some expected results claimed more than the tests checked (UT-SUM-01, IT-REP-02) "
                                  "and two tests logged nothing to quote (UT-PRG-04, IT-REP-15).",
         "Assertions and logged output added in the same commit."],
        ["QA-03", "Assignment 1 documents", "Four flowcharts still showed behaviour from before the review fixes, "
                                            "and some UML details were imprecise.",
         "Flowcharts and UML regenerated from the final code."],
    ], [2.3, 3.0, 9.8, 9.8], caption="Tooling problems and review improvements", font_size=8, spacer=False)
    r.portrait_section()

    # ===================================================================================== 3
    r.heading("3. Evaluation")
    r.heading("3.1 Testing summary", 2)
    r.para(f"Every requirement of Scenario 3 was met on the final version: all {N_AUTO} automated tests and all "
           f"{N_SYS} system tests pass, and {N_PATHS - len(UNTESTED_PATHS)} of the {N_PATHS} execution paths are "
           "covered (Section 1.3). Table 12 summarises each feature.")
    r.table(["Feature", "Paths", "Result", "Defects found during testing", "Observations"], [
        ["Add a new device (FR1)", "9", "All pass", "BUG-03", "Generated ID shown before the questions; duplicate "
                                                              "IPs always rejected, including with extra spaces."],
        ["Update status (FR2)", "9", "All pass", "BUG-01, BUG-02, BUG-04 (in the save it uses)", "Record stays on "
                                                                                                "its line (IT-MGR-02); "
                                                                                                "not-found and same-"
                                                                                                "status handled."],
        ["View all devices (FR3)", "3", "All pass", "None (TD-01 was a test error)", "Numeric IP sort and summary "
                                                                                    "percentages correct."],
        ["Menu, quit and start-up (FR4, FR5)", "8", "All pass (P-MENU-7 untested)", "BUG-05",
         "Every invalid choice handled; closes cleanly when input ends."],
        ["Search (FR6, extra)", "3", "All pass", "None", "Case-insensitive name and partial-IP search."],
        ["Activity log (FR7, extra)", "2", "All pass", "None", "A failed log write leaves the saved change in place "
                                                              "and warns the user (IT-MGR-07, ST-27)."],
        ["Persistence (NFR)", "1 + error paths", "All pass", "BUG-01, BUG-02, BUG-04", "Data survives restarts; "
                                                                                       "damaged lines are kept in "
                                                                                       "devices_rejected.txt."],
    ], [3.6, 1.6, 1.6, 4.0, 5.8], caption="Feature results", font_size=8.5)
    r.para("Patterns and unexpected behaviour:", bold_prefix="")
    r.bullets([
        "**Defects clustered in error-handling code.** Four of the five defects (BUG-01, 02, 04 and 05) were in "
        "code that only runs when something goes wrong: a read-only or locked file, or unusual input bytes. No "
        "defect was found in a normal 'happy path'. This matches the decision to concentrate testing on file "
        "handling, and suggests error paths deserve the most attention in future work too.",
        "**A fix introduced a new defect.** BUG-04 was created by the fix for BUG-02. It was only caught because "
        "the independent review re-examined the changed code, which shows why regression testing and review after "
        "every fix matter.",
        "**Tests only find what they look for.** All 165 tests passed before the review, yet the review found "
        "three more real defects (BUG-03, 04, 05), each in a situation no test had been designed for.",
        "**Not every failure is a program bug.** One failure (TD-01) was a mistake in the expected result, one "
        "test (TD-02) checked less than it claimed, and three problems were in the test tools themselves (TOOL-01 "
        "to TOOL-03).",
        "**Untested paths were found by review, not by testing.** The final QA review found paths no test had "
        "run; the new tests for them all passed first time, which raised confidence without finding new defects.",
        "**Rounding:** with one device in each status the percentages show 33.3% each, which adds up to 99.9%. This "
        "is correct rounding to one decimal place, not an error, but a user could notice it.",
    ])

    r.heading("3.2 Software quality assessment", 2)
    r.para("The assessment uses four of the product quality characteristics of ISO/IEC 25010 (ISO/IEC, 2011), as "
           "summarised by Sommerville (2016).")
    r.heading("Reliability", 3)
    r.para("Strengths: no test, including end of input, read-only and missing files, damaged lines, a byte order "
           "mark and invalid command-line options, made the program crash or lose data. Saves go through a "
           "temporary file and replace devices.txt in one step, the previous version is kept as devices.bak, and "
           "unreadable lines are kept in devices_rejected.txt rather than deleted. Weaknesses: there is no file "
           "locking, so two copies of the program running at the same time could overwrite each other's changes "
           "(last save wins); only one backup generation is kept; IP addresses on unreadable (damaged) lines are "
           "not known to the duplicate check, although the user is warned; comment lines added to devices.txt by "
           "hand are "
           "not kept when it is next saved (they remain in devices.bak); and the 'secure' part of the client's "
           "request is only partly met, because the data is protected against corruption but not against "
           "unauthorised reading (no access control or encryption).")
    r.heading("Usability", 3)
    r.para("Strengths: a numbered menu, an example in every prompt, a 'leave blank to cancel' option at every "
           "data-entry question (name, IP address, device ID, status), specific error messages (for example, which part of an IP address is wrong and which device "
           "already uses an address), and messages marked [OK], [!] or [X] as well as coloured, so they are clear "
           "without colour. Weaknesses: the full menu is printed again after every action, so the screen scrolls "
           "a lot; there is no way to delete a device or correct a name or IP address; long lists are not paged; "
           "file error messages include the full file path, which is long; and only IPv4 is supported.")
    r.heading("Maintainability", 3)
    r.para(f"Strengths: a layered design with one responsibility per class (21 classes, 1 interface, 1 enum); one "
           f"MenuCommand subclass per menu option, so a new option needs one new class; storage hidden behind "
           f"IDeviceRepository; XML comments on every public member; zero compiler warnings (warnings are errors); "
           f"no formatting issues reported by dotnet format; and {N_AUTO} automated tests that make changes safe. "
           f"Weaknesses: the user-interface classes have no automated unit tests (0% coverage by stages 1-2) and "
           f"rely on the system tests; the Device model depends on the static InputValidator; and the reliance on "
           f"exact message text in the system tests means rewording a message requires updating the tests.")
    r.heading("Performance", 3)
    r.para("Measured on the final version with 10,000 devices (IT-PERF-01, logged output): " + PERF
           + ". Typical networks of tens or hundreds of devices are therefore handled instantly. The design reloads "
             "the whole file for every operation, which keeps the data always up to date and the code simple, but "
             "the time grows in proportion to the number of devices; for hundreds of thousands of devices a "
             "database would be needed.")

    r.heading("3.3 Testing and debugging review", 2)
    r.para("The strategy was effective. Re-reading SaveAll after its first passing test cycle prompted two "
           "error-recovery tests (IT-REP-13 and IT-REP-14), which failed straight away and exposed BUG-01 and "
           "BUG-02. The automated system-test harness, with expected results fixed before the "
           "first run and PASS/FAIL decided by the script, made the system tests repeatable (each full run takes "
           "seconds) and removed the temptation to accept 'nearly right' output. Saving the data files before and "
           "after each run made file-related failures easy to diagnose, and keeping a log at the time each bug was "
           "found, with the commit numbers, meant the before/after code in Table 10 could be copied exactly from "
           "git rather than reconstructed.")
    r.para("The main weakness was that the tests were written together with the code, so they shared the same "
           "blind spots: three defects survived 165 passing tests and were only found by the AI-assisted review, "
           "and the later QA review still found paths with no test. The user-interface code is not covered by unit tests, and the system tests check text "
           "messages, which makes them sensitive to wording changes. Colour output and the real interactive feel "
           "cannot be checked by redirected system tests, so a short manual run is still needed.")
    r.para("Unresolved issues: no known defect is open. The first review also left five findings marked "
           "'uncertain'. Three were implemented anyway: rejecting unknown command-line options (REV-02), making the "
           "activity-log write a separate statement (REV-06), and documenting the TD-01 correction in the system "
           "test script. One, '#' comment lines being dropped on save, was accepted as a documented limitation. One, "
           "renaming Ui/Ip to UI/IP, was declined because it would change every diagram for little benefit. Path "
           "P-MENU-7 remains untested (Section 1.3). The known limitations by design are no file locking for "
           "simultaneous users, a single backup generation, comment lines not kept on save, IP addresses on damaged "
           "lines not protected, IPv4 only, and no access control or encryption.")

    r.heading("3.4 Improvements and recommendations", 2)
    r.bullets([
        "**Delete and edit:** add menu options to remove a device and to correct its name or IP address (the "
        "repository already supports rewriting the file).",
        "**Concurrency and storage:** open devices.txt with an exclusive lock while saving, or move to SQLite behind "
        "the existing IDeviceRepository interface; nothing else in the program would need to change.",
        "**Security:** require a login for changes and encrypt the data file, so the client's 'secure' requirement "
        "is fully met.",
        "**IPv6 and status checks:** support IPv6 addresses, and optionally 'ping' devices to suggest their status "
        "automatically.",
        "**Usability:** clear the screen between actions in interactive use only, page long lists, and allow sorting "
        "by name or status.",
        "**Testing:** run the tests automatically on every commit (continuous integration), measure coverage of the "
        "system tests as well, add unit tests for the commands by passing a text reader/writer into ConsoleUI, and "
        "ask a second person to write some of the test cases to reduce shared blind spots.",
    ])

    r.heading("3.5 Learning reflection", 2)
    r.para("[DRAFT FOR THE STUDENT: this section must be rewritten in your own words before submission. The points "
           "below are prompts based on what actually happened in this project.]", italic=True)
    r.bullets([
        "Writing tests before or alongside the code changed how the code was written: for example, passing Random "
        "into DeviceIdGenerator so that a test can force a collision.",
        "Boundary values (255/256, 7/8/9 digits, 30/31 characters) were where the rules had to be most precise; "
        "writing them down as tests forced exact decisions about what is valid.",
        "Passing tests are not proof of no bugs: 165 passing tests did not reveal BUG-03, 04 and 05.",
        "A fix needs its own test, because the fix for BUG-02 created BUG-04.",
        "Keeping a log at the time a bug is found, with the commit and the exact error output, makes the debugging "
        "record accurate and the lessons clearer.",
        "Evaluation means stating weaknesses honestly (for example the lack of file locking), not only strengths.",
    ])

    r.heading("References")
    for ref in [
        "ISO/IEC (2011) ISO/IEC 25010:2011 Systems and software engineering - Systems and software Quality "
        "Requirements and Evaluation (SQuaRE) - System and software quality models. Geneva: ISO.",
        "McCabe, T.J. (1976) 'A complexity measure', IEEE Transactions on Software Engineering, SE-2(4), pp. 308-320.",
        "Microsoft (2024) Unit testing C# with xUnit and dotnet test. Available at: https://learn.microsoft.com/en-us/"
        "dotnet/core/testing/unit-testing-with-dotnet-test (Accessed: 2 December 2026).",
        "Myers, G.J., Sandler, C. and Badgett, T. (2012) The Art of Software Testing. 3rd edn. Hoboken, NJ: Wiley.",
        "Sommerville, I. (2016) Software Engineering. 10th edn. Harlow: Pearson.",
    ]:
        p = r.doc.add_paragraph(ref)
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.first_line_indent = Cm(-0.8)

    # ===================================================================================== appendices
    r.heading("Appendix A: Evidence index")
    r.para("The files below are supporting material kept with the project and available on request; the key "
           "excerpts are already included in Tables 8 and 10 and in Appendix C.", size=9)
    r.table(["Evidence", "Location (Assignment_2 folder)"], [
        ["Final automated test results (stages 1-2)", "Test_Evidence/runs/run_010.trx and run_010.txt"],
        ["All test cycles", "Test_Evidence/test_runs.csv and Test_Evidence/runs/run_001 ... run_010"],
        ["Final system test run (stage 3)", f"Test_Evidence/system/{os.path.basename(FINAL_SYSTEM_RUN)}/ (one folder "
                                            "per test: input, transcript, data before/after)"],
        ["Earlier system test runs", "Test_Evidence/system/run_20261202_164800 (TD-01), run_20261202_170754 "
                                     "(BUG-03/05 before fix), run_20261202_171328 (code freeze)"],
        ["Code coverage", "Test_Evidence/coverage/.../coverage.cobertura.xml"],
        ["Development and debugging log", "Debugging_Evidence/Development_Log.md"],
        ["Before/after diffs", "Debugging_Evidence/diffs/"],
    ], [6.0, 10.6], caption="Evidence index", font_size=8.5)
    r.para("System test run information (run_info.txt):", italic=True)
    r.code(S.run_info, size=8)

    r.heading("Appendix B: Automated test results by test class")
    totals = U.by_class()
    r.table(["Stage", "Test class", "Tests", "Passed"],
            [[k.split("|")[0], k.split("|")[1], str(v[0]), str(v[1])] for k, v in sorted(totals.items())],
            [3.0, 8.0, 2.5, 2.5], caption="Final automated results by class (run_010.trx)", font_size=8.5)

    r.heading("Appendix C: Transcript of the brief's scenario (ST-01)")
    r.para("Complete transcript of system test ST-01 from the final run, showing the brief's narrative: add a "
           "device, update a device's status, view all devices, quit. Typed input is echoed after each prompt.",
           size=9)
    transcript = "\n".join(line.rstrip() for line in S.transcript("ST-01").splitlines())
    r.code(transcript, size=7)

    r.finish(OUT_DOCX, page_numbers)
    return r


def main() -> None:
    first = build()
    pdf = to_pdf(OUT_DOCX)
    pages = heading_pages(pdf, [text for level, text in first.headings if level <= 2])
    build(pages)
    pdf = to_pdf(OUT_DOCX)
    print(f"DOCX: {OUT_DOCX}")
    print(f"PDF : {pdf} ({page_count(pdf)} pages)")
    missing = [t for lvl, t in first.headings if lvl <= 2 and t not in pages]
    if missing:
        print("Headings not located for page numbers:", missing)


if __name__ == "__main__":
    main()
