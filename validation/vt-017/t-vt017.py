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
import pty
import re
import shutil
import signal
import subprocess
import sys
import threading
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


APPEND_STEP = False     # run the step of the check box also where SKIP_CHECK leaves out the rule


def append_step(entry, save, append, status, data, path):
    """The added step after T-1: the focus to the check box through AT-SPI, the
    key Space, and the second save; the file holds the text twice."""
    log("step outside the rule of T-1: the focus to the check box through AT-SPI, then the key Space from the keyboard of the rig")
    entry.queryEditableText().setTextContents(TEXT)
    until("the text field holds the text again", lambda: text_of(entry) == TEXT)
    log(f"interfaces of the check box: {sorted(append.get_interfaces())}")
    try:
        moved = append.queryComponent().grabFocus()
        log(f"Component.grabFocus() of the check box returned {moved}")
    except Exception as error:
        moved = False
        log(f"Component.grabFocus() of the check box raised {type(error).__name__}: {str(error)[:120]}")
    if not moved or "focused" not in states(append):
        log("the focus did not reach the check box through AT-SPI; states: " + ", ".join(states(append)))
        for name, node in (("text field", entry), ("save", save)):
            try:
                log(f"Component.grabFocus() of the {name} returned {node.queryComponent().grabFocus()}")
            except Exception as error:
                log(f"Component.grabFocus() of the {name} raised {type(error).__name__}: {str(error)[:120]}")
        # AT-SPI cannot move the focus in this stack: the keyboard of the rig does
        # (Shift+Tab from where the focus is, until the check box has it)
        log("the focus is moved with the keys Shift+Tab of the keyboard of the rig")
        for n in range(6):
            if "focused" in states(append):
                break
            host_key("shifttab")
            time.sleep(0.5)
        log(f"the check box has the focus after {n} presses of Shift+Tab" if "focused" in states(append) else "the focus is not on the check box")
    until("the check box has the focus", lambda: "focused" in states(append))
    host_key("spc")
    until("the check box is checked", lambda: "checked" in states(append))
    press(save, "Save (the second save, with the check box checked)")
    want = TEXT.encode("utf-8") * 2
    until("the file holds the text twice", lambda: os.path.exists(path) and open(path, "rb").read() == want)
    check(open(path, "rb").read() == want, f"the file note-2.txt holds the text twice ({len(want)} bytes)")
    check(sorted(os.listdir(data)) == ["note-2.txt"], "no other file is in the data directory")


def operate(outdir, program, env):
    """Row T-1: every control, by the actions of the accessibility interface."""
    global ORCA_MARK
    ORCA_MARK = len(debug_text()) if SCENE == "orca" else 0
    app, window, data = start(outdir, program, env)
    time.sleep(3 + LATER_WAIT)
    entry, save, clear, append, combo, status = controls(window)
    check(all(n is not None for n in (entry, save, clear, append, combo, status)), "every control is in the tree")
    # 1. the state at the start
    if PICTURE:
        judge_picture(outdir, window)
    check(text_of(status) == "Ready", "the status line reads 'Ready'")
    check(text_of(entry) == "", "the text field is empty")
    check("checked" not in states(append), "the check box is not checked")
    check(not os.path.exists(data) or os.listdir(data) == [], "the data directory has no file")
    scene_check(entry)
    # 2. the text field
    entry.queryEditableText().setTextContents(TEXT)
    until("the text field holds the text that was set", lambda: text_of(entry) == TEXT)
    if PICTURE:
        judge_text_picture(outdir, entry)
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
    # the drop-down has the name of its label ("File"); the selected entry is the
    # text of the label inside its toggle button
    until("the drop-down shows the second entry", lambda: (first(combo, lambda n: n.getRole() == pyatspi.ROLE_LABEL
                                                                  and (n.name or "") in ("Note 1", "Note 2", "Note 3")).name == "Note 2"))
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
    # 7. the check box by the rule of T-1 (an action of AT-SPI)
    status7 = 0
    if not SKIP_CHECK:
        action = append.queryAction()
        if action.nActions > 0:
            action.doAction(0)
            until("the check box is checked", lambda: "checked" in states(append))
            action.doAction(0)
            until("the check box is not checked again", lambda: "checked" not in states(append))
        else:
            log(f"STOP of the rule of T-1: the check box offers no action (nActions {action.nActions})")
            status7 = 1
    # 8. a step of its own, outside the rule of T-1: the check box with a key
    if APPEND_STEP or not SKIP_CHECK:
        append_step(entry, save, append, status, data, path)
    if SKIP_CHECK:
        log("the check box is left out of the rule in this run (SKIP_CHECK)")
    elif status7 == 0:
        log("every control was operated")
    extra = messages(outdir, program)
    for line in extra:
        log(f"message of the program: {line[:200]}")
    bad = [l for l in extra if FATAL.search(l)]
    check(not bad, f"the program wrote no message that makes it unusable ({len(extra)} other messages are recorded)")
    return status7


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
    host_capture("r1-window")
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


def picture(outdir, node):
    """The pixels of the window of the program, or of one element in it: (width,
    height, rows of bytes). The window is read by its own identifier (xwd -id):
    with a compositing window manager the root window does not hold what the
    windows draw. The element is cut out by its extents in the window."""
    import struct
    info = subprocess.run(["xwininfo", "-name", WINDOW], capture_output=True, text=True).stdout
    found = re.search(r"Window id: (0x[0-9a-fA-F]+)", info)
    if not found:
        raise Anomaly("xwininfo does not find the window of the program")
    path = os.path.join(outdir, "window.xwd")
    subprocess.run(["xwd", "-id", found.group(1), "-silent", "-out", path], check=True)
    with open(path, "rb") as f:
        data = f.read()
    os.unlink(path)
    head = struct.unpack(">25I", data[:100])
    header_size, width, height = head[0], head[4], head[5]
    bpp, per_line, ncolors = head[11], head[12], head[19]
    offset = header_size + ncolors * 12
    if node.getRole() == pyatspi.ROLE_FRAME:
        x0, y0, x1, y1 = 0, 0, width, height
    else:
        extents = node.queryComponent().getExtents(pyatspi.WINDOW_COORDS)
        x0, y0 = max(extents.x, 0), max(extents.y, 0)
        x1, y1 = min(extents.x + extents.width, width), min(extents.y + extents.height, height)
    step = bpp // 8
    rows = []
    for y in range(y0, y1):
        rows.append(data[offset + y * per_line + x0 * step: offset + y * per_line + x1 * step])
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


SHARE = {}              # the shares of the pixels that differ from the reference, by name of the picture
REFERENCE3 = None       # the picture of the text field with the Japanese text of the input method, unconfined
LAST_PICTURE3 = None
REFERENCE2 = None       # the picture of the text field with the text of the test, unconfined
LAST_PICTURE2 = None


def judge_text_picture(outdir, entry):
    """In a run of the search: the text field with the text of the test (it
    has Japanese characters, so the fonts of the packages are needed) looks like
    that of the unconfined run."""
    global LAST_PICTURE2
    time.sleep(1.5)
    shot = picture(outdir, entry)
    LAST_PICTURE2 = shot
    if REFERENCE2 is None:
        return
    share = compare(REFERENCE2, shot)
    SHARE["text"] = share
    log(f"the picture of the text field differs from the reference in {share * 100:.2f} % of {shot[0]} x {shot[1]} pixels")
    check(share < 0.01, "the text field with the Japanese text looks like the unconfined one")


