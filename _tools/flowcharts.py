"""Generates the Assignment 1 flowcharts (Graphviz DOT) and renders them to PNG and SVG.

Shapes follow standard flowchart conventions:
  oval = start/end, rectangle = process, diamond = decision,
  parallelogram = input/output, cylinder = data file.
"""
from __future__ import annotations

import os
import subprocess

DOT = r"C:\Program Files\Graphviz\bin\dot.exe"
OUT = r"d:\Assignment\shawsat\Programing\CET1004_Project\Assignment_1\Flowcharts"

STYLE = """
  graph [fontname="Arial", fontsize=11, nodesep=0.35, ranksep=0.32, pad=0.25, bgcolor="white"];
  node  [fontname="Arial", fontsize=10, style="filled", fillcolor="#FFFFFF", color="#1F3A5F", penwidth=1.3, margin="0.12,0.06"];
  edge  [fontname="Arial", fontsize=9, color="#333333", arrowsize=0.7];
"""


def terminal(name, label):
    return f'  {name} [shape=oval, fillcolor="#D9E2F3", label="{label}"];\n'


def process(name, label):
    return f'  {name} [shape=box, label="{label}"];\n'


def decision(name, label):
    return f'  {name} [shape=diamond, fillcolor="#FFF2CC", label="{label}", margin="0.04,0.02"];\n'


def io(name, label):
    return f'  {name} [shape=parallelogram, fillcolor="#E2EFDA", label="{label}"];\n'


def datafile(name, label):
    return f'  {name} [shape=cylinder, fillcolor="#FCE4D6", label="{label}"];\n'


def graph(name, body, rankdir="TB"):
    return f"digraph {name} {{\n  rankdir={rankdir};\n{STYLE}\n{body}}}\n"


CHARTS = {}

# ----------------------------------------------------------------------------- main menu
CHARTS["main_menu_flowchart"] = graph("MainMenu", "".join([
    terminal("start", "Start program"),
    decision("opts", "Command-line\\noptions valid?"),
    io("starterr", "Show 'The application could\\nnot start: ...'; exit code 1"),
    process("create", "Resolve data folder; create repository,\\nActivityLog, DeviceIdGenerator, DeviceManager,\\nConsoleUI and the MenuCommand[] array"),
    io("showmenu", "Display main menu\\n1 Add  2 Update  3 View\\n4 Search  5 Activity log  0 Quit"),
    io("read", "Read choice"),
    decision("valid", "Whole number\\n0 to 5?"),
    io("invalid", "Show error:\\n'not a valid option'"),
    decision("quit", "Choice\\n= 0?"),
    process("exec", "commands[choice - 1].Execute()\\n(polymorphic call)"),
    decision("exc", "Exception\\nthrown?"),
    decision("kind", "Which\\nexception?"),
    io("ended", "Show warning:\\n'No more input was received'"),
    io("dserr", "Show file error message +\\n'operation was not completed'"),
    io("othererr", "Show 'An unexpected\\nerror occurred: ...'"),
    io("bye", "Display 'Goodbye!'"),
    terminal("end", "End program"),
    """
  start -> opts;
  opts -> starterr [label=" no"];
  starterr -> end;
  opts -> create [label=" yes"];
  create -> showmenu -> read -> valid;
  valid -> invalid [label=" no"];
  invalid -> showmenu [constraint=false];
  valid -> quit [label=" yes"];
  quit -> bye [label=" yes"];
  quit -> exec [label=" no"];
  exec -> exc;
  read -> exc [style=dashed, label=" input ended\\n while reading"];
  exc -> showmenu [label=" no", constraint=false];
  exc -> kind [label=" yes"];
  kind -> ended [label=" InputClosed"];
  kind -> dserr [label=" DataStore"];
  kind -> othererr [label=" other"];
  ended -> bye;
  dserr -> showmenu [constraint=false];
  othererr -> showmenu [constraint=false];
  bye -> end;
"""]))

