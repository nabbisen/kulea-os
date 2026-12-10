#!/usr/bin/env python3
"""VT-032, step 2, WP-9: does the guest play a tone through an audio device?

usage: python3 validation/vt-032/87-audio.py NAME [LABEL...]
       python3 validation/vt-032/87-audio.py --evidence NAME [LABEL...]

  NAME    a guest with the text console (guests/NAME.qcow2), started with
          "snapshot" and "audio-out" for each device
  LABEL   devices of DEVICES, all by default

For each device, guest-tone.sh plays a sine tone of FREQUENCY Hz with
aucat(1) and tries a recording (design rule 1). QEMU writes the output of
the device to audio.wav in the directory of the run. The host reads that file
with the module wave of the standard library and finds the frequency with
the most energy (Goertzel filters from 50 to 10000 Hz in steps of 10 Hz, on
the loudest tenth of a second), and counts the zero crossings of the loud
part. Writes evidence/audio-tone.txt; with --evidence, from the last stored
run of each device, without a guest.

The host reads the header of audio.wav itself (struct of the standard
library): QEMU leaves the sizes of the RIFF chunk and of the data chunk at 0
(O-47), which the module wave refuses. The samples are then the rest of the
file after the header of the data chunk. The file is untrusted data: only
16-bit PCM is accepted.
"""

import math
import os
import struct
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402  (procedure file beside this one)

ROOT_PASSWORD = "rig-root-password"      # test account, as in install.conf
FREQUENCY = 1000                         # as in guest-tone.sh
DEVICES = {
    # the devices that gave an audio(4) device in step 1 (audio-variants.txt)
    "ac97": "-device AC97,audiodev=audio",
    "es1370": "-device ES1370,audiodev=audio",
    "usb-audio": "-device usb-audio,bus=usb.0,audiodev=audio",
    # the guest definition as it is (30-guest.sh), without KULEA_RIG_AUDIO
    "definition": None,
}


