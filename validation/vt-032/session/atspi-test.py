"""VT-032, step 2, WP-5: a test through the accessibility interface (AT-SPI).

Runs in the guest, as the session user, inside the Xfce session, with
python3 and the package py3-atspi of the release (decision of the
architecture role in H-001-04). It is a file of the test account.

usage: python3 atspi-test.py edit FILE OUTDIR
       python3 atspi-test.py missing OUTDIR
       python3 atspi-test.py stopped FILE OUTDIR

edit     Starts mousepad(1) with FILE, an existing empty file. Finds the
         window of mousepad in the accessibility tree, inserts TEXT into its
         text area through the EditableText interface, and saves the file by
         the action of its menu item "Save" through the Action interface.
         No key event and no pointer event is sent. The effect is not
         checked here through AT-SPI: the content of FILE is read by root
         after the test and compared by the host.
missing  Looks for an element that does not exist and ends with status 1
         after LIMIT seconds.
stopped  An application that does not answer (review W-2): starts
         mousepad(1) with FILE, finds its text area, stops the process of
         mousepad with SIGSTOP, and then calls the interface: the text of
         the text area, the name of the window, and an insertion. Each call
         is logged with its result or its exception and its duration. The
         status is 0 when every call returned, 1 when a call raised an
         exception. mousepad is continued and ended afterwards.

Each test ends itself after HARD_LIMIT seconds with status 1, when the
interpreter gets control back. A call that blocks in a library does not give
it back; for that case atspi.sh ends the program from outside.

Writes OUTDIR/atspi.log: what the test did and found, and on a failure the
accessibility tree of the application. Status: 0 done, 1 the test failed
(an element was not found, or the time ran out), 3 the program failed
(an exception). Only status 1 shows that the failing test works.
"""

import os
import signal
import subprocess
import sys
import time

import pyatspi

TEXT = "Written through AT-SPI by the test of VT-032.\n"
LIMIT = 60            # seconds for each search
HARD_LIMIT = 300      # seconds for the whole test (signal; see above)
FAILED, ERROR = 1, 3  # exit status: the test failed; the program failed
MISSING = "kulea-element-that-does-not-exist"

log_file = None


def log(message):
    stamp = time.strftime("%H:%M:%S")
    log_file.write(f"{stamp} {message}\n")
    log_file.flush()


def describe(node):
    try:
        return f"{node.getRoleName()} {node.name!r}"
    except Exception as error:  # an element may vanish while it is read
        return f"(unreadable: {error})"


def dump(node, depth=0, limit=12):
    log("  " * depth + describe(node))
    if depth >= limit:
        return
    try:
        children = list(node)
    except Exception:
        return
    for child in children:
        if child is not None:
            dump(child, depth + 1, limit)


def wait_for(what, find):
    """Call find() until it returns an element, at most LIMIT seconds."""
    deadline = time.monotonic() + LIMIT
    while time.monotonic() < deadline:
        found = find()
        if found is not None:
            log(f"found {what}: {describe(found)}")
            return found
        time.sleep(1)
    log(f"not found within {LIMIT} s: {what}")
    return None


def application(names):
    desktop = pyatspi.Registry.getDesktop(0)
    for app in desktop:
        if app is not None and app.name in names:
            return app
    return None


def first(root, test):
    return pyatspi.findDescendant(root, test, breadth_first=True)


