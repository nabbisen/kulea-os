"""VT-017: tests of the prototype through the accessibility interface (AT-SPI).

Runs as the session user, inside the Xfce session of the guest vt017-g (or, for
row B-6, on Xvfb with a bus that the test starts), with python3 and the package
py3-atspi of the release (KOS-SEC-05, section 2.4). It is a file of the test
account, delivered with the job.

usage: python3 t-vt017.py MODE OUTDIR PROGRAM [KEY=VALUE ...]

  explore  Starts the program, writes the tree and what each control offers
           (exploratory runs; not a row).
  tree     Row A-1: the tree of the window, of the dialog of "Clear", and of the
           open list of the drop-down: role, name, states, interfaces, actions.
  operate  Row T-1: operates every control with the actions of the accessibility
           interface only, and asserts after each step. The text that was saved
           is confirmed by the file.

The program starts with an empty data directory of its own below the scratch
directory (KOS-SEC-05, section 2.4, rule 1), exactly one instance runs (rule 2),
and the run stops at the first anomaly (rule 5). KEY=VALUE pairs are given to
the program as environment variables (the trials). No key event and no pointer
event is sent: the test reads the tree and calls the actions of the elements.

Writes OUTDIR/NAME.log (what the test did and found) and OUTDIR/test-status. Status:
0 done, 1 an assertion failed or an element was not found, 3 the test failed
by an exception.
"""

import os
import re
import shutil
import signal
import subprocess
import sys
import time

import pyatspi

LIMIT = 60            # seconds for each search
HARD_LIMIT = 300      # seconds for the whole test
INTERFACES = ("Action", "Component", "Text", "EditableText", "Selection", "Value", "Table",
              "Image", "Hypertext", "Document")
WINDOW = "VT-017 prototype"
TEXT = "Note from the test: caf\u00e9 \u65e5\u672c\u8a9e"      # UTF-8, not only ASCII
FILES = ("note-1.txt", "note-2.txt", "note-3.txt")

log_file = None
process = None
PREFIX = []             # a command that starts the program (ktrace in the trials of S-1)
PICTURE = False         # operate: judge the picture of the window (S-1)
SKIP_CHECK = False      # operate: leave out the check box (it offers no action; see T-1)


def log(message):
    log_file.write(f"{time.strftime('%H:%M:%S')} {message}\n")
    log_file.flush()


class Anomaly(Exception):
    """An assertion failed or an element was not found: the run stops."""


def check(condition, what):
    if not condition:
        raise Anomaly(what)
    log(f"ok: {what}")


def states(node):
    try:
        return sorted(getattr(s, "value_nick", str(s)) for s in node.getState().getStates())
    except Exception as error:
        return [f"unreadable: {error}"]


def offered(node):
    names = []
    for interface in INTERFACES:
        try:
            getattr(node, "query" + interface)()
            names.append(interface)
        except Exception:
            pass
    return names


def actions(node):
    try:
        action = node.queryAction()
        return [action.getName(i) for i in range(action.nActions)]
    except Exception:
        return []


def text_of(node):
    try:
        text = node.queryText()
        return text.getText(0, text.characterCount)
    except Exception:
        return None


def describe(node):
    try:
        shown = text_of(node)
        extra = f" text={shown!r}" if shown not in (None, "") and shown != node.name else ""
        return (f"{node.getRoleName()} name={node.name!r}{extra} states={states(node)} "
                f"interfaces={offered(node)} actions={actions(node)}")
    except Exception as error:      # an element may vanish while it is read
        return f"(unreadable: {error})"


def dump(node, depth=0, limit=16):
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


def desktop_apps():
    return [a for a in pyatspi.Registry.getDesktop(0) if a is not None]


def application():
    for app in desktop_apps():
        if "vt017" in (app.name or "").lower():
            return app
    return None


