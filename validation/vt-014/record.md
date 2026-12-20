# VT-014 Login class and resource limits

| Item | Value |
|---|---|
| Task | VT-014 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3) |
| RFC and Handoff | [RFC 003](../../rfcs/accepted/003-desktop-session-toolkit-and-privilege.md), sections 5.2, 5.5, 5.6, 5.7, and 7; [H-003-04](../../rfcs/handoffs/003-desktop-session-toolkit-and-privilege/H-003-04-login-class-and-limits.md) |
| Date | 2026-12-19 to 2026-12-20. The clock of the guest reads UTC. |
| Baseline release | OpenBSD 8.0, amd64, as released. No patch is applied. `/etc/login.conf` of the guest is the file of the release in every run (section 3). |
| Carried out by | The developer role |
| State | Parts 1 and 2: the guest, the content and the statement of the workload, the rows C-1 to C-5, W-1, W-2, W-3, K-1, and the proposal for the class (sections 4 to 6 and 9 to 13). The rows W-4 and W-5 follow in Part 3. |
| Result | C-1 to C-5 are Shown: a class file in `/etc/login.conf.d` governs the limits of a session that `xenodm(1)` starts, of the fallback session, of a program that a start entry of the session runs, and of a sign-in on the text console, and the class takes its authentication styles and password hashing from `default`. Section 7 holds two findings that the rows do not ask for. W-1 to W-3 and K-1 are Shown: the workload runs to its end with `default` and with `staff` without reaching a limit; the highest readings (a Firefox process with 487,388 to 499,240 kB of data size, 48 processes, a highest descriptor number of 97 to 100) are a third of the limits of `default` at most, and the kernel counters are at most 16 % of their bounds. The proposal for the class is in section 12; W-4 and W-5 follow. |

## 1. Question

The entry of VT-014 in the backlog (KOS-PMG-04) reads as follows; it is copied.

> The limits with which the default browser and the office suite operate under the reference workload, and confirmation that a class supplied in `/etc/login.conf.d/` applies to sessions started by the display manager.

H-003-04 turns it into the rows of its WP-3: C-1 to C-5 for the confirmation, W-1 to W-5 and K-1 for the limits. The class is the class `kulea` of ADR-0028, section 6, rule 6.

## 2. Result

The words of a result are those of RFC 003, section 5.2: Shown, Shown not to hold, Not observable in the rig, Not determined.

### 2.1 Coverage of WP-3

| Row | Result | In short |
|---|---|---|
| C-1 class file in `/etc/login.conf.d/kulea`, `/etc/login.conf` unchanged, governs a session that `xenodm(1)` starts | Shown | A process of the session reads the values of the file (section 6.1). `/etc/login.conf` has the same SHA-256 before and after |
| C-2 the same in the fallback session, and in a program that a start entry of the session runs | Shown | Section 6.2 |
| C-3 a class of the same name in `/etc/login.conf` | Shown | The file in `/etc/login.conf.d` decides (section 6.3) |
| C-4 the class takes authentication styles and password hashing from `default` | Shown | Sign-in, unlock of the screen locker, and `passwd(1)` work; the hash has the scheme and cost `$2b$11$` under `kulea` and under `default` (section 6.4) |
| C-5 the same class governs a sign-in on the text console | Shown | Section 6.5 |
| W-1 workload with `default` | Shown (one run) | The workload ran to its end; no limit was reached; the highest data size of one process was 32 % of the limit; the user was shown nothing (section 9) |
| W-2 workload with `staff` | Shown (one run) | The same (section 9) |
| W-3 peaks with a non-limiting class | Shown (three runs) | Data size 487,388 to 499,240 kB (Firefox), stack 148 to 152 kB, processes 48, highest descriptor number 97 to 100 (Firefox); the memory, swap, and `/tmp` readings are in section 10.3 |
| K-1 peaks of the kernel counters | Shown (three runs) | 1,027 of 7,030 files, 114 of 1,310 processes, 407 to 415 of 2,620 threads (section 11) |
| W-4 the proposed values in three runs | Not yet run | Part 3 |
| W-5 one limit just below the peak | Not yet run | Part 3 |

