"""Generates the UML class diagrams from uml_dump.json (a reflection dump of the compiled program).

Class boxes (attributes, operations, visibility, types, static/abstract markers) come straight from
the compiled code, so they cannot drift from it. Relationships are listed in RELATIONSHIPS below and
every one is checked against the dump (both ends must exist, and inheritance/realisation must match
the real base types and interfaces).
"""
from __future__ import annotations

import html
import json
import os
import subprocess
import sys

DOT = r"C:\Program Files\Graphviz\bin\dot.exe"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = r"d:\Assignment\shawsat\Programing\CET1004_Project\Assignment_1\UML"

with open(os.path.join(HERE, "uml_dump.json"), encoding="utf-8-sig") as handle:
    TYPES = {t["name"]: t for t in json.load(handle)}

# kind: generalisation | realisation | composition | aggregation | association | dependency
# (source, target, kind, source multiplicity, target multiplicity, label)
RELATIONSHIPS = [
    # Inheritance and interfaces
    ("AddDeviceCommand", "MenuCommand", "generalisation", "", "", ""),
    ("UpdateStatusCommand", "MenuCommand", "generalisation", "", "", ""),
    ("ViewDevicesCommand", "MenuCommand", "generalisation", "", "", ""),
    ("SearchDevicesCommand", "MenuCommand", "generalisation", "", "", ""),
    ("ViewActivityLogCommand", "MenuCommand", "generalisation", "", "", ""),
    ("TextFileDeviceRepository", "IDeviceRepository", "realisation", "", "", ""),
    ("DataStoreException", "Exception", "generalisation", "", "", ""),
    ("InputClosedException", "Exception", "generalisation", "", "", ""),
    # Structural relationships (fields / properties)
    ("Device", "Ipv4Address", "association", "", "1", "IpAddress"),
    ("Device", "DeviceStatus", "association", "", "1", "Status"),
    ("OperationResult", "Device", "association", "", "0..1", "Device"),
    ("StatusSummary", "DeviceStatus", "association", "", "3", "_counts key"),
    ("DeviceManager", "IDeviceRepository", "aggregation", "", "1", "_repository"),
    ("DeviceManager", "DeviceIdGenerator", "aggregation", "", "1", "_idGenerator"),
    ("DeviceManager", "ActivityLog", "aggregation", "", "0..1", "_activityLog"),
    ("MenuCommand", "DeviceManager", "association", "0..*", "1", "Manager"),
    ("MenuCommand", "ConsoleUI", "association", "0..*", "1", "Ui"),
    ("MainMenu", "MenuCommand", "aggregation", "1", "0..*", "_commands[]"),
    ("MainMenu", "ConsoleUI", "association", "", "1", "_ui"),
    # Dependencies (uses / creates / throws)
    ("IDeviceRepository", "Device", "dependency", "", "", "loads / saves"),
    ("TextFileDeviceRepository", "DataStoreException", "dependency", "", "", "throws"),
    ("DeviceManager", "OperationResult", "dependency", "", "", "returns"),
    ("DeviceManager", "Device", "dependency", "", "", "creates"),
    ("DeviceManager", "InputValidator", "dependency", "", "", "uses"),
    ("Device", "InputValidator", "dependency", "", "", "uses"),
    ("DeviceStatusExtensions", "DeviceStatus", "dependency", "", "", "adds methods to"),
    ("StatusSummary", "Device", "dependency", "", "", "counts"),
    ("ViewDevicesCommand", "StatusSummary", "dependency", "", "", "creates"),
    ("ConsoleUI", "InputClosedException", "dependency", "", "", "throws"),
    ("ConsoleUI", "Device", "dependency", "", "", "displays"),
    ("Program", "MainMenu", "dependency", "", "", "creates"),
    ("Program", "DeviceManager", "dependency", "", "", "creates"),
    ("Program", "TextFileDeviceRepository", "dependency", "", "", "creates"),
    ("Program", "ConsoleUI", "dependency", "", "", "creates"),
    ("Program", "ActivityLog", "dependency", "", "", "creates"),
    ("Program", "DeviceIdGenerator", "dependency", "", "", "creates"),
    ("Program", "MenuCommand", "dependency", "", "", "creates 5 subclasses"),
    ("ActivityLog", "DataStoreException", "dependency", "", "", "throws"),
    ("TextFileDeviceRepository", "ActivityLog", "dependency", "", "", "uses TimestampFormat"),
    ("DeviceManager", "Ipv4Address", "dependency", "", "", "uses"),
    ("MainMenu", "InputValidator", "dependency", "", "", "uses"),
    ("MainMenu", "InputClosedException", "dependency", "", "", "catches"),
    ("MainMenu", "DataStoreException", "dependency", "", "", "catches"),
    ("AddDeviceCommand", "InputValidator", "dependency", "", "", "uses"),
    ("AddDeviceCommand", "Ipv4Address", "dependency", "", "", "uses"),
    ("UpdateStatusCommand", "InputValidator", "dependency", "", "", "uses"),
]

