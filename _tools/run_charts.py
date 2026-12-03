"""Assignment 2 testing run charts: one chart per feature showing every execution path (numbered),
plus the regression run chart (pass/fail per test cycle) from test_runs.csv."""
from __future__ import annotations

import csv
import os
import subprocess

DOT = r"C:\Program Files\Graphviz\bin\dot.exe"
A2 = r"d:\Assignment\shawsat\Programing\CET1004_Project\Assignment_2"
OUT = os.path.join(A2, "Run_Charts")

# Path ID -> (short outcome, covering tests). Used by the charts and by the coverage matrix.
PATHS = {
    "P-START-1": ("Unknown or incomplete command-line option: error, exit code 1", ["ST-22", "UT-PRG-02", "UT-PRG-04"]),
    "P-MENU-1": ("Valid option 1-5: run the feature, then show the menu again", ["ST-01", "ST-24"]),
    "P-MENU-2": ("Whole number outside 0-5: error, menu again", ["ST-15", "UT-VAL-04"]),
    "P-MENU-3": ("Not a whole number (text, blank, decimal): error, menu again", ["ST-15", "UT-VAL-04"]),
    "P-MENU-4": ("0 = Quit: 'Goodbye!', exit code 0", ["ST-01", "ST-15"]),
    "P-MENU-5": ("Input ends: warning, 'Goodbye!', exit code 0", ["ST-16", "ST-17"]),
    "P-MENU-6": ("File error inside an option: error message, menu again", ["ST-18", "ST-26", "IT-MGR-05", "IT-REP-09"]),
    "P-MENU-7": ("Unexpected error inside an option: message, menu again (defensive catch-all)",
                 ["None: no test can trigger it without changing the code"]),
    "P-ADD-1": ("Valid name and unused IP: saved as online, logged, confirmation",
                ["ST-01", "ST-21", "ST-23", "UT-MGR-02", "IT-MGR-01", "IT-MGR-04"]),
    "P-ADD-2": ("Invalid name: error, asked again", ["ST-03", "UT-VAL-02", "UT-MGR-05"]),
    "P-ADD-3": ("Invalid IP format: error, asked again", ["ST-04", "UT-IP-03..07", "UT-MGR-05"]),
    "P-ADD-4": ("IP already used: error naming the device, asked again", ["ST-05", "UT-MGR-03", "UT-MGR-04", "IT-MGR-06"]),
    "P-ADD-5": ("Blank name: cancelled, nothing saved", ["ST-06"]),
    "P-ADD-6": ("Blank IP: cancelled, nothing saved", ["ST-05"]),
    "P-ADD-7": ("Save fails (read-only devices.txt): error, nothing saved", ["ST-26", "IT-REP-09"]),
    "P-ADD-8": ("DeviceManager re-check rejects (file changed by another program): error, nothing saved",
                ["UT-MGR-03", "UT-MGR-06 (manager level only)"]),
    "P-ADD-9": ("Saved, but the activity log cannot be written: confirmation + warning", ["ST-27", "IT-MGR-07"]),
    "P-UPD-1": ("Found, new status chosen: record rewritten in place, logged, confirmation",
                ["ST-01", "ST-09", "ST-14", "UT-MGR-07", "IT-MGR-02"]),
    "P-UPD-2": ("ID not exactly 8 digits: error, back to menu", ["ST-07", "UT-VAL-01", "UT-MGR-10"]),
    "P-UPD-3": ("ID not found: 'was not found', back to menu", ["ST-08", "UT-MGR-08"]),
    "P-UPD-4": ("Status choice not 1-3: error, asked again", ["ST-09", "UT-VAL-05"]),
    "P-UPD-5": ("Same status as now: 'No change was made'", ["ST-10", "UT-MGR-09", "UT-DEV-05"]),
    "P-UPD-6": ("Blank status: cancelled, nothing changed", ["ST-11"]),
    "P-UPD-7": ("Save fails (read-only file): error, data unchanged", ["ST-18", "IT-MGR-05"]),
    "P-UPD-8": ("Blank ID: cancelled, nothing changed", ["ST-25"]),
    "P-UPD-9": ("Saved, but the activity log cannot be written: confirmation + warning", ["IT-MGR-07"]),
    "P-VIEW-1": ("Devices stored: table sorted by IP + status summary", ["ST-01", "ST-02", "ST-21", "UT-MGR-11", "UT-SUM-02"]),
    "P-VIEW-2": ("No devices / no file: 'No devices recorded yet'", ["ST-12", "UT-SUM-01", "IT-REP-01"]),
    "P-VIEW-3": ("Damaged lines: warning, valid devices still shown", ["ST-13", "ST-14", "ST-23", "IT-REP-05", "IT-REP-06"]),
    "P-SRCH-1": ("Matches found: table + count", ["ST-19", "UT-MGR-12"]),
    "P-SRCH-2": ("No match: warning", ["ST-19", "UT-MGR-12"]),
    "P-SRCH-3": ("Blank search text: warning", ["ST-19"]),
    "P-LOG-1": ("Entries exist: the most recent (up to 15) shown, oldest first", ["ST-20", "ST-28", "IT-LOG-03"]),
    "P-LOG-2": ("Log empty or missing: 'The activity log is empty'", ["ST-20", "IT-LOG-04"]),
    "P-PER-1": ("Program restarted: all saved data is read back", ["ST-02", "IT-MGR-01", "IT-REP-02"]),
}