def judge_im_picture(outdir, entry):
    """The text field with the Japanese text that the input method made: it looks
    like that of the unconfined run (the glyphs come from the fonts of the packages)."""
    global LAST_PICTURE3
    time.sleep(1.5)
    shot = picture(outdir, entry)
    LAST_PICTURE3 = shot
    if REFERENCE3 is None:
        return
    share = compare(REFERENCE3, shot)
    SHARE["japanese"] = share
    log(f"the picture of the Japanese text differs from the reference in {share * 100:.2f} % of {shot[0]} x {shot[1]} pixels")
    check(share < 0.01, "the Japanese text in the text field looks like the unconfined one")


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
    SHARE["window"] = share
    log(f"the picture of the window differs from the reference in {share * 100:.2f} % of the pixels")
    check(share < 0.02, "the window looks like the unconfined window (text and controls are drawn)")


OUT = None              # the output directory of the run (the signals to the host are files in it)
KEYSEQ = 0
ORCA_DEBUG = "/tmp/vt017-orca-debug.txt"
orca_process = None


def host_key(combo, limit=90):
    """Ask the host to press a key or keys of the keyboard of the rig (the
    guest sees a USB keyboard): the test writes signal-key-COMBO-N, the job asks
    the host, which presses the keys and answers. COMBO: the names of the keys
    in one word (tab, shifttab, spc, ret, ctrlspc, ...); a signal name has a-z, 0-9 and "-" only."""
    global KEYSEQ
    KEYSEQ += 1
    name = f"key-{combo}-{KEYSEQ}"
    open(os.path.join(OUT, "signal-" + name), "w").close()
    deadline = time.monotonic() + limit
    while not os.path.exists(os.path.join(OUT, "ack-" + name)):
        if time.monotonic() > deadline:
            raise Anomaly(f"the host did not answer the key {combo} within {limit} s")
        time.sleep(0.2)
    log(f"key pressed by the host: {combo}")


def host_text(words, limit=90):
    """The same for text: the host types the characters (a-z, space)."""
    global KEYSEQ
    KEYSEQ += 1
    name = f"text-{words}-{KEYSEQ}"
    open(os.path.join(OUT, "signal-" + name), "w").close()
    deadline = time.monotonic() + limit
    while not os.path.exists(os.path.join(OUT, "ack-" + name)):
        if time.monotonic() > deadline:
            raise Anomaly(f"the host did not answer the text {words} within {limit} s")
        time.sleep(0.2)
    log(f"text typed by the host: {words}")


def start_orca():
    """Orca with its debug output in a file (the transcript is the lines
    SPEECH OUTPUT of that log)."""
    global orca_process
    if os.path.exists(ORCA_DEBUG):
        os.unlink(ORCA_DEBUG)
    version = subprocess.run(["orca", "--version"], capture_output=True, text=True)
    log(f"orca --version: {version.stdout.strip()} {version.stderr.strip()[:200]}")
    err = open(os.path.join(OUT, "orca.err"), "w")
    # Orca writes its debug file with a large buffer when the file is a plain
    # file (the lines come at the end of the run); a terminal is written line by
    # line. So the debug file is a pseudo terminal, and a thread copies what
    # comes out of it to ORCA_DEBUG at once.
    master, slave = pty.openpty()
    path = os.ttyname(slave)
    log(f"the debug file of Orca is the terminal {path}")

    def copy():
        with open(ORCA_DEBUG, "wb") as out:
            while True:
                try:
                    data = os.read(master, 65536)
                except OSError:
                    return
                if not data:
                    return
                out.write(data.replace(b"\r\n", b"\n"))
                out.flush()

    threading.Thread(target=copy, daemon=True).start()
    orca_process = subprocess.Popen(["orca", "--debug", "--debug-file", path], stdout=err, stderr=err)
    log(f"started orca, process {orca_process.pid}")
    try:
        until("the log of Orca has speech output", lambda: len(speech_lines(0)) > 0, limit=90)
    except Anomaly:
        # what Orca did: the first and last lines of its log, and whether it runs
        lines = debug_text()
        log(f"orca runs: {orca_process.poll() is None}; its log has {len(lines)} lines")
        with open(os.path.join(OUT, "orca-log-excerpt.txt"), "w") as f:
            f.write("\n".join(lines[:60] + ["..."] + lines[-60:]) + "\n")
        help_text = subprocess.run(["orca", "--help"], capture_output=True, text=True).stdout
        log("orca --help (debug options): " + " | ".join(l.strip() for l in help_text.splitlines() if "debug" in l.lower()))
        raise
    time.sleep(5)


def stop_orca():
    if orca_process and orca_process.poll() is None:
        orca_process.terminate()
        try:
            orca_process.wait(10)
        except subprocess.TimeoutExpired:
            orca_process.kill()
    log(f"orca ended with status {orca_process.returncode if orca_process else None}")


def debug_text():
    try:
        with open(ORCA_DEBUG, errors="replace") as f:
            return f.read().splitlines()
    except OSError:
        return []


# The text only: Orca writes the voice after the text, and a long line was
# read to its first part only once (the correction of row A-3, 2026-12-22).
SPEECH = re.compile(r"""SPEECH OUTPUT: (['"])(.*?)\1(?: \{.*)?\s*$""")


def speech_lines(since):
    """The speech of Orca after line SINCE of its log: the text of each line
    SPEECH OUTPUT."""
    lines = debug_text()
    result = []
    for line in lines[since:]:
        if "SPEECH OUTPUT" in line:
            m = SPEECH.search(line)
            result.append(m.group(2) if m else line)
    return result


def orca(outdir, program, env):
    """Rows A-2 to A-4, exploratory form: Orca runs, the program starts, the
    host presses Tab (and Shift+Tab) and the transcript of each step is logged."""
    start_orca()
    app, window, data = start(outdir, program, env)
    time.sleep(6)
    mark = len(debug_text())
    log(f"speech after the start of the window: {speech_lines(0)[-6:]}")
    for number in range(1, 10):
        host_key("tab")
        time.sleep(3)
        said = speech_lines(mark)
        mark = len(debug_text())
        log(f"after Tab {number}: {said}")
    return 0


def focused_in(node):
    """The deepest element with the state focused, or None."""
    for child in node:
        if child is None:
            continue
        found = focused_in(child)
        if found is not None:
            return found
    return node if "focused" in states(node) else None


def described(node):
    if node is None:
        return "nothing"
    return f"{node.getRoleName()} {node.name!r}"


def step(label, key, mark, seconds=3):
    """One key of the keyboard of the rig; logs the focus and what Orca said."""
    host_key(key)
    time.sleep(seconds)
    log(f"{label}: focus on {described(focused_in(application()))}; Orca said {speech_lines(mark)}")
    return len(debug_text())


def a2(outdir, program, env):
    """Row A-2: the focus through every control by the keyboard, with Orca."""
    start_orca()
    app, window, data = start(outdir, program, env)
    time.sleep(8)
    log(f"at the start: focus on {described(focused_in(application()))}; Orca said {speech_lines(0)[-8:]}")
    mark = len(debug_text())
    for number in range(1, 8):
        mark = step(f"Tab {number}", "tab", mark)
    for number in range(1, 3):
        mark = step(f"Shift+Tab {number}", "shifttab", mark)
    return 0


