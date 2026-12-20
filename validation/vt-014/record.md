# VT-014 Login class and resource limits

| Item | Value |
|---|---|
| Task | VT-014 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3) |
| RFC and Handoff | [RFC 003](../../rfcs/accepted/003-desktop-session-toolkit-and-privilege.md), sections 5.2, 5.5, 5.6, 5.7, and 7; [H-003-04](../../rfcs/handoffs/003-desktop-session-toolkit-and-privilege/H-003-04-login-class-and-limits.md) |
| Date | 2026-12-19 to 2026-12-20. The clock of the guest reads UTC. |
| Baseline release | OpenBSD 8.0, amd64, as released. No patch is applied. `/etc/login.conf` of the guest is the file of the release in every run (section 3). |
| Carried out by | The developer role |
| State | Complete (Parts 1 to 4): the guest, the content and the statement of the workload, the rows C-1 to C-5, W-1 to W-6, K-1, the proposal for the class, and the proposed consequences. Reviewed and accepted on 2026-12-21; the decisions are in section 19. |
| Result | C-1 to C-5 are Shown: a class file in `/etc/login.conf.d` governs the limits of a session that `xenodm(1)` starts, of the fallback session, of a program that a start entry of the session runs, and of a sign-in on the text console, and the class takes its authentication styles and password hashing from `default`. Section 7 holds two findings that the rows do not ask for. W-1 to W-3 and K-1 are Shown: the workload runs to its end with `default` and with `staff` without reaching a limit; the highest readings (a Firefox process with 487,388 to 499,240 kB of data size, 48 processes, a highest descriptor number of 97 to 100) are a third of the limits of `default` at most, and the kernel counters are at most 16 % of their bounds. The proposal for the class is in section 12 (processes 192 and 384 after W-6; data size and open files as `default`). W-4 and W-5 (sections 13 and 14): the workload with the proposed class ran to its end in three runs without reaching a limit; with a data size limit of 448M, just below the peak, the browser stopped (the user was shown "Video can't be played because the file is corrupt" and then no browser window and no message), and with an open-files limit of 96 the browser did not start (no window, no message). |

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
| W-6 the pages from several sites (8 and 16 sites, one run each) | Shown | The browser has one process more for each site (10 with local files, 17 to 19 with 8 sites, 25 to 27 with 16); the highest data size of one process does not grow with the sites (402,516 to 416,804 kB); the sum grows by 69 to 79 MB for each site (section 16) |
| W-4 the proposed values in three runs | Shown (three runs) | The workload ran to its end each time; the highest data size was 484,620 to 490,696 kB of 1,572,864, the highest descriptor number 101 to 118 of 512, the processes 48 of 160 (section 13) |
| W-5 one limit just below the peak | Shown (one run for each limit) | Data size 448M: the browser stopped; open files 96: the browser did not start; in both runs the other programs ran to the end and the user was shown no message that names a limit (section 14) |

## 3. Method

The six rules of the design of H-003-04, section 6, as they were carried out.

1. `/etc/login.conf` is never changed. Its SHA-256 is written at the start and at the end of each run: `4c3eaa337cf032facabf9fc40c0109a2e472cee880e8e1e1d9fd27555b4e6336` in every run of the rows C-1, C-2, C-4, and C-5 and in the runs of the stage `packages` and of the workload. The only exception is row C-3, in the snapshot of its run: the file has `10871b85ad71c84606488a494fc9a7ad255fb4da758b5da190f7f1f94b6dae96` there, after the class of the same name was appended.
2. The class `kulea` of the rows C (`classes/kulea`) has values that neither `default` nor `staff` has: data size 1111M and 1222M, processes 111 and 222, open files 333 and 444, stack 5M, umask 027. `default` has data size 1536M, processes 128 and 256, open files 512 and 1024, stack 4M, umask 022 (the file `etc/etc.amd64/login.conf` of the release). They are test values and no proposal.
3. A limit is read where it acts: in a process of the session, by `ulimit(1)` of its shell (the current and the upper value), not from the class file and not from the password file (`limits.sh`). The password file names the class only (`userinfo(8)`), which the job prints before each run.
4. The class file is a file of the task (committed). The job installs it in `/etc/login.conf.d` of the snapshot of the run, compares its SHA-256 with the committed one, and changes the class of the account `tester` with `usermod -L kulea tester`. The class of the account was `staff` before, as the installer makes it.
5. and 6. The measurement rules of W-3 and W-4 and the rows of WP-3 as the Handoff names them: sections 9 to 14.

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