STYLE = """
  graph [fontname="Arial", fontsize=17, nodesep=0.2, ranksep=0.22, pad=0.15, labelloc=t];
  node  [fontname="Arial", fontsize=16, style="filled", fillcolor="#FFFFFF", color="#1F3A5F", penwidth=1.2, margin="0.10,0.05"];
  edge  [fontname="Arial", fontsize=14, color="#333333", arrowsize=0.7];
"""

KIND_FILL = {"ok": "#E2EFDA", "error": "#FBE3E3", "cancel": "#EDEDED", "info": "#FFF2CC", "untested": "#FFFFFF"}


def start(name, label):
    return f'  {name} [shape=oval, fillcolor="#D9E2F3", label="{label}"];\n'


def step(name, label):
    return f'  {name} [shape=box, label="{label}"];\n'


def ask(name, label):
    return f'  {name} [shape=diamond, fillcolor="#FFF2CC", label="{label}", margin="0.03,0.02"];\n'


def path_end(path_id, kind):
    outcome, tests = PATHS[path_id]
    label = f"<<B>{path_id}</B><BR/>{outcome}<BR/><FONT POINT-SIZE='13'>Tests: {', '.join(tests)}</FONT>>"
    safe = path_id.replace("-", "_")
    return safe, f'  {safe} [shape=box, style="rounded,filled", fillcolor="{KIND_FILL[kind]}", label={label}];\n'


def chart(name, title, nodes, edges, ends):
    body = "".join(nodes)
    for _, node in ends:
        body += node
    return f'digraph {name} {{\n  label=<<B>{title}</B>>;\n{STYLE}{body}{edges}}}\n'


