"""Reads the saved test evidence (TRX results, system-test transcripts and result CSVs) so that every
'Actual output' in the Assignment 2 report is copied from real output. Nothing here invents text: if
an expected line cannot be found in the evidence, an EvidenceError is raised and the build stops."""
from __future__ import annotations

import csv
import glob
import os
import xml.etree.ElementTree as ET

A2 = r"d:\Assignment\shawsat\Programing\CET1004_Project\Assignment_2"
TRX_NS = {"t": "http://microsoft.com/schemas/VisualStudio/TeamTest/2010"}
FINAL_TRX = os.path.join(A2, "Test_Evidence", "runs", "run_010.trx")
FINAL_SYSTEM_RUN = os.path.join(A2, "Test_Evidence", "system", "run_20261203_091709")
CARRIAGE_RETURN = chr(13)
NEWLINE = chr(10)


class EvidenceError(Exception):
    pass


class UnitEvidence:
    def __init__(self, trx_path: str = FINAL_TRX):
        root = ET.parse(trx_path).getroot()
        self.counters = root.find(".//t:Counters", TRX_NS).attrib
        self.times = root.find(".//t:Times", TRX_NS).attrib
        self.results = []
        for node in root.findall(".//t:UnitTestResult", TRX_NS):
            stdout = node.find(".//t:StdOut", TRX_NS)
            self.results.append({
                "name": node.get("testName"),
                "outcome": node.get("outcome"),
                "duration": node.get("duration"),
                "stdout": (stdout.text or "").strip() if stdout is not None else "",
            })

    def find(self, method: str, data: list[str] | None = None) -> list[dict]:
        matches = [r for r in self.results if f".{method}" in r["name"]]
        if data:
            selected = []
            for item in data:
                found = [r for r in matches if item in r["name"]]
                if not found:
                    raise EvidenceError(f"No TRX result for {method} with data {item!r}")
                selected.extend(found)
            matches = selected
        if not matches:
            raise EvidenceError(f"No TRX result for {method}")
        return matches

    def actual(self, method: str, data: list[str] | None = None) -> tuple[str, str]:
        """Returns (logged output, Pass/Fail). Every test used in the report must log its observed values."""
        rows = self.find(method, data)
        outcome = "Pass" if all(r["outcome"] == "Passed" for r in rows) else "Fail"
        lines = [r["stdout"] for r in rows if r["stdout"]]
        if len(lines) != len(rows):
            raise EvidenceError(f"{method}: a selected test logged no output, so no actual value can be quoted")
        return NEWLINE.join(line.replace(CARRIAGE_RETURN, "") for line in lines), outcome

    def by_class(self) -> dict[str, list[int]]:
        totals: dict[str, list[int]] = {}
        for r in self.results:
            cls = r["name"].split("(")[0].rsplit(".", 2)[-2]
            stage = "Unit" if ".Unit." in r["name"] else "Integration"
            entry = totals.setdefault(f"{stage}|{cls}", [0, 0])
            entry[0] += 1
            entry[1] += 1 if r["outcome"] == "Passed" else 0
        return totals


class SystemEvidence:
    def __init__(self, run_dir: str = FINAL_SYSTEM_RUN):
        self.run_dir = run_dir
        with open(os.path.join(run_dir, "system_test_results.csv"), encoding="utf-8-sig") as handle:
            self.results = {row["TestId"]: row for row in csv.DictReader(handle)}
        with open(os.path.join(run_dir, "run_info.txt"), encoding="utf-8-sig") as handle:
            self.run_info = handle.read().strip()

    def transcript(self, test_id: str) -> str:
        with open(os.path.join(self.run_dir, test_id, "transcript.txt"), encoding="utf-8-sig") as handle:
            return handle.read()

    def lines(self, test_id: str, phrases: list[str]) -> str:
        """Returns, in order, the first transcript line containing each phrase (verbatim)."""
        text_lines = self.transcript(test_id).splitlines()
        position = 0
        found = []
        for phrase in phrases:
            for index in range(position, len(text_lines)):
                if phrase in text_lines[index]:
                    found.append(text_lines[index].strip())
                    position = index + 1
                    break
            else:
                raise EvidenceError(f"{test_id}: phrase not found in transcript: {phrase!r}")
        return NEWLINE.join(found)

    def file_line(self, test_id: str, file_name: str, line_number: int) -> str:
        path = os.path.join(self.run_dir, test_id, "data", file_name)
        with open(path, encoding="utf-8-sig") as handle:
            return handle.read().splitlines()[line_number - 1]

    def result(self, test_id: str) -> str:
        return "Pass" if self.results[test_id]["Result"] == "PASS" else "Fail"

    def exit_code(self, test_id: str) -> str:
        return self.results[test_id]["ExitCode"]


def coverage_summary() -> dict:
    files = sorted(glob.glob(os.path.join(A2, "Test_Evidence", "coverage", "*", "coverage.cobertura.xml")),
                   key=os.path.getmtime)
    root = ET.parse(files[-1]).getroot()
    per_class: dict[str, list[int]] = {}
    for cls in root.iter("class"):
        name = cls.get("name").split(".")[-1].split("<")[0].split("/")[0]
        lines = cls.find("lines")
        entry = per_class.setdefault(name, [0, 0])
        entry[0] += sum(1 for line in lines if int(line.get("hits")) > 0)
        entry[1] += len(lines)
    return {
        "line_rate": float(root.get("line-rate")),
        "branch_rate": float(root.get("branch-rate")),
        "lines": (int(root.get("lines-covered")), int(root.get("lines-valid"))),
        "branches": (int(root.get("branches-covered")), int(root.get("branches-valid"))),
        "per_class": per_class,
        "file": files[-1],
    }


def test_runs() -> list[dict]:
    with open(os.path.join(A2, "Test_Evidence", "test_runs.csv"), encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))