# ----------------------------------------------------------------------------- add device
CHARTS["add_device_flowchart"] = graph("AddDevice", "".join([
    terminal("start", "Option 1:\\nAdd a new device"),
    process("gen", "GenerateNewDeviceId():\\nload IDs from devices.txt;\\nrandom 10000000-99999999\\nuntil not already used"),
    decision("skip", "Lines skipped\\nwhile reading?"),
    io("warn", "Show warning: N line(s)\\ncould not be read"),
    io("showid", "Display new device ID"),
    io("name", "Prompt for device name"),
    decision("nblank", "Name\\nblank?"),
    decision("nvalid", "Name valid?\\n(1-30 chars: letters,\\ndigits, spaces, - _ .)"),
    io("nerr", "Show name error"),
    io("ip", "Prompt for IP address"),
    decision("iblank", "IP\\nblank?"),
    decision("ivalid", "Valid IPv4?\\n(4 parts, 0-255,\\nno leading zeros)"),
    io("ierr", "Show IP format error"),
    decision("dup", "IP already\\nused by a\\ndevice?"),
    io("duperr", "Show 'already used by\\n<ID> (<name>)'"),
    io("cancel", "Show 'cancelled -\\nnothing was saved'"),
    decision("recheck", "AddDevice():\\nre-checks pass?"),
    io("fail", "Show error message\\n(nothing saved)"),
    process("save", "Create Device (status = online);\\nSaveAll() writes all devices\\n(temp file, then replace)"),
    datafile("file", "devices.txt"),
    process("log", "Record ADD entry"),
    datafile("logfile", "activity_log.txt"),
    io("ok", "Display confirmation:\\n'Device ... was added\\nwith status online'\\n(+ warning if the log\\ncould not be written)"),
    terminal("end", "Return to main menu"),
    process("savefail", "Save fails: DataStoreException\\npassed to the main menu\\n(see Figure 2)"),
    """
  start -> gen -> skip;
  skip -> warn [label=" yes"];
  skip -> showid [label=" no"];
  warn -> showid;
  showid -> name -> nblank;
  nblank -> cancel [label=" yes"];
  nblank -> nvalid [label=" no"];
  nvalid -> nerr [label=" no"];
  nerr -> name [constraint=false];
  nvalid -> ip [label=" yes"];
  ip -> iblank;
  iblank -> cancel [label=" yes"];
  iblank -> ivalid [label=" no"];
  ivalid -> ierr [label=" no"];
  ierr -> ip [constraint=false];
  ivalid -> dup [label=" yes"];
  dup -> duperr [label=" yes"];
  duperr -> ip [constraint=false];
  dup -> recheck [label=" no"];
  recheck -> fail [label=" no"];
  recheck -> save [label=" yes"];
  save -> log -> ok -> end;
  save -> file [style=dashed, arrowhead=none];
  save -> savefail [style=dashed, label=" error"];
  log -> logfile [style=dashed, arrowhead=none];
  cancel -> end;
  fail -> end;
  { rank=same; save; file; }
  { rank=same; log; logfile; }
"""]))

# ----------------------------------------------------------------------------- update status
CHARTS["update_status_flowchart"] = graph("UpdateStatus", "".join([
    terminal("start", "Option 2:\\nUpdate a device's status"),
    io("id", "Prompt for 8-digit device ID"),
    decision("idblank", "ID\\nblank?"),
    decision("idok", "Exactly\\n8 digits?"),
    io("iderr", "Show 'must be exactly\\n8 digits'"),
    process("find", "FindById(): load devices.txt\\nand search for the ID"),
    decision("skip", "Lines skipped\\nwhile reading?"),
    io("warn", "Show warning: N line(s)\\ncould not be read"),
    decision("found", "Device\\nfound?"),
    io("nf", "Show 'Device <ID>\\nwas not found'"),
    io("show", "Display device details"),
    io("status", "Prompt for new status\\n1 = online, 2 = offline,\\n3 = maintenance"),
    decision("sblank", "Blank?"),
    io("cancel", "Show 'update cancelled.\\nNothing was changed'"),
    decision("sok", "1, 2 or 3?"),
    io("serr", "Show 'not a valid choice'"),
    process("upd", "UpdateDeviceStatus(): load all devices\\n(file order); find device;\\nChangeStatus(newStatus)"),
    decision("changed", "Status\\ndifferent?"),
    io("same", "Show 'already <status>.\\nNo change was made'"),
    process("save", "SaveAll() in the SAME order:\\nthe record stays on its line"),
    datafile("file", "devices.txt"),
    process("log", "Record UPDATE entry\\n'old -> new'"),
    datafile("logfile", "activity_log.txt"),
    io("ok", "Display confirmation:\\n'status changed: old -> new'\\n(+ warning if the log\\ncould not be written)"),
    process("savefail", "Save fails: DataStoreException\\npassed to the main menu\\n(see Figure 2)"),
    terminal("end", "Return to main menu"),
    """
  start -> id -> idblank;
  idblank -> cancel [label=" yes"];
  idblank -> idok [label=" no"];
  idok -> iderr [label=" no"];
  idok -> find [label=" yes"];
  find -> skip;
  skip -> warn [label=" yes"];
  skip -> found [label=" no"];
  warn -> found;
  found -> nf [label=" no"];
  found -> show [label=" yes"];
  show -> status -> sblank;
  sblank -> cancel [label=" yes"];
  sblank -> sok [label=" no"];
  sok -> serr [label=" no"];
  serr -> status [constraint=false];
  sok -> upd [label=" yes"];
  upd -> changed;
  changed -> same [label=" no"];
  changed -> save [label=" yes"];
  save -> log -> ok -> end;
  save -> file [style=dashed, arrowhead=none];
  save -> savefail [style=dashed, label=" error"];
  log -> logfile [style=dashed, arrowhead=none];
  iderr -> end; nf -> end; cancel -> end; same -> end;
  { rank=same; save; file; }
  { rank=same; log; logfile; }
"""]))

