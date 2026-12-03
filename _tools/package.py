"""Builds Final_Submission/ (zip of the Visual Studio solution + PDFs) and verifies the zip on its own:
extracts it to a fresh temporary folder, builds, runs the automated tests and the system tests there."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

PROJECT = r"d:\Assignment\shawsat\Programing\CET1004_Project"
SOLUTION = os.path.join(PROJECT, "Assignment_1", "Source_Code", "NetworkDeviceTracker")
FINAL = os.path.join(PROJECT, "Final_Submission")
ZIP_PATH = os.path.join(FINAL, "Complete_Visual_Studio_Project.zip")
EXCLUDED_DIRS = {".git", "bin", "obj", ".vs", "TestResults", "results"}
EXCLUDED_EXT = {".tmp", ".user", ".suo"}


def run(cmd: list[str], cwd: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def check_source() -> str:
    status = run(["git", "status", "--porcelain", "--", "."], SOLUTION).stdout.strip()
    if status:
        sys.exit(f"Refusing to package: uncommitted changes in the solution:\n{status}")
    described = run(["git", "describe", "--tags", "--exact-match"], SOLUTION).stdout.strip()
    data_dir = os.path.join(SOLUTION, "NetworkDeviceTracker", "Data")
    extras = [f for f in os.listdir(data_dir) if f not in ("devices.txt", "activity_log.txt")]
    if extras:
        sys.exit(f"Refusing to package: unexpected files in Data: {extras}")
    if os.path.getsize(os.path.join(data_dir, "activity_log.txt")) != 0:
        sys.exit("Refusing to package: activity_log.txt is not empty (reset the demo data).")
    return described or run(["git", "rev-parse", "--short", "HEAD"], SOLUTION).stdout.strip()


def build_zip() -> list[str]:
    os.makedirs(FINAL, exist_ok=True)
    if os.path.exists(ZIP_PATH):
        os.remove(ZIP_PATH)
    names = []
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as archive:
        for folder, dirs, files in os.walk(SOLUTION):
            dirs[:] = [d for d in dirs if d not in EXCLUDED_DIRS]
            for name in files:
                if os.path.splitext(name)[1].lower() in EXCLUDED_EXT:
                    continue
                full = os.path.join(folder, name)
                arcname = os.path.join("NetworkDeviceTracker", os.path.relpath(full, SOLUTION))
                archive.write(full, arcname)
                names.append(arcname)
    return names


def verify_zip() -> dict:
    temp = tempfile.mkdtemp(prefix="cet1004_zipcheck_")
    with zipfile.ZipFile(ZIP_PATH) as archive:
        archive.extractall(temp)
    root = os.path.join(temp, "NetworkDeviceTracker")
    result = {"folder": root}
    build = run(["dotnet", "build", "NetworkDeviceTracker.sln", "-c", "Release", "-nologo"], root)
    result["build"] = "OK" if build.returncode == 0 else "FAILED"
    result["build_summary"] = [l for l in build.stdout.splitlines() if "Warning(s)" in l or "Error(s)" in l]
    test = run(["dotnet", "test", "NetworkDeviceTracker.sln", "-c", "Release", "--no-build", "-nologo"], root)
    result["tests"] = [l.strip() for l in test.stdout.splitlines() if "Passed!" in l or "Failed!" in l
                       or l.strip().startswith(("Total tests", "Passed:", "Failed:"))]
    system = run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                  os.path.join(root, "SystemTests", "Run-SystemTests.ps1"), "-NoBuild",
                  "-EvidenceDir", os.path.join(temp, "system_results")], root)
    result["system"] = [l for l in system.stdout.splitlines() if l.startswith("System tests:")]
    return result


def copy_documents() -> None:
    copies = {
        os.path.join(PROJECT, "Assignment_1", "Design_Document.pdf"): "Assignment_1_Design_Document.pdf",
        os.path.join(PROJECT, "Assignment_2", "Testing_Evaluation_Report.pdf"): "Assignment_2_Testing_Evaluation.pdf",
        os.path.join(PROJECT, "Assignment_1", "Design_Document.docx"): "Assignment_1_Design_Document.docx",
        os.path.join(PROJECT, "Assignment_1", "Screencast_Script.docx"): "Assignment_1_Screencast_Script.docx",
        os.path.join(PROJECT, "Assignment_2", "Testing_Evaluation_Report.docx"): "Assignment_2_Testing_Evaluation.docx",
    }
    for source, target in copies.items():
        shutil.copyfile(source, os.path.join(FINAL, target))


if __name__ == "__main__":
    version = check_source()
    files = build_zip()
    copy_documents()
    print(f"Source version: {version}")
    print(f"Zip: {ZIP_PATH} ({len(files)} files, {os.path.getsize(ZIP_PATH) // 1024} KB)")
    print("Includes .sln:", any(f.endswith(".sln") for f in files), "| .cs files:",
          sum(f.endswith(".cs") for f in files), "| .txt files:", sum(f.endswith(".txt") for f in files))
    check = verify_zip()
    for key, value in check.items():
        print(f"{key}: {value}")