EXTERNAL = {"Exception"}  # .NET types shown as small boxes

DIAGRAMS = {
    "uml_class_diagram_domain": {
        "title": "UML class diagram (1 of 4): domain model and validation",
        "types": ["Device", "Ipv4Address", "DeviceStatus", "DeviceStatusExtensions", "StatusSummary",
                  "OperationResult", "InputValidator"],
    },
    "uml_class_diagram_services": {
        "title": "UML class diagram (2 of 4): business logic and persistence",
        "types": ["DeviceManager", "DeviceIdGenerator", "IDeviceRepository", "TextFileDeviceRepository",
                  "ActivityLog", "DataStoreException", "Exception", "Device", "OperationResult", "InputValidator",
                  "Ipv4Address"],
        "collapsed": ["Device", "OperationResult", "InputValidator", "Ipv4Address"],
    },
    "uml_class_diagram_ui": {
        "title": "UML class diagram (3 of 4): presentation layer - program start-up, menu and console",
        "types": ["Program", "MainMenu", "ConsoleUI", "InputClosedException", "MenuCommand", "DeviceManager",
                  "TextFileDeviceRepository", "ActivityLog", "DeviceIdGenerator", "InputValidator",
                  "DataStoreException", "Device", "Exception"],
        "collapsed": ["MenuCommand", "DeviceManager", "TextFileDeviceRepository", "ActivityLog", "DeviceIdGenerator",
                      "InputValidator", "DataStoreException", "Device"],
    },
    "uml_class_diagram_commands": {
        "title": "UML class diagram (4 of 4): menu command hierarchy (inheritance and polymorphism)",
        "types": ["MenuCommand", "AddDeviceCommand", "UpdateStatusCommand", "ViewDevicesCommand",
                  "SearchDevicesCommand", "ViewActivityLogCommand", "DeviceManager", "ConsoleUI", "StatusSummary",
                  "InputValidator", "Ipv4Address"],
        "collapsed": ["DeviceManager", "ConsoleUI", "StatusSummary", "InputValidator", "Ipv4Address"],
        # Invisible edges put the five subclasses on two rows so the diagram fits a page.
        "extra": ['"AddDeviceCommand" -> "SearchDevicesCommand" [style=invis];',
                  '"UpdateStatusCommand" -> "ViewActivityLogCommand" [style=invis];'],
    },
}


def esc(text: str) -> str:
    return html.escape(text, quote=False)


def member_line(text: str, static: bool = False, abstract: bool = False) -> str:
    content = esc(text)
    if abstract:
        content = f"<I>{content}</I>"
    if static:
        content = f"<U>{content}</U>"
    return content


def attribute_lines(t: dict) -> list[str]:
    lines = []
    for f in t["fields"]:
        text = f"{f['visibility']} {f['name']}: {f['type']}"
        if f["isConst"]:
            value = f["value"]
            if f["type"] == "string":
                value = f'"{value}"'
            elif f["type"] == "char":
                value = f"'{value}'"
            # Long text constants are shown without their value to keep the boxes readable.
            text += f" = {value} {{const}}" if len(value) <= 24 else " {const}"
        elif f["isReadOnly"]:
            text += " {readOnly}"
        lines.append(member_line(text, static=f["isStatic"] or f["isConst"]))
    for p in t["properties"]:
        access = "{get}" if not p["setter"] else f"{{get; {'private ' if p['setter'] == '-' else ''}set}}"
        text = f"{p['visibility']} {p['name']}: {p['type']} {access}"
        if p["isAbstract"]:
            text += " {abstract}"
        elif p["isOverride"]:
            text += " {override}"
        lines.append(member_line(text, static=p["isStatic"], abstract=p["isAbstract"]))
    return lines


