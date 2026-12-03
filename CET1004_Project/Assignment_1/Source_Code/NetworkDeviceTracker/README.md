# Network Device Tracker (CET1004 Assignment 1, Scenario 3)

A C# (.NET 8) console application that keeps track of network devices in a text file (`devices.txt`). It can add devices with a unique 8-digit ID, rejects duplicate IP addresses, updates a device's status in place and lists all devices.

## How to run

**Visual Studio 2022 (17.8 or later):** open `NetworkDeviceTracker.sln` and press **Ctrl+F5** (Start Without Debugging).

**Command line (.NET 8 SDK):**

```
dotnet run --project NetworkDeviceTracker
```

The program uses the data files in `NetworkDeviceTracker/Data/` and prints the folder it is using at start-up.

## Menu

| Option | Feature |
|---|---|
| 1 | Add a new device: an 8-digit ID is generated, then the name and IP address are requested; duplicate IPs are refused; the device is saved as online |
| 2 | Update a device's status (online / offline / maintenance); the existing record in devices.txt is updated in place |
| 3 | View all devices: a table sorted by IP address, with a summary of counts and percentages per status |
| 4 | Search devices by part of a name or IP address *(extra)* |
| 5 | View the activity log of all adds and status changes *(extra)* |
| 0 | Quit |

Invalid input is explained and the question asked again; leaving an answer blank cancels.

## Data files (`NetworkDeviceTracker/Data/`)

| File | Contents |
|---|---|
| `devices.txt` | One device per line: `ID|Name|IPAddress|status` (after a `#` header line) |
| `activity_log.txt` | Time-stamped history: `yyyy-MM-dd HH:mm:ss | ACTION | ID | details` |
| `devices.bak` | Previous version of devices.txt, written before each save (created automatically) |
| `devices_rejected.txt` | Lines of devices.txt that could not be read, moved out on the next save (created only if needed) |

## Project structure

```
NetworkDeviceTracker.sln
NetworkDeviceTracker/          the application
  Program.cs                   start-up: finds the data folder, creates and connects the objects
  Models/                      Device, Ipv4Address, DeviceStatus, StatusSummary, OperationResult
  Persistence/                 IDeviceRepository, TextFileDeviceRepository, ActivityLog, DataStoreException
  Services/                    DeviceManager (business rules), DeviceIdGenerator
  Validation/                  InputValidator
  UI/                          ConsoleUI, MainMenu, InputClosedException
  Commands/                    MenuCommand (abstract) and one subclass per menu option
  Data/                        devices.txt, activity_log.txt
NetworkDeviceTracker.Tests/    xUnit unit and integration tests (170)
SystemTests/                   scripted system tests of the real program (28)
```

Key design points:
- **Inheritance and polymorphism:** each menu option is a `MenuCommand` subclass, and `MainMenu` calls `Execute()` on the chosen one.
- **Encapsulation:** a `Device` can only change its status through `ChangeStatus()`, and an `Ipv4Address` is always valid.
- **Interface:** storage sits behind `IDeviceRepository`. The tests use an in-memory version.
- **Safe saving:** data is written to a temporary file and then replaces `devices.txt` in one step.

## How to test

```
dotnet test                                                                   # 170 unit + integration tests
powershell -ExecutionPolicy Bypass -File SystemTests/Run-SystemTests.ps1      # 28 system tests
```

The system tests run the real program with scripted keyboard input against a fresh copy of test data. They save every transcript and the data files before and after each run, and decide PASS or FAIL automatically. Command-line option used by the tests: `--data-dir <folder>` (use a different data folder).
