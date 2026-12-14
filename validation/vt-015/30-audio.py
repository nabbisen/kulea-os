#!/usr/bin/env python3
"""VT-015: the analysis of audio.wav of a run (rows A-1 to A-5, A-7).

usage: python3 -I -B validation/vt-015/30-audio.py RUNDIR [FIRST [LAST]]

QEMU writes what the guest plays to RUNDIR/audio.wav (back end wav). The file
is read here as data: the header (struct) and the samples (array). For each
second the program prints the level (RMS of the 16-bit samples, 0 to 32768)
and the test tone that is present (the seconds with a change of the tone or of the level of more than 3 percent, and every tenth second), found with the Goertzel algorithm at the
frequencies that t-audio.sh uses for each program. A tone is "present" when
its magnitude is at least a quarter of the level of the second and the second
is not silent (level above 50). FIRST and LAST limit the seconds printed.
"""

import array
import math
import os
import struct
import sys

TONES = {440: "firefox", 523: "mpv", 659: "vlc", 784: "parole", 880: "panel test", 988: "volume keys"}
SILENT = 50


def read_wav(path):
    with open(path, "rb") as f:
        data = f.read()
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise ValueError("not a WAV file")
    pos, fmt, samples = 12, None, None
    while pos + 8 <= len(data):
        name, size = data[pos:pos + 4], struct.unpack("<I", data[pos + 4:pos + 8])[0]
        body = data[pos + 8:pos + 8 + size]
        if name == b"fmt ":
            fmt = struct.unpack("<HHIIHH", body[:16])
        elif name == b"data":
            # QEMU leaves the size at 0 or at its maximum when the guest is
            # stopped before the file is closed: the rest of the file is data
            samples = data[pos + 8:] if size == 0 or size >= len(data) - pos - 8 else body
            break
        pos += 8 + size + (size & 1)
    if fmt is None or samples is None:
        raise ValueError("no fmt or data chunk")
    tag, channels, rate, _, _, bits = fmt
    if bits != 16:
        raise ValueError(f"{bits} bits not handled")
    pcm = array.array("h")
    pcm.frombytes(samples[:len(samples) // 2 * 2])
    return channels, rate, pcm


def goertzel(block, rate, freq):
    k = 2 * math.cos(2 * math.pi * freq / rate)
    s1 = s2 = 0.0
    for x in block:
        s1, s2 = x + k * s1 - s2, s1
    power = s1 * s1 + s2 * s2 - k * s1 * s2
    return math.sqrt(max(power, 0.0)) * 2 / len(block)


def main():
    run = sys.argv[1]
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    last = int(sys.argv[3]) if len(sys.argv) > 3 else 10 ** 9
    channels, rate, pcm = read_wav(os.path.join(run, "audio.wav"))
    frames = len(pcm) // channels
    print(f"audio.wav: {frames} frames, {rate} Hz, {channels} channels, {frames / rate:.1f} s")
    left = pcm[0::channels]
    previous = None
    previous_level = 0.0
    for second in range(int(frames / rate)):
        if second < first or second > last:
            continue
        block = left[second * rate:(second + 1) * rate]
        rms = math.sqrt(sum(x * x for x in block) / len(block))
        if rms < SILENT:
            found = "silence"
        else:
            mags = {f: goertzel(block[:8192], rate, f) for f in TONES}
            best = max(mags, key=mags.get)
            found = TONES[best] if mags[best] * 4 >= rms else "unknown"
        # print the changes and every tenth second
        line = f"{second:4d} s  level {rms:7.0f}  {found}"
        # the changes of the tone, a change of the level of more than 3 percent,
        # and every tenth second
        if found != previous or second % 10 == 0 or abs(rms - previous_level) > 0.03 * max(rms, previous_level, 1):
            print(line)
        previous = found
        previous_level = rms


if __name__ == "__main__":
    sys.exit(main())
