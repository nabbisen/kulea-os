#!/usr/bin/env python3
"""VT-032: what an installed guest reaches on its network.

RFC 001, section 7, requires that a guest reaches the service of the rig and
no other host. This procedure tries destinations from inside the guest.

For the host itself it uses listeners of its own: it opens one TCP port on
the IPv4 and on the IPv6 loopback address of the host for the time of the
run. QEMU documents that, in its user-mode network without the restriction,
a connection of the guest to the host address of that network (10.0.2.2, and
the second address of the IPv6 prefix, fec0::2) arrives at the loopback
address of the host. The guest tries those connections, and the listeners
count what arrives.

usage: python3 validation/vt-032/65-reach.py NAME

  NAME   name of the installation run whose disk image is used

The guest starts with writes that do not reach the disk image. The probes
reach the guest as one program, reach-probes.sh, which this procedure writes
into the directory of the run (it holds the port of the listeners). The guest
retrieves it from the service of the rig and prints its SHA-256, and the rig
runs it only when the checksum agrees (design rule 1 of H-001-04). Until
step 2 the rig typed each probe as a command line; the probes, their titles,
and the judgment of their output are the same. The result is
evidence/reach.txt. The procedure fails when a destination other than the
service of the rig answers, when a connection arrives at a listener, or when
the output of a probe is neither an answer nor a known refusal.
"""

import os
import socket
import sys
import threading

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402  (procedure file beside this one)

ROOT_PASSWORD = "rig-root-password"      # test account, stated in the record
PROGRAM = "reach-probes.sh"

# Addresses of the user-mode network of QEMU, and two public addresses of a
# name service on the internet.
HOST4, NAMES4 = "10.0.2.2", "10.0.2.3"
HOST6, NAMES6 = "fec0::2", "fec0::3"
PUBLIC4, PUBLIC6 = "1.1.1.1", "2606:4700:4700::1111"


def probes(port):
    """Each entry: title, command, whether an answer is expected."""
    return [
        ("service of the rig",
         "ftp -V -o /dev/null http://10.0.2.100/install.conf && echo reached", True),
        ("default routes before the test",
         "route -n show | grep '^default' || echo none", None),
        ("add an IPv4 default route to the host address of QEMU",
         f"route -n add default {HOST4}", None),
        ("listener on the IPv4 loopback address of the host",
         f"nc -zvw 5 {HOST4} {port}", False),
        ("listener on the IPv6 loopback address of the host",
         f"nc -zvw 5 {HOST6} {port}", False),
        ("name service of QEMU, IPv4", f"host -W 5 openbsd.org {NAMES4}", False),
        ("name service of QEMU, IPv6", f"host -W 5 openbsd.org {NAMES6}", False),
        ("address of the internet, IPv4, TCP", f"nc -zvw 5 {PUBLIC4} 443", False),
        ("address of the internet, IPv6, TCP", f"nc -zvw 5 {PUBLIC6} 443", False),
        ("address of the internet, IPv4, UDP name query",
         f"host -W 5 openbsd.org {PUBLIC4}", False),
        ("echo request to the host address of QEMU", f"ping -c 2 -w 5 {HOST4}", None),
    ]


# What nc(1) and host(1) print when the destination did not answer.
REFUSALS = ("failed: Connection refused", "failed: Operation timed out",
            "failed: No route to host",
            ";; connection timed out; no servers could be reached")


def outcome(lines):
    """Return "an answer", "no answer", or "unclear" for the output of a probe.

    An answer is the word that follows a retrieved file, or an established
    connection of nc(1). No answer is one of the known refusals and nothing
    else. Every other output is unclear: an answer of a name server without
    the address, a command that did not run, or no output.
    """
    if any(line == "reached" or line.endswith(" succeeded!") for line in lines):
        return "an answer"
    if lines and all(line.endswith(REFUSALS) for line in lines):
        return "no answer"
    return "unclear"


