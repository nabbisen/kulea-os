#!/usr/bin/env python3
"""VT-032, step 2, WP-2: a variable store of the firmware that names a
preferred display resolution.

usage: python3 -I validation/vt-032/74-varstore.py [WIDTH HEIGHT]

Reads the empty variable store of the firmware package (OVMF_VARS.4m.fd,
or KULEA_FW_VARS), adds one variable, and writes the result to
firmware/OVMF_VARS-WIDTHxHEIGHT.fd in the work area. Default: 1366 768.

The variable is the one that the setup menu of OVMF writes under "OVMF
Platform Configuration", "Change Preferred Resolution for Next Boot":
name "PlatformConfig", vendor GUID 7235c51c-0c80-4cab-87ac-3b084a6304b1,
attributes non-volatile and boot-service access (0x3), data the horizontal
and the vertical resolution as two 32-bit little-endian numbers. The firmware
reads it at its start and uses the resolution for its graphics output, which
it then passes to the kernel (efifb(4)).

The variable is written in the format of the authenticated variable store,
which the file declares, at the first free place after the last variable.
The program refuses a store that has another format, that already holds a
variable of that name, or that has no free space. It does not change anything
else of the file, and it prints the SHA-256 of the input and of the output.
"""

import hashlib
import os
import struct
import sys
import uuid

WORK = os.environ.get("KULEA_WORK", ".git-exclude/work/phase1")
SOURCE = os.environ.get("KULEA_FW_VARS", "/usr/share/edk2/x64/OVMF_VARS.4m.fd")

FV_SIGNATURE = b"_FVH"
AUTH_STORE = uuid.UUID("aaf32c78-947b-439a-a180-2e144ec37792")   # authenticated variables
PLATFORM_CONFIG = uuid.UUID("7235c51c-0c80-4cab-87ac-3b084a6304b1")
NAME = "PlatformConfig"
START_ID = 0x55AA
VAR_ADDED = 0x3F
NV_BS = 0x3
HEADER = 60          # size of the header of an authenticated variable


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def main():
    if len(sys.argv) not in (1, 3):
        fail("usage: 74-varstore.py [WIDTH HEIGHT]")
    width, height = (1366, 768) if len(sys.argv) == 1 else map(int, sys.argv[1:3])
    with open(SOURCE, "rb") as f:
        data = bytearray(f.read())
    if data[40:44] != FV_SIGNATURE:
        fail("the input is not a firmware volume")
    header_length, = struct.unpack_from("<H", data, 48)
    store = header_length
    if uuid.UUID(bytes_le=bytes(data[store:store + 16])) != AUTH_STORE:
        fail("the variable store is not in the authenticated format")
    size, store_format, state = struct.unpack_from("<IBB", data, store + 16)
    if store_format != 0x5A or state != 0xFE:
        fail("the variable store is not formatted and healthy")
    end = store + size
    offset = store + 28
    while offset + HEADER <= end:
        start_id, var_state = struct.unpack_from("<HB", data, offset)
        if start_id != START_ID:
            break
        name_size, data_size = struct.unpack_from("<II", data, offset + 36)
        vendor = uuid.UUID(bytes_le=bytes(data[offset + 44:offset + 60]))
        name = bytes(data[offset + HEADER:offset + HEADER + name_size]).decode("utf-16-le").rstrip("\0")
        if name == NAME and vendor == PLATFORM_CONFIG and var_state == VAR_ADDED:
            fail("the store holds a PlatformConfig variable already")
        offset = (offset + HEADER + name_size + data_size + 3) & ~3

    name_bytes = (NAME + "\0").encode("utf-16-le")
    value = struct.pack("<II", width, height)
    record = struct.pack("<HBBIQ16sIII16s", START_ID, VAR_ADDED, 0, NV_BS, 0, bytes(16), 0,
                         len(name_bytes), len(value), PLATFORM_CONFIG.bytes_le)
    record += name_bytes + value
    if offset + len(record) > end or any(b != 0xFF for b in data[offset:offset + len(record)]):
        fail("no free space at the end of the variables")
    data[offset:offset + len(record)] = record

    out_dir = os.path.join(WORK, "firmware")
    os.makedirs(out_dir, mode=0o700, exist_ok=True)
    out = os.path.join(out_dir, f"OVMF_VARS-{width}x{height}.fd")
    with open(out + ".new", "wb") as f:
        f.write(data)
    os.replace(out + ".new", out)
    with open(SOURCE, "rb") as f:
        print("input ", hashlib.sha256(f.read()).hexdigest(), SOURCE)
    print("output", hashlib.sha256(data).hexdigest(), out)
    print(f"variable {NAME} {PLATFORM_CONFIG} attributes 0x{NV_BS:x} at offset 0x{offset:x}: "
          f"{width} x {height}, bytes {value.hex()}")


if __name__ == "__main__":
    main()