## 3. Method

The six rules of the design of H-003-04, section 6, as they were carried out.

1. `/etc/login.conf` is never changed. Its SHA-256 is written at the start and at the end of each run: `4c3eaa337cf032facabf9fc40c0109a2e472cee880e8e1e1d9fd27555b4e6336` in every run of the rows C-1, C-2, C-4, and C-5 and in the runs of the stage `packages` and of the workload. The only exception is row C-3, in the snapshot of its run: the file has `10871b85ad71c84606488a494fc9a7ad255fb4da758b5da190f7f1f94b6dae96` there, after the class of the same name was appended.
2. The class `kulea` of the rows C (`classes/kulea`) has values that neither `default` nor `staff` has: data size 1111M and 1222M, processes 111 and 222, open files 333 and 444, stack 5M, umask 027. `default` has data size 1536M, processes 128 and 256, open files 512 and 1024, stack 4M, umask 022 (the file `etc/etc.amd64/login.conf` of the release). They are test values and no proposal.
3. A limit is read where it acts: in a process of the session, by `ulimit(1)` of its shell (the current and the upper value), not from the class file and not from the password file (`limits.sh`). The password file names the class only (`userinfo(8)`), which the job prints before each run.
4. The class file is a file of the task (committed). The job installs it in `/etc/login.conf.d` of the snapshot of the run, compares its SHA-256 with the committed one, and changes the class of the account `tester` with `usermod -L kulea tester`. The class of the account was `staff` before, as the installer makes it.
5. and 6. The measurement rules of W-3 and W-4 and the rows of WP-3 as the Handoff names them: sections 9 to 12.

The guest of every run is `vt014-g` (section 4). A run starts from its recorded disk state with the option `snapshot`, so that the disk is never written; the disk state is compared before and after the run, and a difference stops the series. Every run goes through the heat guard of VT-027, at the lowest priority, one guest at a time.

## 4. WP-1 The guest and the packages

`vt014-g` is a copy of the recorded state of `vt015-d` (the guest with the prototype Xfce profile, the default service set, `messagebus(8)` and `apmd(8)` on), made by `20-guest.py --make`; `vt015-d` is not written. The stage `packages` runs `pkg_add -v -I libreoffice` as root in the guest. `/etc/installurl` names the local copy of the mirror; the guest verifies every package by its signature, as on a user system. All packages were in the local copy: the stage asked for no package file. The stage added 19 packages (`evidence/packages-job.txt`, `evidence/packages-sizes.txt`), 290,141,739 bytes of package files, of which `libreoffice-26.8.0.3v0` is 257,828,040. The file system `/usr/local` of the guest grew from 2,432,444 to 3,260,366 kB used (`evidence/packages-job.txt`). The office suite is a candidate; no selection follows from this task.

The stage `content` retrieves `content.tar` from the service of the rig, compares its SHA-256 (`0f2217f0…c985`, the manifest `evidence/content-manifest.txt`) with the manifest, and unpacks it in the home directory of `tester` (`evidence/content-job.txt`). The recorded disk states are in `evidence/guest-states.txt`: after the copy, after the stage `packages`, and after the stage `content`. Every row runs from the last.

## 5. WP-2 The reference workload

Section 5.1 gives the content, section 5.2 the workload as it was run, and section 5.3 the readings.

### 5.1 The content

`10-content.py` makes every file from a fixed seed (14) and from nothing else; no file of the host and no network is used. A second run gives the same manifest (`10-content.py --check`). The files and the archive stay in the work area and are not committed; `evidence/content-manifest.txt` lists every file with its size and SHA-256, and for the two groups of many files (the 80 images, the 1,000 files of the folder) one digest of the lines `NAME SHA-256`. The generator is `ffmpeg` of the host for the video and the sound (the manifest names its version); a different encoder version gives other bytes of the same content, and the manifest then differs.

