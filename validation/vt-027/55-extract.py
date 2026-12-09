#!/usr/bin/env python3
"""VT-027, WP-3: checks and stores the measurements of a run.

usage: python3 -I validation/vt-027/55-extract.py RUN

The guest is not trusted. Its output is text that the guest wrote to the
serial port. For every measurement in runs/RUN/serial.log this program
checks:

  - the checksum that the guest printed for its program agrees with the file
    that the host offered
  - the structure: the line "=== script HASH", the begin marker, the lines of
    the measurement, the end marker, "lines N", "sha256 HASH", "=== finished"
  - the number of the lines and their SHA-256 agree with the values that
    the guest reported
  - every line can be parsed: a record of records.py, a note ("# ..."), a
    carried file ("x PATH CONTENT"), or a value ("v NAME VALUE")

A measurement that fails a check is rejected, not repaired, and the program
ends with a failure. An accepted measurement is stored in the work area as
measurements/RUN-LABEL.txt and measurements/RUN-LABEL.info. The program
is run with python3 -I.
"""

import hashlib
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import records  # noqa: E402

PROGRAM = records.HERE + "/measure.pl"
HEX = re.compile(r"^[0-9a-f]{64}$")


def read_lines(path):
    with open(path, "rb") as f:
        data = f.read()
    return data.decode("latin-1").replace("\r", "").split("\n")


def check_line(line):
    """Return a text that names the defect of a line, or None."""
    if not line.isascii() or any(ord(c) < 0x20 or ord(c) == 0x7f for c in line):
        return "character outside printable ASCII"
    if line.startswith("# "):
        return None
    if line.startswith("x "):
        parts = line.split(" ")
        if len(parts) != 3:
            return "carried file without two fields"
        try:
            records.decode(parts[1])
            if parts[2] != "-":
                records.decode(parts[2])
        except ValueError as error:
            return str(error)
        return None
    if line.startswith("v "):
        parts = line.split(" ")
        if len(parts) != 3:
            return "value without two fields"
        try:
            if parts[2] != "-":
                records.decode(parts[2])
        except ValueError as error:
            return str(error)
        return None
    try:
        records.parse_line(line)
    except ValueError as error:
        return str(error)
    return None


def main():
    if len(sys.argv) != 2:
        records.fail("usage: 55-extract.py RUN")
    records.check_place()
    run = sys.argv[1]
    base = os.path.join(records.WORK, "runs", run)
    lines = read_lines(os.path.join(base, "serial.log"))
    offered = records.sha256_file(PROGRAM)
    times = {}
    session = os.path.join(base, "session.txt")
    if os.path.exists(session):
        for entry in read_lines(session):
            if "\t" in entry:
                label, seconds = entry.split("\t", 1)
                times[label] = seconds

    # The script that measures the patch files, when this run used it.
    if "patchfiles-script" in times:
        seen = {l[len("=== patchfiles script "):] for l in lines
                if l.startswith("=== patchfiles script ")}
        if seen != {times["patchfiles-script"]}:
            records.fail("the script that the guest ran for the patch files is not the one "
                         f"that the host offered: {sorted(seen)} against {times['patchfiles-script']}")
    begins = [i for i, line in enumerate(lines)
              if line.startswith("=== measurement begin ")]
    if not begins:
        records.fail(f"no measurement in the output of {run}")
    os.makedirs(os.path.join(records.WORK, "measurements"), mode=0o700, exist_ok=True)
    rejected = 0
    for begin in begins:
        label = lines[begin][len("=== measurement begin "):]
        problems = []
        script = lines[begin - 1] if begin else ""
        if not script.startswith("=== script ") or not HEX.match(script[11:]):
            problems.append("no line with the checksum of the program before the begin marker")
            script_hash = None
        else:
            script_hash = script[11:]
            if script_hash != offered:
                problems.append("the guest ran a program that is not the one offered: "
                                f"{script_hash} against {offered}")
        try:
            end = lines.index("=== measurement end", begin)
        except ValueError:
            problems.append("no end marker")
            end = None
        body = []
        reported_count = reported_hash = None
        if end is not None:
            body = lines[begin + 1:end]
            tail = lines[end + 1:end + 4]
            if (len(tail) == 3 and re.fullmatch(r"lines [0-9]+", tail[0])
                    and re.fullmatch(r"sha256 [0-9a-f]{64}", tail[1])
                    and tail[2] == "=== finished"):
                reported_count = int(tail[0].split()[1])
                reported_hash = tail[1].split()[1]
            else:
                problems.append("the lines after the end marker are not 'lines N', "
                                "'sha256 HASH', '=== finished'")
        if reported_count is not None:
            if len(body) != reported_count:
                problems.append(f"the guest reported {reported_count} lines, "
                                f"{len(body)} arrived")
            if records.sha256_of_lines([l for l in body if l.isascii()]) != reported_hash:
                problems.append("the SHA-256 of the lines differs from the one the guest reported")
        bad = 0
        for number, line in enumerate(body, 1):
            defect = check_line(line)
            if defect:
                bad += 1
                if bad <= 5:
                    problems.append(f"line {number} cannot be parsed ({defect})")
        if bad > 5:
            problems.append(f"... and {bad - 5} more lines that cannot be parsed")
        if problems:
            rejected += 1
            print(f"REJECTED {run} {label}:")
            for problem in problems:
                print("  " + problem)
            continue
        stem = os.path.join(records.WORK, "measurements", f"{run}-{label}")
        with open(stem + ".txt.new", "w", encoding="ascii") as out:
            out.write("\n".join(body) + "\n")
        os.replace(stem + ".txt.new", stem + ".txt")
        notes = sum(1 for l in body if l.startswith("# "))
        carried = sum(1 for l in body if l.startswith(("x ", "v ")))
        info = [f"run\t{run}", f"label\t{label}", f"program\t{script_hash}",
                f"lines\t{len(body)}", f"sha256\t{reported_hash}",
                f"records\t{len(body) - notes - carried}", f"notes\t{notes}",
                f"seconds\t{times.get(label, '?')}"]
        with open(stem + ".info", "w", encoding="ascii") as out:
            out.write("\n".join(info) + "\n")
        print(f"accepted {run} {label}: {len(body)} lines, sha256 {reported_hash}, "
              f"{notes} notes, time {times.get(label, '?')}")
    if rejected:
        sys.exit(1)


if __name__ == "__main__":
    main()
