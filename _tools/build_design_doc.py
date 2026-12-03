"""Builds the CET1004 Assignment 1 Design Document (DOCX + PDF) from the frozen code's diagrams."""
from __future__ import annotations

import os
import shutil

from convert import heading_pages, page_count, to_pdf
from docgen import ReportBuilder
from evidence import SystemEvidence, UnitEvidence

N_AUTO = len(UnitEvidence().results)
N_SYS = len(SystemEvidence().results)

ROOT = r"d:\Assignment\shawsat\Programing\CET1004_Project"
A1 = os.path.join(ROOT, "Assignment_1")
FLOW = os.path.join(A1, "Flowcharts")
UML = os.path.join(A1, "UML")
OUT_DOCX = os.path.join(A1, "Design_Document.docx")


def build(page_numbers=None) -> ReportBuilder:
    r = ReportBuilder("CET1004 Assignment 1 - Design Document - Network Device Tracker")
    r.cover(
        "Network Device Tracker",
        "CET1004 Assignment 1: Software Application & Design Documentation\nDesign Document",
        ["Scenario 3: A console-based Network Device Tracker (C# / .NET 8)", "",
         "Student name: [Student Name]", "Student ID: [Student ID]",
         "Module: CET1004", "University of Sunderland", "December 2026"])
    r.contents_placeholder()

    # =====================================================================================
    r.heading("1. Requirements Analysis")
    r.heading("1.1 Introduction", 2)
    r.para("This document is the design blueprint for the Network Device Tracker, a console application written "
           "in C# for .NET 8. It was produced for a small software consultancy's client who needs \"a reliable "
           "and secure way to store, manage, and retrieve structured information and log files\". Of the three "
           "use cases offered, Scenario 3 (Network Device Tracker) was chosen because it is the only one that "
           "requires data to be read, written and updated in place in a text file, which matches the client's "
           "need most closely.")
    r.para("The document follows the order of the brief: requirements analysis (Section 1), system design with "
           "flowcharts (Section 2), UML class diagrams (Section 3) and pseudocode for the main methods "
           "(Section 4). The diagrams and pseudocode were produced from, and checked against, the final version of "
           "the code.")

    r.heading("1.2 Problem description", 2)
    r.para("A network administrator needs to keep track of the devices on a network (routers, switches, servers, "
           "printers) and their current state. Keeping this information in someone's head or in an unstructured "
           "note leads to two common problems:")
    r.bullets([
        "**IP address conflicts:** two devices accidentally configured with the same address stop each other "
        "from working, so a new device must never be given an address that is already in use.",
        "**Out-of-date status information:** when a device goes offline or into maintenance, the record must "
        "be changed in place, not duplicated, so there is always exactly one up-to-date record per device.",
    ])
    r.para("The application solves this with a simple menu-driven program that stores one record per device in "
           "devices.txt, gives every device a unique 8-digit ID, rejects duplicate IP addresses, and lets the "
           "user update and list device statuses. The data is kept between runs.")

    r.heading("1.3 Project objectives", 2)
    r.numbered([
        "Implement every feature described in Scenario 3: add a device, update a device's status, view all "
        "devices and quit, using devices.txt for storage.",
        "Use object-oriented design (encapsulation, inheritance, polymorphism, interfaces) so that the code is "
        "modular, reusable and easy to extend.",
        "Validate every user input and handle file errors so that the program never crashes and never "
        "corrupts or silently loses stored data.",
        "Demonstrate the required programming concepts: data types and variables, sequence, conditionals, "
        "loops, calculation, file input/output, data structures and arrays, validation/error handling, and "
        "classes and methods.",
        "Go beyond the brief with useful extras (search, an activity log, a status summary with percentages, "
        "colour-coded output and safe saving) without making the program harder to use.",
        "Produce code that follows Microsoft's C# conventions (Microsoft, 2024a), with clear comments, and that is "
        "supported by automated tests (reported in Assignment 2).",
    ])

    r.heading("1.4 Functional requirements", 2)
    r.para("Functional requirements state what the system must do; non-functional requirements state how well "
           "it must do it (Sommerville, 2016). FR1-FR5 come directly from the scenario text. FR6-FR8 are additional "
           "features that go beyond the brief.")
    r.table(
        ["ID", "Requirement", "Source", "Implemented in"],
        [
            ["FR1", "Add a new device: the system generates a new, unique 8-digit ID, then asks for the device "
                    "name and IP address.", "Brief", "AddDeviceCommand, DeviceManager.GenerateNewDeviceId, "
                                                     "DeviceIdGenerator"],
            ["FR1.1", "Check for duplicate IP addresses to prevent conflicts; a duplicate is rejected and the "
                      "user is told which device already uses it.", "Brief", "DeviceManager.IsIpAddressInUse, "
                                                                              "DeviceManager.AddDevice"],
            ["FR1.2", "A new device gets the default status \"online\" and a confirmation message is displayed "
                      "before returning to the menu.", "Brief", "DeviceManager.AddDevice, AddDeviceCommand"],
            ["FR2", "Update a device's status: prompt for a device ID, search for the record; if it exists ask for "
                    "the new status and write the change back to devices.txt, updating the existing record.",
             "Brief", "UpdateStatusCommand, DeviceManager.UpdateDeviceStatus, TextFileDeviceRepository.SaveAll"],
            ["FR2.1", "If the record does not exist, notify the user and return to the menu.", "Brief",
             "UpdateStatusCommand"],
            ["FR3", "View all devices: read all records from devices.txt and display a formatted list showing "
                    "ID, name, IP address and current status.", "Brief", "ViewDevicesCommand, "
                                                                         "ConsoleUI.WriteDeviceTable"],
            ["FR4", "Quit the program from the menu.", "Brief", "MainMenu (option 0)"],
            ["FR5", "Show the menu again after every operation until the user quits.", "Brief", "MainMenu.Run"],
            ["FR6", "Search devices by part of a name or IP address (case-insensitive).", "Extra",
             "SearchDevicesCommand, DeviceManager.SearchDevices"],
            ["FR7", "Record every add and status change in activity_log.txt with a timestamp, and let the user "
                    "view the most recent entries.", "Extra", "ActivityLog, ViewActivityLogCommand"],
            ["FR8", "Show a status summary under the device list: total and count and percentage for each "
                    "status.", "Extra", "StatusSummary"],
        ],
        [1.3, 8.0, 1.4, 5.9], caption="Functional requirements", font_size=8.5)

    r.heading("1.5 Non-functional requirements", 2)
    r.table(
        ["ID", "Category", "Requirement", "How it is met"],
        [
            ["NFR-PERSIST", "Persistence", "All device data and the activity log survive closing and restarting "
                                           "the program.", "Plain text files in the Data folder, read at the "
                                                           "start of every operation."],
            ["NFR-REL", "Reliability", "Invalid input or a damaged file never crashes the program or loses "
                                       "data.", "Validation loops; try/catch with DataStoreException; damaged "
                                                "lines are moved to devices_rejected.txt; saves go through a "
                                                "temporary file and keep devices.bak."],
            ["NFR-SEC", "Security (data integrity)", "Stored data cannot be corrupted or silently lost, and every "
                                                      "change can be traced.",
             "All input validated; replace-on-save; devices.bak; damaged lines kept in devices_rejected.txt; "
             "time-stamped activity log. Confidentiality is out of scope (see 1.8)."],
            ["NFR-USAB", "Usability", "Clear numbered menu, examples in every prompt, a way to cancel, and "
                                      "messages that are clear with or without colour.", "ConsoleUI prefixes "
                                                                                          "[OK] / [!] / [X] "
                                                                                          "plus colour; 'leave "
                                                                                          "blank to cancel'."],
            ["NFR-PERF", "Performance", "Each operation completes in well under one second for realistic "
                                        "network sizes.", "Measured in testing: about 0.1 s per operation "
                                                          "with 10,000 devices."],
            ["NFR-MAINT", "Maintainability", "Code is easy to read, change and extend.", "Layered design, one "
                                                                                        "class per menu option, "
                                                                                        "XML comments, "
                                                                                        "automated tests."],
            ["NFR-PORT", "Portability", "Runs anywhere .NET 8 runs; the data files can be read in any text "
                                        "editor.", "Console-only ASCII output; UTF-8 text files."],
        ],
        [2.4, 2.4, 6.1, 5.7], caption="Non-functional requirements", font_size=8.5)

    r.heading("1.6 User requirements", 2)
    r.para("Written as user stories for the main user, a network administrator:")
    r.bullets([
        "As an administrator, I want to add a device by typing only its name and IP address, so that I do not "
        "have to invent IDs myself.",
        "As an administrator, I want the system to refuse an IP address that is already used, so that I never "
        "create an address conflict.",
        "As an administrator, I want to change a device's status using its ID, so that the record always shows "
        "its current state.",
        "As an administrator, I want to see all devices in a neat table with a summary, so that I can check "
        "the state of the network at a glance.",
        "As an administrator, I want to search for a device and see a history of changes, so that I can find "
        "information and audit what was done (extra features).",
        "As an administrator, I want mistakes to be explained clearly and to be able to cancel, so that I can "
        "use the program without training.",
    ])

    r.heading("1.7 System requirements", 2)
    r.table(
        ["Item", "Requirement"],
        [
            ["Operating system", "Windows 10/11 (developed and tested on Windows 11). Also runs on Linux and "
                                 "macOS with .NET 8."],
            ["Runtime / SDK", ".NET 8 runtime to run; .NET 8 SDK to build (SDK 8.0.428 was used)."],
            ["Development tools", "Visual Studio 2022 (17.8 or later) or Visual Studio Code with the C# "
                                  "extension. The solution file is a standard .sln."],
            ["Hardware", "Any PC able to run .NET 8; less than 50 MB of disk space; no network access needed."],
            ["Data files", "Data\\devices.txt and Data\\activity_log.txt inside the project folder (created "
                           "automatically if missing)."],
            ["Testing", "xUnit test project (needs internet access once to download the xUnit packages)."],
        ],
        [4.0, 12.6], caption="System requirements", font_size=9)

    r.heading("1.8 Validation rules and interpretation of the brief", 2)
    r.para("Where the brief does not specify a detail, the following decisions were made and applied "
           "consistently:")
    r.table(
        ["Topic", "Decision", "Reason"],
        [
            ["Device ID", "Random number from 10000000 to 99999999, regenerated until it is not already used; "
                          "stored as text.", "Always exactly 8 digits (no leading zero); unique by construction."],
            ["IP address", "IPv4 only: exactly 4 parts separated by dots, each a whole number 0-255, digits "
                           "only, no leading zeros (e.g. 010).", "The built-in IPAddress.TryParse accepts "
                                                                  "shorthand such as \"10.1\", which would "
                                                                  "allow bad data. An IPv4 address is a 32-bit "
                                                                  "number (Postel, 1981)."],
            ["Duplicate IP", "Compared as numbers (see Ipv4Address.ToUInt32), so spacing cannot bypass the "
                             "check.", "Prevents conflicts reliably."],
            ["Device name", "1-30 characters: letters, digits, spaces, '-', '_' and '.'.", "'|' separates "
                                                                                             "the fields in the "
                                                                                             "file; 30 keeps the "
                                                                                             "table aligned."],
            ["Status", "Exactly online, offline or maintenance, chosen by number (1-3). New devices are "
                       "online.", "The brief's examples; choosing by number avoids typing errors."],
            ["Invalid input in Add", "An error is shown and the question is asked again; leaving the answer "
                                     "blank cancels.", "The user is never forced to start again or get "
                                                       "stuck."],
            ["Update errors", "A badly formatted ID or an ID that is not found shows a message and returns to "
                              "the menu; choosing the current status reports \"no change\".", "As the brief "
                                                                                              "states."],
            ["Security ('secure' in the brief)", "Interpreted as protecting the integrity of the stored data "
                                                 "(validation, safe saving, backups, audit log). Passwords, user "
                                                 "accounts and encryption are out of scope.",
             "The brief's scenario does not mention users or secrecy; a console prototype for one administrator "
             "needs reliable data most. Listed as a future improvement in Assignment 2."],
            ["Updating the record", "All records are loaded, the one record is changed in memory, and the "
                                    "file is rewritten in the same order.", "The record stays on the same "
                                                                            "line, as 'updating the existing "
                                                                            "record' requires."],
        ],
        [2.8, 7.4, 6.4], caption="Validation rules and interpretations", font_size=8.5)

    # =====================================================================================
    r.heading("2. System Design")
    r.heading("2.1 System architecture", 2)
    r.para("The application uses a layered architecture. Calls flow downwards: the presentation layer calls "
           "DeviceManager, which calls the data access layer. The domain model classes are shared by every layer. "
           "This keeps responsibilities separate and makes each part easy to test on its own:")
    r.bullets([
        "**Presentation layer** (UI and Commands folders): ConsoleUI does all console input and output, "
        "MainMenu runs the menu loop, and one MenuCommand subclass handles each menu option.",
        "**Business logic layer** (Services and Validation): DeviceManager applies the rules (unique IDs, "
        "unique IPs, default status, update in place); DeviceIdGenerator creates IDs; InputValidator holds "
        "the validation rules.",
        "**Domain model** (Models): Device, Ipv4Address, DeviceStatus, StatusSummary and OperationResult "
        "represent the data and its rules.",
        "**Data access layer** (Persistence): IDeviceRepository defines how devices are loaded and saved; "
        "TextFileDeviceRepository implements it with devices.txt, and ActivityLog writes activity_log.txt.",
    ])
    r.figure(os.path.join(FLOW, "system_architecture.png"), "Layered system architecture", width_in=5.0)
    r.para("Program.Main is the composition root: it works out where the data folder is, creates the "
           "long-lived objects (ConsoleUI, the repository, the activity log, the ID generator, DeviceManager, the "
           "five command objects and MainMenu), connects them (for example, the repository is passed into DeviceManager's constructor) "
           "and starts the menu. Because DeviceManager depends on the IDeviceRepository interface rather than "
           "the text-file class, the storage could be replaced (for example by a database) without changing "
           "any business logic; the automated tests already do this with an in-memory repository. Two dependencies "
           "cross the layers on purpose: Device uses InputValidator so that it can never hold invalid data, and "
           "MainMenu catches DataStoreException so that file errors are shown to the user instead of stopping the "
           "program.")

    r.heading("2.2 Application workflow: main menu", 2)
    r.para("The main menu runs in a loop until the user chooses 0. Every choice is validated; an invalid choice "
           "shows an error and the menu is shown again. The chosen option is run through the MenuCommand array "
           "(a polymorphic call), and any file error raised inside an option is caught so the program keeps "
           "running.")
    r.figure(os.path.join(FLOW, "main_menu_flowchart.png"), "Main menu flowchart", width_in=5.0)

    r.heading("2.3 Feature flowcharts", 2)
    r.para("Flowchart symbols: oval = start/end, rectangle = process, diamond = decision, parallelogram = "
           "input/output, cylinder = data file.")
    r.heading("2.3.1 Add a new device", 3)
    r.para("The ID is generated first (as the brief requires), then the name and IP address are requested. "
           "Each input is validated in a loop; the IP address is also checked against the stored devices. "
           "DeviceManager re-checks everything before saving, so the rules cannot be bypassed.")
    r.figure(os.path.join(FLOW, "add_device_flowchart.png"), "Add device flowchart", width_in=5.0)
    r.heading("2.3.2 Update a device's status", 3)
    r.figure(os.path.join(FLOW, "update_status_flowchart.png"), "Update status flowchart", width_in=5.2)
    r.heading("2.3.3 View all devices", 3)
    r.figure(os.path.join(FLOW, "view_devices_flowchart.png"), "View all devices flowchart", width_in=5.0)

    r.heading("2.4 System components", 2)
    r.table(
        ["Class", "Layer", "Responsibility"],
        [
            ["Program", "Start-up", "Entry point; resolves the data folder; creates and connects all objects."],
            ["MainMenu", "Presentation", "Menu loop; validates the choice; runs the chosen MenuCommand; "
                                         "catches errors."],
            ["ConsoleUI", "Presentation", "All console input/output: prompts, coloured messages, the device "
                                          "table; handles end of input."],
            ["MenuCommand (abstract)", "Presentation", "Base class of every menu option: Title, Execute(), "
                                                       "shared helpers."],
            ["AddDeviceCommand, UpdateStatusCommand, ViewDevicesCommand, SearchDevicesCommand, "
             "ViewActivityLogCommand", "Presentation", "One class per menu option; each overrides Title and "
                                                       "Execute()."],
            ["DeviceManager", "Business logic", "Add, update, find, list and search devices; enforces unique "
                                                "IDs and IP addresses."],
            ["DeviceIdGenerator", "Business logic", "Creates random unique 8-digit IDs."],
            ["InputValidator", "Business logic", "Reusable validation rules for IDs, names, menu and status "
                                                 "choices."],
            ["Device", "Domain", "One device; protects its data; converts to and from a file line."],
            ["Ipv4Address", "Domain", "Validates and stores an IPv4 address; numeric value for sorting and "
                                      "comparison."],
            ["DeviceStatus / DeviceStatusExtensions", "Domain", "The three statuses and their text form."],
            ["StatusSummary", "Domain", "Counts and percentages per status."],
            ["OperationResult", "Domain", "Success/failure and a message for expected outcomes."],
            ["IDeviceRepository", "Data access", "Interface for loading and saving all devices."],
            ["TextFileDeviceRepository", "Data access", "Reads and writes devices.txt safely."],
            ["ActivityLog", "Data access", "Appends to and reads activity_log.txt."],
            ["DataStoreException, InputClosedException", "Errors", "Custom exceptions for file problems and "
                                                                   "the end of input."],
        ],
        [5.2, 2.6, 8.8], caption="System components", font_size=8.5)

    r.heading("2.5 File storage design", 2)
    r.para("All data is stored as plain text in the project's Data folder using the .NET file API (Microsoft, "
           "2024b), so it can be opened in any editor and shown in the screencast. The folder is found automatically: the program searches upwards from its "
           "own folder for NetworkDeviceTracker.csproj and uses the Data folder next to it (so the files are "
           "visible in Visual Studio); the automated tests pass --data-dir to use a separate folder.")
    r.table(
        ["File", "Purpose", "Format"],
        [
            ["devices.txt", "The device records (required by the brief).",
             "A '#' header line, then one device per line:\nID|Name|IPAddress|status"],
            ["activity_log.txt", "History of every add and status change (extra).",
             "yyyy-MM-dd HH:mm:ss | ACTION | ID | details"],
            ["devices.bak", "The previous version of devices.txt, copied before every save.", "Same as devices.txt"],
            ["devices_rejected.txt", "Lines of devices.txt that could not be read, moved out (never deleted) "
                                     "when the file is next saved.", "timestamp | line N | reason | original "
                                                                     "text"],
        ],
        [3.4, 6.6, 6.6], caption="Data files", font_size=8.5)
    r.para("Example devices.txt (the demonstration data supplied with the project):", italic=True)
    r.code("# ID|Name|IPAddress|Status  (one device per line)\n48213907|Router-01|192.168.1.1|online\n"
           "73950264|Core-Switch-01|192.168.1.2|online\n30487615|File-Server-01|192.168.1.10|maintenance\n"
           "62091758|Printer-Floor2|192.168.1.50|offline\n15862043|Firewall-01|192.168.1.254|online")
    r.para("Example activity_log.txt entries:", italic=True)
    r.code("2026-12-02 16:45:04 | ADD    | 55424244 | Test-PC 192.168.1.77 online\n"
           "2026-12-02 16:45:04 | UPDATE | 73950264 | online -> maintenance")
    r.para("Saving is done in a safe order (Figure 6). The new content is written to a temporary file which then "
           "replaces devices.txt in one step, so a failure part-way through can never leave a half-written "
           "file. The '|' separator can never appear inside a field because device names may not contain it "
           "and IDs, IP addresses and statuses cannot contain it by definition.")
    r.figure(os.path.join(FLOW, "file_storage_flowchart.png"), "Saving devices.txt safely (SaveAll)", width_in=4.2)

    r.heading("2.6 How the required programming concepts are demonstrated", 2)
    r.table(
        ["Concept (brief)", "Where it is used", "Example from the code"],
        [
            ["Data types and variables", "Device, Ipv4Address, StatusSummary, DeviceStatus",
             "string Id; byte[] _octets; uint ToUInt32(); double GetPercentage(); enum DeviceStatus"],
            ["Sequence programming", "DeviceManager.AddDevice",
             "validate -> load -> check ID/IP -> create Device -> save -> log -> confirm"],
            ["Conditional statements", "Ipv4Address.TryParse, MainMenu.Run, DeviceStatusExtensions",
             "if (value > MaxOctetValue) ...; switch (status) ..."],
            ["Loops and repetition", "MainMenu.Run, AddDeviceCommand prompts, LoadAll, DeviceIdGenerator",
             "while (running); while (true) re-prompt; for each line; for (attempt = 1; ...)"],
            ["Calculation", "Ipv4Address.ToUInt32, StatusSummary.GetPercentage, ConsoleUI widths",
             "value = (value * 256) + octet;  count * 100.0 / Total"],
            ["Data persistence (file read/write)", "TextFileDeviceRepository, ActivityLog",
             "File.ReadAllLines, File.WriteAllLines, File.Move, File.AppendAllText"],
            ["Data structures and arrays", "Throughout",
             "byte[] octets, MenuCommand[] commands, string[] parts, List<Device>, Dictionary<DeviceStatus,int>, "
             "HashSet<string>"],
            ["Validation / error handling", "InputValidator, Ipv4Address, repository, MainMenu",
             "TryParse methods; try/catch; DataStoreException; InputClosedException"],
            ["Classes and methods (OOP)", "21 classes (17 sealed, 1 abstract, 3 static), 1 interface, 1 enum",
             "Encapsulation (private set), inheritance (MenuCommand), polymorphism (Execute), "
             "interface (IDeviceRepository)"],
        ],
        [3.6, 5.2, 7.8], caption="Programming concepts mapped to the code", font_size=8.5)

    # =====================================================================================
    r.heading("3. UML Class Diagrams")
    r.heading("3.1 Overview", 2)
    r.para("The class boxes were generated from the compiled program: a reflection tool lists every class, "
           "field, property and method with its visibility and type, so the boxes match the code exactly. The "
           "relationships were added by hand, and an automatic check confirmed that every inheritance and interface "
           "relationship drawn matches the real code. Figure 7 shows all 23 types and their main relationships; "
           "Figures 8-11 show the full details in four parts. The notation follows UML 2.5.1 (Object Management "
           "Group, 2017; Fowler, 2004). A property whose type is another class is shown both as an attribute in the "
           "box and as a named association line, so that each diagram can be read on its own.")
    r.heading("3.2 Notation", 2)
    r.table(
        ["Symbol", "Meaning", "Example"],
        [
            ["+ / - / #", "public / private / protected member", "+ ChangeStatus(...), - _octets, # Manager"],
            ["Underlined", "static member (including constants)", "Ipv4Address.TryParse, OctetCount"],
            ["Italic name / {abstract}", "abstract class or member", "MenuCommand, Title, Execute()"],
            ["{override}", "member that overrides a base-class member", "AddDeviceCommand.Title, Execute()"],
            ["{leaf}", "sealed class: it cannot be inherited from", "Device, DeviceManager (17 classes)"],
            ["{readOnly} / {const} / {get; private set}", "field set once / constant / property with a "
                                                          "private setter", "_octets, OctetCount, Device.Status"],
            ["\u00abinterface\u00bb, \u00abenumeration\u00bb, \u00abstatic\u00bb, \u00ababstract\u00bb",
             "stereotypes", "IDeviceRepository, DeviceStatus, InputValidator, MenuCommand"],
            ["Solid line, hollow triangle", "generalisation (inheritance)", "AddDeviceCommand -> MenuCommand"],
            ["Dashed line, hollow triangle", "realisation (implements an interface)",
             "TextFileDeviceRepository -> IDeviceRepository"],
            ["Hollow diamond", "aggregation: the part is created elsewhere and passed in",
             "DeviceManager (diamond) -> IDeviceRepository"],
            ["Solid arrow", "association: a field or property of that type", "Device -> Ipv4Address, "
                                                                            "MenuCommand -> ConsoleUI"],
            ["Dashed arrow \u00ablabel\u00bb", "dependency (uses, creates, throws, catches, returns)",
             "ConsoleUI ..> InputClosedException"],
        ],
        [4.4, 6.0, 6.2], caption="UML notation used", font_size=8.5)

    r.landscape_section()
    r.heading("3.3 Class diagrams", 2)
    r.figure(os.path.join(UML, "uml_class_overview.png"), "UML class overview (all 23 types and their main "
             "relationships)", width_in=9.6, max_height_in=5.7)
    for image, caption in [("uml_class_diagram_domain.png", "Domain model and validation"),
                           ("uml_class_diagram_services.png", "Business logic and persistence"),
                           ("uml_class_diagram_ui.png", "Presentation layer: start-up, menu and console"),
                           ("uml_class_diagram_commands.png", "Menu command hierarchy")]:
        r.figure(os.path.join(UML, image), caption, width_in=9.6, max_height_in=6.2, new_page=True)
    r.portrait_section()

    r.heading("3.4 Explanation of the design and relationships", 2)
    r.bullets([
        "**Encapsulation:** Device's ID, name and IP address are read-only after construction and its Status "
        "has a private setter, so the only way to change a status is ChangeStatus(). Ipv4Address keeps its "
        "four octets in a private array and can only be created through TryParse(), so every Ipv4Address "
        "object is valid.",
        "**Inheritance and polymorphism:** the five menu options inherit from the abstract MenuCommand class, "
        "which provides the shared Manager and Ui properties and the WarnAboutSkippedRecords() helper. "
        "MainMenu stores them in a MenuCommand[] array and simply calls _commands[choice - 1].Execute(); the "
        "correct subclass's override runs. Adding a menu option means writing one new subclass (the Command "
        "design pattern, Gamma et al., 1994). DataStoreException and InputClosedException inherit from "
        "System.Exception.",
        "**Abstraction (interface):** DeviceManager depends on IDeviceRepository, not on the text-file class. "
        "TextFileDeviceRepository implements it for the real program and an InMemoryDeviceRepository (in the "
        "test project) implements it for fast unit tests.",
        "**Association and aggregation:** each Device holds exactly one Ipv4Address (multiplicity 1). This is "
        "an association rather than composition, because the Ipv4Address is an immutable value object that is "
        "created and validated by Ipv4Address.TryParse before any Device exists and is then passed in. "
        "DeviceManager aggregates the repository, ID generator and activity log, which are created in Program and "
        "passed in through its constructor (dependency injection), so they could be replaced.",
        "**Multiplicity:** MainMenu holds 0..* commands (Program supplies five; the constructor does not require "
        "a minimum); each command uses exactly 1 DeviceManager and 1 ConsoleUI; an OperationResult refers to 0..1 "
        "Device; the activity log is optional (0..1).",
        "**Sealed classes:** every concrete class is sealed ({leaf}), so MenuCommand is the only class designed "
        "to be inherited from; this makes the intended extension point clear.",
        "**Static classes:** InputValidator and DeviceStatusExtensions hold stateless helper methods, so they "
        "are static and need no objects.",
    ])

    # =====================================================================================
    r.heading("4. Pseudocode")
    r.para("Pseudocode is given for the ten main methods, in structured English. Each one follows the logic of "
           "the final C# method with the same name step by step.")

    pseudocode = [
        ("4.1 MainMenu.Run()", "Runs the menu loop until the user quits (Figure 2).", """
METHOD Run()
    SET running TO true
    WHILE running
        TRY
            // ShowMenu lists options 1-5 from the commands array, then 0 = Quit
            CALL ShowMenu()
            SET input TO ConsoleUI.ReadLine("Enter your choice (0-5): ")
            IF NOT TryParseMenuChoice(input, 0, number of commands, OUT choice) THEN
                DISPLAY error "'input' is not a valid option. Please enter a number from 0 to 5."
                CONTINUE WHILE                           // show the menu again
            ENDIF
            IF choice = 0 THEN
                SET running TO false
            ELSE
                CALL commands[choice - 1].Execute()      // polymorphic call
            ENDIF
        CATCH InputClosedException                       // no more input (e.g. end of a script)
            DISPLAY warning "No more input was received, so the application will close."
            SET running TO false
        CATCH DataStoreException AS ex                   // file problem inside an option
            DISPLAY error ex.Message
            DISPLAY "The operation was not completed. Please check the data file and try again."
        CATCH any other Exception AS ex
            DISPLAY error "An unexpected error occurred: " + ex.Message
        ENDTRY
    ENDWHILE
    DISPLAY "Goodbye!"
END METHOD"""),
        ("4.2 DeviceIdGenerator.GenerateUniqueId(existingIds)", "Creates a random unique 8-digit ID; "
                                                                "DeviceManager.GenerateNewDeviceId() first "
                                                                "loads every stored ID into a HashSet and "
                                                                "passes it in.", """
METHOD GenerateUniqueId(existingIds)
    FOR attempt FROM 1 TO MaxAttempts (1000)
        SET number TO random whole number from 10000000 up to (but not including) 100000000
        SET candidate TO number converted to text
        IF existingIds does NOT contain candidate THEN
            RETURN candidate
        ENDIF
    ENDFOR
    THROW InvalidOperationException("Could not generate a unique device ID after 1000 attempts.")
END METHOD"""),
        ("4.3 AddDeviceCommand.Execute()", "The user-facing Add flow (Figure 3). The prompts loop until valid "
                                           "input is entered or the user leaves the answer blank to cancel.", """
METHOD Execute()
    DISPLAY heading "ADD A NEW DEVICE"
    SET id TO DeviceManager.GenerateNewDeviceId()       // first read of devices.txt
    CALL WarnAboutSkippedRecords()                       // warn if any lines could not be read
    DISPLAY "New device ID: " + id

    // PromptForName loops: blank -> null; invalid -> show error and ask again
    SET name TO PromptForName()
    IF name is null THEN
        DISPLAY warning "Adding the device was cancelled. Nothing was saved."
        RETURN
    ENDIF

    // PromptForIpAddress loops: blank -> null; bad format -> error;
    // already used -> "already used by <ID> (<name>)", then ask again
    SET address TO PromptForIpAddress()
    IF address is null THEN
        DISPLAY warning "Adding the device was cancelled. Nothing was saved."
        RETURN
    ENDIF

    SET result TO DeviceManager.AddDevice(id, name, address as text)
    IF result.Success THEN
        // e.g. "Device <id> '<name>' (<ip>) was added with status online."
        DISPLAY success result.Message
    ELSE
        DISPLAY error result.Message
    ENDIF
END METHOD"""),
        ("4.4 DeviceManager.AddDevice(id, name, ipText)", "Re-checks every rule and stores the new device "
                                                          "(defence in depth: the rules hold even if the UI "
                                                          "checks are bypassed).", """
METHOD AddDevice(id, name, ipText)
    IF NOT IsValidDeviceId(id) THEN RETURN Fail("A device ID must be exactly 8 digits.")
    IF NOT IsValidDeviceName(name, OUT nameError) THEN RETURN Fail(nameError)
    IF NOT Ipv4Address.TryParse(ipText, OUT address, OUT ipError) THEN RETURN Fail(ipError)

    SET devices TO repository.LoadAll() as a list        // read devices.txt
    IF a device in devices has Id = id THEN
        RETURN Fail("The ID " + id + " is already in use. Please try again.")
    ENDIF
    SET owner TO the device in devices whose IpAddress equals address (or nothing)
    IF owner exists THEN
        RETURN Fail("The IP address <address> is already used by device <owner.Id> "
                    + "(<owner.Name>).")
    ENDIF

    SET device TO new Device(id, name, address, Online)  // default status online
    ADD device TO END OF devices
    CALL repository.SaveAll(devices)                     // write devices.txt safely
    SET logWarning TO LogChange("ADD", device.Id, name + " " + address + " online")
    SET message TO "Device <id> '<name>' (<address>) was added with status online."
    RETURN Ok(message + logWarning, device)
END METHOD"""),
        ("4.5 DeviceManager.UpdateDeviceStatus(id, newStatus)", "Changes one record and writes it back in the "
                                                                "same position (Figure 4).", """
METHOD UpdateDeviceStatus(id, newStatus)
    IF NOT IsValidDeviceId(id) THEN RETURN Fail("A device ID must be exactly 8 digits.")

    SET devices TO repository.LoadAll() as a list        // in file order
    SET device TO the device in devices with Id = id (or nothing)
    IF device does not exist THEN
        RETURN Fail("Device " + id + " was not found.")
    ENDIF

    SET oldStatus TO device.Status
    IF NOT device.ChangeStatus(newStatus) THEN           // returns false if the status is the same
        RETURN Fail("Device <id> is already <newStatus>. No change was made.", device)
    ENDIF

    CALL repository.SaveAll(devices)                     // same order: the record stays on its line
    SET change TO oldStatus + " -> " + newStatus
    SET logWarning TO LogChange("UPDATE", device.Id, change)
    RETURN Ok("Device <id> (<name>) status changed: " + change + "." + logWarning, device)
END METHOD"""),
        ("4.6 Ipv4Address.TryParse(text, OUT address, OUT error)", "Validates an IPv4 address.", """
METHOD TryParse(text, OUT address, OUT error)
    SET address TO null
    IF text is null, empty or only spaces THEN
        SET error TO "The IP address cannot be empty."
        RETURN false
    ENDIF
    SET parts TO text with surrounding spaces removed, split at every "."
    IF number of parts <> 4 THEN
        SET error TO "An IP address must have exactly 4 numbers separated by dots, e.g. 192.168.1.10."
        RETURN false
    ENDIF
    CREATE array octets of 4 bytes
    FOR i FROM 0 TO 3
        SET part TO parts[i]
        IF part is empty OR longer than 3 characters OR contains a character that is not 0-9 THEN
            SET error TO "Part <i+1> of the IP address (\"<part>\") must be a whole number from 0 to 255."
            RETURN false
        ENDIF
        IF part has more than 1 character AND starts with "0" THEN
            SET error TO "Part <i+1> of the IP address (\"<part>\") must not start with a zero."
            RETURN false
        ENDIF
        SET value TO part converted to a whole number
        IF value > 255 THEN
            SET error TO "Part <i+1> of the IP address (<value>) is larger than 255."
            RETURN false
        ENDIF
        SET octets[i] TO value
    ENDFOR
    SET address TO new Ipv4Address(octets)
    SET error TO empty text
    RETURN true
END METHOD"""),
        ("4.7 Ipv4Address.ToUInt32()", "Calculates the 32-bit numeric value used for sorting and comparing "
                                       "addresses (e.g. 192.168.1.10 = 3232235786).", """
METHOD ToUInt32()
    // value is an unsigned 32-bit number, so 128.0.0.0 and above stay positive
    SET value TO 0
    FOR EACH octet IN octets
        SET value TO (value * 256) + octet               // base-256 place values
    ENDFOR
    RETURN value
END METHOD"""),
        ("4.8 TextFileDeviceRepository.LoadAll()", "Reads devices.txt and skips (but remembers) any lines that "
                                                   "cannot be used (Figure 5).", """
METHOD LoadAll()
    CLEAR skippedLines
    CREATE empty list devices
    IF devices.txt does not exist THEN RETURN devices    // a missing file means no devices yet
    TRY
        SET lines TO every line of devices.txt           // a byte order mark is removed automatically
    CATCH IOException AS ex
        THROW DataStoreException("Could not read the devices file '<path>': " + ex.Message)
    CATCH UnauthorizedAccessException
        THROW DataStoreException("Access to the devices file '<path>' was denied.")
    ENDTRY
    CREATE empty sets seenIds and seenAddresses
    FOR index FROM 0 TO number of lines - 1
        SET line TO lines[index]
        IF line is blank OR (line without leading spaces) starts with "#" THEN CONTINUE FOR
        IF NOT Device.TryParseRecord(line, OUT device) THEN
            ADD "<timestamp> | line <index+1> | invalid format | <line>" TO skippedLines
            CONTINUE FOR
        ENDIF
        IF seenIds contains device.Id OR seenAddresses contains device.IpAddress.ToUInt32() THEN
            ADD "<timestamp> | line <index+1> | duplicate ID or IP address | <line>" TO skippedLines
            CONTINUE FOR
        ENDIF
        ADD device.Id TO seenIds
        ADD device.IpAddress.ToUInt32() TO seenAddresses
        ADD device TO devices
    ENDFOR
    RETURN devices
END METHOD"""),
        ("4.9 TextFileDeviceRepository.SaveAll(devices)", "Writes all devices safely (Figure 6).", """
METHOD SaveAll(devices)
    SET tempPath TO devices.txt path + ".tmp"
    TRY
        CREATE the data folder if it does not exist
        SET lines TO a list containing HeaderLine
        FOR EACH device IN devices
            ADD device.ToFileRecord() TO lines           // "ID|Name|IP|status"
        ENDFOR
        WRITE lines TO tempPath
        IF skippedLines is not empty THEN
            // fails here, before any change, if the file is locked or read-only
            OPEN devices_rejected.txt for appending
        ENDIF
        IF devices.txt exists THEN
            CALL CopyToBackup()                          // devices.txt -> devices.bak (made writable)
        ENDIF
        MOVE tempPath over devices.txt                   // replaces the file in one step
        IF devices_rejected.txt was opened THEN
            WRITE every skipped line TO devices_rejected.txt
            CLEAR skippedLines
        ENDIF
    CATCH IOException or UnauthorizedAccessException
        THROW DataStoreException("Could not save the devices file ...")
    FINALLY
        DELETE tempPath if it still exists
    ENDTRY
END METHOD"""),
        ("4.10 DeviceManager.GetAllDevices() and StatusSummary", "Used by View all devices: sort by IP and "
                                                                 "calculate the summary.", """
METHOD GetAllDevices()
    // numeric order, so 10.0.0.2 comes before 10.0.0.10
    RETURN repository.LoadAll() sorted by device.IpAddress.ToUInt32()
END METHOD

CONSTRUCTOR StatusSummary(devices)
    FOR EACH status IN (Online, Offline, Maintenance)
        SET counts[status] TO 0
    ENDFOR
    SET total TO 0
    FOR EACH device IN devices
        ADD 1 TO counts[device.Status]
        ADD 1 TO total
    ENDFOR
    SET Total TO total
END CONSTRUCTOR

METHOD GetPercentage(status)
    IF Total = 0 THEN RETURN 0                           // avoid dividing by zero
    // 100.0 forces decimal division (whole-number division would give 0)
    RETURN counts[status] * 100.0 / Total
END METHOD"""),
    ]
    for title, intro, code in pseudocode:
        too_long = [line for line in code.split("\n") if len(line) > 104]
        if too_long:
            raise SystemExit(f"Pseudocode line too long in {title}: {too_long[0]!r}")
        r.heading(title, 2)
        r.para(intro)
        r.code(code.strip("\n"), size=7.5)

    # =====================================================================================
    r.heading("5. Design Validation")
    r.para("The design was checked against the implementation in three ways, reported in full in Assignment 2 "
           "(Testing & Evaluation):")
    r.bullets([
        f"{N_AUTO} automated unit and integration tests (xUnit) of the classes shown in Section 3, all passing on "
        "the submitted version.",
        f"{N_SYS} scripted system tests that run the real program with typed input, covering the paths in the "
        "flowcharts of Section 2 (one defensive error handler cannot be triggered by any test; see Assignment "
        "2), all passing.",
        "An AI-assisted independent code review and a final quality-assurance review, whose confirmed findings "
        "were fixed or corrected before this document was finalised.",
    ])

    r.heading("References")
    for ref in [
        "Fowler, M. (2004) UML Distilled: A Brief Guide to the Standard Object Modeling Language. 3rd edn. "
        "Boston, MA: Addison-Wesley.",
        "Gamma, E., Helm, R., Johnson, R. and Vlissides, J. (1994) Design Patterns: Elements of Reusable "
        "Object-Oriented Software. Reading, MA: Addison-Wesley.",
        "Microsoft (2024a) Common C# code conventions. Available at: https://learn.microsoft.com/en-us/dotnet/"
        "csharp/fundamentals/coding-style/coding-conventions (Accessed: 2 December 2026).",
        "Microsoft (2024b) File and stream I/O (.NET). Available at: https://learn.microsoft.com/en-us/dotnet/"
        "standard/io/ (Accessed: 2 December 2026).",
        "Object Management Group (2017) OMG Unified Modeling Language (OMG UML), Version 2.5.1. Available at: "
        "https://www.omg.org/spec/UML/2.5.1 (Accessed: 2 December 2026).",
        "Postel, J. (1981) RFC 791: Internet Protocol. Internet Engineering Task Force. Available at: "
        "https://www.rfc-editor.org/rfc/rfc791 (Accessed: 2 December 2026).",
        "Sommerville, I. (2016) Software Engineering. 10th edn. Harlow: Pearson.",
    ]:
        p = r.doc.add_paragraph(ref)
        p.paragraph_format.left_indent = __import__("docx.shared", fromlist=["Cm"]).Cm(0.8)
        p.paragraph_format.first_line_indent = __import__("docx.shared", fromlist=["Cm"]).Cm(-0.8)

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