| Element | Made by the generator as |
|---|---|
| Four text pages | `text-1.html` to `text-4.html`, 40 paragraphs of 110 words each, with 20 JPEG images of 1280 by 720 pixels each (quality 85, a gradient, shapes, and noise; 80 images, 9.9 MB) |
| Two script pages | `script-1.html` and `script-2.html`: the script builds a table of 20,000 rows once and sorts an array of 1,000,000 numbers (`Float64Array`, from a fixed generator with another seed on each page) at the start and every 10 s |
| One video page | `video.html` with `video.webm`: VP9 and Opus, 1280 by 720, 25 frames a second, 20 s, in a loop; the page starts it on a click of the user |
| One PDF file | `document.pdf`: 100 pages of text (Helvetica), written by hand |
| One text document | `text-document.odt`: 100 pages (a page break before each of 100 headings), 31,000 words, 20 images of 16 by 9 cm (on the pages 2, 7, 12, … 97) |
| One spreadsheet | `spreadsheet.ods`: 20,000 rows below one row of headings and 20 columns; column T holds `=SUM(A:S of the row)`; one line chart of the first 200 rows of column T |
| One folder of 1,000 files | `folder/file-0001.txt` to `file-1000.txt`, 1,024 bytes each |
| One text file of 1 MB | `edit/large.txt`, 1,048,576 bytes |
| One sound file | `sound.ogg`: Opus in Ogg, 60 s, a sine tone, to be played in a loop |

**Difference from RFC 001, section 5.1, rule 7.** The rule allows POSIX shell and Python 3 with its standard library on the host. The generator uses three more programs of the host, because the standard library encodes none of the formats the Handoff asks for: `ffmpeg` (version n9.1) makes the video (VP9 and Opus) and the sound file (Opus in Ogg); the Python package Pillow (version 13.0.0) makes the JPEG images; and `soffice` of the host (LibreOffice 26.8.3.1) was used for the check below only, not for the content. The content is fixed by the manifest, which names the version of `ffmpeg`. Nothing was installed for this task.

The generator was checked on the host before the first run: the text document gives 100 pages, and the spreadsheet shows its data, the formula column, and the chart (`soffice --headless --convert-to`, with a temporary profile on the host; not committed).

The browser reads files below `~/Downloads`, `/tmp`, and `~/.mozilla` only (its `unveil(2)` rules, `www/firefox-esr/files/unveil.content` and `unveil.main` in the ports tree of the release), so the web files are in `~/Downloads/workload`; the other files are in `~/workload`. This is a place chosen for the files, and no rule of the confinement of the browser is changed.

### 5.2 The workload as it was run

The statement is complete for the runs of sections 9 and 10; where an element is not as the Handoff writes it, it is named here and in 5.4.

**The computer and the session.** The standard guest (4,096 MB, two processors, 1,360 by 768 pixels; `kern.maxfiles` 7,030, `kern.maxproc` 1,310, `kern.maxthread` 2,620, `evidence/w1-job.txt`) from the recorded disk state of section 4, started with the option `snapshot`. The account `tester` signs in at the sign-in screen of `xenodm(1)` into the default Xfce profile session of the prototype profile (VT-015) with its default service set. The programs: `firefox-esr-153.4.0`, `libreoffice-26.8.0.3v0` (Writer and Calc), `thunar-4.20.10`, `mousepad-0.7.0`, `mpv-0.41.0p1`, `xfce4-session-4.20.4`, and `xterm(1)` of the base system.

**The opening.** The test of the session (`t-workload.sh`, started through the launcher of the rig) opens the programs one after another and waits for each window (each wait has an end):

| Program | What it is given |
|---|---|
| Firefox ESR | One window with eight tabs, one `file://` address each: `text-1.html` to `text-4.html`, `script-1.html`, `script-2.html`, `video.html`, `document.pdf`; the profile directory `~/.mozilla/firefox/vt014` holds the preferences of `firefox-user.js` (5.4); the host starts the video with one click on its page |
| LibreOffice | `soffice --writer text-document.odt` and `soffice --calc spreadsheet.ods`; the second call is handed to the first `soffice.bin`, so there is one process of the suite with two windows |
| Thunar | The folder of 1,000 files |
| Mousepad | `large.txt` (1 MB) |
| `xterm` | One window with its shell |
| `mpv` | `--no-video --loop=inf` with `sound.ogg`; no window |