def tab_to(name, mark, limit=8):
    """Tab until the element with the focus has this name."""
    for number in range(limit):
        node = focused_in(application())
        if node is not None and node.name == name:
            return mark
        mark = step(f"Tab to {name}", "tab", mark, 2)
    raise Anomaly(f"the focus did not reach {name!r}")


def a34(outdir, program, env):
    """Rows A-4 and A-3: the message of the status line after Save, and the
    message of the announce call after Clear, by the keyboard, with Orca."""
    start_orca()
    app, window, data = start(outdir, program, env)
    time.sleep(8)
    entry, save, clear, append, combo, status = controls(window)
    entry.queryEditableText().setTextContents(TEXT)
    until("the text field holds the text", lambda: text_of(entry) == TEXT)
    time.sleep(3)
    mark = len(debug_text())
    mark = tab_to("Save", mark)
    log(f"--- A-4: Space on Save; before: focus on {described(focused_in(application()))}")
    before = mark
    mark = step("A-4 Space on Save", "spc", mark, 6)
    message = f"Saved {len(TEXT.encode('utf-8'))} bytes to note-1.txt"
    log(f"summary: the message of Save {message!r} in the transcript: "
        f"{'YES' if any(message in s for s in speech_lines(before)) else 'NO'}")
    log(f"A-4: the status line reads {text_of(status)!r}")
    mark = tab_to("Clear", mark)
    log("--- A-3: Space on Clear")
    mark = step("A-3 Space on Clear", "spc", mark, 5)
    until("the dialog is in the tree", lambda: dialog_of(application()) is not None)
    for number in range(4):
        node = focused_in(application())
        if node is not None and node.name == "Clear" and dialog_of(application()) is not None:
            break
        mark = step("A-3 Tab in the dialog", "tab", mark, 2)
    before = mark
    mark = step("A-3 Space on Clear of the dialog", "spc", mark, 8)
    log(f"summary: the message of Clear 'The text was cleared' in the transcript: "
        f"{'YES' if any('The text was cleared' in s for s in speech_lines(before)) else 'NO'}")
    until("the dialog is gone", lambda: dialog_of(application()) is None)
    until("the text field is empty", lambda: text_of(entry) == "")
    log(f"A-3: the focus after the dialog is on {described(focused_in(application()))}; the status line reads {text_of(status)!r}")
    time.sleep(5)
    log(f"A-3: what Orca said later: {speech_lines(mark)}")
    return 0


# A listener of its own process, so that events arrive while the test waits.
LISTENER = r"""
import sys, time, pyatspi
out = open(sys.argv[1], "a", buffering=1)
def on(e):
    try:
        s = e.source
        app = s.getApplication()
        print(f"{time.time():.2f}\t{app.name if app else None}\t{e.type}\tsource={s.getRoleName()} {s.name!r} "
              f"detail1={e.detail1} any_data={str(e.any_data)[:60]!r}", file=out)
    except Exception as x:
        print(f"{time.time():.2f}\t?\t{e.type}\t(unreadable: {type(x).__name__})", file=out)
pyatspi.Registry.registerEventListener(on, "object:announcement", "object:text-changed", "object:property-change",
                                       "object:state-changed:showing", "object:children-changed", "window:create")
print("listening", file=out)
pyatspi.Registry.start()
"""

MEANS = (("label", "the label with the role of a status, its text changed"),
         ("medium", "the announce call, medium priority"),
         ("high", "the announce call, high priority"),
         ("alert", "a label with the role of an alert, its text changed"),
         ("notification", "a desktop notification of the application"))


def events_since(path, when):
    with open(path, errors="replace") as f:
        lines = [l.rstrip("\n").split("\t", 3) for l in f]
    seen, result = set(), []
    for parts in lines:
        if len(parts) == 4 and float(parts[0]) >= when:
            what = f"{parts[1]}: {parts[2]} {parts[3]}"
            if what not in seen and ("vt017" in parts[1] or "notify" in parts[1] or "announcement" in parts[2]):
                seen.add(what)
                result.append(what)
    return result


def a5(outdir, program, env):
    """Row A-5: each means of giving the message of "Save", with the focus on
    "Save" and unmoved: the events that a listener receives, and what Orca says."""
    log("settings of Orca: dconf below /org/gnome/orca/: " + repr(sh("dconf dump /org/gnome/orca/ 2>&1")) +
        "; files of the user: " + sh("ls ~/.local/share/orca 2>&1"))
    start_orca()
    events = os.path.join(outdir, "events.txt")
    listener = subprocess.Popen([sys.executable, "-c", LISTENER, events])
    until("the listener listens", lambda: os.path.exists(events) and "listening" in open(events).read())
    message = f"Saved {len(TEXT.encode('utf-8'))} bytes to note-1.txt"
    for word, what in MEANS:
        log(f"=== means {word}: {what}")
        app, window, data = start(os.path.join(outdir, word), program, dict(env, VT017_MEANS=word))
        time.sleep(8)
        entry, save, clear, append, combo, status = controls(window)
        if env.get("VT017_ONLY") == "none" and word == "label":
            for name, node in (("text field", entry), ("check box", append), ("button Save", save)):
                try:
                    log(f"grabFocus without confinement, {name}: returned {node.queryComponent().grabFocus()}")
                except Exception as error:
                    log(f"grabFocus without confinement, {name}: raised {type(error).__name__}: {str(error)[:80]}")
        entry.queryEditableText().setTextContents(TEXT)
        until("the text field holds the text", lambda: text_of(entry) == TEXT)
        time.sleep(3)
        mark = tab_to("Save", len(debug_text()))
        time.sleep(3)
        mark, when = len(debug_text()), time.time()
        host_key("spc")
        time.sleep(12)
        said = speech_lines(mark)
        path = os.path.join(data, "note-1.txt")
        check(os.path.exists(path) and open(path, "rb").read() == TEXT.encode("utf-8"), "the file was saved")
        log(f"focus after Save: {described(focused_in(application()))}")
        seen = events_since(events, when)
        for line in seen[:14]:
            log(f"event: {line}")
        log(f"Orca said: {said}")
        log(f"summary: means {word}: events {len(seen)}; the message spoken: {'YES' if any(message in s for s in said) else 'NO'}")
        stop()
        for line in messages(os.path.join(outdir, word), program)[:6]:
            log(f"message of the program: {line[:600]}")
        time.sleep(4)
    listener.kill()
    return 0


def convert(entry, label):
    """Type "nihongo", convert, commit: does the field hold the Japanese text?"""
    entry.queryEditableText().setTextContents("")
    time.sleep(1)
    host_text("nihongo")
    time.sleep(3)
    host_key("spc")
    time.sleep(3)
    host_key("ret")
    time.sleep(4)
    got = text_of(entry)
    log(f"{label}: the text field holds {got!r}")
    return got == KANJI


def alive(when):
    code = process.poll()
    log(f"the program {when}: " + ("runs" if code is None else f"ended with status {code}"))
    return code is None


def active_window():
    ident = sh("xprop -root _NET_ACTIVE_WINDOW | awk '{print $NF}'")
    if not re.fullmatch(r"0x0*[1-9a-fA-F][0-9a-fA-F]*", ident):
        # with the id 0, xwininfo(1) waits for a click on a window
        return f"none (_NET_ACTIVE_WINDOW reads {ident})"
    return sh(f"xwininfo -id {ident} 2>&1 | grep 'xwininfo:'")