The statement is complete for the runs of sections 9 to 14; where an element is not as the Handoff writes it, it is named here and in 5.4.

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
| `w4-1`, `w4-2`, `w4-3` | `kulea-proposed` | W-4 | 45, 45, 46 | `evidence/w4-N-*` |
| `w5-data` | `kulea-w5-data` | W-5 | 47 | `evidence/w5-data-*` |
| `w5-files` | `kulea-w5-files` | W-5 | 47 | `evidence/w5-files-*` |

Calibration runs `w0c` and `w0f` (Part 1) opened the programs with `kulea-open` to find the positions of the buttons and to check the steps; they are not counted in W-3. Runs that were cut off (two of `w1`, one of `w4-3`: one stopped by me, two by the end of a session of mine) were deleted by name and run again; the run in the table is the one that ran to its end, the first that did so. Nothing in the guest was changed for the readings; `readings.sh` runs as a root job of the guest at a low priority.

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

For each resource of the class, the soft value is **three times the highest reading of every run in which the limit of that resource did not bind**, rounded up to a step, and **never below the value of `default`**; the upper value keeps the ratio of `default` between its upper and soft value. The runs are those of W-1 to W-4 and W-6 for all resources, and `w5-data` (open files and processes) and `w5-files` (data size and processes) besides, where the limit of the resource was not the one that was lowered. The steps are 256M for the data size and 32 for the processes and 64 for the open files. The stack gets no entry. The factor three is a decision and not a measurement: the data size differs by 3.5 % over the runs (484,620 to 501,628 kB), the highest descriptor number by 22 % (97 to 125), so the factor does not cover the run-to-run variation of the open files and is not meant to; it covers what the reference workload does not contain (more tabs, larger documents), which this task did not measure (section 17, items 1 and 10; row W-6 in section 16 for the pages from several sites). `default` is the floor because a class of the same purpose must not give a session less than the base system gives it, and the workload gives no reason to.

### 12.2 The numbers and their distance

| Resource | Highest reading (all runs without a binding limit) | `default` (soft, upper) | `staff` (soft, upper) | Rule | Proposed (soft, upper) |
|---|---|---|---|---|---|
| Data size | 501,628 kB = 489.9 MiB (`firefox-esr`, `w1`) | 1536M, 1536M (3.1 times the reading) | 1536M, unlimited | 3 × 489.9 = 1,470 MiB, up to 256M: 1536M; ratio 1:1 | 1536M, 1536M |
| Processes | 57 (the account, `w6-16`; 48 in every run of the full workload) | 128, 256 (2.2 times) | 256, 512 (4.5 times) | 3 × 57 = 171, up to 32: 192; ratio 1:2 | 192, 384 |
| Open files | 125 (highest descriptor number, `firefox-esr`, `w6-8`) | 512, 1024 (4.1 times) | 512, 1024 | 3 × 125 = 375, up to 64: 384, below `default`: 512; ratio 1:2 | 512, 1024 |
| Stack | 152 kB (`firefox-esr`) | 4M, kernel cap 32M (27 times) | as `default` | 3 × 152 kB is far below `default` | no entry (the value of `default`) |