The audio device of the standard guest is a USB audio device; the rig does not record what it plays in these runs, so that the sound is not shown to arrive; the browser shows the symbol of a tab that plays sound, and `mpv` runs to the end of each run.

**The activity.** When all programs are open, the host performs one step every 30 s of the guest clock for 40 steps (20 minutes), in the cycle of four of the Handoff: (0) the next tab of the browser (Ctrl and Page Down) and five pages down; (1) one changed cell in the spreadsheet (the host types the number `100 + n` into the cell below the previous one, from `A2`); (2) five pages down in the text document; (3) a change of the folder in the file manager (up, then back). The host reaches a program by a click on its button in the window list of the panel and then presses keys. The clock is the clock of the guest: a pause of the heat guard lengthens the run and no period.

**The readings.** A root job reads every 30 s of the guest clock (`readings.sh`): for each process of `tester` the data size (`ps -o dsiz`, which shows the private writable memory that `RLIMIT_DATA` compares), the stack size of the main thread (`ssiz`), the resident size, the open files (the lines of `fstat -u` with a numeric descriptor), and the highest descriptor number (the open-files limit is compared with the number of a new descriptor); the number of processes and threads of the account; `kern.nfiles`, `kern.nprocs`, `kern.nthreads`; the line of memory and swap of `top(1)`; and the use of `/tmp`. `evidence/NAME-readings.txt` has one line for each moment (the first field is the moment, UTC, then the epoch), `evidence/NAME-procs.txt` has one line for each process and moment. `60-analyse.py` takes the peaks from them.

### 5.3 The runs

| Label | Class | What | Moments read | Evidence |
|---|---|---|---|---|
| `w1` | `default` | W-1 | 47 | `evidence/w1-*` |
| `w2` | `staff` | W-2 | 50 | `evidence/w2-*` |
| `w3-1`, `w3-2`, `w3-3` | `kulea-open` | W-3, K-1 | 50, 47, 46 | `evidence/w3-N-*` |

Calibration runs `w0c` and `w0f` (Part 1) opened the programs with `kulea-open` to find the positions of the buttons and to check the steps; they are not counted in W-3. Two runs of `w1` were cut off (one stopped by me, one by the end of a session of mine at 1,656 s) and deleted by name; the run in the table is the one that ran to its end, the first that did so. Nothing in the guest was changed for the readings; `readings.sh` runs as a root job of the guest at a low priority.

### 5.4 Elements that are not as the Handoff writes them

1. The web files are in `~/Downloads/workload` and the others in `~/workload` (section 5.1: the confinement of the browser).
2. `firefox-user.js` sets the preferences of the first start: no welcome page, no question for the default browser, no message of an update, no telemetry. It sets no preference of the confinement. A first start without them is what a new user has; the first-start pages were not part of the workload.
3. The first start of LibreOffice shows the dialog "Welcome to LibreOffice!" on the window of the text document, and the host closes it with the key Escape (`evidence/captures/NAME-welcome-before.png` and `-after.png`). The first-start dialog is part of the first start of the office suite only; it was not part of the workload either.
4. A key (Shift) every 30 s while the programs are opened, so that the screen saver does not blank the screen.
5. The Handoff's "one video page 1280 by 720 with sound in a loop": the page starts on a click, because the browser does not start a video with sound by itself.

## 6. Rows C: the class governs a session

Every run signs in as `tester` at the sign-in screen of `xenodm(1)` (the host types the account and the password; the captures of that screen carry the artwork of the system and stay in the work area), except where a row says otherwise. The values that a process read are in kilobytes for the data and the stack, as `ulimit(1)` prints them: 1,111M is 1,137,664 kB, 1,222M is 1,251,328 kB.

### 6.1 C-1 A session that `xenodm(1)` starts

The account `tester` had the class `staff` before the row: the installer of the release writes `staff` as the class of the first account it creates (`distrib/miniroot/install.sub`, the line that builds the entry of the password file), and the guest was installed that way. For ADR-0028 this means that the kulea Installer has to set the class; the installer of the release does not.