def wait_for(what, find, limit=LIMIT):
    deadline = time.monotonic() + limit
    while time.monotonic() < deadline:
        found = find()
        if found is not None:
            return found
        if process is not None and process.poll() is not None:
            log(f"the program ended with status {process.returncode} while the test waited for: {what}")
            raise Anomaly(f"the program ended (status {process.returncode}); not found: {what}")
        time.sleep(0.5)
    log(f"not found within {limit} s: {what}")
    log("applications in the accessibility tree: " +
        ", ".join(repr(a.name) for a in desktop_apps()))
    raise Anomaly(f"not found: {what}")


def first(root, test):
    try:
        return pyatspi.findDescendant(root, lambda n: n is not None and test(n), breadth_first=True)
    except Exception:
        return None


def by_role_name(root, role, name):
    return first(root, lambda n: n.getRole() == role and (n.name or "").strip() == name)


def start(outdir, program, env):
    """Start exactly one instance, with its own empty directories."""
    global process
    if subprocess.run(["pgrep", "-x", "vt017-proto"], capture_output=True).returncode == 0:
        raise Anomaly("an instance of vt017-proto runs already (rule 2)")
    scratch = os.path.join(outdir, "scratch")
    shutil.rmtree(scratch, ignore_errors=True)
    for sub in ("data", "config", "cache", "state"):
        os.makedirs(os.path.join(scratch, sub))
    environment = dict(os.environ, XDG_DATA_HOME=os.path.join(scratch, "data"),
                       XDG_CONFIG_HOME=os.path.join(scratch, "config"),
                       XDG_CACHE_HOME=os.path.join(scratch, "cache"),
                       XDG_STATE_HOME=os.path.join(scratch, "state"))
    environment.update(env)
    started = time.monotonic()
    err = open(os.path.join(outdir, "program.err"), "w")
    process = subprocess.Popen(PREFIX + [program], env=environment, stdout=err, stderr=err)
    log(f"started {program}, process {process.pid}, environment {sorted(env.items())}")
    app = wait_for("application vt017-proto", application)
    window = wait_for("window of the program", lambda: first(
        app, lambda n: n.getRole() == pyatspi.ROLE_FRAME and n.name == WINDOW))
    log(f"the window is in the tree after {time.monotonic() - started:.1f} s")
    return app, window, os.path.join(scratch, "data", "vt017-proto")


def stop():
    if process and process.poll() is None:
        process.terminate()
        try:
            process.wait(10)
        except subprocess.TimeoutExpired:
            process.kill()
    log(f"the program ended with status {process.returncode if process else None}")


def press(node, what):
    """The first action of the element (the default action)."""
    names = actions(node)
    check(bool(names), f"{what} offers actions {names}")
    node.queryAction().doAction(0)
    log(f"performed {names[0]!r} of {what}")


def controls(window):
    entry = first(window, lambda n: n.getRole() == pyatspi.ROLE_TEXT
                  and n.getState().contains(pyatspi.STATE_EDITABLE))
    check(entry is not None, "the text field is in the tree")
    save = by_role_name(window, pyatspi.ROLE_PUSH_BUTTON, "Save")
    clear = by_role_name(window, pyatspi.ROLE_PUSH_BUTTON, "Clear")
    append = first(window, lambda n: n.getRole() == pyatspi.ROLE_CHECK_BOX)
    combo = first(window, lambda n: n.getRole() == pyatspi.ROLE_COMBO_BOX)
    status = first(window, lambda n: n.getRole() in (pyatspi.ROLE_STATUS_BAR, pyatspi.ROLE_LABEL)
                   and ("Ready" in (n.name or "") or "Ready" in (text_of(n) or "")
                        or "Saved" in (n.name or "") or "Not saved" in (n.name or "")))
    return entry, save, clear, append, combo, status