def after_error(entry):
    """After the restart in the variant with the promise error: the processor
    time in one minute (a loop that tries again would show), and whether the
    window takes plain text from the keyboard."""
    first_time = cputime(process.pid)
    time.sleep(60)
    log(f"processor time of the program in 60 s after the restart: {cputime(process.pid) - first_time:.2f} s")
    entry.queryEditableText().setTextContents("")
    time.sleep(1)
    log(f"before typing: the focus is on {described(focused_in(application()))}; the active window: {active_window()}")
    host_text("abc")
    time.sleep(3)
    host_key("ret")
    time.sleep(3)
    log(f"typed 'abc' and Return: the text field holds {text_of(entry)!r}")


def core_file(text):
    """What a refusal by pledge(2) leaves: the core file, its mode and owner, and
    whether the text of the field can be read in it (one search)."""
    time.sleep(5)
    found = sh("find \"$HOME\" /tmp . -name vt017-proto.core 2>/dev/null | sort -u").split("\n")[0]
    if not found:
        log("core file: none")
        return
    log("core file: " + sh(f"ls -l '{found}'"))
    with open(found, "rb") as f:
        data = f.read()
    for label, needle in (("the whole test text (UTF-8)", text.encode("utf-8")), ("its ASCII beginning", b"Note from the test: ")):
        log(f"core file: {label} occurs {data.count(needle)} times in {len(data)} bytes")


def s7(outdir, program, env):
    """Row S-7: a service that starts, or starts again, after the second call."""
    global PREFIX
    kind = env.pop("VT017_SERVICE")
    error_variant = "error" in env.get("VT017_PROMISES2", "")
    if "VT017_IBUS_DIR" in env:
        os.environ["VT017_IBUS_DIR"] = env.pop("VT017_IBUS_DIR")
    trace = "/tmp/vt017-s7.k"
    PREFIX = ["ktrace", "-di", "-f", trace]
    if kind in ("ibus", "fcitx"):
        start_im(kind)
    app, window, data = start(outdir, program, env)
    time.sleep(10)
    entry = controls(window)[0]
    lives = alive("after the window and the second call")
    works = False
    if kind == "orca":
        start_orca()
        time.sleep(10)
        lives = alive("after Orca was started")
        if lives:
            mark = len(debug_text())
            mark = step("Tab", "tab", mark, 5)
            mark = step("Tab", "tab", mark, 5)
            said = [s for s in speech_lines(0)]
            log(f"all speech of Orca: {said[:20]}")
            works = any("Append to the file" in s for s in said) or any(s in ("File", "Save") for s in said)
            lives = alive("after two presses of Tab with Orca")
    else:
        daemon = "ibus-daemon" if kind == "ibus" else "fcitx5"
        if kind == "fcitx":
            host_key("ctrlspc")
            time.sleep(3)
        check(convert(entry, "before the restart"), "the input method works before the restart")
        entry.queryEditableText().setTextContents(TEXT)
        until("the text field holds the test text", lambda: text_of(entry) == TEXT)
        log(f"stop {daemon}: " + sh(f"pkill -x {daemon}; sleep 4; pgrep -x {daemon} || echo none"))
        lives = alive(f"after {daemon} was stopped")
        if kind == "ibus":
            log("start ibus-daemon again: " + sh(f"ibus-daemon -d -x -r {ibus_address_option()}; sleep 8; pgrep -x ibus-daemon; ibus engine anthy; sleep 2; ibus engine").replace("\n", " "))
        else:
            log("start fcitx5 again: " + sh("fcitx5 -d >/tmp/fcitx5-out.txt 2>&1; sleep 8; pgrep -x fcitx5; fcitx5-remote -n").replace("\n", " "))
        time.sleep(5)
        lives = alive(f"after {daemon} was started again")
        if lives and error_variant:
            after_error(entry)
            lives = alive("after the typing without a conversion")
        if lives:
            if kind == "fcitx" and sh("fcitx5-remote -n") != "anthy":
                host_key("ctrlspc")
                time.sleep(3)
                log("fcitx5-remote -n after Ctrl+Space: " + sh("fcitx5-remote -n"))
            works = convert(entry, "after the restart")
            lives = alive("after the input of the second conversion")
    if process.poll() is not None or error_variant:
        core_file(TEXT)
    log(f"summary: {kind}: the program lives: {'YES' if lives else 'NO'}; the service works for it afterwards: {'YES' if works else 'NO'}")
    said = messages(outdir, program)
    log(f"messages of the program: {len(said)} lines")
    for line in said[:8]:
        log(f"message of the program: {line[:400]}")
    if error_variant:
        kinds = {}
        for line in said:
            if "IBUS" in line or "ibus" in line:
                key = re.sub(r"\d+", "N", line)[:160]
                kinds[key] = kinds.get(key, 0) + 1
        for key, n in sorted(kinds.items(), key=lambda k: -k[1])[:8]:
            log(f"message of the client library, {n} times: {key}")
    stop()
    time.sleep(1)
    dump = subprocess.run(["kdump", "-f", trace], capture_output=True, text=True, errors="replace").stdout
    dump = re.sub(r"\\\n\s*", "", dump).splitlines()
    if error_variant:
        timed = subprocess.run(["kdump", "-T", "-f", trace], capture_output=True, text=True, errors="replace").stdout.splitlines()
        refused = [" ".join(l.split()) for l in timed if " PLDG " in l]
        kinds = {}
        for line in refused:
            what = line.split(" PLDG ", 1)[1].strip()
            stamp = line.split()[2]
            first_stamp, _, n = kinds.get(what, (stamp, stamp, 0))
            kinds[what] = (first_stamp, stamp, n + 1)
        log(f"ktrace: refusals by pledge(2): {len(refused)}")
        for what, (a, b, n) in sorted(kinds.items(), key=lambda k: -k[1][2]):
            log(f"ktrace: {n} times {what!r}, the first at {a}, the last at {b} (seconds of the guest)")
        log(f"ktrace: calls of kill(2): {sum(1 for l in timed if ' CALL  kill(' in l)}")
    for line in [" ".join(l.split())[:200] for l in dump if re.search(r"PLDG|PSIG.*SIGABRT", l)][:6]:
        log(f"ktrace: {line}")
    sockets = [" ".join(l.split())[:200] for l in dump if re.search(r"sockaddr.*AF_(UNIX|LOCAL)", l)]
    for line in sockets[-6:]:
        log(f"ktrace, the last sockets of the program: {line}")
    return 0


XSETTING = {}           # the values of the session before a row changed them


def xset(prop, value, kind="string"):
    """A setting of the Xfce profile: the channel xsettings of xfconf, which
    xfsettingsd passes to the toolkit."""
    if prop not in XSETTING:
        before = sh(f"xfconf-query -c xsettings -p {prop} 2>/dev/null")
        XSETTING[prop] = before
    done = sh(f"xfconf-query -c xsettings -p {prop} -n -t {kind} -s '{value}' 2>&1 || "
              f"xfconf-query -c xsettings -p {prop} -s '{value}' 2>&1")
    log(f"setting {prop}: before {XSETTING[prop]!r}, now {sh(f'xfconf-query -c xsettings -p {prop} 2>&1')!r} {done}")


