# CET1004 Submission Checklist: Network Device Tracker

This checklist maps every requirement in the two assignment briefs to where it is met, and lists what the student still has to do. Page numbers refer to the PDFs in `Final_Submission/`. Every document also has a Markdown copy next to its DOCX/PDF.

## Assignment 1: Software Application & Design Documentation (70%)

| Brief requirement | Status | Where it is met |
|---|---|---|
| **Task 1 (25 marks): design documentation** | | |
| Requirements analysis: summary of key functionality | Done | Design Document §1: introduction, problem, objectives, FR1–FR8, NFRs incl. security, user and system requirements, interpretations of the brief |
| System design: high-level architecture with flowcharts | Done | §2: architecture (Fig. 1), main menu (Fig. 2), Add (Fig. 3), Update (Fig. 4), View (Fig. 5), SaveAll (Fig. 6), components, file design |
| UML class diagram: key classes and relationships | Done | §3: overview (Fig. 7) and 4 detailed diagrams (Figs. 8–11), generated from the compiled code; notation table |
| Pseudocode for at least 3 major methods | Done (10) | §4: MainMenu.Run, GenerateUniqueId, AddDeviceCommand.Execute, AddDevice, UpdateDeviceStatus, TryParse, ToUInt32, LoadAll, SaveAll, GetAllDevices + StatusSummary |
| Single PDF or Word file | Done | `Assignment_1_Design_Document.pdf` / `.docx` |
| **Task 2 (60 marks): software implementation** | | |
| Every scenario behaviour (8-digit ID first, duplicate IP check, default online, confirmation, update in place, not found, formatted list, quit) | Done | Source code; system tests ST-01–ST-28 |
| Data types, sequence, conditionals, loops, calculation, file read/write, data structures/arrays, validation/error handling, classes/methods | Done | Design Document Table 7 maps each concept to the code |
| OOP: encapsulation, inheritance, polymorphism, interface | Done | Device / Ipv4Address, MenuCommand + 5 subclasses, IDeviceRepository |
| Above and beyond | Done | Search, activity log, status summary (%), colour output, numeric IP sort, safe save + backup, damaged-line recovery |
| Extra: graphical window | Done (optional) | `NetworkDeviceTracker.Gui` (Windows Forms) reuses the console classes and data file; 14/14 checks in `Assignment_2/Test_Evidence/gui_check/`. The console app remains the assessed program and the default startup project |
| Readable, well-commented code | Done | XML comments throughout, 0 build warnings, `dotnet format` clean |
| Zip of the whole Visual Studio folder (.sln, .cs, .txt) | Done | `Complete_Visual_Studio_Project.zip`: builds, tests and system-tests cleanly from a fresh unzip |
| **Task 3 (15 marks): screencast** | | |
| Video of 7 minutes or less (MP4) | **Student** | Follow `Assignment_1/Screencast_Script.pdf` (timed at 6:25, exact inputs and expected output) |

## Assignment 2: Testing & Evaluation Document (30%)

| Brief requirement | Status | Where it is met |
|---|---|---|
| **Task 1 (35 marks): testing** | | |
| Formal test plan, three-stage process | Done | Report §1.1–1.2 (unit, integration, system) |
| Testing run chart: paths per feature | Done | §1.3 (35 paths, Figs. 1–5), §1.4 regression run chart (Fig. 6) |
| Types of testing per feature/path | Done | §1.5 (Tables 5–6), §1.6 path coverage matrix |
| Test case table: function, input, expected, actual, pass/fail, notes | Done | §1.7 Table 8 (55 rows, actual output copied from the evidence) |
| **Task 2 (35 marks): debugging** | | |
| Table: error, feature, problem, fix (before/after code), notes | Done | §2.2 Table 10 (BUG-01–05, TD-01–02; code copied from git), §2.3 Table 11 |
| **Task 3 (30 marks): evaluation** | | |
| Testing summary | Done | §3.1 |
| Quality assessment: reliability, usability, maintainability, performance | Done | §3.2 |
| Testing and debugging review, unresolved issues | Done | §3.3 |
| Improvements and recommendations | Done | §3.4 |
| Learning reflection | **Student** | §3.5 is a marked DRAFT: rewrite it in your own words |
| Single PDF or Word file | Done | `Assignment_2_Testing_Evaluation.pdf` / `.docx` |

## Final results (evidence)

| Check | Result | Evidence |
|---|---|---|
| Automated tests (unit + integration) | 170 / 170 passed | `Assignment_2/Test_Evidence/runs/run_010.trx` |
| System tests (real program, scripted input) | 28 / 28 passed | `Assignment_2/Test_Evidence/system/run_20261203_091709/` |
| Build | 0 warnings, 0 errors | Zip verification on a fresh copy |
| Code coverage (stages 1–2) | 60% of lines, 70% of branches; 86–100% of the non-UI classes | `Assignment_2/Test_Evidence/coverage/` |
| Known untested path | P-MENU-7 (menu catch-all for unexpected errors) | Stated in Report §1.3 and §3.3 |
| Graphical window checks | 14 / 14 passed (add, validation messages, duplicate IP, update in place, no-change, search, log, shared data) | `Assignment_2/Test_Evidence/gui_check/gui_check_output.txt` |
| Git tags | `v1.0-freeze` (application code), `v1.0-submission` (final tests; same app code) | Solution folder git history |

## Still to do by the student

- [ ] Replace `[Student Name]` and `[Student ID]` in the three DOCX files, then export the PDFs again (Word: File > Save As > PDF).
- [ ] Rewrite the Learning Reflection (Report §3.5) in your own words.
- [ ] Record the screencast (7 minutes or less) and save it as `Final_Submission/Assignment_1_Screencast.mp4`.
- [ ] Check the online references: open each web link in both reference lists (Microsoft, OMG, RFC 791) and set the "Accessed:" date to the day you checked it.
- [ ] Complete the AI declaration form on Canvas for **both** assignments. The reports say the code reviews were AI-assisted, so the declaration must match.
- [ ] Practise explaining the code: the screencast must explain the design choices (the script lists the classes to show).

## Document index

| Document | Word | PDF | Markdown |
|---|---|---|---|
| Design Document (A1) | `Assignment_1/Design_Document.docx` | `.pdf` | `Assignment_1/Design_Document.md` |
| Screencast Script (A1) | `Assignment_1/Screencast_Script.docx` | `.pdf` | `Assignment_1/Screencast_Script.md` |
| Testing & Evaluation Report (A2) | `Assignment_2/Testing_Evaluation_Report.docx` | `.pdf` | `Assignment_2/Testing_Evaluation_Report.md` |
| Project plan and analysis | `Planning/Project_Plan_and_Analysis.docx` | `.pdf` | `Planning/Project_Plan_and_Analysis.md` |
| Development and debugging log | – | – | `Assignment_2/Debugging_Evidence/Development_Log.md` |
| Project overview | – | – | `README.md` |
| Solution overview (inside the zip) | – | – | `Assignment_1/Source_Code/NetworkDeviceTracker/README.md` |

**Note on the graphical window:** the design document, UML, test report and screencast script describe the console application, which is what the briefs ask for. The window was added afterwards as an optional extra. You can show it at the end of the screencast if time allows, but the 6:25 plan does not include it.