def edit(path):
    process = subprocess.Popen(["mousepad", path])
    log(f"started mousepad {path}, process {process.pid}")
    # Mousepad 0.7 names its application in the tree by its identifier.
    app = wait_for("application mousepad",
                   lambda: application(("mousepad", "org.xfce.mousepad")))
    if app is None:
        log("applications in the accessibility tree:")
        dump(pyatspi.Registry.getDesktop(0), limit=1)
        return FAILED
    frame = wait_for("window of mousepad",
                     lambda: first(app, lambda n: n.getRole() == pyatspi.ROLE_FRAME))
    text = wait_for("editable text area", lambda: first(
        app, lambda n: n.getRole() == pyatspi.ROLE_TEXT
        and n.getState().contains(pyatspi.STATE_EDITABLE)))
    if frame is None or text is None:
        dump(app)
        return FAILED
    editable = text.queryEditableText()
    editable.insertText(0, TEXT, len(TEXT))
    log(f"inserted {len(TEXT)} characters through EditableText")
    save = wait_for("menu item Save", lambda: first(
        app, lambda n: n.getRole() == pyatspi.ROLE_MENU_ITEM
        # GTK pads the name of a menu item with spaces for its accelerator.
        and n.name.strip() == "Save"))
    if save is None:
        dump(app)
        return FAILED
    action = save.queryAction()
    names = [action.getName(i) for i in range(action.nActions)]
    log(f"actions of the menu item: {names}")
    if not names:
        return FAILED
    action.doAction(0)
    log(f"performed action {names[0]!r} of the menu item Save")
    # The effect is observed outside AT-SPI: root reads the file after the
    # test, and the host compares it. The program stays open for the capture.
    time.sleep(5)
    return 0


def stopped(path):
    process = subprocess.Popen(["mousepad", path])
    log(f"started mousepad {path}, process {process.pid}")
    app = wait_for("application mousepad",
                   lambda: application(("mousepad", "org.xfce.mousepad")))
    if app is None:
        return FAILED
    frame = wait_for("window of mousepad",
                     lambda: first(app, lambda n: n.getRole() == pyatspi.ROLE_FRAME))
    text = wait_for("editable text area", lambda: first(
        app, lambda n: n.getRole() == pyatspi.ROLE_TEXT
        and n.getState().contains(pyatspi.STATE_EDITABLE)))
    if frame is None or text is None:
        return FAILED
    os.kill(process.pid, signal.SIGSTOP)
    log(f"process {process.pid} of mousepad stopped with SIGSTOP")
    calls = [
        ("Text.getText of the text area", lambda: text.queryText().getText(0, -1)),
        ("name of the window", lambda: frame.name),
        ("EditableText.insertText", lambda: text.queryEditableText().insertText(
            0, TEXT, len(TEXT))),
    ]
    status = 0
    for what, call in calls:
        start = time.monotonic()
        try:
            value = call()
            log(f"call {what}: returned {value!r} after {time.monotonic() - start:.1f} s")
        except Exception as error:
            log(f"call {what}: {type(error).__name__}: {error} "
                f"after {time.monotonic() - start:.1f} s")
            status = FAILED
    os.kill(process.pid, signal.SIGCONT)
    process.terminate()
    log(f"process {process.pid} of mousepad continued and ended")
    return status


def missing():
    desktop = pyatspi.Registry.getDesktop(0)
    found = wait_for(f"element named {MISSING!r}", lambda: first(
        desktop, lambda n: n is not None and n.name == MISSING))
    return 0 if found is not None else FAILED


def main():
    global log_file
    if len(sys.argv) == 4 and sys.argv[1] in ("edit", "stopped"):
        outdir = sys.argv[3]
    elif len(sys.argv) == 3 and sys.argv[1] == "missing":
        outdir = sys.argv[2]
    else:
        print(__doc__, file=sys.stderr)
        return 2
    log_file = open(os.path.join(outdir, "atspi.log"), "a", encoding="utf-8")
    def expired(signum, frame):
        log(f"the test did not end within {HARD_LIMIT} s; it ends with status 1")
        os._exit(FAILED)
    signal.signal(signal.SIGALRM, expired)
    signal.alarm(HARD_LIMIT)
    log(f"test {sys.argv[1]} begins; DISPLAY={os.environ.get('DISPLAY')!r}, "
        f"session bus {'set' if os.environ.get('DBUS_SESSION_BUS_ADDRESS') else 'not set'}")
    try:
        status = {"edit": lambda: edit(sys.argv[2]), "missing": missing,
                  "stopped": lambda: stopped(sys.argv[2])}[sys.argv[1]]()
    except Exception as error:
        log(f"error: {type(error).__name__}: {error}")
        status = ERROR
    log(f"test {sys.argv[1]} ends with status {status}")
    return status


if __name__ == "__main__":
    sys.exit(main())