def samples(path):
    """The samples of the first channel, as floats, the sample rate, the
    number of channels, and a note on the sizes of the header."""
    with open(path, "rb") as f:
        data = f.read()
    if data[0:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise ValueError("not a RIFF WAVE file")
    position, fmt, note = 12, None, ""
    while position + 8 <= len(data):
        name, size = data[position:position + 4], struct.unpack("<I", data[position + 4:position + 8])[0]
        body = position + 8
        if name == b"fmt ":
            if size < 16:
                raise ValueError("short fmt chunk")
            fmt = struct.unpack("<HHIIHH", data[body:body + 16])
        elif name == b"data":
            if fmt is None:
                raise ValueError("data before fmt")
            if size == 0 or body + size > len(data):
                note = (f"the size of the data chunk in the header is {size}; "
                        f"the {len(data) - body} bytes after it are taken")
                size = len(data) - body
            frames = data[body:body + size]
            break
        position = body + size + (size & 1)
    else:
        raise ValueError("no data chunk")
    tag, channels, rate, _, align, bits = fmt
    if tag != 1 or bits != 16 or channels < 1 or align != 2 * channels:
        raise ValueError(f"not 16-bit PCM: format {tag}, {channels} channels, {bits} bits")
    frames = frames[:len(frames) - len(frames) % align]
    values = memoryview(frames).cast("h")
    return [float(v) for v in values[::channels]], rate, channels, note


def goertzel(block, rate, frequency):
    coefficient = 2 * math.cos(2 * math.pi * frequency / rate)
    s1 = s2 = 0.0
    for x in block:
        s1, s2 = x + coefficient * s1 - s2, s1
    return s1 * s1 + s2 * s2 - coefficient * s1 * s2


def analyse(path):
    data, rate, channels, note = samples(path)
    out = [f"audio.wav: {len(data)} frames, {rate} Hz, {channels} channels, 16 bits"]
    if note:
        out.append(note)
    window = rate // 10
    loudest, best = 0, -1.0
    for start in range(0, max(1, len(data) - window), window):
        energy = sum(x * x for x in data[start:start + window])
        if energy > best:
            loudest, best = start, energy
    peak = max((abs(x) for x in data), default=0)
    loud = [i for i, x in enumerate(data) if abs(x) > peak / 4] if peak else []
    out.append(f"largest sample value: {int(peak)}")
    if not loud:
        out.append("no sound in the file")
        return out, None
    first, last = loud[0], loud[-1]
    out.append(f"sound from {first / rate:.2f} s to {last / rate:.2f} s of the file "
               f"({(last - first) / rate:.2f} s)")
    part = data[first:last]
    crossings = sum(1 for a, b in zip(part, part[1:]) if (a < 0) != (b < 0))
    out.append(f"zero crossings in that part: {crossings}, "
               f"{crossings / 2 / ((last - first) / rate):.1f} Hz")
    block = data[loudest:loudest + window]
    powers = [(goertzel(block, rate, f), f) for f in range(50, 10001, 10)]
    powers.sort(reverse=True)
    found = powers[0][1]
    total = sum(p for p, _ in powers)
    out.append(f"frequency with the most energy (steps of 10 Hz): {found} Hz, "
               f"{100 * powers[0][0] / total:.1f} % of the energy of all steps; next: "
               + ", ".join(f"{f} Hz" for _, f in powers[1:4]))
    return out, found


def HEADER(name):
    return ["Audio: a played tone (VT-032, step 2, WP-9)", "",
            f"Guest {name} with snapshot. The guest played a sine tone of {FREQUENCY} Hz, 3 s,",
            "with aucat(1); QEMU wrote the output of the device to audio.wav (back end wav).", ""]


def main():
    if len(sys.argv) < 2:
        rig.fail("usage: 87-audio.py [--evidence] NAME [LABEL...]")
    if sys.argv[1] == "--evidence":
        if len(sys.argv) < 3:
            rig.fail("usage: 87-audio.py --evidence NAME [LABEL...]")
        return evidence(sys.argv[2], sys.argv[3:] or list(DEVICES))
    name = sys.argv[1]
    labels = sys.argv[2:] or list(DEVICES)
    disk = os.path.join(rig.WORK, "guests", name + ".qcow2")
    if not os.path.isfile(disk) or any(label not in DEVICES for label in labels):
        rig.fail(f"no guest {name}, or a device that is not one of {list(DEVICES)}")

    lines = HEADER(name)
    for label in labels:
        for number in range(1, 1000):
            run = os.path.join(rig.WORK, "runs", f"{name}-audio2-{label}-{number}")
            if not os.path.exists(run):
                break
        if DEVICES[label] is None:
            os.environ.pop("KULEA_RIG_AUDIO", None)
        else:
            os.environ["KULEA_RIG_AUDIO"] = DEVICES[label]
        result = {}

        def steps(g):
            g.wait_still(20, 900, "login prompt")
            rig.sign_in(g, "root", ROOT_PASSWORD)
            result["status"] = rig.run_file(g, os.path.join(rig.HERE, "guest-tone.sh"), 300)
            g.power_down()

        rig.operate(rig.Guest(run, disk, ["snapshot", "audio-out"]), steps)
        lines += describe(run, label)
    rig.write_evidence("audio-tone.txt", lines[:-1])
    return 0


def describe(run, label):
    """The lines of the evidence for one stored run."""
    options = DEVICES[label] or "the audio device of 30-guest.sh"
    lines = [f"Device {label}: {options}; run {os.path.basename(run)}"]
    with open(os.path.join(run, "serial.log"), encoding="utf-8", errors="replace") as f:
        text = f.read().replace("\r", "")
    if "=== guest-tone begin" in text:
        section = text[text.rindex("=== guest-tone begin"):]
        end = section.find("=== guest-tone end")
        lines.append("  in the guest" + ("" if end >= 0 else
                     " (guest-tone.sh did not end; the rig stopped the run)") + ":")
        section = section[:end] if end >= 0 else section
        lines += ["    | " + line for line in section.split("\n")[1:] if line.strip()]
    else:
        lines.append("  guest-tone.sh did not begin; see rig.log of the run")
    path = os.path.join(run, "audio.wav")
    if os.path.exists(path):
        try:
            found_lines, found = analyse(path)
        except (ValueError, struct.error) as error:
            found_lines, found = [f"audio.wav could not be read: {error}"], None
    else:
        found_lines, found = ["no audio.wav"], None
    lines.append("  on the host:")
    lines += ["    " + line for line in found_lines]
    verdict = ("the tone was found" if found is not None and abs(found - FREQUENCY) <= 10
               else "the tone was NOT found")
    return lines + [f"  result: {verdict}", ""]


def evidence(name, labels):
    lines = HEADER(name)
    for label in labels:
        runs = sorted((r for r in os.listdir(os.path.join(rig.WORK, "runs"))
                       if r.startswith(f"{name}-audio2-{label}-")),
                      key=lambda r: int(r.rsplit("-", 1)[1]))
        if runs:
            lines += describe(os.path.join(rig.WORK, "runs", runs[-1]), label)
    rig.write_evidence("audio-tone.txt", lines[:-1])
    return 0


if __name__ == "__main__":
    sys.exit(main())
