"""Builds the Assignment 1 screencast script (DOCX + PDF)."""
from __future__ import annotations

from convert import to_pdf
from docgen import ReportBuilder
from evidence import SystemEvidence, UnitEvidence

OUT = r"d:\Assignment\shawsat\Programing\CET1004_Project\Assignment_1\Screencast_Script.docx"
N_AUTO = len(UnitEvidence().results)
N_SYS = len(SystemEvidence().results)
WORDS_PER_SECOND = 140 / 60  # a calm speaking pace


def main() -> None:
    sections = [
        ("1. Introduction", 0, 20, "Title slide or the open solution in Visual Studio.",
         "Hello, I'm [name]. This is my CET1004 screencast for Scenario 3, the Network Device Tracker: a C# console "
         "application that stores network devices in a text file. I'll demonstrate every feature, show the data "
         "files changing, and explain the main code.", []),
        ("2. Project structure", 20, 50, "Solution Explorer, expanding each folder as you mention it.",
         "The solution is organised in layers. Models holds data classes such as Device and Ipv4Address. "
         "Persistence is the only code that reads and writes files. Services holds the business rules in "
         "DeviceManager. UI and Commands handle the console, with one class per menu option. Data holds "
         "devices.txt and the activity log, and there is a separate xUnit test project.", []),
        ("3. Start and main menu", 50, 70, "Press Ctrl+F5. Point at the 'Data folder' line and the menu.",
         "The program shows its data folder, then the menu. Options 1 to 3 and 0 come from the brief; 4 and 5 are "
         "extras. An invalid choice like 9 gives a clear error.",
         [["9", "[X] '9' is not a valid option. Please enter a number from 0 to 5."]]),
        ("4. Add a device", 70, 140, "Console, then the devices.txt tab.",
         "Option 1 generates the unique 8-digit ID first, as the brief requires. A name containing a pipe is "
         "rejected, because the pipe separates fields in the file. An IP address that is already used is refused, "
         "and I'm told which device has it. A part over 255 is also rejected. With a valid, unused address the "
         "device is saved as online and confirmed. In devices.txt the new record is the last line: ID, name, IP "
         "and status.",
         [["1", "New device ID: (8 digits)"], ["Lab|PC", "[X] The device name contains '|' ..."],
          ["Lab-PC-01", "(asks for the IP address)"],
          ["192.168.1.1", "[X] The IP address 192.168.1.1 is already used by device 48213907 (Router-01). ..."],
          ["192.168.1.300", "[X] Part 4 of the IP address (300) is larger than 255."],
          ["192.168.1.60", "[OK] Device ... 'Lab-PC-01' (192.168.1.60) was added with status online."]]),
        ("5. Update a status", 140, 195, "Console, then devices.txt (Visual Studio reloads it automatically).",
         "Option 2 updates a status. An ID that isn't 8 digits is rejected, and an unknown ID is reported as not "
         "found, as the brief says. For the core switch I choose 3, maintenance. In devices.txt the same line has "
         "changed: the record is updated in place, not added again, and the old version is kept as devices.bak.",
         [["2", "Enter the 8-digit device ID ..."], ["1234567", "[X] A device ID must be exactly 8 digits ..."],
          ["2", ""], ["99999999", "[!] Device 99999999 was not found. Returning to the menu."],
          ["2", ""], ["73950264", "Device found: 73950264 Core-Switch-01 (192.168.1.2) - online"],
          ["3", "[OK] Device 73950264 (Core-Switch-01) status changed: online -> maintenance."]]),
        ("6. View all devices", 195, 225, "Console.",
         "Option 3 reads every record and shows a table of ID, name, IP address and status, coloured by status and "
         "sorted numerically by IP. Underneath, a summary calculates each status as a count and a percentage.",
         [["3", "Table of 6 devices; Total: 6 | online: 3 (50.0%) | offline: 1 (16.7%) | maintenance: 2 (33.3%)"]]),
        ("7. Extra features", 225, 250, "Console, then the activity_log.txt tab.",
         "Option 4 searches by part of a name or IP address. Option 5 shows the activity log: every add and status "
         "change is stored with a timestamp in activity_log.txt.",
         [["4", ""], ["router", "Router-01 listed; 1 device(s) found."], ["5", "ADD and UPDATE entries listed"]]),
        ("8. Persistence", 250, 270, "Console: quit, start again with Ctrl+F5, view.",
         "If I quit and start again, viewing shows everything was saved, because the data is read back from the "
         "text file.",
         [["0", "Goodbye!"], ["(Ctrl+F5) 3", "Same 6 devices, Lab-PC-01 included"]]),
        ("9. Code walkthrough", 270, 365, "Code tabs in the order mentioned.",
         "MenuCommand is an abstract class with an abstract Execute method, and each menu option overrides it. "
         "MainMenu keeps them in an array and calls commands[choice - 1].Execute(): that's polymorphism. "
         "In Device, the ID, name and IP can't change and the status has a private setter, so it only changes "
         "through ChangeStatus: encapsulation. Ipv4Address.TryParse checks for four parts from 0 to 255, and "
         "ToUInt32 turns the address into one number for sorting and duplicate checks. DeviceManager holds the "
         "rules: AddDevice re-checks the input, rejects a duplicate IP and saves the device as online; "
         "UpdateDeviceStatus saves the list in its original order, so the record stays on its line. "
         "TextFileDeviceRepository saves to a temporary file and then replaces devices.txt in one step. File "
         "errors become a DataStoreException, which the menu catches, so the program never crashes.", []),
        ("10. Conclusion", 365, 385, "Back to the running program or the solution.",
         f"So the application meets every requirement of Scenario 3, with validation, safe file handling and extra "
         f"features. It passed {N_AUTO} automated tests and {N_SYS} scripted system tests, described in my "
         f"Assignment 2 report. Thank you for watching.", []),
    ]

    def clock(seconds: int) -> str:
        return f"{seconds // 60}:{seconds % 60:02d}"

    r = ReportBuilder("CET1004 Assignment 1 - Screencast Script - Network Device Tracker")
    r.cover("Screencast Script", "CET1004 Assignment 1, Task 3: Screencast Demonstration (maximum 7 minutes)\n"
                                 "Network Device Tracker",
            ["", "Student name: [Student Name]", "Student ID: [Student ID]", "December 2026"])

    total = sections[-1][2]
    r.heading("1. Purpose and timing")
    r.para(f"This script plans a demonstration of {clock(total)}, leaving {420 - total} seconds of margin under the "
           "7-minute limit. It covers everything the brief asks for: the main menu, every key feature working, how "
           "the program stores and retrieves data in its text files, and the main design choices and code "
           "features. The narration is a suggestion: say it in your own words, because you must be able to explain "
           "your code. The speaking time assumes a calm pace of about 140 words per minute; the rest of each slot "
           "is for typing and switching windows.")
    rows = []
    for title, start, end, screen, narration, _ in sections:
        words = len(narration.split())
        rows.append([f"{clock(start)} - {clock(end)}", title, f"{end - start} s",
                     f"{words} words (about {round(words / WORDS_PER_SECOND)} s)"])
    r.table(["Time", "Section", "Slot", "Narration"], rows, [3.0, 5.4, 2.0, 6.2], caption="Timeline", font_size=9)

    r.heading("2. Before recording (checklist)")
    r.numbered([
        "Reset the demonstration data: in the project's Data folder, devices.txt must contain exactly the 5 "
        "demonstration devices (Router-01, Core-Switch-01, File-Server-01, Printer-Floor2, Firewall-01), "
        "activity_log.txt must be empty, and devices.bak / devices_rejected.txt must not exist.",
        "Open NetworkDeviceTracker.sln in Visual Studio 2022 and expand the project folders in Solution Explorer. "
        "Open these tabs in order: Data\\devices.txt, Data\\activity_log.txt, Commands\\MenuCommand.cs, "
        "UI\\MainMenu.cs, Models\\Device.cs, Models\\Ipv4Address.cs, Services\\DeviceManager.cs, "
        "Persistence\\TextFileDeviceRepository.cs.",
        "Start the program with Ctrl+F5 (Start Without Debugging) so the console window stays open. In VS Code, "
        "use 'dotnet run --project NetworkDeviceTracker' in the integrated terminal instead; the debug console "
        "cannot accept typed input.",
        "Make the console readable on video: font size 18-20, window about 110 x 32 characters.",
        "Screen recorder (e.g. OBS Studio): 1920 x 1080, 30 fps, output format MP4 (or record MKV and use File > "
        "Remux Recordings to make an MP4). Test the microphone level first.",
        "Turn off notifications, close unrelated windows and rehearse once with a timer; aim for about 6:30.",
    ])

    r.heading("3. Script")
    for title, start, end, screen, narration, inputs in sections:
        r.heading(f"{title} ({clock(start)} - {clock(end)})", 2)
        r.rich([("b", "On screen: "), ("", screen)])
        r.rich([("b", "Narration: "), ("i", narration)])
        if inputs:
            r.table(["Type exactly", "You should see"], inputs, [3.6, 13.0], font_size=8.5, code_columns=(0,))

    r.heading("4. After recording")
    r.bullets([
        "Check the length is 7 minutes or less and that the console text is readable at full screen.",
        "Save it as Assignment_1_Screencast.mp4 and put it in the Final_Submission folder.",
        "Reset the demonstration data again (see the checklist) before you zip the project, so the submitted "
        "devices.txt contains the clean demonstration records.",
    ])
    r.finish(OUT)
    print(OUT)
    print(to_pdf(OUT))
    for title, start, end, _, narration, _ in sections:
        speak = len(narration.split()) / WORDS_PER_SECOND
        print(f"{title:24} slot {end - start:3d}s  speech {speak:5.1f}s")


if __name__ == "__main__":
    main()