def build_charts() -> dict[str, str]:
    charts = {}

    e = {p: path_end(p, k) for p, k in [("P-START-1", "error"), ("P-MENU-1", "ok"), ("P-MENU-2", "error"),
                                          ("P-MENU-3", "error"), ("P-MENU-4", "ok"), ("P-MENU-5", "info"),
                                          ("P-MENU-6", "error"), ("P-MENU-7", "untested")]}
    charts["run_chart_main_menu"] = chart("Menu", "Run chart: start-up and main menu (8 paths)", [
        start("s", "Program starts"), ask("args", "Command-line\\noptions valid?"),
        step("menu", "Show menu, read choice"), ask("eof", "Input\\nended?"), ask("num", "Whole\\nnumber?"),
        ask("range", "In range\\n0-5?"), ask("zero", "Choice\\n= 0?"), step("run", "Run commands[choice-1]"),
        ask("err", "File error\\nraised?"), ask("other", "Other error\\nraised?")], f"""
  s -> args;
  args -> {e['P-START-1'][0]} [label=" no"];
  args -> menu [label=" yes"];
  menu -> eof;
  eof -> {e['P-MENU-5'][0]} [label=" yes"];
  eof -> num [label=" no"];
  num -> {e['P-MENU-3'][0]} [label=" no"];
  num -> range [label=" yes"];
  range -> {e['P-MENU-2'][0]} [label=" no"];
  range -> zero [label=" yes"];
  zero -> {e['P-MENU-4'][0]} [label=" yes"];
  zero -> run [label=" no"];
  run -> err;
  err -> {e['P-MENU-6'][0]} [label=" yes"];
  err -> other [label=" no"];
  other -> {e['P-MENU-7'][0]} [label=" yes"];
  other -> {e['P-MENU-1'][0]} [label=" no"];
""", list(e.values()))

    e = {p: path_end(p, k) for p, k in [("P-ADD-1", "ok"), ("P-ADD-2", "error"), ("P-ADD-3", "error"),
                                          ("P-ADD-4", "error"), ("P-ADD-5", "cancel"), ("P-ADD-6", "cancel"),
                                          ("P-ADD-7", "error"), ("P-ADD-8", "error"), ("P-ADD-9", "info")]}
    charts["run_chart_add_device"] = chart("Add", "Run chart: 1 Add a new device (9 paths)", [
        start("s", "Option 1"), step("gen", "Generate unique ID;\\nwarn about damaged lines"),
        ask("nb", "Name\\nblank?"), ask("nv", "Name\\nvalid?"), ask("ib", "IP\\nblank?"), ask("iv", "IP format\\nvalid?"),
        ask("iu", "IP already\\nused?"), ask("rc", "Manager\\nre-checks\\npass?"), ask("sv", "Save\\nsucceeds?"),
        ask("lg", "Log entry\\nwritten?")], f"""
  s -> gen -> nb;
  nb -> {e['P-ADD-5'][0]} [label=" yes"];
  nb -> nv [label=" no"];
  nv -> {e['P-ADD-2'][0]} [label=" no"];
  {e['P-ADD-2'][0]} -> nb [style=dashed, label=" ask again", constraint=false];
  nv -> ib [label=" yes"];
  ib -> {e['P-ADD-6'][0]} [label=" yes"];
  ib -> iv [label=" no"];
  iv -> {e['P-ADD-3'][0]} [label=" no"];
  {e['P-ADD-3'][0]} -> ib [style=dashed, label=" ask again", constraint=false];
  iv -> iu [label=" yes"];
  iu -> {e['P-ADD-4'][0]} [label=" yes"];
  {e['P-ADD-4'][0]} -> ib [style=dashed, label=" ask again", constraint=false];
  iu -> rc [label=" no"];
  rc -> {e['P-ADD-8'][0]} [label=" no"];
  rc -> sv [label=" yes"];
  sv -> {e['P-ADD-7'][0]} [label=" no"];
  sv -> lg [label=" yes"];
  lg -> {e['P-ADD-9'][0]} [label=" no"];
  lg -> {e['P-ADD-1'][0]} [label=" yes"];
""", list(e.values()))

    e = {p: path_end(p, k) for p, k in [("P-UPD-1", "ok"), ("P-UPD-2", "error"), ("P-UPD-3", "info"),
                                          ("P-UPD-4", "error"), ("P-UPD-5", "info"), ("P-UPD-6", "cancel"),
                                          ("P-UPD-7", "error"), ("P-UPD-8", "cancel"), ("P-UPD-9", "info")]}
    charts["run_chart_update_status"] = chart("Update", "Run chart: 2 Update a device's status (9 paths)", [
        start("s", "Option 2"), ask("idb", "ID\\nblank?"), ask("idf", "Exactly\\n8 digits?"), ask("found", "Device\\nfound?"),
        ask("sb", "Status\\nblank?"), ask("sv", "Choice\\n1, 2 or 3?"), ask("same", "Same as\\ncurrent?"),
        ask("save", "Save\\nsucceeds?"), ask("lg", "Log entry\\nwritten?")], f"""
  s -> idb;
  idb -> {e['P-UPD-8'][0]} [label=" yes"];
  idb -> idf [label=" no"];
  idf -> {e['P-UPD-2'][0]} [label=" no"];
  idf -> found [label=" yes"];
  found -> {e['P-UPD-3'][0]} [label=" no"];
  found -> sb [label=" yes"];
  sb -> {e['P-UPD-6'][0]} [label=" yes"];
  sb -> sv [label=" no"];
  sv -> {e['P-UPD-4'][0]} [label=" no"];
  {e['P-UPD-4'][0]} -> sb [style=dashed, label=" ask again", constraint=false];
  sv -> same [label=" yes"];
  same -> {e['P-UPD-5'][0]} [label=" yes"];
  same -> save [label=" no"];
  save -> {e['P-UPD-7'][0]} [label=" no"];
  save -> lg [label=" yes"];
  lg -> {e['P-UPD-9'][0]} [label=" no"];
  lg -> {e['P-UPD-1'][0]} [label=" yes"];
""", list(e.values()))

    e = {p: path_end(p, k) for p, k in [("P-VIEW-1", "ok"), ("P-VIEW-2", "info"), ("P-VIEW-3", "info"),
                                          ("P-PER-1", "ok")]}
    charts["run_chart_view_persistence"] = chart(
        "ViewPersist", "Run charts: 3 View all devices (3 paths) and persistence (1 path)", [
            start("v", "Option 3"), ask("bad", "Damaged\\nlines?"), ask("any", "Any\\ndevices?"),
            start("r", "Restart program"), step("rl", "Every operation reloads\\ndevices.txt")], f"""
  v -> bad;
  bad -> {e['P-VIEW-3'][0]} [label=" yes"];
  bad -> any [label=" no"];
  {e['P-VIEW-3'][0]} -> any [style=dashed, label=" then"];
  any -> {e['P-VIEW-2'][0]} [label=" no"];
  any -> {e['P-VIEW-1'][0]} [label=" yes"];
  r -> rl -> {e['P-PER-1'][0]};
""", list(e.values()))

    e = {p: path_end(p, k) for p, k in [("P-SRCH-1", "ok"), ("P-SRCH-2", "info"), ("P-SRCH-3", "info"),
                                          ("P-LOG-1", "ok"), ("P-LOG-2", "info")]}
    charts["run_chart_search_log"] = chart(
        "SearchLog", "Run charts: 4 Search (3 paths) and 5 Activity log (2 paths)", [
            start("q", "Option 4"), ask("tb", "Text\\nblank?"), ask("m", "Any\\nmatches?"),
            start("l", "Option 5"), ask("le", "Any log\\nentries?")], f"""
  q -> tb;
  tb -> {e['P-SRCH-3'][0]} [label=" yes"];
  tb -> m [label=" no"];
  m -> {e['P-SRCH-2'][0]} [label=" no"];
  m -> {e['P-SRCH-1'][0]} [label=" yes"];
  l -> le;
  le -> {e['P-LOG-2'][0]} [label=" no"];
  le -> {e['P-LOG-1'][0]} [label=" yes"];
""", list(e.values()))
    return charts