The file `classes/kulea-proposed` (committed) is the class of W-4. It has the processes of the first version of the proposal, 160 and 320 (three times 48); with the runs of W-6 (section 16) the rule gives **192 and 384**, and the proposal of this record is the one of the table. The file is not changed, because W-4 ran with it, and W-4 was not run again; a limit that is higher cannot change the result of its three runs (48 processes against 160). The class of the same content as the table, under the name `kulea`, is the proposal. Of its three values two are those of `default` (data size and open files). That is the result of the measurement: the workload with `default` ran to its end (section 9), and its highest readings are a third of the limits at most. The proposal differs from `default` in the number of processes only, and there because the factor three on the highest number of processes of a run without a limit is above the 128 of `default`.

W-4 (section 13) runs the workload three times with this class. W-5 (section 14) sets one limit just below the peak.

## 13. W-4: the proposed values in three runs

Three runs with `classes/kulea-proposed` (`w4-1`, `w4-2`, `w4-3`; evidence `evidence/w4-N-*`, the peaks in `evidence/analysis-w4-w5.txt`). A process of the session read data size 1,572,864 kB (upper 1,572,864), stack 4,096 kB (upper 32,768), processes 160 (upper 320), and open files 512 (upper 1,024) in each run. The class file as installed has the SHA-256 of the committed file (the job compares it), and `/etc/login.conf` has `4c3eaa33…6336` before and after each run.

| Reading | `w4-1` | `w4-2` | `w4-3` | Range | Limit |
|---|---|---|---|---|---|
| Runs to its end (the six programs run after the 40 steps) | yes | yes | yes | | |
| Data size of one process, highest (kB) | 490,696 | 489,960 | 484,620 | 484,620 to 490,696 | 1,572,864 |
| Processes of the account, highest | 48 | 48 | 48 | 48 | 160 |
| Highest descriptor number of one process | 101 | 116 | 118 | 101 to 118 | 512 |
| Stack of the main thread, highest (kB) | 148 | 152 | 148 | 148 to 152 | 4,096 |
| `kern.nfiles`, `kern.nprocs`, `kern.nthreads`, highest | 1,027; 114; 408 | 1,027; 114; 407 | 1,027; 114; 411 | the same | 7,030; 1,310; 2,620 |
| Memory in use in all, highest (MB); swap (kB) | 3,558; 0 | 3,542; 0 | 3,557; 0 | 3,542 to 3,558; 0 | |

**No limit was reached** in any of the three runs: the highest data size is 31 % of the limit, the highest descriptor number 23 % of the limit, the processes 30 %. The log of the browser is empty (0 bytes) and no message of a limit is in the logs (`evidence/w4-N-job.txt`, `evidence/w4-N-xsession-errors.txt`). The class gives these runs the same result as `default` (W-1); that the proposal is nearly `default` was said in section 12.

**The highest descriptor number varies more than the other readings.** The browser process holding it read 97 to 102 in the five runs of W-1, W-2, and W-3, and 101, 116, and 118 in W-4 (119 in the data size run of W-5, which has no limit on open files, and 112 to 125 in W-6). The rule of section 12 takes the highest reading of every run in which the limit did not bind, so it uses 125 and not the range of three runs; three times 125 is 375. The proposed value, 512, is the value of `default` and stays the proposal, because the floor of the rule is above 375. A descriptor number that the browser takes is not fixed by the content.

## 14. W-5: one limit just below the measured peak

One run for each limit, each with the full workload (40 steps). A single run: what it shows is what happened in that run (RFC 003, section 5.7). The class files are `classes/kulea-w5-data` and `classes/kulea-w5-files`; every other limit is that of `default` (the first line of `evidence/w5-*-workload-record.txt`). `/etc/login.conf` has `4c3eaa33…6336` before and after both.

### 14.1 Data size 448M (`w5-data`)

The limit is 458,752 kB (448M, soft and upper), below the lowest of the highest data sizes in W-3 (476.0 MiB).