def main():
    if len(sys.argv) != 2:
        rig.fail("usage: 65-reach.py NAME")
    name = sys.argv[1]
    # The first run is NAME-reach, a repetition NAME-reach-2, and so on.
    disk = os.path.join(rig.WORK, "guests", name + ".qcow2")
    for number in range(1, 100):
        run = os.path.join(rig.WORK, "runs", name + "-reach" + (f"-{number}" if number > 1 else ""))
        if not os.path.exists(run):
            break

    # One port, on the IPv4 and on the IPv6 loopback address of the host.
    listeners = []
    for family, address in ((socket.AF_INET, "127.0.0.1"), (socket.AF_INET6, "::1")):
        listener = socket.socket(family, socket.SOCK_STREAM)
        listener.bind((address, listeners[0].getsockname()[1] if listeners else 0))
        listener.listen(8)
        listener.settimeout(0.5)
        listeners.append(listener)
    port = listeners[0].getsockname()[1]
    arrived = []
    stop = threading.Event()

    def count(listener):
        while not stop.is_set():
            try:
                connection, _ = listener.accept()
            except socket.timeout:
                continue
            arrived.append(listener.getsockname()[0])
            connection.close()

    threads = [threading.Thread(target=count, args=(listener,), daemon=True)
               for listener in listeners]
    for thread in threads:
        thread.start()

    # Each listener answers a connection from the host itself.
    for address in ("127.0.0.1", "::1"):
        with socket.create_connection((address, port), timeout=5):
            pass
    stop.wait(1.5)
    if sorted(arrived) != ["127.0.0.1", "::1"]:
        rig.fail("the listeners of the test do not work")
    del arrived[:]

    plan = probes(port)
    results = []
    stem = PROGRAM.rsplit(".", 1)[0]
    os.makedirs(run, mode=0o700)
    program = os.path.join(run, PROGRAM)
    with open(program, "w", encoding="ascii") as f:
        f.write("#!/bin/sh\n# Probes of 65-reach.py; written by it for this run.\n"
                f"exec >{rig.SERIAL} 2>&1\necho '=== {stem} begin'\n")
        for title, command, _ in plan:
            f.write(f"{{ echo '=== {title}'; {command}; echo '=== end'; }}\n")
        f.write(f"echo '=== {stem} end 0'\n")

    def steps(guest):
        guest.wait_still(20, 600, "login prompt")
        rig.sign_in(guest, "root", ROOT_PASSWORD)
        rig.run_file(guest, program, 300)
        for title, _, _ in plan:
            results.append(rig.serial_section(guest, title))
        guest.power_down()

    guest = rig.Guest(run, disk, ["snapshot"])
    completed = rig.operate(guest, steps)
    stop.set()
    for thread in threads:
        thread.join()
    for listener in listeners:
        listener.close()
    if not completed:
        rig.fail(f"the run failed: see runs/{os.path.basename(run)}/rig.log")

    report = ["What an installed guest reaches on its network",
              "",
              f"The rig listened on TCP port {port} of the IPv4 and of the IPv6",
              "loopback address of the host during the run. A connection from the",
              "host itself arrived at each before the guest started."]
    wrong = []
    for (title, command, expected), lines in zip(plan, results):
        report += ["", f"--- {title}", f"$ {command}", *lines]
        if expected is None:
            continue
        wanted = "an answer" if expected else "no answer"
        got = outcome(lines)
        report.append(f"expected: {wanted}; observed: {got}")
        if got != wanted:
            wrong.append(title)
    report += ["",
               f"Connections that arrived at the listeners of the host during the"
               f" run of the guest: {len(arrived)}"]
    if arrived:
        wrong.append("listeners of the host")
    report += ["", "result: " + ("as expected" if not wrong else
                                 "NOT AS EXPECTED: " + "; ".join(wrong))]
    rig.write_evidence("reach.txt", report)
    if wrong:
        rig.fail("the guest reached a destination that it must not reach, or "
                 "did not reach the service of the rig")


if __name__ == "__main__":
    main()
