"""
maketasks.py — Merge and sort Markdown task records into tasks.md

This script scans all Markdown (.md) files in the current directory
(excluding tasks.md), extracts root-level task records, validates their
dates, preserves their nested content, sorts them chronologically, and
writes them to tasks.md in a deterministic, human-readable format.

Usage
-----
    python3 maketasks.py [options]

Options
-------
    --overwrite
        Overwrite tasks.md instead of appending to it.

    --group-months      
        Insert blank line to group tasks by month.

    --no-blank-lines
        Do not insert blank lines between task entries.

    --help
        Display this help message and exit.

Record format
-------------
A root record is any line that:
    - begins at column 0
    - starts with a dash ("-")
    - is followed by a valid ISO date (YYYY-MM-DD)
    - is followed by arbitrary text ("data")

Example:
    - 2026-01-15 Some description here

Nested lines
------------
Any line that does NOT start at column 0 with "-" is treated as nested
content belonging to the most recent root record. Nested lines may use
any indentation (spaces or tabs) and are preserved exactly as written.

Example:
    - 2026-01-15 Parent task
        This is nested content.
        - 2026-01-17 This is also nested content, not a new record.

Date validation
---------------
Invalid dates are skipped and recorded as warnings. A header section is
written at the top of tasks.md containing:
    - a timestamp indicating when the script ran
    - a list of warnings (only if any exist)

Output format
-------------
Each record is written to tasks.md in the form:

    - YYYY-MM-DD data [[filename]]
        <nested lines>

Where:
    - filename is the source file name without the .md extension
    - data is the text following the date in the root record
    - nested lines are preserved verbatim

Purpose
-------
This script provides a deterministic, minimal, and predictable way to
aggregate Markdown task entries from multiple files into a single
chronologically ordered task log, without altering the original files
or modifying their structure.
"""

import os
import re
import sys
from datetime import datetime

# Root header: MUST start at column 0
ROOT_HEADER_RE = re.compile(r'^-\s*(\d{4}-\d{2}-\d{2})\s+(.*)$')

def is_valid_date(date_str):
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def parse_markdown_file(path, filename, warnings):
    records = []

    with open(path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    i = 0
    while i < len(lines):
        line = lines[i].rstrip("\n")

        # Root-level header only if it starts at column 0
        m = ROOT_HEADER_RE.match(line)
        if m:
            date = m.group(1)
            data = m.group(2)

            # Validate date
            if not is_valid_date(date):
                warnings.append(f"{filename}: Invalid date '{date}' in line: {line}")
                i += 1
                continue

            current = {
                "date": date,
                "data": data,
                "nested": [],
                "filename": filename
            }

            i += 1

            # Collect nested lines (any indentation allowed)
            while i < len(lines):
                next_line = lines[i].rstrip("\n")

                # Stop if empty
                if next_line.strip() == "":
                    break

                # Stop if new root header
                if ROOT_HEADER_RE.match(next_line):
                    break

                # Otherwise it's nested content
                current["nested"].append(next_line)
                i += 1

            records.append(current)

        else:
            i += 1

    return records


def print_help():
    print("""
maketasks.py — Merge and sort Markdown task records into tasks.md

Usage:
    python3 maketasks.py [options]

Options:
    --overwrite         Overwrite tasks.md instead of appending.
    --no-blank-lines    Do not insert blank lines between tasks.
    --group-months      Insert blank line to group tasks by month.
    --help              Show this help message and exit.
""")
    sys.exit(0)


def main():
    # Handle --help early
    if "--help" in sys.argv:
        print_help()

    all_records = []
    warnings = []

    # Parse all .md files except tasks.md
    for fname in os.listdir("."):
        if fname.endswith(".md") and fname != "tasks.md":
            filename_no_ext = os.path.splitext(fname)[0]
            path = os.path.join(".", fname)
            recs = parse_markdown_file(path, filename_no_ext, warnings)
            all_records.extend(recs)

    # Sort ONLY root records
    all_records.sort(key=lambda r: datetime.strptime(r["date"], "%Y-%m-%d"))

    # Write header + warnings + records
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open("tasks.md", "w" if "--overwrite" in sys.argv else "a", encoding="utf-8") as out:
        out.write(f"# Automatically created by maketasks.py {now}\n")

        if warnings:
            out.write("## Warnings\n")
            for w in warnings:
                out.write(f"- {w}\n")
            out.write("\n")

        out.write("## Tasks\n")
        prev_record = None
        for r in all_records:
            if (prev_record is not None 
                and "--group-months" in sys.argv 
                and prev_record['date'][5:7] != r['date'][5:7]):
                out.write("\n")
            
            out.write(f"- {r['date']} {r['data']} [[{r['filename']}]]\n")

            for nested in r["nested"]:
                out.write(nested + "\n")

            if "--no-blank-lines" not in sys.argv:
                out.write("\n")

            prev_record = r


if __name__ == "__main__":
    in_vscode = os.environ.get("TERM_PROGRAM") == "vscode"
    in_debugger = "debugpy" in sys.modules
    if in_vscode or in_debugger and len(sys.argv) == 1:
        sys.argv.extend(["--overwrite", "--group-months", "--no-blank-lines"])
        print ("Running in vscode with options --overwrite --group-months --no-blank-lines")

    main()
    print("OK")