def xrestore(prop, kind="string"):
    before = XSETTING.pop(prop, None)
    if before is None:
        return
    if before == "":
        sh(f"xfconf-query -c xsettings -p {prop} -r 2>&1")
    else:
        sh(f"xfconf-query -c xsettings -p {prop} -s '{before}' 2>&1")
    log(f"setting {prop} restored: {sh(f'xfconf-query -c xsettings -p {prop} 2>&1')!r}")


def rect(node, coords=None):
    e = node.queryComponent().getExtents(pyatspi.WINDOW_COORDS if coords is None else coords)
    return (e.x, e.y, e.width, e.height)


def layout(label, window):
    """The sizes and places of the window and of its controls and labels, as
    AT-SPI gives them; controls outside the window and on one another."""
    entry, save, clear, append, combo, status = controls(window)
    items = [("label Text", by_role_name(window, pyatspi.ROLE_LABEL, "Text")), ("text field", entry),
             ("label File", by_role_name(window, pyatspi.ROLE_LABEL, "File")), ("drop-down", combo),
             ("check box", append), ("Save", save), ("Clear", clear), ("status line", status)]
    w, h = rect(window)[2:]
    log(f"layout {label}: window {w} x {h} pixels; status line reads {text_of(status)!r}")
    places = [(name, rect(node)) for name, node in items if node is not None]
    log(f"layout {label}: " + "; ".join(f"{n} {r[2]}x{r[3]} at {r[0]},{r[1]}" for n, r in places))
    outside = [n for n, (x, y, cw, ch) in places if x < 0 or y < 0 or x + cw > w or y + ch > h]
    over = []
    for i, (n, (x, y, cw, ch)) in enumerate(places):
        for m, (x2, y2, cw2, ch2) in places[i + 1:]:
            if min(x + cw, x2 + cw2) > max(x, x2) and min(y + ch, y2 + ch2) > max(y, y2):
                over.append(f"{n} on {m}")
    log(f"summary: layout {label}: window {w} x {h}; {len(places)} of 8 read; outside the window: {outside or 'none'}; "
        f"overlapping: {over or 'none'}")
    on_display(label)
    return (w, h)


def on_display(label):
    """Where the window is on the display (xwininfo(1)), and how much of it is
    below the lower edge: AT-SPI gives places inside the window only."""
    def numbers(*arguments):
        out = subprocess.run(["xwininfo", *arguments], capture_output=True, text=True, timeout=30).stdout
        return {k: int(v) for k, v in re.findall(r"(Absolute upper-left X|Absolute upper-left Y|Width|Height):\s+(-?\d+)", out)}
    mine, root = numbers("-name", WINDOW), numbers("-root")
    y, h = mine["Absolute upper-left Y"], mine["Height"]
    log(f"summary: layout {label}: on the display of {root['Width']} x {root['Height']} the window is at "
        f"{mine['Absolute upper-left X']},{y}, {mine['Width']} x {h}; below the lower edge: {max(0, y + h - root['Height'])} pixels")


def look(outdir, program, env):
    """What the window shows on the display: after 30 s, and after input from the
    keyboard of the rig. The colours of the window's own picture (xwd(1)) are
    counted: a window with nothing drawn has one."""
    app, window, data = start(outdir, program, env)
    entry, save, clear, append, combo, status = controls(window)
    ident = re.search(r"Window id: (0x[0-9a-fA-F]+)",
                      subprocess.run(["xwininfo", "-name", WINDOW], capture_output=True, text=True, timeout=30).stdout).group(1)

    def colours(label):
        width, height, step, per_line, pixels = window_pixels(ident)
        seen = {pixels[r * per_line + c * step: r * per_line + c * step + step] for r in range(height) for c in range(width)}
        log(f"summary: {label}: the picture of the window ({width} x {height}) has {len(seen)} colours")

    time.sleep(30)
    colours("30 s after the start")
    host_capture("look-start")
    host_text("abc")
    time.sleep(2)
    for key in ("tab", "tab", "spc"):
        host_key(key)
        time.sleep(1)
    time.sleep(10)
    log(f"summary: after the keys: the text field holds {text_of(entry)!r}; the check box is checked: "
        f"{append.getState().contains(pyatspi.STATE_CHECKED)}")
    colours("after the keys")
    host_capture("look-after-keys")
    said = messages(outdir, program)
    log(f"summary: messages of the program: {len(said)} lines, of which {sum('Failed to attach to x11 shm' in l for l in said)} "
        "say 'Failed to attach to x11 shm'")
    for line in said:
        if "renderer" in line.lower():
            log(f"message of the program: {line[:200]}")
    stop()
    return 0


def inspect(outdir, label):
    """The means of level 2 (the build with the feature inspect) in the session,
    with the settings of the session: text cut off, overlap, targets, contrast."""
    program = os.environ["VT017_INSPECT"]
    data = os.path.join(outdir, "inspect-data")
    os.makedirs(data, exist_ok=True)
    done = subprocess.run([program, "inspect", "0", "420", "100"], capture_output=True, text=True, timeout=90,
                          env=dict(os.environ, XDG_DATA_HOME=data, GTK_A11Y="none", GSK_RENDERER="cairo"))
    log(f"--- level 2, {label}: status {done.returncode}")
    if done.returncode != 0:
        errors = [l for l in done.stderr.splitlines() if l.strip() and "Theme parser" not in l]
        first = next((i for i, l in enumerate(errors) if "panicked" in l), None)
        for line in (errors[first:first + 3] if first is not None else []) + errors[-3:]:
            log(f"  level2 {label}: error output: {line[:300]}")
    for line in done.stdout.splitlines():
        if not line.startswith("widget "):
            log(f"  level2 {label}: {line[:220]}")


def save_works(window, data, label):
    entry, save, clear, append, combo, status = controls(window)
    path = os.path.join(data, "note-1.txt")
    if os.path.exists(path):
        os.unlink(path)
    entry.queryEditableText().setTextContents(TEXT)
    until("the text field holds the text", lambda: text_of(entry) == TEXT)
    press(save, f"Save ({label})")
    until("the file holds the text", lambda: os.path.exists(path) and open(path, "rb").read() == TEXT.encode("utf-8"))


def v1(outdir, program, env):
    """Row V-1: a larger text size (200 %), before the start and while the
    program runs; two settings give it: the font of the interface, and the
    resolution."""
    inspect(outdir, "default")
    for word, prop, value, kind in (("font", "/Gtk/FontName", "Sans 24", "string"), ("dpi", "/Xft/DPI", "192", "int")):
        log(f"=== the setting {prop} = {value}, while the program runs")
        app, window, data = start(os.path.join(outdir, word + "-running"), program, env)
        time.sleep(6)
        first_size = layout(f"{word} default", window)
        host_capture(f"v1-{word}-default")
        xset(prop, value, kind)
        time.sleep(10)
        check(alive(f"after {prop} = {value}"), "the program runs after the change of the setting")
        second_size = layout(f"{word} changed while running", window)
        host_capture(f"v1-{word}-running")
        log(f"summary: {word}: the window changed while running: {'YES' if second_size != first_size else 'NO'} "
            f"({first_size} to {second_size})")
        save_works(window, data, "at the larger text")
        stop()
        log(f"=== the setting {prop} = {value}, before the start")
        app, window, data = start(os.path.join(outdir, word + "-start"), program, env)
        time.sleep(6)
        layout(f"{word} set before the start", window)
        host_capture(f"v1-{word}-start")
        save_works(window, data, "at the larger text")
        stop()
        inspect(outdir, f"{prop} {value}")
        xrestore(prop)
        time.sleep(5)
    return 0