| Moment (UTC) | What the readings and the log show |
|---|---|
| 10:58:34 to 11:09:04 | The programs open and the steps run. The highest data size of a browser process reads 408,316 kB at 10:58:34, 453,308 at 11:01:04, and 457,156 at 11:08:34: process 90842, the one that the log shows decoding the video (`MediaDecoderStateMachine`) |
| 11:09:34 | The same process reads **458,748 kB**, 4 kB below the limit, and stays there (457,692 to 458,748 kB) |
| In the log | The first 30 lines of the log (34,597 bytes in all) are `Decode error: NS_ERROR_DOM_MEDIA_DEMUXER_ERR` lines of that process; the log has no time for its lines |
| Step 20 (11:10:34), capture `w5-data-activity-20.png` | The video tab shows **"Video can't be played because the file is corrupt."** The file is the one whose SHA-256 the stage `content` verified in the guest and that the runs without a limit play |
| 11:12:34 to 11:13:04 | All ten processes of the browser are gone. The end of the log: `out of memory: 0x00000000000044E8 bytes requested`, then four lines `Exiting due to channel error.` |
| Step 39 (11:20:37), capture `w5-data-activity-39.png` | The panel has no button of the browser; no window, no dialog, no notification of a failure. `soffice.bin`, `thunar`, `mousepad`, `xterm`, and `mpv` run |

**What fails:** the content process that decodes the video cannot get memory above the limit; the browser as a whole is gone about three minutes later, with all its tabs. The other programs are not affected. **What the user is shown:** a message that names a corrupt file in the video tab, then no browser, with no message of any kind in the captures. **Not determined:** which process made the request that failed (the log does not name it; the readings show the process of 458,748 kB and a parent of at most 422,848 kB), and why the whole browser and not one tab ended. A dialog between the captures (at the steps 0, 20, and 39) would not be seen.

### 14.2 Open files 96 (`w5-files`)

The limit is 96 (soft and upper), below the lowest of the highest descriptor numbers in W-3 (97) and above that of the other programs of the session (91 or less: `xfsettingsd`).

- The test of the session finds the window of the browser at 11:37:29, 4 s after it started. No process of the browser is in the first reading 30 s later or in any later one: it started and was gone within 30 s (the readings have 0 lines of `firefox-esr`).
- The log of the browser (`evidence/w5-files-job.txt`, 1,465 bytes) has eight lines "process N exited on signal 6" (the child processes aborted) and `Failed to launch tab subprocess @InitializeChannel`. It names no limit; the cause is the class file, the only difference from the run `w1` with the same session.
- The captures `w5-files-open.png`, `w5-files-activity-00.png`, `-20.png`, and `-39.png` show a panel without a button of the browser, and no dialog or notification of a failure. The other programs run to the end (`soffice.bin`, `thunar`, `mousepad`, `xterm`, `mpv`); the highest values of the account are those of the programs without the browser (38 processes, `kern.nfiles` 856).
- **The steps of the cycle that the host performs on the browser acted elsewhere**: the host clicks at the place of the button of the browser, and the panel has other buttons there, so that the activity of this run is not the whole workload (the other three steps of the cycle ran). That is a result of the run; the workload was not changed.

**What fails:** the browser does not start its tabs and ends. **What the user is shown:** nothing: no window, no dialog, and no message in the captures.

## 15. Proposed consequences