`evidence/c1-job.txt`, `evidence/c1-limits-session-test.txt`. The test is started by the launcher of the rig, an entry of the session start (an XDG autostart entry of `tester`), so that it is a process of the session; its chain of parents is `limits.sh`, `test.sh`, `launcher.sh`, `xfce4-session`, `xenodm`, `xenodm`. It read:

| Limit | Current | Upper | `default` of the release | `staff` of the release |
|---|---|---|---|---|
| data size | 1,137,664 kB | 1,251,328 kB | 1536M, 1536M | 1536M, infinity |
| stack size | 5,120 kB | 32,768 kB | 4M, no upper value in the class | as `default` |
| processes | 111 | 222 | 128, 256 | 256, 512 |
| open files | 333 | 444 | 512, 1024 | as `default` |
| umask | 027 | | 022 | as `default` |

The values are those of the file `classes/kulea` and no value of `default` or `staff`. `/etc/login.conf` has the same SHA-256 before and after the run. The upper value of the stack is 32,768 kB, not the 64M of the file: the kernel limit of the architecture is `MAXSSIZ`, 32 MiB (`sys/arch/amd64/include/vmparam.h` of the release), and a larger value in a class file is lowered to it.

### 6.2 C-2 The fallback session and a start entry

`evidence/c2-job.txt`. The sign-in with F1 after the password starts the fallback session (`/etc/kulea/xenodm/Xsession failsafe`: one `xterm`, no desktop process: `none: the fallback session`). The host typed `sh /home/tester/.rig/limits.sh` in its terminal; the shell read the same values as in C-1 (current 1,137,664 kB, 111, 333, 5,120; upper 1,251,328 kB, 222, 444, 32,768). The host then ended the terminal, and a normal sign-in followed with a start entry of the session (`~/.config/autostart/vt014-entry.desktop`, written by the job) that runs `limits.sh` and writes its output to a file: the process of the entry has the parents `sh -c`, `xfce4-session`, `xenodm` and read the same values.

### 6.3 C-3 A class of the same name in `/etc/login.conf`

`evidence/c3-job.txt`. The class `kulea` with other values (data size 2222M, processes 222 and 333, open files 555 and 666, stack 6M, umask 077; `classes/kulea-in-login-conf`) was appended to `/etc/login.conf` in the snapshot of the run: its SHA-256 changed from `4c3eaa33…6336` to `10871b85…ae96`, and `grep` finds one entry `kulea` in the file. The session read the values of the file in `/etc/login.conf.d` (1,137,664 kB, 111, 333, 5,120 kB, umask 027), none of the class in `/etc/login.conf`. This agrees with `login_getclass(3)` of the release (`lib/libc/gen/login_cap.c`): it passes `/etc/login.conf.d/CLASS` and then `/etc/login.conf` to `cgetent(3)`, which takes the first entry of that name.

### 6.4 C-4 Authentication styles and password hashing

`evidence/c4-job.txt`, `evidence/c4-auth.txt`, the captures `evidence/captures/c4-*`. The class file has `tc=default`. In the release `default` takes `auth=passwd,skey` from `auth-defaults` and has `localcipher=blowfish,a`.

- The sign-in at the sign-in screen works (every run of this section).
- The screen locker works: `xfce4-screensaver-command --lock` activates the lock (`The screensaver is active`), the host wakes it and types the password (the capture `c4-c4-locked.png` shows the lock dialog), and the state read after that is `The screensaver is inactive` (01:17:25 active, 01:17:42 inactive; `evidence/c4-auth.txt`). The locker asks the authentication styles of the class of the user (`auth_userokay(3)` in `files/ask-pass.c` of its port).
- The password set under the class: `passwd(1)` in a terminal of the session ends with `password updated successfully` (status 0), the hash has changed (the job compares a digest of the field, which it does not print), and its scheme and cost are `$2b$11$`. After `usermod -L default tester`, `passwd(1)` again: `$2b$11$`, changed. The account's hash before the first `passwd(1)`, set when the guest was installed, also has `$2b$11$`. No part of a hash is in the evidence.

### 6.5 C-5 The text console

