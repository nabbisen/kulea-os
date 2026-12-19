# VT-014 Login class and resource limits

| Item | Value |
|---|---|
| Task | VT-014 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3) |
| RFC and Handoff | [RFC 003](../../rfcs/accepted/003-desktop-session-toolkit-and-privilege.md), sections 5.2, 5.5, 5.6, 5.7, and 7; [H-003-04](../../rfcs/handoffs/003-desktop-session-toolkit-and-privilege/H-003-04-login-class-and-limits.md) |
| Date | 2026-12-19. The clock of the guest reads UTC. |
| Baseline release | OpenBSD 8.0, amd64, as released. No patch is applied. `/etc/login.conf` of the guest is the file of the release in every run (section 3). |
| Carried out by | The developer role |
| State | Part 1: the guest, the content of the workload, and the rows C-1 to C-5 (sections 4 to 6). The rows W-1 to W-5 and K-1 follow in Parts 2 and 3. |
| Result | C-1 to C-5 are Shown: a class file in `/etc/login.conf.d` governs the limits of a session that `xenodm(1)` starts, of the fallback session, of a program that a start entry of the session runs, and of a sign-in on the text console, and the class takes its authentication styles and password hashing from `default`. Section 7 holds two findings that the rows do not ask for. |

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
| W-1, W-2, W-3, W-4, W-5, K-1 | Not yet run | Parts 2 and 3 |

## 3. Method

The six rules of the design of H-003-04, section 6, as they were carried out.

1. `/etc/login.conf` is never changed. Its SHA-256 is written at the start and at the end of each run: `4c3eaa337cf032facabf9fc40c0109a2e472cee880e8e1e1d9fd27555b4e6336` in every run of the rows C-1, C-2, C-4, and C-5 and in the runs of the stage `packages` and of the workload. The only exception is row C-3, in the snapshot of its run: the file has `10871b85ad71c84606488a494fc9a7ad255fb4da758b5da190f7f1f94b6dae96` there, after the class of the same name was appended.
2. The class `kulea` of the rows C (`classes/kulea`) has values that neither `default` nor `staff` has: data size 1111M and 1222M, processes 111 and 222, open files 333 and 444, stack 5M, umask 027. `default` has data size 1536M, processes 128 and 256, open files 512 and 1024, stack 4M, umask 022 (the file `etc/etc.amd64/login.conf` of the release). They are test values and no proposal.
3. A limit is read where it acts: in a process of the session, by `ulimit(1)` of its shell (the current and the upper value), not from the class file and not from the password file (`limits.sh`). The password file names the class only (`userinfo(8)`), which the job prints before each run.
4. The class file is a file of the task (committed). The job installs it in `/etc/login.conf.d` of the snapshot of the run, compares its SHA-256 with the committed one, and changes the class of the account `tester` with `usermod -L kulea tester`. The class of the account was `staff` before, as the installer makes it.
5. and 6. The measurement rules of W-3 and W-4 and the rows of WP-3 as the Handoff names them: Part 2.

The guest of every run is `vt014-g` (section 4). A run starts from its recorded disk state with the option `snapshot`, so that the disk is never written; the disk state is compared before and after the run, and a difference stops the series. Every run goes through the heat guard of VT-027, at the lowest priority, one guest at a time.

## 4. WP-1 The guest and the packages

`vt014-g` is a copy of the recorded state of `vt015-d` (the guest with the prototype Xfce profile, the default service set, `messagebus(8)` and `apmd(8)` on), made by `20-guest.py --make`; `vt015-d` is not written. The stage `packages` runs `pkg_add -v -I libreoffice` as root in the guest. `/etc/installurl` names the local copy of the mirror; the guest verifies every package by its signature, as on a user system. All packages were in the local copy: the stage asked for no package file. The stage added 19 packages (`evidence/packages-job.txt`, `evidence/packages-sizes.txt`), 290,141,739 bytes of package files, of which `libreoffice-26.8.0.3v0` is 257,828,040. The file system `/usr/local` of the guest grew from 2,432,444 to 3,260,366 kB used (`evidence/packages-job.txt`). The office suite is a candidate; no selection follows from this task.

The stage `content` retrieves `content.tar` from the service of the rig, compares its SHA-256 (`0f2217f0…c985`, the manifest `evidence/content-manifest.txt`) with the manifest, and unpacks it in the home directory of `tester` (`evidence/content-job.txt`). The recorded disk states are in `evidence/guest-states.txt`: after the copy, after the stage `packages`, and after the stage `content`. Every row runs from the last.

## 5. WP-2 The reference workload

Part 2 completes this section with the statement of the workload as it was run, the replacements, and the readings. The content is complete now.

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

## 9. Files

`10-content.py` (generator), `20-guest.py` (guest and stages), `30-rows.py` with `job-class.sh`, `t-limits.sh`, `t-auth.sh`, `limits.sh` (rows C), `classes/` (the class files), `evidence/` (output of the runs; `40-evidence.py` copies it from the work area).