1. **The class `kulea` carries the values of section 12 in `/etc/login.conf.d/kulea`** (DEV-03). The workload does not need more than `default` gives for the data size and the open files; it needs 48 of 128 processes. The value of the class is that it is one file, changed without a change of `/etc/login.conf`, with its limits named; the architecture role decides the numbers.
2. **A limit that the browser reaches does not tell the user.** With a data size limit just below its use, the user is shown a video error that blames the file and then a vanished browser; with a low open-files limit, no browser at all. No limit of the class should be set near the use of the browser; the class should keep the margin of section 12 (three times the highest reading, at least the value of `default`), and a change that lowers a value below `default` needs a new measurement. Open files: the browser took descriptor numbers up to 119 in the runs (97 to 119); a limit below about 128 is not usable for it.
3. **The class carries limits only.** The class `setenv` does not reach a session of `xenodm(1)` (section 7.1); an environment for the session comes from the session start file of the profile. The profile owns its `xenodm-config`, so a longer `exportList` is a second way; it was not tried.
4. **The upper value of the stack is 32 MiB** in the kernel of the release (section 7.2): the class asks for no more.
5. **The kernel bounds** `kern.maxfiles`, `kern.maxproc`, and `kern.maxthread` need no change for this workload: the highest counters are 14.6 %, 8.7 %, and 15.8 % of them (section 11). No kernel bound is near.
6. **The installer of the release gives `staff` to the first account** (section 6.1); the class `kulea` is set by the site script of the installation (ADR-0028, item 6), and the test that the account has the class is an acceptance test.
7. **For VT-004:** the workload uses 3,539 to 3,576 MB of the 4,096 MB of the standard guest in all (the line `Real` of `top(1)`), at most 1,799 MB active, with 338 MB free at the lowest and no swap; section 10.3 has the numbers.
9. **The process limit is the one that grows with the use of the browser**: one process for each site (section 16), so that a user with many sites open reaches the limit of processes before the limit of the data size of one process. The numbers of section 12 give 192 for the soft limit; the 128 of `default` would be near with about 80 sites (an estimate, section 16.2).
8. **For the architecture role:** the factor three of section 12 is a decision. The runs of W-4 and W-5 show that the margin has a use (section 14) and do not show how large it must be.

## 16. W-6: the pages of the workload from several sites

The question of the row: the pages of the workload are local files, so the browser holds the eight tabs in few processes and one process carries the data size of all of them. Pages from several sites can be held in one process for each site. What does the browser do with the number of its processes and the data size of one process when each tab is a page of its own site?

**The service.** `job-sites.sh` copies the web files of the workload (the copy that the stage `content` put in the home directory of `tester`, compared file by file with SHA-256) below `/var/www/htdocs/workload`, writes `/etc/httpd.conf` (new in the snapshot; one `server` for each of the names `site01.test` to `site16.test`, all listening on `127.0.0.1` port 80, with the media types of `/usr/share/misc/mime.types`), and adds one line `127.0.0.1 siteNN.test` for each name to `/etc/hosts`, then starts `httpd(8)` of the base system. No package is added and nothing leaves the guest. Before the session starts the job fetches `text-1.html` from each of the 16 names and compares its size ("the names that answer with the file: 16 of 16", `evidence/w6-16-job.txt`; `w6-8` ran with the job as it was before that check and with one line of `/etc/hosts` for all names, of which the resolver reads the first nine, so that `w6-8` could use eight names only, the number it needed; see the differences in 16.3). The class is `kulea-open` (the session read data size 134,217,728 kB, stack 32,768 kB, processes 1,310, open files 7,030). `/etc/login.conf` is unchanged, `4c3eaa33…6336` before and after.

**The runs.** The browser alone, with the profile of `firefox-user.js`, one tab for each name: `w6-8` has the eight pages of the workload each from its own name (`site01.test` to `site08.test`), `w6-16` has the same eight pages twice, each tab from its own name (`site01.test` to `site16.test`). After 150 s for the tabs to load the host shows the tab of the video, clicks into the page, and returns to the first tab; the readings of `readings.sh` then run for 600 s of the guest clock (20 moments), with no cycle of activity. The `httpd(8)` log shows requests for every name of the run (`evidence/w6-N-job.txt`, the lines "the requests that httpd logged"; in `w6-16` for 16 of 16 names), and the captures show the pages of the service (`evidence/captures/w6-N-open.png`: `http://site01.test/text-1.html`, "Not Secure" being the label of a page without TLS).

### 16.1 The readings

The window is the 600 s after the video was started; the values are the lowest and the highest of the 20 moments. The local-files columns are the three runs `w3-1` to `w3-3` from 150 s after the browser started to their end (39 to 43 moments each, with the cycle of activity and the other programs), computed in the same way (`evidence/analysis-w6.txt`).