def focus_save():
    for _ in range(3):
        host_key("tab")
        time.sleep(1)
    log(f"the focus is on {described(focused_in(application()))}")


def v2(outdir, program, env):
    """Row V-2: the high contrast theme, while the program runs and before the
    start; the theme that GTK reads and the contrast values of level 2."""
    inspect(outdir, "theme of the session")
    app, window, data = start(os.path.join(outdir, "running"), program, env)
    time.sleep(6)
    host_capture("v2-default")
    first_picture = picture(outdir, window)
    focus_save()
    host_capture("v2-default-focus")
    xset("/Net/ThemeName", "HighContrast")
    time.sleep(10)
    check(alive("after the theme HighContrast"), "the program runs after the change of the theme")
    host_capture("v2-hc-running-focus")
    share = compare(first_picture, picture(outdir, window))
    log(f"summary: the picture of the window differs from the one of the session's theme in {share * 100:.1f} % of its pixels")
    layout("HighContrast changed while running", window)
    save_works(window, data, "high contrast")
    stop()
    app, window, data = start(os.path.join(outdir, "start"), program, env)
    time.sleep(6)
    host_capture("v2-hc-start")
    share = compare(first_picture, picture(outdir, window))
    log(f"summary: set before the start: the picture differs from the one of the session's theme in {share * 100:.1f} %")
    focus_save()
    host_capture("v2-hc-start-focus")
    layout("HighContrast set before the start", window)
    save_works(window, data, "high contrast")
    stop()
    inspect(outdir, "HighContrast")
    xrestore("/Net/ThemeName")
    return 0


def window_pixels(ident):
    """One picture of the window: (width, height, bytes per pixel, bytes per
    line, pixel data) of xwd(1)."""
    import struct
    data = subprocess.run(["xwd", "-id", ident, "-silent"], capture_output=True, check=True).stdout
    head = struct.unpack(">25I", data[:100])
    header_size, width, height, bpp, per_line, ncolors = head[0], head[4], head[5], head[11], head[12], head[19]
    return (width, height, bpp // 8, per_line, data[header_size + ncolors * 12:])


def crop(shot, area):
    width, height, step, per_line, pixels = shot
    x, y, w, h = area
    x0, y0, x1, y1 = max(x - 4, 0), max(y - 4, 0), min(x + w + 4, width), min(y + h + 4, height)
    return b"".join(pixels[row * per_line + x0 * step: row * per_line + x1 * step] for row in range(y0, y1))


def transition(label, ident, area, key):
    """Pictures of one control as fast as xwd gives them, from before a key of
    the keyboard of the rig until 2 s after it; the pictures that are neither the
    first nor the last one are the frames of an animation."""
    stop_flag = threading.Event()
    frames = []

    def record():
        while not stop_flag.is_set():
            frames.append((time.monotonic(), crop(window_pixels(ident), area)))

    thread = threading.Thread(target=record, daemon=True)
    thread.start()
    time.sleep(1)
    host_key(key)
    time.sleep(2)
    stop_flag.set()
    thread.join(30)
    changes = [frames[0]]
    for when, pixels in frames[1:]:
        if pixels != changes[-1][1]:
            changes.append((when, pixels))
    first_shot, last_shot = frames[0][1], frames[-1][1]
    between = {p for _, p in changes if p != first_shot and p != last_shot}
    span = changes[-1][0] - changes[1][0] if len(changes) > 2 else 0.0
    rate = (len(frames) - 1) / (frames[-1][0] - frames[0][0])
    log(f"summary: {label}: {len(frames)} pictures ({rate:.0f} a second); before and after "
        f"{'differ' if first_shot != last_shot else 'are the same'}; pictures between the two: {len(between)} "
        f"(from the first change to the last {span * 1000:.0f} ms)")


def transitions(label, window):
    entry, save, clear, append, combo, status = controls(window)
    info = subprocess.run(["xwininfo", "-name", WINDOW], capture_output=True, text=True).stdout
    ident = re.search(r"Window id: (0x[0-9a-fA-F]+)", info).group(1)
    for _ in range(8):                  # to the drop-down, the control before the check box
        if focused_in(application()) is not None and focused_in(application()).name == "File":
            break
        host_key("tab")
        time.sleep(1)
    time.sleep(2)
    transition(f"{label}: focus to the check box", ident, rect(append), "tab")
    time.sleep(1)
    transition(f"{label}: Space checks the check box", ident, rect(append), "spc")
    time.sleep(1)
    transition(f"{label}: focus from the check box to Save", ident, rect(append), "tab")
    time.sleep(1)
    transition(f"{label}: Space presses Save", ident, rect(save), "spc")
    time.sleep(1)


def v3(outdir, program, env):
    """Row V-3: animations switched off, before the start and while the program
    runs; animations on are the control that shows that the means sees frames."""
    log("names of the setting in libgtk: " + sh("strings /usr/local/lib/libgtk-4.so.* | grep -i 'EnableAnimations' | sort -u").replace("\n", " "))
    inspect(outdir, "default")
    app, window, data = start(os.path.join(outdir, "running"), program, env)
    time.sleep(6)
    transitions("animations on", window)
    xset("/Gtk/EnableAnimations", "0", "int")
    time.sleep(8)
    check(alive("after animations were switched off"), "the program runs after the change of the setting")
    transitions("animations switched off while running", window)
    host_capture("v3-off-running")
    stop()
    app, window, data = start(os.path.join(outdir, "start"), program, env)
    time.sleep(6)
    transitions("animations off before the start", window)
    host_capture("v3-off-start")
    stop()
    inspect(outdir, "animations off")
    xrestore("/Gtk/EnableAnimations")
    return 0


def memory_reading(label):
    """The readings of VT-015 (top, vmstat, uvmexp, resident sizes added up),
    without the processes of this test."""
    rows = subprocess.run(["ps", "-axo", "pid=,ppid=,user=,rss="], capture_output=True, text=True).stdout.split("\n")
    mine = os.getpid()
    total = count = user_total = user_count = 0
    for row in rows:
        parts = row.split()
        if len(parts) != 4 or int(parts[0]) == mine or int(parts[1]) == mine:
            continue
        total, count = total + int(parts[3]), count + 1
        if parts[2] == "tester":
            user_total, user_count = user_total + int(parts[3]), user_count + 1
    top = sh("top -b -d1 2>/dev/null | grep -E '^Memory|^Swap'").replace("\n", " | ")
    avm = sh("vmstat 2>&1 | tail -n 1").split()
    log(f"memory {label}: top: {top}")
    log(f"memory {label}: vmstat avm {avm[2] if len(avm) > 3 else avm}; "
        + sh("sysctl vm.uvmexp 2>&1 | tr ' ' '\\n' | grep -E '^(npages|free|active|inactive|wired|swpginuse)=' | tr '\\n' ' '"))
    log(f"summary: memory {label}: resident sizes added up: {count} processes {total} kB; of tester: {user_count} processes {user_total} kB")


def m1(outdir, program, env):
    """Row M-1: the resident memory of the program and of the session with and
    without it. One first start in a run; three runs for each renderer."""
    time.sleep(60)
    memory_reading("without the program")
    time.sleep(10)
    memory_reading("without the program, 10 s later")
    data = os.path.join(outdir, "data")
    os.makedirs(data, exist_ok=True)
    err = open(os.path.join(outdir, "program.err"), "w")
    started = subprocess.Popen([program], env=dict(os.environ, XDG_DATA_HOME=data, **env), stdout=err, stderr=err)
    time.sleep(30)
    check(started.poll() is None, "the program runs 30 s after its start")
    one = sh(f"ps -o rss=,vsz= -p {started.pid}").split()
    log(f"summary: the program after 30 s: resident {one[0]} kB, virtual {one[1]} kB")
    memory_reading("with the program")
    time.sleep(10)
    memory_reading("with the program, 10 s later")
    log(f"the program after all readings: resident and virtual {sh(f'ps -o rss=,vsz= -p {started.pid}')} kB")
    started.terminate()
    started.wait(30)
    for line in messages(outdir, program):
        if "renderer" in line.lower():
            log(f"message of the program: {line[:200]}")
    return 0


HIRAGANA = "\u306b\u307b\u3093\u3054"
KANJI = "\u65e5\u672c\u8a9e"


def imrow(outdir, program, env):
    """Rows I-1 and I-2: hiragana and kanji entered with the keyboard of the
    rig into the confined program, read through AT-SPI and from the saved file."""
    kind = env.get("VT017_IM")
    start_im(kind)
    log(f"the input method {kind}; GTK_IM_MODULE={env.get('GTK_IM_MODULE')} XMODIFIERS={env.get('XMODIFIERS')}")
    log("versions: " + sh("pkg_info -e 'ibus-*' 'ibus-anthy-*' 'ibus-gtk4-*' 'fcitx-*' 'fcitx-anthy-*' 'fcitx-gtk-*' 'gtk+4-*' 2>&1").replace("\n", " "))
    app, window, data = start(outdir, program, env)
    time.sleep(4)
    entry, save, clear, append, combo, status = controls(window)
    if kind == "fcitx":
        host_key("ctrlspc")
        time.sleep(3)
        log("fcitx5-remote -n after Ctrl+Space: " + sh("fcitx5-remote -n"))
    path = os.path.join(data, "note-1.txt")
    for label, keys, want in (("hiragana", ("ret",), HIRAGANA), ("kanji", ("spc", "ret"), KANJI)):
        host_text("nihongo")
        time.sleep(3)
        host_capture(f"{label}-preedit")
        for n, key in enumerate(keys):
            host_key(key)
            time.sleep(3)
        host_capture(f"{label}-committed")
        until(f"the text field holds the {label}", lambda: text_of(entry) == want, limit=20)
        log(f"{label}: the text field holds {text_of(entry)!r} (read through AT-SPI)")
        press(save, "Save")
        until(f"the file holds the {label}", lambda: os.path.exists(path) and open(path, "rb").read() == want.encode("utf-8"))
        log(f"{label}: the file note-1.txt holds {open(path, 'rb').read()!r}")
        entry.queryEditableText().setTextContents("")
        until("the text field is empty", lambda: text_of(entry) == "")
        time.sleep(2)
    # the candidate window, for a person to judge (captures)
    entry.queryComponent()
    host_text("nihongo")
    time.sleep(2)
    host_key("spc")
    time.sleep(2)
    host_key("spc")
    time.sleep(3)
    host_capture("candidates")
    for key in ("esc", "esc", "esc"):
        host_key(key)
        time.sleep(1)
    for line in messages(outdir, program):
        log(f"message of the program: {line[:200]}")
    return 0


def host_capture(name, limit=60):
    """Ask the host for a capture of the display (a file of the run in the
    work area; it is looked at by a person and is not in the results)."""
    signal_name = f"capture-{name}"
    open(os.path.join(OUT, "signal-" + signal_name), "w").close()
    deadline = time.monotonic() + limit
    while not os.path.exists(os.path.join(OUT, "ack-" + signal_name)):
        if time.monotonic() > deadline:
            raise Anomaly(f"the host did not answer the capture {name} within {limit} s")
        time.sleep(0.2)
    log(f"capture of the display: {name}")


FCITX_PROFILE = """[Groups/0]
Name=Default
Default Layout=us
DefaultIM=anthy

[Groups/0/Items/0]
Name=keyboard-us
Layout=

[Groups/0/Items/1]
Name=anthy
Layout=

[GroupOrder]
0=Default
"""


def sh(command, limit=30):
    done = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=limit)
    return (done.stdout + done.stderr).strip()