# ----------------------------------------------------------------------------- view all
CHARTS["view_devices_flowchart"] = graph("ViewDevices", "".join([
    terminal("start", "Option 3:\\nView all devices"),
    decision("exists", "devices.txt\\nexists?"),
    process("readall", "Read all lines of devices.txt"),
    datafile("file", "devices.txt"),
    decision("more", "More\\nlines?"),
    decision("skip", "Blank or\\n'#' comment?"),
    decision("parse", "Valid record and\\nID/IP not seen\\nbefore?"),
    process("add", "Add Device to list"),
    process("count", "Count line as skipped"),
    process("sort", "Sort devices by IP address\\n(numeric value from ToUInt32())"),
    decision("skipped", "Any lines\\nskipped?"),
    io("warn", "Show warning: N line(s)\\ncould not be read"),
    decision("any", "Any\\ndevices?"),
    io("none", "Show 'No devices\\nrecorded yet'"),
    io("table", "Display table:\\nID | Name | IP Address | Status"),
    process("summary", "StatusSummary: count per status,\\npercentage = count x 100.0 / total"),
    io("showsum", "Display 'Total: n | online: n (x%) ...'"),
    terminal("end", "Return to main menu"),
    """
  start -> exists;
  exists -> sort [label=" no (empty list)"];
  exists -> readall [label=" yes"];
  readall -> file [style=dashed, arrowhead=none];
  { rank=same; readall; file; }
  readall -> more;
  more -> skip [label=" yes"];
  skip -> more [label=" yes", constraint=false];
  skip -> parse [label=" no"];
  parse -> add [label=" yes"];
  parse -> count [label=" no"];
  add -> more [constraint=false];
  count -> more [constraint=false];
  more -> sort [label=" no"];
  sort -> skipped;
  skipped -> warn [label=" yes"];
  skipped -> any [label=" no"];
  warn -> any;
  any -> none [label=" no"];
  any -> table [label=" yes"];
  table -> summary -> showsum -> end;
  none -> end;
"""]))

# ----------------------------------------------------------------------------- file storage / save
CHARTS["file_storage_flowchart"] = graph("SaveAll", "".join([
    terminal("start", "SaveAll(devices)"),
    process("dir", "Create the data folder\\nif it does not exist"),
    process("tmp", "Write header line + one line per device\\nto devices.txt.tmp"),
    decision("skipped", "Lines skipped\\nby last load?"),
    process("open", "Open devices_rejected.txt for appending\\n(if this fails, devices.txt is untouched)"),
    decision("exists", "devices.txt\\nexists?"),
    process("bak", "Copy devices.txt to devices.bak\\n(backup made writable)"),
    process("move", "Move devices.txt.tmp over devices.txt\\n(replace in one step)"),
    decision("opened", "Rejected file\\nopened?"),
    process("rej", "Write the skipped lines to\\ndevices_rejected.txt; clear the list"),
    process("clean", "finally: delete any leftover\\ndevices.txt.tmp"),
    terminal("end", "Return (saved)"),
    decision("err", "IOException or\\nUnauthorizedAccess\\nin any step above?"),
    process("wrap", "Throw DataStoreException\\nwith a friendly message"),
    process("clean2", "finally: delete any leftover\\ndevices.txt.tmp"),
    terminal("end2", "Exception passed to the caller\\n(main menu shows the error)"),
    """
  start -> dir -> tmp -> skipped;
  skipped -> open [label=" yes"];
  skipped -> exists [label=" no"];
  open -> exists;
  exists -> bak [label=" yes"];
  exists -> move [label=" no"];
  bak -> move -> opened;
  opened -> rej [label=" yes"];
  opened -> clean [label=" no"];
  rej -> clean -> end;
  err -> wrap [label=" yes"];
  wrap -> clean2 -> end2;
  { rank=same; tmp; err; }
"""]))