| Reading | Local files (`w3-1` to `w3-3`) | 8 sites (`w6-8`) | 16 sites (`w6-16`) |
|---|---|---|---|
| Processes of the browser | 10 | 17 to 19 | 25 to 27 |
| Processes of the account | 46 to 48 (with the other programs of the workload) | 47 to 49 | 55 to 57 |
| Sum of the data sizes of the processes of the browser (kB) | 949,636 to 1,099,612 | 1,185,248 to 1,330,548 | 1,740,740 to 1,962,976 |
| Highest data size of one process (kB) | 390,464 to 499,240 | 402,516 to 413,348 | 406,548 to 416,804 |
| Highest descriptor number of one process | 97 to 100 | 125 | 112 |

### 16.2 What the readings say

1. **The number of processes of the browser grows with the number of sites, by one process for each site.** From local files (10 processes) to 8 sites it is 7 to 9 more; from 8 to 16 sites it is 8 more at the lowest and at the highest reading (17 to 19, then 25 to 27). The account has the same number of processes more.
2. **The data size of the browser grows by about 70 to 80 MB for each site** (from 8 to 16 sites the sum rises by 555,492 kB at the lowest and 632,428 kB at the highest reading, 69,436 to 79,054 kB for each of the 8 sites). It is held in more processes, so that **the highest data size of one process does not grow with the sites**: 402,516 to 416,804 kB in both runs. It is not higher than with local files; the runs with local files read up to 499,240 kB, but they also had the cycle of activity, and the runs of W-6 have none, so that the two highest values are not a comparison of the same load.
3. **The highest descriptor number** was 125 with 8 sites and 112 with 16: it does not rise with the sites, and it varies between runs as in the other runs (97 to 125 over all runs of the task).
4. **What this means for the limits.** The limit for processes is the one that more sites approach: one process for each site. The 128 processes of `default` are not reached by 16 sites (57 of the account with the browser alone; about 65 with the other programs of the workload, as an estimate from the 38 processes of the other programs in W-3); if the rise continues at one process for each site, which the two runs do not show beyond 16, the limit of 128 would be near with about 80 sites in all tabs and windows, and the limit of 160 of the proposal with about 110. The limit of the data size of one process, 1536M, is far above the highest value of one process (about 27 %). The open-files limit is not near.

### 16.3 Differences from the Handoff and faults

1. **The first run of `w6-8` was faulty and was run again**: the host clicked the button of the browser in the window list, which minimized the only window, and the video was not started. The runner no longer clicks the button (the browser is the window in front); the readings of that run were not kept. It is a repeat for a cause of mine, not of the rig.
2. **The first run of `w6-16` was faulty and was run again**: all names stood on one line of `/etc/hosts`, the resolver reads at most nine names from a line (`MAXTOKEN` 10 in `lib/libc/asr/asr_private.h`), so that tabs 10 to 16 showed an error page and `httpd(8)` logged requests for nine names. The job now writes one line for each name and checks that every name answers. `w6-8` was not run again: its eight names are in the first nine of the line, so that the job as run differs from the committed job only in the format of `/etc/hosts` and in the check, and the requests of its log show all eight names.
3. The one-process-per-site rise is from two runs (8 and 16 sites), one run each: a single run is a statement about that run. The extrapolation in 16.2 item 4 is an estimate, not a measurement.

### 16.4 What this row changes in the proposal

The data size and the open files: nothing. The highest data size of one process is not higher with sites, and three times the highest descriptor number (125 in `w6-8`) is 375, below the 512 of `default`.

**The processes: the rule of section 12.1 gives 192 and 384.** The highest number of processes of the account in a run without a binding limit is now 57 (`w6-16`), three times it is 171, up to the step of 32 it is 192; the upper value keeps the ratio 1:2, 384. `classes/kulea-proposed`, which W-4 ran, has 160 and 320 (from 48 processes); it is not changed and W-4 was not run again. The runs of W-4 read 48 processes against its 160, so that a higher limit cannot change their result. The proposal of this record for the processes is therefore 192 and 384; the file of W-4 differs in that value only.

## 17. Limits of the result