`evidence/c5-job.txt`, the captures `evidence/captures/c5-console-*`. The host switched to the first console with Ctrl, Alt, and F1 while `xenodm(1)` shows its sign-in screen, and signed in as `tester` at the prompt of `login(1)`. The shell of the console read the values of the file (current 1,137,664 kB, 111, 333, 5,120 kB; upper 1,251,328 kB, 222, 444, 32,768 kB; umask 027). `login(1)` also set `KULEA_CLASS_FILE`, the variable that the class sets with `setenv` (section 7.1).

## 7. Findings outside the rows

### 7.1 The environment of a class does not reach the session of `xenodm(1)`

The class file sets `setenv=KULEA_CLASS_FILE=login.conf.d`. On the console `login(1)` sets it (C-5). In the sessions that `xenodm(1)` starts (C-1, C-2, C-3) the variable is not set: no process of `tester` has it (`evidence/c1-job.txt`, the list of the processes whose environment holds it: none of 29, while all 29 hold `USER`). The cause is in `xenodm/session.c` of the release. The environment of the session is the one that the display manager made for the user before (`vinfo->userEnviron`). After `setusercontext(3)` has set the variables of the class in the environment of the display manager's own process, `defaultEnv()` copies only the variables that the resource `exportList` names into the environment of the session (lines 337 to 348 and 462 to 472). The guest runs `xenodm(1)` with `/etc/kulea/xenodm/xenodm-config` of the prototype profile (`validation/vt-015/profile`), not with the file of the release; that file keeps the line of the release, `DisplayManager.exportList: XDG_RUNTIME_DIR`, so no other variable is copied. The limits and the umask are not affected, because they belong to the process and are inherited. A class `kulea` that sets limits only, as ADR-0028 says, is not affected. Proposed consequence (Part 3): the class carries limits only, and an environment for the session comes from the session start file of the profile. The profile owns its `xenodm-config`, so a longer `exportList` would be a second way; it was not tried.

### 7.2 The upper value of the stack

Section 6.1: a stack limit above 32 MiB in a class file is lowered by the kernel to 32 MiB.

## 8. Test data

The accounts of the guest are test data of the rig: `root` with `rig-root-password`, `tester` and `tester2` with `rig-user-password`. The rows C-4 set the password of `tester` to `rig-class-password-1` and `rig-class-password-2` in the snapshot of the run; the snapshot is discarded. No password hash is in the repository.

## 9. W-1 and W-2: the workload with `default` and with `staff`

`evidence/w1-*` (`default`), `evidence/w2-*` (`staff`); the peaks in `evidence/analysis-w1-w2-w3.txt`. One run of each; a single run shows no typical value (RFC 003, section 5.7), and the third column is a statement about that run.

| | `w1` (`default`) | `w2` (`staff`) |
|---|---|---|
| Limits read in the session (data kB, stack kB, processes, open files; upper values in brackets) | 1,572,864 (1,572,864); 4,096 (32,768); 128 (256); 512 (1,024) | 1,572,864 (134,217,728); 4,096 (32,768); 256 (512); 512 (1,024) |
| Runs to the end? | Yes: after the 40 steps `firefox-esr` (10 processes), `soffice.bin`, `thunar`, `mousepad`, `xterm`, and `mpv` still run | Yes, the same |
| Highest data size of one process | 501,628 kB, `firefox-esr` (22:42:56) | 490,528 kB, `firefox-esr` (23:26:15) |
| Highest main-thread stack | 148 kB | 152 kB |
| Highest number of processes of the account | 48 | 48 |
| Highest descriptor number of one process | 97 (`firefox-esr`) | 102 (`firefox-esr`) |
| Most open files of one process | 87 (`xfsettingsd`); 85 `firefox-esr` | 87 (`xfsettingsd`); 85 `firefox-esr` |
| `/etc/login.conf` SHA-256 before and after | `4c3eaa33…6336`, `4c3eaa33…6336` | the same |

**Which limit first.** None. The highest data size of one process was 32 % of the limit of `default`, the highest descriptor number 19 to 20 % of the limit for open files, and the number of processes 38 % (`default`) or 19 % (`staff`). In the thirty-odd minutes of each session no message of a limit (a failed allocation, a failed `fork`, "too many open files") is in the session log, the log of the system, or the output of the programs (`evidence/NAME-xsession-errors.txt`, `evidence/NAME-job.txt`).