# ----------------------------------------------------------------------------- architecture
CHARTS["system_architecture"] = graph("Architecture", """
  graph [fontname="Arial", fontsize=12, nodesep=0.3, ranksep=0.45, pad=0.2, newrank=true];
  node  [fontname="Arial", fontsize=11, shape=box, style="rounded,filled", fillcolor="#FFFFFF", color="#1F3A5F", penwidth=1.3];
  edge  [fontname="Arial", fontsize=10, color="#333333", arrowsize=0.8];

  user [shape=oval, fillcolor="#D9E2F3", label="User at the console"];

  subgraph cluster_ui { label="Presentation layer  (UI/, Commands/)"; style="rounded,filled"; fillcolor="#EEF3FA"; color="#9DB3D1";
    ui [label="ConsoleUI
prompts, colours, device table"];
    menu [label="MainMenu
menu loop, catches errors"];
    cmds [label="MenuCommand (abstract) and 5 subclasses
Add | UpdateStatus | ViewDevices | Search | ViewActivityLog"];
  }
  subgraph cluster_svc { label="Business logic layer  (Services/, Validation/)"; style="rounded,filled"; fillcolor="#F3F8EE"; color="#A9C79A";
    mgr [label="DeviceManager
business rules"];
    gen [label="DeviceIdGenerator
unique 8-digit IDs"];
    val [label="InputValidator
validation rules"];
  }
  subgraph cluster_model { label="Domain model  (Models/)"; style="rounded,filled"; fillcolor="#FFF8E6"; color="#E0C27A";
    model [label="Device   Ipv4Address   DeviceStatus
StatusSummary   OperationResult"];
  }
  subgraph cluster_data { label="Data access layer  (Persistence/)"; style="rounded,filled"; fillcolor="#FBEEE8"; color="#D9A28A";
    irepo [label="IDeviceRepository
(interface)"];
    repo [label="TextFileDeviceRepository"];
    log [label="ActivityLog"];
  }
  f1 [shape=cylinder, style=filled, fillcolor="#FCE4D6", label="devices.txt
(+ devices.bak, devices_rejected.txt)"];
  f2 [shape=cylinder, style=filled, fillcolor="#FCE4D6", label="activity_log.txt"];
  prog [shape=box, style="filled", fillcolor="#EDEDED", label="Program.Main
creates and connects all objects"];

  user -> ui [dir=both, label=" types / reads"];
  ui -> menu [dir=back];
  menu -> cmds [label=" Execute()"];
  cmds -> mgr [label=" calls"];
  mgr -> gen; mgr -> val [style=dashed];
  mgr -> irepo [label=" LoadAll / SaveAll"];
  irepo -> repo [style=dashed, arrowhead=onormal, label=" implemented by"];
  mgr -> log [label=" Record"];
  repo -> f1 [dir=both, label=" read / write"];
  log -> f2 [dir=both, label=" append / read"];
  mgr -> model [style=dotted, label=" uses"];
  prog -> menu [style=dotted, label=" starts"];
  { rank=same; user; prog; }
  { rank=same; mgr; model; }
  { rank=same; f1; f2; }
""")


def render_all() -> list[str]:
    os.makedirs(OUT, exist_ok=True)
    produced = []
    for name, source in CHARTS.items():
        dot_path = os.path.join(OUT, name + ".dot")
        with open(dot_path, "w", encoding="utf-8") as handle:
            handle.write(source)
        for fmt, extra in (("png", ["-Gdpi=200"]), ("svg", [])):
            out_path = os.path.join(OUT, f"{name}.{fmt}")
            subprocess.run([DOT, f"-T{fmt}", *extra, "-o", out_path, dot_path], check=True)
            produced.append(out_path)
    return produced


if __name__ == "__main__":
    for path in render_all():
        print(path)