def explore(outdir, program, env):
    app, window, data = start(outdir, program, env)
    time.sleep(2)
    log("--- tree of the application")
    dump(app)
    entry, save, clear, append, combo, status = controls(window)
    log(f"entry {entry is not None}, save {save is not None}, clear {clear is not None}, "
        f"append {append is not None}, combo {combo is not None}, status {status is not None}")
    if clear is not None:
        press(clear, "Clear")
        time.sleep(2)
        log("--- tree after Clear")
        for a in desktop_apps():
            if "vt017" in (a.name or "").lower():
                dump(a)
        dialog = first(application(), lambda n: n.getRole() in (pyatspi.ROLE_ALERT, pyatspi.ROLE_DIALOG))
        if dialog is not None:
            cancel = by_role_name(dialog, pyatspi.ROLE_PUSH_BUTTON, "Cancel")
            if cancel is not None:
                press(cancel, "Cancel")
                time.sleep(1)
    if combo is not None:
        toggle = first(combo, lambda n: n.getRole() == pyatspi.ROLE_TOGGLE_BUTTON)
        press(toggle, "the toggle button of the drop-down")
        time.sleep(2)
        log("--- tree with the open list")
        dump(application())
        lst = first(application(), lambda n: n.getRole() == pyatspi.ROLE_LIST)
        if lst is not None:
            selection = lst.querySelection()
            log(f"list: nSelectedChildren {selection.nSelectedChildren}")
            done = selection.selectChild(1)
            log(f"Selection.selectChild(1) returned {done}")
            time.sleep(1.5)
            log("--- tree after the selection")
            dump(application())
    if append is not None:
        try:
            action = append.queryAction()
            log(f"check box: nActions {action.nActions}; states {states(append)}")
            for i in range(action.nActions):
                log(f"check box action {i}: {action.getName(i)!r}")
            if action.nActions:
                action.doAction(0)
                time.sleep(1)
                log(f"check box after doAction(0): states {states(append)}")
            else:
                log("the check box offers no action")
        except Exception as error:
            log(f"check box: {type(error).__name__}: {error}")
        for child in append:
            log(f"check box child: {describe(child)}")
    return 0


def until(what, predicate, limit=20):
    """Wait until predicate() is true; the run stops when it is not."""
    deadline = time.monotonic() + limit
    while time.monotonic() < deadline:
        try:
            if predicate():
                log(f"ok: {what}")
                return
        except Exception:
            pass
        time.sleep(0.3)
    raise Anomaly(f"not true within {limit} s: {what}")


def dialog_of(app):
    return first(app, lambda n: n.getRole() in (pyatspi.ROLE_ALERT, pyatspi.ROLE_DIALOG))


def tree(outdir, program, env):
    """Row A-1."""
    app, window, data = start(outdir, program, env)
    time.sleep(3)
    log("=== 1. the window")
    dump(app)
    entry, save, clear, append, combo, status = controls(window)
    log("=== summary of the controls: role, name that the program gives, name in the tree")
    for what, node, given in (("text field", entry, "Text"), ("check box", append, "Append to the file"),
                              ("button", save, "Save"), ("button", clear, "Clear"),
                              ("drop-down", combo, "File"), ("status line", status, "Ready")):
        name = node.name if node is not None else None
        log(f"summary: {what}: role {node.getRoleName() if node is not None else None!r}, given {given!r}, "
            f"name in the tree {name!r}: {'the same' if name == given else 'DIFFERENT'}")
    press(clear, "Clear")
    until("the dialog is in the tree", lambda: dialog_of(application()) is not None)
    time.sleep(1)
    log("=== 2. the dialog of Clear (the application, with the window and the dialog)")
    dump(application())
    dialog = dialog_of(application())
    log(f"summary: dialog: role {dialog.getRoleName()!r}, name in the tree {dialog.name!r}, "
        f"states {states(dialog)}")
    press(by_role_name(dialog, pyatspi.ROLE_PUSH_BUTTON, "Cancel"), "Cancel of the dialog")
    until("the dialog is gone", lambda: dialog_of(application()) is None)
    toggle = first(combo, lambda n: n.getRole() == pyatspi.ROLE_TOGGLE_BUTTON)
    press(toggle, "the toggle button of the drop-down")
    until("the list is in the tree", lambda: first(application(), lambda n: n.getRole() == pyatspi.ROLE_LIST) is not None)
    time.sleep(1)
    log("=== 3. the window with the open list of the drop-down")
    dump(application())
    return 0


