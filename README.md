# maketasks.py

A minimal, deterministic script that scans Markdown files for task
entries, validates their dates, preserves nested content, sorts them
chronologically, and writes them into a unified `tasks.md` file.

This tool is designed for people who keep daily notes or logs in
multiple `.md` files and want a clean, predictable way to merge all
root-level tasks into a single timeline.

---

## Features

- Scans all `.md` files in the current directory (except `tasks.md`)
- Extracts **root-level** task records of the form:
  ```
  - YYYY-MM-DD description...
  ```
- Preserves **nested lines** exactly as written (any indentation allowed)
- Validates dates (invalid dates are skipped and logged as warnings)
- Sorts tasks chronologically
- Writes output to `tasks.md` with a timestamped header
- Optional overwrite mode
- Optional compact mode (no blank lines between tasks)

---

## Usage

```bash
python3 maketasks.py [options]
```

### Options

| Option | Description |
|--------|-------------|
| `--overwrite` | Overwrite `tasks.md` instead of appending |
| `--no-blank-lines` | Do not insert blank lines between tasks |
| `--group-months` | Insert blank line to group tasks by month |
| `--help` | Show help message and exit |

---

## Input Format

A root task must:

- start at column 0  
- begin with `-`  
- contain a valid ISO date (`YYYY-MM-DD`)  
- contain arbitrary text after the date  

Example:

```
- 2026-01-15 Fix the flux capacitor
```

Nested lines belong to the most recent root task:

```
- 2026-01-15 Parent task
    This is nested content.
    - 2026-01-17 This is also nested content, not a new task.
```

---

## Output Format

Each task is written to `tasks.md` as:

```
- YYYY-MM-DD data [[filename]]
    <nested lines>
```

Where:

- `filename` is the source file (without `.md`)
- `data` is the text after the date
- nested lines are preserved verbatim

A header is added at the top:

```
# Automatically created by maketasks.py YYYY-MM-DD HH:MM:SS
## Warnings
- file: Invalid date '2026-99-99' in line: ...
```

Warnings appear only if needed.

---

## Why this script exists

To provide a **predictable**, **minimal**, and **human-friendly** way to
aggregate Markdown task entries without modifying the original files or
introducing unnecessary complexity.

It does one thing, and it does it well.

---

## License

You may use, modify, or adapt this script freely.