**What the user is shown.** Nothing: no window, dialog, or notification of a limit; the captures at the steps 0, 20, and 39 show the programs at work (`evidence/captures/w1-activity-*.png`, `w2-activity-*.png`; the sign-in screen is not among them).

## 10. W-3: the peaks with a non-limiting class

Three runs with the class `kulea-open` (`classes/kulea-open`: every limit `infinity`). A process of the session read data size 134,217,728 kB, stack 32,768 kB, processes 1,310, and open files 7,030 (`evidence/w3-N-workload-record.txt`, the first line: the values that the kernel sets when the class asks for infinity; the same in the three runs). The method of 5.2, the same content and disk state, one run after the other; the range is that of the three runs. `/etc/login.conf` has `4c3eaa33…6336` before and after each.

### 10.1 Per class of resource

| Resource | `w3-1` | `w3-2` | `w3-3` | Range | The program that holds it |
|---|---|---|---|---|---|
| Data size of one process (kB) | 493,372 (00:10:42) | 499,240 (00:42:01) | 487,388 (01:19:29) | 487,388 to 499,240 | `firefox-esr`; of `soffice.bin` at most 259,112 to 261,040 |
| Stack of the main thread (kB) | 148 | 148 | 152 | 148 to 152 | `firefox-esr` |
| Processes of the account | 48 | 48 | 48 | 48 | all programs of the session; `firefox-esr` has 10 of them |
| Highest descriptor number of one process | 97 | 100 | 97 | 97 to 100 | `firefox-esr` (`soffice.bin` 31 to 32) |
| Most open files of one process | 87 | 87 | 87 | 87 | `xfsettingsd` (`firefox-esr` 85, `xfce4-panel` 82) |
| Open files of the account (sum) | 840 | 840 | 840 | 840 | |

Each value is the highest of the readings of a run, taken every 30 s: a peak that lasts less than 30 s may fall between two readings (10.4). The moment in the brackets is the reading (UTC) with the highest data size; for the other values the peak is reached at the opening of the programs and stays, so that no moment is given (`evidence/w3-N-procs.txt`). Which tab or document makes a data size of 480 MB or more is not determined: the readings name the program, not the kind of process.

### 10.2 The program of the office suite

`soffice.bin` of the office suite (Writer and Calc, 100 pages and 20,000 rows) holds 259,112 to 261,040 kB of data size and 403,712 to 405,140 kB resident, about half of the data size of the browser.

### 10.3 Memory, swap, and `/tmp` (for VT-004)

The standard guest has 4,096 MB of memory and 2,690 MB of swap. The readings are those that `top(1)` prints (`Real: active/total`) and that `swapctl` and `df` give.

| Reading | `w3-1` | `w3-2` | `w3-3` | Range |
|---|---|---|---|---|
| Memory active, highest (MB) | 1,798 | 1,781 | 1,786 | 1,781 to 1,798 |
| Memory in use in all ("tot"), highest (MB) | 3,576 | 3,539 | 3,548 | 3,539 to 3,576 |
| Free memory, lowest (MB) | 338 | 375 | 366 | 338 to 375 |
| Swap in use, highest (kB) | 0 | 0 | 0 | 0 |
| `/tmp` in use, highest (kB) | 7,834 | 7,858 | 7,822 | 7,822 to 7,858 |

The readings of `w1` and `w2` are within the same ranges (`evidence/analysis-w1-w2-w3.txt`). No minimum size of memory is proposed (Handoff, WP-3). The workload did not use swap.

### 10.4 Limits of the readings

The readings are taken every 30 s; a peak of shorter duration is not seen. The stack is that of the main thread of a process; the stacks of its other threads are not read. The values are those of one workload with one content (eight tabs, two documents); a user who opens more has higher values, and this task does not measure how much higher.

## 11. K-1: the kernel counters

The counters of the whole system, read at each moment of the three runs of W-3, and the bounds of the release that the guest reads (`kern.maxfiles` 7,030, `kern.maxproc` 1,310, `kern.maxthread` 2,620; in the standard guest with 4,096 MB of memory).