def ibus_address_option():
    """The trial of row S-7 with a fixed directory for the socket of IBus: the
    option of the daemon, else nothing (the daemon chooses a name below /tmp)."""
    directory = os.environ.get("VT017_IBUS_DIR")
    if not directory:
        return ""
    os.makedirs(directory, mode=0o700, exist_ok=True)
    return f"--address=unix:dir={directory}"


def start_im(kind):
    """The input method of the run. The session starts fcitx5 by itself (an entry
    of the autostart); the run stops what it does not use and starts the one that
    it uses, with the engine anthy (Japanese)."""
    if kind == "ibus":
        log("stop fcitx5: " + sh("pkill -x fcitx5; sleep 2; pgrep -x fcitx5 || echo none"))
        log("input mode of anthy (0: hiragana): " + sh("gsettings set org.freedesktop.ibus.engine.anthy.common input-mode 0; gsettings get org.freedesktop.ibus.engine.anthy.common input-mode"))
        log("ibus-daemon: " + sh(f"ibus-daemon -d -x -r {ibus_address_option()}; sleep 8; pgrep -x ibus-daemon || echo none"))
        until("ibus answers", lambda: sh("ibus engine").strip() != "", limit=40)
        log("ibus engine anthy: " + sh("ibus engine anthy; sleep 3; ibus engine"))
    elif kind == "fcitx":
        log("stop ibus: " + sh("pkill -x ibus-daemon; pkill -f ibus-; sleep 1; pgrep -x ibus-daemon || echo none"))
        log("stop fcitx5: " + sh("pkill -x fcitx5; sleep 3; pgrep -x fcitx5 || echo none"))
        os.makedirs(os.path.expanduser("~/.config/fcitx5"), exist_ok=True)
        with open(os.path.expanduser("~/.config/fcitx5/profile"), "w") as f:
            f.write(FCITX_PROFILE)
        log("fcitx5 -d: " + sh("fcitx5 -d >/tmp/fcitx5-out.txt 2>&1; sleep 8; pgrep -x fcitx5 || echo none"))
        log("fcitx5 output: " + sh("tail -n 12 /tmp/fcitx5-out.txt | cut -c1-200").replace("\n", " | "))
        log("fcitx5-remote: " + sh("fcitx5-remote; echo; fcitx5-remote -n; echo; fcitx5-remote --help 2>&1 | head -n 12").replace("\n", " | "))
        log("fcitx5-remote -s anthy: " + sh("fcitx5-remote -s anthy; sleep 2; fcitx5-remote -n"))
    else:
        raise Anomaly(f"no input method {kind}")


def stop_im():
    sh("pkill -x ibus-daemon; pkill -x fcitx5; pkill -f ibus-engine; pkill -f ibus-ui; true")