def render_charts() -> list[str]:
    os.makedirs(OUT, exist_ok=True)
    produced = []
    for name, source in build_charts().items():
        dot_path = os.path.join(OUT, name + ".dot")
        with open(dot_path, "w", encoding="utf-8") as handle:
            handle.write(source)
        for fmt, extra in (("png", ["-Gdpi=200"]), ("svg", [])):
            out_path = os.path.join(OUT, f"{name}.{fmt}")
            subprocess.run([DOT, f"-T{fmt}", *extra, "-o", out_path, dot_path], check=True)
        produced.append(os.path.join(OUT, name + ".png"))
    return produced


def regression_chart() -> str:
    """Stacked bar chart of passed and failed tests in every recorded test cycle (real data)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    with open(os.path.join(A2, "Test_Evidence", "test_runs.csv"), encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    cycles = [int(r["Cycle"]) for r in rows]
    passed = [int(r["Passed"]) for r in rows]
    failed = [int(r["Failed"]) for r in rows]
    commits = [r["Commit"].replace("+uncommitted", "*") for r in rows]

    good, critical = "#0aac23", "#dc3c3d"
    ink, ink2, grid, axis = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
    fig, ax = plt.subplots(figsize=(9, 4.2), dpi=200)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")
    width = 0.55
    ax.bar(cycles, passed, width, color=good, label="Passed", edgecolor="#ffffff", linewidth=1)
    ax.bar(cycles, failed, width, bottom=passed, color=critical, label="Failed", hatch="///",
           edgecolor="#ffffff", linewidth=1)
    for x, p, f in zip(cycles, passed, failed):
        total = p + f
        text = f"{p}/{total}" + (f"\n{f} failed" if f else "")
        ax.text(x, total + 3, text, ha="center", va="bottom", fontsize=8, color=ink)
    ax.set_xticks(cycles)
    ax.set_xticklabels([f"{c}\n{commit}" for c, commit in zip(cycles, commits)], fontsize=8, color=ink2)
    ax.set_xlabel("Test cycle and git commit (* = fix not yet committed)", fontsize=9, color=ink2)
    ax.set_ylabel("Number of automated tests", fontsize=9, color=ink2)
    ax.set_ylim(0, max(p + f for p, f in zip(passed, failed)) * 1.25)
    ax.yaxis.grid(True, color=grid, linewidth=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(axis)
    ax.tick_params(axis="y", colors=ink2, labelsize=8, length=0)
    ax.tick_params(axis="x", length=0)
    ax.set_title("Regression run chart: automated test results per test cycle (stages 1 and 2)",
                 fontsize=10, color=ink, loc="left")
    ax.legend(loc="upper left", fontsize=8, frameon=False)
    fig.tight_layout()
    path = os.path.join(OUT, "regression_run_chart.png")
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(path, facecolor="#ffffff")
    plt.close(fig)
    return path


if __name__ == "__main__":
    for chart_path in render_charts():
        print(chart_path)
    print(regression_chart())