| Counter | `w3-1` | `w3-2` | `w3-3` | Range | Bound | Highest share |
|---|---|---|---|---|---|---|
| `kern.nfiles` | 1,027 | 1,027 | 1,027 | 1,027 | 7,030 | 14.6 % |
| `kern.nprocs` | 114 | 114 | 114 | 114 | 1,310 | 8.7 % |
| `kern.nthreads` | 410 | 407 | 410 | 407 to 410 | 2,620 | 15.6 % |

`w1` and `w2` read the same: 1,027, 114, and 408 and 415 (the highest of all five runs; 15.8 % of the bound). A bound that the workload nears would be a proposed consequence; none is near.

## 12. The proposal for the class `kulea` (the architecture role decides)

### 12.1 The rule

For each resource of the class, the soft value is **three times the highest reading of the three runs of W-3**, rounded up to a step, and **never below the value of `default`**; the upper value keeps the ratio of `default` between its upper and soft value. The steps are 256M for the data size and 32 for the processes and 64 for the open files. The stack gets no entry. The factor three is a decision and not a measurement: the three runs of W-3 differ by 2.4 % in the data size (487,388 to 499,240 kB), so the factor does not cover the run-to-run variation; it covers what the reference workload does not contain (more tabs, larger documents), which this task did not measure. `default` is the floor because a class of the same purpose must not give a session less than the base system gives it, and the workload gives no reason to.

### 12.2 The numbers and their distance

| Resource | Highest reading (W-3) | `default` (soft, upper) | `staff` (soft, upper) | Rule | Proposed (soft, upper) |
|---|---|---|---|---|---|
| Data size | 499,240 kB = 487.5 MiB (`firefox-esr`) | 1536M, 1536M (3.1 times the reading) | 1536M, unlimited | 3 × 487.5 = 1,463 MiB, up to 256M: 1536M; ratio 1:1 | 1536M, 1536M |
| Processes | 48 | 128, 256 (2.7 times) | 256, 512 (5.3 times) | 3 × 48 = 144, up to 32: 160; ratio 1:2 | 160, 320 |
| Open files | 100 (highest descriptor number, `firefox-esr`) | 512, 1024 (5.1 times) | 512, 1024 | 3 × 100 = 300, up to 64: 320, below `default`: 512; ratio 1:2 | 512, 1024 |
| Stack | 152 kB (`firefox-esr`) | 4M, kernel cap 32M (27 times) | as `default` | 3 × 152 kB is far below `default` | no entry (the value of `default`) |

The file is `classes/kulea-proposed` (committed; the class of the same content under the name `kulea` is the proposal). Of its three values two are those of `default` (data size and open files). That is the result of the measurement: the workload with `default` ran to its end (section 9), and its highest readings are a third of the limits at most. The proposal differs from `default` in the number of processes only: the factor three on the 48 processes of the workload gives 144, which is above the 128 of `default`, and the step gives 160.

W-4 runs the workload three times with this class and states whether any limit was reached (Part 3). W-5 sets one limit just below the peak (Part 3).

## 13. Limits of the result

1. One workload with one content and one length (20 minutes), as the Handoff fixes it; it is not what a user does in a working day. The values are lower bounds of what a heavier use needs.
2. The first-start pages of the browser and the first-start dialog of the office suite were not part of the workload (5.4).
3. Readings every 30 s (10.4); the stack of the main thread only.
4. The program is named, not the tab or the document that makes the peak.
5. The sound of the guest is not recorded (5.2).
6. The runs are of one guest build and of one state of the disk; the range of W-3 is the variation between runs of that state.

## 14. Files

`10-content.py` (generator), `20-guest.py` (guest and stages), `30-rows.py` with `job-class.sh`, `t-limits.sh`, `t-auth.sh`, `limits.sh` (rows C), `classes/` (the class files), `50-workload.py` with `job-workload.sh`, `t-workload.sh`, `readings.sh`, `firefox-user.js`, `window-buttons.json` (the workload), `60-analyse.py` (the peaks), `classes/` (the class files), `evidence/` (output of the runs; `40-evidence.py` copies it from the work area).