1. One workload with one content and one length (20 minutes), as the Handoff fixes it; it is not what a user does in a working day. The values are lower bounds of what a heavier use needs.
2. The first-start pages of the browser and the first-start dialog of the office suite were not part of the workload (5.4).
3. Readings every 30 s (10.4); the stack of the main thread only.
4. The program is named, not the tab or the document that makes the peak.
5. The sound of the guest is not recorded (5.2).
6. The runs are of one guest build and of one state of the disk; the range of W-3 is the variation between runs of that state.
7. W-5 is one run for each limit and the three captures of a run; a message that appears between two captures is not seen, and the process that made the failing request is not named (section 14.1).
8. In `w5-files` the host's clicks on the button of the browser acted on other buttons, so that run did not perform the whole activity (section 14.2).
9. The peak of the open files is not as steady as that of the data size: 97 to 119 over the runs (section 13).
10. **The pages are local files.** The browser then holds the eight tabs in few processes, and one process carries the data size of all of them (the readings of W-1 to W-4: ten browser processes, one of them with 484,620 to 501,628 kB). Pages from several sites can be held in one process for each site; the workload of the sections 5 and 9 to 13 does not show how the number of processes and the data size of one process behave then. Row W-6 answers what it can of this (section 16).
11. W-6 is one run for each number of sites, with the browser alone and pages served from the loopback address of the guest without network delay; the pages of real sites are larger and more active than the pages of the workload, so that the data size for each site of W-6 (69 to 79 MB) is a value for these pages. The start of the video is not shown by a capture.

## 18. Files

`10-content.py` (generator), `20-guest.py` (guest and stages), `30-rows.py` with `job-class.sh`, `t-limits.sh`, `t-auth.sh`, `limits.sh` (rows C), `classes/` (the class files), `50-workload.py` with `job-workload.sh`, `t-workload.sh`, `readings.sh`, `firefox-user.js`, `window-buttons.json` (the workload), `60-analyse.py` (the peaks), `classes/` (the class files), `evidence/` (output of the runs; `40-evidence.py` copies it from the work area).

## 19. Decisions

Decided by the architecture role and approved by the project owner with version 0.12.0 of the project (`CHANGELOG.md`). The numbers are those of section 15. ADR-0028 stays Proposed; gate G1 decides it.

| Consequence | Decision |
|---|---|
| 1, 8, 9 (the values of the class, the factor, the processes) | KOS-SEC-03, section 2.2: the class has the data size and the open files of `default`, and 192 and 384 processes (sections 12 and 16.4). The factor three is taken as proposed and is named a judgment in the document. The values are reviewed with the selection of the default applications (VT-020) and at every adoption of a baseline release. The header of ADR-0028. |
| 2 (a reached limit is not shown to the user) | KOS-ARC-04, section 10: stated as a limitation. No mechanism is designed. Whether the product tells a user that a program reached a limit is an open question for gate G1. |
| 3 (the class carries limits only) | KOS-ARC-04, section 4.3: the statement that the user context sets the environment of the session is corrected, and an environment for the session comes from the session start file of the profile. KOS-SEC-02, section 4.2. The longer `exportList` is not used. |
| 4 (the stack) | KOS-SEC-03, section 2.2: the class sets no stack size. |
| 5 (the kernel bounds) | No change. No bound is near. |
| 6 (the installer assigns `staff`) | No change of the design: ADR-0028, section 6, rule 6, and section 8, item 3, already state the change of the class by the site script and its acceptance test. The header of ADR-0028 names the observation. |
| 7 (memory, for VT-004) | No change yet. The readings of section 10.3 are an input of VT-004, which sets the minimum sizes. |
| Row C-3 | KOS-ARC-02, DEV-03: the precedence of the file is observed. |
| Row W-6 | Accepted as the basis of the number of processes. The number of sites that a user opens is not bounded by this task; the estimate of section 16.2, item 4, is not entered in a document. |

The file `classes/kulea-proposed` stays as the class of the runs W-4, with 160 and 320 processes. The class of the design has 192 and 384.