BASELINE = re.compile(r"Theme parser error|^\s*$|dbind-WARNING.*GetItems")


# A message with which the program cannot be called working: the text cannot be
# drawn without a font configuration; the accessibility bus is the point of the rows.
FATAL = re.compile(r"Fontconfig error|CRITICAL|Unable to connect to the accessibility bus|cannot open display")


def messages(outdir, program):
    """The lines that the program wrote to its standard error, without the
    messages that every run has (the parser of the theme)."""
    path = os.path.join(outdir, "program.err")
    with open(path, errors="replace") as f:
        return [l.rstrip() for l in f if not BASELINE.search(l)]


def operate(outdir, program, env):
    """Row T-1: every control, by the actions of the accessibility interface."""
    app, window, data = start(outdir, program, env)
    time.sleep(3)
    entry, save, clear, append, combo, status = controls(window)
    check(all(n is not None for n in (entry, save, clear, append, combo, status)), "every control is in the tree")
    # 1. the state at the start
    if PICTURE:
        judge_picture(outdir, window)
    check(text_of(status) == "Ready", "the status line reads 'Ready'")
    check(text_of(entry) == "", "the text field is empty")
    check("checked" not in states(append), "the check box is not checked")
    check(not os.path.exists(data) or os.listdir(data) == [], "the data directory has no file")
    # 2. the text field
    entry.queryEditableText().setTextContents(TEXT)
    until("the text field holds the text that was set", lambda: text_of(entry) == TEXT)
    # 3. the drop-down: open, select the second entry, close
    toggle = first(combo, lambda n: n.getRole() == pyatspi.ROLE_TOGGLE_BUTTON)
    press(toggle, "the toggle button of the drop-down")
    until("the list is open", lambda: "expanded" in states(combo))
    lst = first(application(), lambda n: n.getRole() == pyatspi.ROLE_LIST)
    check(lst is not None and lst.queryComponent() is not None, "the list is in the tree")
    selection = lst.querySelection()
    check(selection.selectChild(1), "Selection.selectChild(1) returned true")
    until("the second item is selected", lambda: "selected" in states(lst[1]))
    box = first(application(), lambda n: n.getRole() == pyatspi.ROLE_LIST_BOX)
    check(box is not None and "default.activate" in actions(box), f"the list box offers {actions(box) if box else None}")
    press(box, "the list box of the open list (activates the selected item)")
    if "expanded" in states(combo):
        press(toggle, "the toggle button of the drop-down (close)")
    until("the list is closed", lambda: "expanded" not in states(combo))
    until("the drop-down names the second entry", lambda: (first(combo, lambda n: n.getRole() == pyatspi.ROLE_TOGGLE_BUTTON).name == "Note 2"))
    # 4. Save, the status line, and the file
    press(save, "Save")
    expected = f"Saved {len(TEXT.encode('utf-8'))} bytes to note-2.txt"
    until(f"the status line reads {expected!r}", lambda: text_of(status) == expected)
    path = os.path.join(data, "note-2.txt")
    with open(path, "rb") as f:
        content = f.read()
    check(content == TEXT.encode("utf-8"), f"the file note-2.txt holds the text exactly ({len(content)} bytes)")
    check(sorted(os.listdir(data)) == ["note-2.txt"], "no other file is in the data directory")
    # 5. Clear, and Cancel in the dialog: the text stays
    press(clear, "Clear")
    until("the dialog is in the tree", lambda: dialog_of(application()) is not None)
    dialog = dialog_of(application())
    check(first(dialog, lambda n: "Clear the text?" in (n.name or "")) is not None, "the dialog asks 'Clear the text?'")
    press(by_role_name(dialog, pyatspi.ROLE_PUSH_BUTTON, "Cancel"), "Cancel of the dialog")
    until("the dialog is gone", lambda: dialog_of(application()) is None)
    check(text_of(entry) == TEXT, "after Cancel the text field still holds the text")
    # 6. Clear, and Clear in the dialog: the text is removed, the label does not change
    press(clear, "Clear")
    until("the dialog is in the tree", lambda: dialog_of(application()) is not None)
    dialog = dialog_of(application())
    confirm = by_role_name(dialog, pyatspi.ROLE_PUSH_BUTTON, "Clear")
    press(confirm, "Clear of the dialog")
    until("the dialog is gone", lambda: dialog_of(application()) is None)
    until("the text field is empty", lambda: text_of(entry) == "")
    check(text_of(status) == expected, "the status line is unchanged (the message of Clear is an announcement)")
    check(os.path.exists(path) and open(path, "rb").read() == TEXT.encode("utf-8"), "the saved file is unchanged")
    # 7. the check box
    if SKIP_CHECK:
        log("the check box is left out of this run (SKIP_CHECK)")
        extra = messages(outdir, program)
        for line in extra:
            log(f"message of the program: {line[:200]}")
        bad = [l for l in extra if FATAL.search(l)]
        check(not bad, f"the program wrote no message that makes it unusable ({len(extra)} other messages are recorded)")
        return 0
    action = append.queryAction()
    check(action.nActions > 0, f"the check box offers an action (nActions {action.nActions})")
    action.doAction(0)
    until("the check box is checked", lambda: "checked" in states(append))
    log("every control was operated")
    for line in messages(outdir, program):
        log(f"message of the program: {line[:200]}")
    return 0


