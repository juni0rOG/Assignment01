# CET1004 Assignments 1 & 2: Project Plan and Analysis

*Working document covering Phases 1–3: brief analysis, scenario selection and architecture. Prepared on 2 December 2026.*

---

## 1. The two assignments at a glance

| | Assignment 1: Software Application & Design Documentation | Assignment 2: Testing & Evaluation Document |
|---|---|---|
| Weight | 70% of the module (approx. 40 hours) | 30% of the module (approx. 20 hours) |
| Learning outcomes | Programming fundamentals and file handling; OOP; SDLC practice; requirements analysis and UML modelling | Test, debug and evaluate software using industry techniques |
| Deliverables | Design document (PDF/DOCX), C# source zip (.sln, .cs, .txt), screencast MP4 of 7 minutes or less, AI declaration form | One report (PDF/Word), AI declaration form |
| Marking | Design: requirements and system design 10, UML and pseudocode 15. Software: OOP 20, elegance and above-and-beyond 20, programming practices 20. Screencast 15 | Testing 35, Debugging 35, Evaluation 30 |

**Dependency:** Assignment 2 tests, debugs and evaluates the *same* application built in Assignment 1. Its test cases, run charts, bug log and evaluation must therefore come from the real code and real test runs. That is why the code is frozen before either document is finalised.

## 2. Requirements checklist

### Assignment 1
| ID | Requirement (from the brief) | Where it is satisfied |
|---|---|---|
| A1.1 | Requirements analysis: summary of key functionality | Design Document §1 |
| A1.2 | System design: high-level architecture, flowcharts | Design Document §2, `Assignment_1/Flowcharts/` |
| A1.3 | UML class diagram: key classes and relationships | Design Document §3, `Assignment_1/UML/` |
| A1.4 | Pseudocode for at least 3 major methods ("all main methods" for Excellent) | Design Document §4 |
| A1.5 | Data types/variables, sequence, conditionals, loops, calculation, file read and write, data structures/arrays, validation/error handling, classes and methods | Source code; mapped in Design Document "concept → code" table |
| A1.6 | Every scenario feature working | Source code; confirmed by system tests ST-01…ST-28 |
| A1.7 | Functionality that goes above and beyond | Search, activity log, status summary (%), colour-coded statuses, numeric IP sort, safe save with backup, damaged-line recovery |
| A1.8 | Coding standards: naming, layout, comments | Source code (XML documentation, consistent layout, zero-warning build) |
| A1.9 | Screencast of 7 minutes or less covering the menu, every feature, file storage and design choices | `Assignment_1/Screencast_Script.docx` (student records the MP4) |
| A1.10 | Zip of the whole Visual Studio folder | `Final_Submission/Complete_Visual_Studio_Project.zip` |

### Assignment 2
| ID | Requirement (from the brief) | Where it is satisfied |
|---|---|---|
| A2.1 | Formal test plan using a three-stage testing process | Report §1 (unit → integration → system) |
| A2.2 | Testing run chart: execution paths per feature | Report §1 path charts |
| A2.3 | Types of testing per feature/path | Report §1 testing-types matrix |
| A2.4 | Test case table: function, input, expected, actual, pass/fail, notes | Report §1 (actual results copied from saved evidence) |
| A2.5 | Debugging table: error, feature, problem, fix (with before/after code), notes | Report §2 (from `Debugging_Evidence/Development_Log.md`) |
| A2.6 | Evaluation: testing summary, quality (reliability, usability, maintainability, performance), testing and debugging review, improvements, learning reflection | Report §3 |

## 3. Scenario comparison

Three independent reviewers each scored all three scenarios from a different angle: the marking rubric, testing and debugging potential, and delivery risk. Scores are averages out of 10; for complexity, 10 means easiest.

| Criterion | Dice Battle Game | Secure Password Manager | **Network Device Tracker** |
|---|---|---|---|
| Implementation complexity | 7.7 | 6.3 | **8.0** |
| OOP opportunities | **8.7** | 7.3 | 6.0 |
| File handling / persistence | 4.0 | 7.3 | **10.0** |
| Data structures and arrays | 7.0 | **8.3** | 7.7 |
| Validation and error handling | 5.0 | 8.0 | **9.0** |
| Testing opportunities (A2) | 6.0 | 8.3 | **9.0** |
| High-mark potential | 6.0 | **8.3** | **8.3** |
| 7-minute screencast | 6.7 | 8.3 | **9.0** |
| **Total (of 80)** | 51.0 | 62.3 | **67.0** |

**Decision: Network Device Tracker** (two of the three reviewers ranked it first).
- It is the only scenario that requires reading, writing **and updating** a text file.
- It behaves predictably, so tests repeat exactly.
- The brief reads like an acceptance test (add → update → view → quit).
- It has clear boundaries to test (IP octets 0/255/256, 7-, 8- and 9-digit IDs).

Its weakness, a thin natural OOP structure, is addressed by the design in §5.

**Runner-up: Password Manager.** It has more algorithmic content, but it involves three fiddly algorithms, and its strength checker has no menu path in the brief.
**Dice Battle Game: not recommended.** It never reads a file back, has little input to validate, and its randomness makes testing and the live demo unpredictable.

## 4. Interpretations of the brief