def im(outdir, program, env):
    """Rows I-1 and I-2, exploratory form: the host types romaji with the
    keyboard of the rig; the entry should hold Japanese text after the conversion."""
    global PREFIX
    kind = env.get("VT017_IM")
    start_im(kind)
    if env.get("VT017_TRACE"):
        PREFIX = ["ktrace", "-di", "-f", "/tmp/vt017-im.k"]
    app, window, data = start(outdir, program, env)
    entry = controls(window)[0]
    time.sleep(4)
    if kind == "fcitx":
        # fcitx5 starts with the keyboard (us); the user switches to the engine
        host_key("ctrlspc")
        time.sleep(3)
        log("fcitx5-remote -n after Ctrl+Space: " + sh("fcitx5-remote -n"))
    host_capture("im-start")
    log(f"the entry holds {text_of(entry)!r} before the input")
    host_text("nihongo")
    time.sleep(3)
    host_capture("im-typed")
    log(f"the entry holds {text_of(entry)!r} after typing nihongo")
    host_key("spc")
    time.sleep(3)
    host_capture("im-converted")
    log(f"the entry holds {text_of(entry)!r} after the space")
    host_key("ret")
    time.sleep(3)
    host_capture("im-committed")
    log(f"the entry holds {text_of(entry)!r} after the return")
    if env.get("VT017_TRACE"):
        stop()
        time.sleep(1)
        dump = subprocess.run(["kdump", "-f", "/tmp/vt017-im.k"], capture_output=True, text=True).stdout
        dump = re.sub(r"\\\n\s*", "", dump).splitlines()
        wanted = [" ".join(l.split())[:200] for l in dump
                  if re.search(r'NAMI.*(immodules|libim-|ibus|fcitx|im-)|connect|sockaddr|AF_UNIX|kill', l)]
        log("the address file of ibus: " + sh("cat ~/.config/ibus/bus/* 2>&1 | head -c 600").replace("\n", " | "))
        log(f"ktrace lines about the input method ({len(wanted)}):")
        for line in wanted[:80]:
            log("  " + line)
    return 0


CAPTURE_TAG = ""        # a capture of the display after the Japanese text, with this name (the cost trials)
SCENE = ""              # the scene of a search or a row: "", orca, ibus, fcitx
ORCA_MARK = 0
LATER_WAIT = 0          # seconds that operate waits after the window (the second pledge)


def scene_env(scene):
    """The environment that the program gets in a scene."""
    if scene in ("ibus", "fcitx"):
        return {"GTK_IM_MODULE": scene, "XMODIFIERS": f"@im={scene}", "XDG_CONFIG_HOME": os.path.expanduser("~/.config")}
    return {}


def scene_prepare(scene):
    """Start what the scene needs, once: Orca, or an input method."""
    global SCENE
    SCENE = scene
    if scene == "hc":
        # the theme of GTK that the session gives is "HighContrast", the setting of
        # Xfce (the channel xsettings of xfconf); xfsettingsd passes it to the toolkit
        before = sh("xfconf-query -c xsettings -p /Net/ThemeName 2>&1").strip()
        log(f"the theme of the session before: {before}")
        THEME_BEFORE.append(before)
        log(sh("xfconf-query -c xsettings -p /Net/ThemeName -s HighContrast 2>&1; sleep 3; xfconf-query -c xsettings -p /Net/ThemeName 2>&1").strip())
    elif scene == "orca":
        start_orca()
    elif scene in ("ibus", "fcitx"):
        start_im(scene)
        log("DBUS_SESSION_BUS_ADDRESS of the test: " + repr(os.environ.get("DBUS_SESSION_BUS_ADDRESS")))
        log("XDG_CONFIG_HOME of the test: " + repr(os.environ.get("XDG_CONFIG_HOME")))
        log("the files of ibus: " + sh("cd ~/.config/ibus/bus 2>&1 && for f in *; do echo \"$f:\"; cat \"$f\"; done").replace("\n", " | "))


THEME_BEFORE = []


def scene_stop():
    stop_orca()
    stop_im()
    if THEME_BEFORE:
        log(sh(f"xfconf-query -c xsettings -p /Net/ThemeName -s '{THEME_BEFORE.pop()}' 2>&1; sleep 2; xfconf-query -c xsettings -p /Net/ThemeName 2>&1").strip())


def scene_check(entry):
    """In operate, after the first assertions: what the scene adds to the
    criterion. Orca: it spoke the title of the window. An input method: the
    keyboard of the rig types "nihongo", converts it, and the text field holds
    the Japanese text (read through AT-SPI); the field is emptied again."""
    if SCENE == "orca":
        until("Orca spoke the title of the window",
              lambda: any("VT-017 prototype" in line for line in speech_lines(ORCA_MARK)), limit=30)
        log(f"speech of Orca at the start: {speech_lines(ORCA_MARK)[:6]}")
    elif SCENE in ("ibus", "fcitx"):
        if SCENE == "fcitx":
            host_key("ctrlspc")
            time.sleep(2)
        host_text("nihongo")
        time.sleep(2)
        host_key("spc")
        time.sleep(2)
        host_key("ret")
        until("the text field holds the Japanese text", lambda: text_of(entry) == "\u65e5\u672c\u8a9e", limit=20)
        if PICTURE:
            if CAPTURE_TAG:
                host_capture("ja-" + CAPTURE_TAG + "-a")
            judge_im_picture(OUT, entry)
            if CAPTURE_TAG:
                host_capture("ja-" + CAPTURE_TAG + "-b")
        entry.queryEditableText().setTextContents("")
        until("the text field is empty again", lambda: text_of(entry) == "")


def main():
    global log_file, OUT
    if len(sys.argv) < 4 or sys.argv[1] not in ("explore", "tree", "operate", "rest", "orca", "im", "a2", "a34", "imrow", "a5", "s7", "v1", "v2", "v3", "m1", "look"):
        print(__doc__, file=sys.stderr)
        return 2
    mode, outdir, program = sys.argv[1:4]
    env = dict(a.split("=", 1) for a in sys.argv[4:])
    for key in ("VT017_PROMISES", "VT017_PROMISES2"):
        if key in env:
            env[key] = env[key].replace(",", " ")      # a word of the parameters has no blank
    os.makedirs(outdir, exist_ok=True)
    OUT = outdir
    log_file = open(os.path.join(outdir, f"{mode}.log"), "w")
    signal.alarm({"rest": 1300, "a5": 900, "s7": 900, "v1": 900, "v2": 900, "v3": 900}.get(mode, HARD_LIMIT))
    status = 0
    try:
        status = {"explore": explore, "tree": tree, "operate": operate, "rest": rest, "orca": orca, "im": im, "a2": a2, "a34": a34, "imrow": imrow, "a5": a5, "s7": s7, "v1": v1, "v2": v2, "v3": v3, "m1": m1, "look": look}[mode](outdir, program, env)
    except Anomaly as error:
        log(f"STOP at the first anomaly: {error}")
        status = 1
    except Exception as error:
        log(f"the test failed: {type(error).__name__}: {error}")
        status = 3
    finally:
        try:
            stop()
            stop_orca()
            stop_im()
        except Exception:
            pass
    with open(os.path.join(outdir, "test-status"), "w") as f:
        f.write(f"{status}\n")
    return status


if __name__ == "__main__":
    sys.exit(main())