def operation_lines(t: dict) -> list[str]:
    lines = []
    for m in t["methods"]:
        params = ", ".join(m["parameters"])
        text = f"{m['visibility']} {m['name']}({params})"
        if not m["isConstructor"]:
            text += f": {m['returnType']}"
        if m["isAbstract"]:
            text += " {abstract}"
        elif m["isOverride"]:
            text += " {override}"
        elif m["isVirtual"]:
            text += " {virtual}"
        lines.append(member_line(text, static=m["isStatic"], abstract=m["isAbstract"]))
    return lines


def class_label(name: str, collapsed: bool = False) -> str:
    if name in EXTERNAL:
        return (f'<<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="4" BGCOLOR="#F2F2F2">'
                f'<TR><TD><FONT POINT-SIZE="8">System</FONT><BR/><B>{esc(name)}</B></TD></TR></TABLE>>')
    t = TYPES[name]
    stereotype = {"interface": "&laquo;interface&raquo;", "enum": "&laquo;enumeration&raquo;",
                  "static class": "&laquo;static&raquo;", "abstract class": "&laquo;abstract&raquo;"}.get(t["kind"], "")
    title = f"<I>{esc(name)}</I>" if t["kind"] in ("abstract class", "interface") else esc(name)
    head_fill = {"interface": "#E2EFDA", "enum": "#FFF2CC", "abstract class": "#FCE4D6"}.get(t["kind"], "#D9E2F3")
    leaf = '<BR/><FONT POINT-SIZE="7">{leaf}</FONT>' if t.get("isSealed") else ""
    header = (f'<TR><TD BGCOLOR="{head_fill}">' + (f'<FONT POINT-SIZE="8">{stereotype}</FONT><BR/>' if stereotype else "")
              + f'<B>{title}</B>{leaf}</TD></TR>')
    rows = [header]
    if not collapsed:
        if t["kind"] == "enum":
            rows.append('<TR><TD ALIGN="LEFT" BALIGN="LEFT">' + "<BR/>".join(esc(v) for v in t["enumValues"]) + "</TD></TR>")
        else:
            attrs = attribute_lines(t)
            ops = operation_lines(t)
            rows.append('<TR><TD ALIGN="LEFT" BALIGN="LEFT">' + ("<BR/>".join(attrs) if attrs else " ") + "</TD></TR>")
            rows.append('<TR><TD ALIGN="LEFT" BALIGN="LEFT">' + ("<BR/>".join(ops) if ops else " ") + "</TD></TR>")
    return ('<<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="3" BGCOLOR="#FFFFFF">'
            + "".join(rows) + "</TABLE>>")


def edge(source, target, kind, src_mult, tgt_mult, label) -> str:
    attrs = []
    if kind in ("generalisation", "realisation"):
        # Drawn from the parent to the child with the arrow reversed, so Graphviz places the
        # parent above its children (the usual UML layout). The triangle still points at the parent.
        style = "solid" if kind == "generalisation" else "dashed"
        return f'  "{target}" -> "{source}" [dir=back, arrowtail=empty, style={style}];\n'
    if kind == "composition":
        attrs += ['dir=both', 'arrowtail=diamond', 'arrowhead=vee']
    elif kind == "aggregation":
        attrs += ['dir=both', 'arrowtail=odiamond', 'arrowhead=vee']
    elif kind == "association":
        attrs += ['arrowhead=vee']
    elif kind == "dependency":
        attrs += ['arrowhead=vee', 'style=dashed', 'color="#666666"', 'fontcolor="#555555"']
    if label:
        text = f"&laquo;{label}&raquo;" if kind == "dependency" else esc(label)
        attrs.append(f'label=<<FONT POINT-SIZE="8">{text}</FONT>>')
    if src_mult:
        attrs.append(f'taillabel="{src_mult}"')
    if tgt_mult:
        attrs.append(f'headlabel="{tgt_mult}"')
    return f'  "{source}" -> "{target}" [{", ".join(attrs)}];\n'