def cputime(pid):
    """The processor time of the process, in seconds: ps -o cputime (m:ss.cc)."""
    out = subprocess.run(["ps", "-o", "cputime=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
    minutes, seconds = out.split(":")
    return int(minutes) * 60 + float(seconds)


def rest(outdir, program, env):
    """Row R-1: the renderer in use, the time to the window, the processor time at rest."""
    log(f"environment of the run: {sorted(env.items())}")
    times = []
    for n in range(1, 4):
        started = time.monotonic()
        app, window, data = start(os.path.join(outdir, f"start{n}"), program, env)
        times.append(time.monotonic() - started)
        log(f"start {n}: {times[-1]:.2f} s from the start of the process to the window in the tree")
        stop()
        if n == 1:
            lines = messages(os.path.join(outdir, "start1"), program)
            log(f"messages of the program in start 1 ({len(lines)} lines; the first 25; GSK_DEBUG=renderer names the renderer):")
            for line in lines[:25]:
                log(f"  program: {line[:200]}")
        time.sleep(3)
    log(f"times to the window: {', '.join(f'{t:.2f}' for t in times)} s; median {sorted(times)[1]:.2f} s")
    app, window, data = start(os.path.join(outdir, "rest"), program, env)
    log("the window is up; 30 s of settling")
    time.sleep(30)
    pid = process.pid
    t0, wall0 = cputime(pid), time.monotonic()
    log(f"cputime at the start of the rest: {t0:.2f} s")
    for minute in range(1, 11):
        time.sleep(60)
        log(f"after {minute} min at rest: cputime {cputime(pid):.2f} s")
    t1 = cputime(pid)
    log(f"the processor time in ten minutes at rest: {t1 - t0:.2f} s (of {time.monotonic() - wall0:.0f} s)")
    resident = subprocess.run(["ps", "-o", "rss=,vsz=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
    log(f"resident and virtual size at the end (kB): {resident}")
    check(process.poll() is None, "the program still runs after the ten minutes")
    entry = controls(window)[0]
    check(entry is not None, "the window still answers through AT-SPI")
    log("the program was not operated during the rest")
    return 0


# The picture of the window. Whether the text is drawn does not show in the
# accessibility tree, so the sets of S-1 are judged also by the picture of the
# window: xwd(1) of the root window, cropped to the frame, compared with the
# picture of an unconfined run.
REFERENCE = None        # (width, height, bytes) of the picture of the unconfined run
LAST_PICTURE = None


def picture(outdir, window):
    """The pixels of the frame of the window: (width, height, rows of bytes)."""
    import struct
    path = os.path.join(outdir, "root.xwd")
    subprocess.run(["xwd", "-root", "-silent", "-out", path], check=True)
    with open(path, "rb") as f:
        data = f.read()
    os.unlink(path)
    head = struct.unpack(">25I", data[:100])
    header_size, width, height = head[0], head[4], head[5]
    bpp, per_line, ncolors = head[11], head[12], head[19]
    offset = header_size + ncolors * 12
    extents = window.queryComponent().getExtents(pyatspi.DESKTOP_COORDS)
    x0, y0 = max(extents.x, 0), max(extents.y, 0)
    x1, y1 = min(extents.x + extents.width, width), min(extents.y + extents.height, height)
    step = bpp // 8
    rows = []
    for y in range(y0, y1):
        line = data[offset + y * per_line + x0 * step: offset + y * per_line + x1 * step]
        rows.append(line)
    return (x1 - x0, y1 - y0, rows)


def compare(first_picture, second_picture):
    """The share of the pixels that differ (0 to 1), or 1 when the sizes differ."""
    w1, h1, rows1 = first_picture
    w2, h2, rows2 = second_picture
    if (w1, h1) != (w2, h2):
        return 1.0
    differ = 0
    step = len(rows1[0]) // w1 if w1 else 4
    for a, b in zip(rows1, rows2):
        if a == b:
            continue
        for i in range(0, len(a), step):
            if a[i:i + step] != b[i:i + step]:
                differ += 1
    return differ / (w1 * h1)


def judge_picture(outdir, window):
    """In a run of the search: the window looks like that of the reference."""
    global LAST_PICTURE
    time.sleep(1.5)
    shot = picture(outdir, window)
    LAST_PICTURE = shot
    if REFERENCE is None:
        return
    share = compare(REFERENCE, shot)
    log(f"the picture of the window: {shot[0]} x {shot[1]} pixels; the reference: {REFERENCE[0]} x {REFERENCE[1]}")
    log(f"the picture of the window differs from the reference in {share * 100:.2f} % of the pixels")
    check(share < 0.02, "the window looks like the unconfined window (text and controls are drawn)")


def main():
    global log_file
    if len(sys.argv) < 4 or sys.argv[1] not in ("explore", "tree", "operate", "rest"):
        print(__doc__, file=sys.stderr)
        return 2
    mode, outdir, program = sys.argv[1:4]
    env = dict(a.split("=", 1) for a in sys.argv[4:])
    os.makedirs(outdir, exist_ok=True)
    log_file = open(os.path.join(outdir, f"{mode}.log"), "w")
    signal.alarm(1300 if mode == "rest" else HARD_LIMIT)
    status = 0
    try:
        status = {"explore": explore, "tree": tree, "operate": operate, "rest": rest}[mode](outdir, program, env)
    except Anomaly as error:
        log(f"STOP at the first anomaly: {error}")
        status = 1
    except Exception as error:
        log(f"the test failed: {type(error).__name__}: {error}")
        status = 3
    finally:
        try:
            stop()
        except Exception:
            pass
    with open(os.path.join(outdir, "test-status"), "w") as f:
        f.write(f"{status}\n")
    return status


if __name__ == "__main__":
    sys.exit(main())
