# CET1004 Project: Network Device Tracker

This folder holds the CET1004 Assignment 1 (software and design documentation) and Assignment 2 (testing and evaluation) deliverables for **Scenario 3: Network Device Tracker**, a C# / .NET 8 console application.

## Folder layout

```
CET1004_Project/
  README.md                         (this file)
  Submission_Checklist.md           every brief requirement -> status and location; what the student still has to do
  Planning/                         Phase 1-3 analysis: requirements checklist, scenario comparison, architecture
    Project_Plan_and_Analysis.md / .docx / .pdf
  Assignment_1/
    Design_Document.docx / .pdf / .md     Task 1: requirements, system design, UML, pseudocode
    Screencast_Script.docx / .pdf / .md   Task 3: timed script (6:25) with exact inputs and expected output
    Source_Code/NetworkDeviceTracker/   Task 2: the Visual Studio solution
      NetworkDeviceTracker.sln
      NetworkDeviceTracker/         the console application (Data/devices.txt, Data/activity_log.txt)
      NetworkDeviceTracker.Tests/   xUnit unit and integration tests
      SystemTests/                  scripted system tests (Run-SystemTests.ps1)
      NetworkDeviceTracker.Gui/     optional graphical window (Windows Forms) using the same classes and data
      README.md                     how to run and test the solution (also inside the zip)
    UML/                            class diagrams (.png, .svg, Graphviz .dot)
    Flowcharts/                     architecture and flowcharts (.png, .svg, .dot)
  Assignment_2/
    Testing_Evaluation_Report.docx / .pdf / .md
    Run_Charts/                     per-feature path charts and the regression run chart
    Test_Evidence/                  every test cycle (runs/), system-test transcripts (system/), coverage,
                                    gui_check/ (automated check of the graphical window + screenshots)
    Debugging_Evidence/             Development_Log.md (written as bugs were found) and before/after diffs
  Final_Submission/
    Complete_Visual_Studio_Project.zip
    Assignment_1_Design_Document.pdf / .docx
    Assignment_1_Screencast_Script.docx
    Assignment_2_Testing_Evaluation.pdf / .docx
    (Assignment_1_Screencast.mp4: to be recorded by the student)
```

## Build, run and test

Requirements: the .NET 8 SDK. Visual Studio 2022 (17.8 or later) or VS Code is optional.

```
cd Assignment_1/Source_Code/NetworkDeviceTracker
dotnet build                                   # or open NetworkDeviceTracker.sln and press Ctrl+F5
dotnet run --project NetworkDeviceTracker      # console app; uses NetworkDeviceTracker/Data/devices.txt
dotnet run --project NetworkDeviceTracker.Gui  # optional graphical window; same data file
dotnet test                                    # 170 unit and integration tests
powershell -ExecutionPolicy Bypass -File SystemTests/Run-SystemTests.ps1   # 28 system tests
```

The application code is tagged `v1.0-freeze` and the final test suite `v1.0-submission` in the local git history of the solution folder (the application code is identical in both). The `.git` folder is not included in the submission zip.

## Status

| Deliverable | Status |
|---|---|
| Working application (all Scenario 3 features plus search, activity log and status summary) | Done: 170/170 automated tests and 28/28 system tests pass |
| Optional graphical window (NetworkDeviceTracker.Gui) | Done: an extra front end reusing the console classes; 14/14 automated GUI checks pass. Not described in the A1/A2 documents, which cover the assessed console app |
| A1 Design Document (DOCX + PDF) | Done |
| A1 Screencast script | Done; the student records the MP4 |
| A2 Testing & Evaluation Report (DOCX + PDF) | Done; the Learning Reflection is a marked draft for the student to rewrite |
| Submission zip | Done; verified by building and testing a fresh copy |

## Still to do by the student

1. Replace `[Student Name]` and `[Student ID]` on the cover pages (DOCX), then export the PDFs again (Word: File > Save As > PDF).
2. Rewrite Section 3.5 "Learning reflection" of the A2 report in your own words (it is marked DRAFT). Also reword the "lessons" notes if you wish.
3. Record the screencast (7 minutes or less) using `Assignment_1/Screencast_Script.pdf`, and save it as `Final_Submission/Assignment_1_Screencast.mp4`.
4. Complete the academic declaration form on Canvas for **both** assignments, declaring the AI assistance used to produce the code, tests and documents.
5. Make sure you can explain every part of the code: the screencast asks you to explain your design choices.