def validate() -> list[str]:
    problems = []
    for source, target, kind, *_ in RELATIONSHIPS:
        for end in (source, target):
            if end not in TYPES and end not in EXTERNAL:
                problems.append(f"Unknown type in relationship: {end}")
        if kind == "generalisation" and source in TYPES and TYPES[source]["baseType"] != target:
            problems.append(f"{source} does not inherit from {target} (base is {TYPES[source]['baseType']})")
        if kind == "realisation" and source in TYPES and target not in TYPES[source]["interfaces"]:
            problems.append(f"{source} does not implement {target}")
    # Every real base type / interface in the code must be drawn.
    drawn = {(s, t) for s, t, k, *_ in RELATIONSHIPS if k in ("generalisation", "realisation")}
    for name, t in TYPES.items():
        if t["baseType"] and (name, t["baseType"]) not in drawn:
            problems.append(f"Missing generalisation {name} -> {t['baseType']}")
        for interface in t["interfaces"]:
            if (name, interface) not in drawn:
                problems.append(f"Missing realisation {name} -> {interface}")
    # Every type must appear in at least one detailed diagram.
    shown = set()
    for spec in DIAGRAMS.values():
        shown |= set(spec["types"]) - set(spec.get("collapsed", []))
    for name in TYPES:
        if name not in shown:
            problems.append(f"Type not shown in any diagram: {name}")
    return problems


def build(name: str, spec: dict) -> str:
    collapsed = set(spec.get("collapsed", []))
    body = ""
    for type_name in spec["types"]:
        body += f'  "{type_name}" [label={class_label(type_name, type_name in collapsed)}];\n'
    members = set(spec["types"])
    for rel in RELATIONSHIPS:
        if rel[0] in members and rel[1] in members:
            body += edge(*rel)
    for line in spec.get("extra", []):
        body += "  " + line + "\n"
    return (f'digraph {name} {{\n  graph [fontname="Arial", fontsize=12, rankdir=TB, nodesep=0.45, ranksep=0.7, '
            f'pad=0.3, labelloc=t, label=<<B>{esc(spec["title"])}</B>>];\n'
            '  node [shape=plain, fontname="Arial", fontsize=9];\n'
            '  edge [fontname="Arial", fontsize=8, color="#1F3A5F", arrowsize=0.8, labeldistance=1.6];\n'
            f"{body}}}\n")


def build_overview() -> str:
    body = ""
    for name, t in TYPES.items():
        stereotype = {"interface": "«interface»\\n", "enum": "«enumeration»\\n", "static class": "«static»\\n",
                      "abstract class": "«abstract»\\n"}.get(t["kind"], "")
        body += f'  "{name}" [label="{stereotype}{name}"];\n'
    body += '  "Exception" [label="System.Exception", style="filled", fillcolor="#F2F2F2"];\n'
    for rel in RELATIONSHIPS:
        body += edge(*rel)
    return ('digraph Overview {\n  graph [fontname="Arial", rankdir=TB, nodesep=0.3, ranksep=0.55, pad=0.3, '
            'labelloc=t, label=<<B>Class overview: all 23 types and their main relationships</B>>];\n'
            '  node [shape=box, fontname="Arial", fontsize=9, style="filled", fillcolor="#FFFFFF", color="#1F3A5F"];\n'
            '  edge [fontname="Arial", fontsize=7, color="#1F3A5F", arrowsize=0.7, labeldistance=1.5];\n'
            f"{body}}}\n")


def render(name: str, source: str) -> None:
    os.makedirs(OUT, exist_ok=True)
    dot_path = os.path.join(OUT, name + ".dot")
    with open(dot_path, "w", encoding="utf-8") as handle:
        handle.write(source)
    subprocess.run([DOT, "-Tpng", "-Gdpi=200", "-o", os.path.join(OUT, name + ".png"), dot_path], check=True)
    subprocess.run([DOT, "-Tsvg", "-o", os.path.join(OUT, name + ".svg"), dot_path], check=True)
    print(os.path.join(OUT, name + ".png"))


if __name__ == "__main__":
    issues = validate()
    if issues:
        print("UML validation problems:")
        for issue in issues:
            print("  -", issue)
        sys.exit(1)
    for diagram_name, diagram_spec in DIAGRAMS.items():
        render(diagram_name, build(diagram_name, diagram_spec))
    render("uml_class_overview", build_overview())
    print("UML validation: OK (all inheritance/realisation relationships match the compiled code)")
