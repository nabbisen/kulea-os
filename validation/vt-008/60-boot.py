#!/usr/bin/env python3
"""VT-008: one start of a guest without any input, watched from the outside.

usage: python3 -I -B validation/vt-008/60-boot.py NAME LABEL RESTARTS LIMIT [encrypted|nolink]

  NAME      the guest; its new state is recorded when the run ends well
  LABEL     the run is runs/NAME-LABEL-N in the work area
  RESTARTS  how many restarts of the machine the run waits for at least
            (1 for a start that runs an upgrade: the upgrade environment
            restarts the machine)
  LIMIT     the longest time of the run, in seconds of the clock of the rig
  encrypted the passphrase is typed when the boot loader asks for it
  nolink    the link of the network card is set down (the monitor command
            set_link of QEMU) before the guest has started: no network in
            this start (row I-1)

The guest gets no transfer disk, so the agent of the task does nothing. The
display is captured when it changes, at most every 8 s, and the times of the
restarts are logged. The run ends when at least RESTARTS restarts were seen
and the display then stayed unchanged for 150 s: the sign-in screen, or a
place where the start waits. The captures say which. Then the power button is
pressed. No key is typed, except the passphrase with "encrypted": the
passphrase is typed once after the start and once after each restart, when
the display has not changed for 15 s.

The captures stay in the work area: they hold the messages of the kernel,
which describe the processor.
"""

import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

guest7 = common.load("guest007", os.path.join(TOP, "vt-007", "20-guest.py"))
PASSPHRASE = "rig-disk-passphrase"       # test data, stated in the record
STILL = 150
PROMPT_STILL = 15
EVERY = 8


def watch(guest, restarts_wanted, limit, encrypted):
    start = rig.CLOCK.now()
    restarts, captures = 0, 0
    last_hash, since, last_capture = None, start, -EVERY
    pauses = rig.CLOCK.pauses
    ask_passphrase = encrypted
    changed_at = 0.0
    while True:
        rig.CLOCK.poll(guest)
        guest.check_running()
        if guest.next_event("RESET", 3) is not None:
            restarts += 1
            guest.log(f"restart {restarts} of the machine")
            ask_passphrase = encrypted
            since = rig.CLOCK.now()
        now_hash = guest.display_hash()
        now = rig.CLOCK.now()
        if rig.CLOCK.pauses != pauses:
            pauses, since = rig.CLOCK.pauses, now
        if now_hash != last_hash:
            last_hash, since, changed_at = now_hash, now, guest.elapsed()
            if now - last_capture >= EVERY and captures < 400:
                captures += 1
                guest.capture(f"b{captures:03d}.png")
                last_capture = now
        still = now - since
        if ask_passphrase and still >= PROMPT_STILL:
            guest.capture(f"passphrase-{restarts}.png")
            guest.type(PASSPHRASE + "\n", show="(passphrase of the disk)")
            ask_passphrase = False
            since = rig.CLOCK.now()
        elif restarts >= restarts_wanted and still >= STILL:
            guest.capture("end.png")
            guest.log(f"the display is unchanged since {changed_at:.0f} s; restarts: {restarts}")
            return
        if now - start > limit:
            guest.capture("failed-limit.png")
            raise rig.RigError(f"the run did not come to rest within {limit} s; restarts: {restarts}")


def link_down(guest):
    """The monitor command set_link of QEMU for the network "net" of
    30-guest.sh. Guest.command of the rig cannot send it, because the command
    has an argument "name" as the method has; the method is not changed."""
    request = {"execute": "set_link", "arguments": {"name": "net", "up": False}}
    guest.sock.sendall(json.dumps(request).encode() + b"\n")
    while True:
        message = guest._read_message(60)
        if message is None or "error" in message:
            raise rig.RigError(f"set_link: {message}")
        if "event" not in message:
            guest.log("the link of the network card is down")
            return


def main():
    a = sys.argv[1:]
    if len(a) not in (4, 5) or a[4:] not in ([], ["encrypted"], ["nolink"]):
        rig.fail("usage: 60-boot.py NAME LABEL RESTARTS LIMIT [encrypted|nolink]")
    name, label, restarts, limit = a[0], a[1], int(a[2]), int(a[3])
    encrypted, nolink = a[4:] == ["encrypted"], a[4:] == ["nolink"]

    def run():
        directory = common.flows.new_run(name, label)
        print(os.path.basename(directory))

        def steps(guest):
            if nolink:
                link_down(guest)
            watch(guest, restarts, limit, encrypted)
            guest.power_down(600)

        return rig.operate(rig.Guest(directory, guest7.image(name)), steps)

    return guest7.persist(name, run)


if __name__ == "__main__":
    sys.exit(main())