| Topic | Interpretation adopted |
|---|---|
| 8-digit ID | Random in 10000000–99999999 (no leading zero), regenerated until unused, stored as text |
| IP address | IPv4 dotted-quad only: exactly 4 parts, each 0–255, digits only, no leading zeros. Duplicates are compared as numbers, so spacing cannot bypass the check |
| Status | Exactly online / offline / maintenance, chosen from a numbered list (1–3). New devices are online |
| Invalid input during Add | Show a clear error and ask again; leaving the field blank cancels |
| Update ID | Wrong format or not found: show a message and return to the menu (as the brief says). Choosing the current status reports "no change" |
| Updating the record | Load all records → change the one record → rewrite the file in the **same order**, so only that line changes |
| File format | One record per line, `ID|Name|IP|status`, with a `#` header line. `|` is not allowed in names |
| Three-stage testing | Stage 1 unit tests, Stage 2 integration tests (real files), Stage 3 system tests (the real program driven by scripted input) |

## 5. Architecture

Layers: **Models** (data and rules) → **Persistence** (files) → **Services** (business logic) → **Commands/UI** (console). `Program` connects everything.

| Class | Responsibility | OOP concept shown |
|---|---|---|
| `DeviceStatus` (enum) + `DeviceStatusExtensions` | The three statuses and their single text mapping | Enum, extension methods |
| `Ipv4Address` | Validates IPv4 text; stores the 4 octets in a byte array; calculates its numeric value for sorting and comparison | Encapsulation, immutability, arrays, calculation, overriding `Equals`/`ToString` |
| `Device` | One device. The ID, name and IP cannot change; the status changes only through `ChangeStatus()`. Converts to and from a file line | Encapsulation, constructor validation |
| `StatusSummary` | Counts and percentages per status | `Dictionary`, calculation |
| `OperationResult` | Success/failure plus a message for expected outcomes | Factory methods |
| `IDeviceRepository` | Storage abstraction (text file in the app, in-memory in the tests) | Interface, polymorphism |
| `TextFileDeviceRepository` | Reads/writes devices.txt: safe save via a temp file, `.bak` backup, damaged lines moved to `devices_rejected.txt` | File I/O, exception wrapping |
| `ActivityLog` | Appends time-stamped history lines to activity_log.txt | File I/O (append) |
| `DataStoreException`, `InputClosedException` | Custom exceptions with user-friendly messages | Inheritance from `Exception` |
| `DeviceIdGenerator` | Unique random 8-digit IDs (the `Random` object is passed in, so tests can control it) | Loops, sets, dependency injection |
| `DeviceManager` | Business rules: add, update, find, list, search, duplicate-IP check | Composition |
| `InputValidator` | Reusable validation rules | Static utility class |
| `ConsoleUI` | All console input/output; colours and text prefixes; the aligned table | Separation of concerns |
| `MenuCommand` (abstract) + 5 subclasses | One class per menu option; the menu calls `Execute()` polymorphically | **Inheritance and polymorphism** |
| `MainMenu` | Menu loop over a `MenuCommand[]` array; catches errors so the program keeps running | Arrays, loops, exception handling |
| `Program` | Entry point; finds the data folder; wires the objects together | Composition root |

## 6. Testing strategy (feeds Assignment 2)
- **Stage 1, Unit (xUnit):** each class in isolation. Boundary values (octets 0/255/256, 7-, 8- and 9-digit IDs, names of 30 and 31 characters, ID range limits), invalid formats, calculations, and the business rules against an in-memory repository.
- **Stage 2, Integration (xUnit, real files in temp folders):**
  - persistence across a simulated restart
  - in-place updates
  - missing, read-only, damaged and BOM-encoded files
  - activity log
  - a 10,000-device performance test
- **Stage 3, System (scripted runs of the real program):** 28 cases whose expected results were committed before their first run. Every transcript and before/after data file is kept as evidence.
- **Honesty rules:**
  - Every "actual result" comes from saved evidence.
  - Every bug in the debugging table comes from the development log, written when the bug was found.
  - No bugs were planted.

## 7. Roadmap (status at completion)
1. Phases 1-2: analysis and scenario selection ✔
2. Phase 3: architecture ✔
3. Phase 4: implementation with tests written alongside the code, plus a genuine development log ✔ (5 defects found and fixed, AI-assisted code review)
4. Phase 5: design document (flowcharts, UML generated from the compiled code, pseudocode for 10 methods) ✔
5. Phase 6: testing and evaluation report (170 automated tests, 28 system tests, all evidence-backed) ✔
6. Phase 7: QA review; findings fixed, untested paths tested, documents regenerated ✔
7. Phase 8: screencast script (6:25 plan) ✔; the recording is done by the student
8. Phase 9: final folder organisation and submission zip ✔

## 8. Decisions recorded
- Scenario: Network Device Tracker (student's choice after the comparison).
- Tools installed: .NET 8 SDK 8.0.428, Graphviz 16.1.2, LibreOffice 26.8, python-docx 1.2.0.
- Cover pages use the placeholders `[Student Name]` / `[Student ID]`.
- The screencast video is recorded by the student; this project supplies the script.
- **AI use must be declared** on the Canvas academic declaration form for both assignments.
