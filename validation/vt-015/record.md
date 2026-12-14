# VT-015 Xfce profile integration

| Item | Value |
|---|---|
| Task | VT-015 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3) |
| RFC and Handoff | [RFC 003](../../rfcs/accepted/003-desktop-session-toolkit-and-privilege.md), sections 5.2, 5.3 and 5.5; of [RFC 001](../../rfcs/done/001-validation-environment-and-baseline-facts.md) the sections 5.1, 5.2 and 7; [H-003-02](../../rfcs/handoffs/003-desktop-session-toolkit-and-privilege/H-003-02-xfce-profile.md) |
| Date | 2026-12-14 (prototype, runs and record). The clock of the guest reads 2026-12-14 UTC. |
| Baseline release | OpenBSD 8.0, amd64, as released. No patch is applied. |
| Carried out by | The developer role |
| State | First complete result accepted in the review of 2026-12-14; the addition of that review (section 6.6) is in work |
| Result | Partly confirmed. Of the 37 rows of H-003-02, 28 are Shown, 1 is Shown not to hold (V-3, the log of notifications), and 5 are Not observable in the rig (S-3, V-2, V-5, A-6, A-8). Three rows have two parts with different results: V-1 and A-5 (Shown, and Not determined) and A-7 (Shown, and Not observable in the rig). No result contradicts a fact of section 1 of ADR-0009, ADR-0011 or ADR-0016. |

## 1. Question

KOS-PMG-04 states the exit evidence of the task as follows.

> A session started by `xenodm(1)` with a configuration supplied through its configuration option. Operation of panel, notifications, power manager, mixer, and screen locker. System-wide defaults applied from `/etc/xdg` and from the defaults directories that KOS-ARC-08 places ahead of it, including the settings store of Xfce. Memory and processor use at idle. The polkit and ConsoleKit2 daemons that run in a default session, and the set-user-ID files that the default package set adds. Selection of the output device in the mixer, and the volume keys with a USB audio device. The notification log. Brightness control. The key combination of the sign-in widget that disables access control, shown to be without effect. A refused sign-in of root. Camera and microphone in the default browser, and sound from the browser and from the media player. The X server on a firmware frame buffer with the aperture setting of the baseline release.

H-003-02 turns it into 37 rows, in five groups (sign-in S, defaults D, session services V, audio and capture A, resources and privilege R). Each row gets one of the four results of RFC 003, section 5.2: **Shown**, **Shown not to hold**, **Not observable in the rig**, **Not determined**. A row is Shown when the observation of this record established the statement of the documents or answered the question of the row. The record is Confirmed only if every row is Shown.

## 2. Result

The answer is partly yes. On OpenBSD 8.0 in the rig, `xenodm(1)` with the flags `-config /etc/kulea/xenodm/xenodm-config` presents a sign-in screen of the project and starts the Xfce session of the prototype profile; the nine default files under `/etc/X11/xenodm` keep the checksums of the file set before the installation, after it, and after a session ran; the fallback session, the return of the sign-in screen, the fail-safe client, the refusal of root and the missing effect of the access-control key are shown, and the X server runs on the firmware frame buffer with `machdep.allowaperture=0`. The defaults of the profile are read ahead of `/etc/xdg` by the settings store, the panel and the start entries, and a change of the user is stored in the home directory. The panel, the notification popup, the power manager process, the screen lock with its password, the start entry and the status item work. Browser, `mpv`, `vlc` and `parole` play through `sndio(7)` with no sound server; the volume control of the panel, its mute, and the volume keys change what is played; `kern.audio.record=0` gives silence and no refusal. A default session started 31 processes of the session account and no polkit, ConsoleKit2 or UPower daemon; the package set adds five files with the set-user-ID or set-group-ID bit; five measured runs give the memory and the processor time of the idle session.

Four results differ from what the documents state or expect, and each is in section 9.

1. **The log of notifications stays empty** in every setting that was tried (V-3). The popup is shown; the panel plugin has nothing to list. The cause is open.
2. **The Xfce session menu cannot take entries of another program** (V-7). It has five entries: Lock Screen, Switch User, Suspend, Shut Down, Log Out. Suspend and Shut Down are greyed in this session. There is no Restart and no Hibernate. The entries of variant A are two launcher buttons beside the menu, and a click on each runs the session action command.
3. **The mixer presents no device control** (A-4). It has one sound card, the server of `sndiod(8)`, and a track for the server, the output and each program. The device that receives the playback is the USB audio device, with `server.device` at its default.
4. **Artwork of Xfce is shown** on the lock screen, and the panel icons of the two entries of variant A are not resolved.

Five rows are Not observable in the rig, with what is missing in section 6: S-3 (no Tier 1 machine), V-2 and V-5 (no battery, no backlight), A-6 (no codec of the internal device) and A-8 (no camera). Three rows have one result for each part (the form of the review of 2026-12-14): V-1, A-5 and A-7 (table).

Coverage of the 37 rows of H-003-02 (the observations are in section 6 under the name of the row):

| Row | Result | In one line |
|---|---|---|
| S-1 | Shown | `xenodm` runs with the project flags; the sign-in screen is shown; `xfce4-session` of `tester` runs after the sign-in |
| S-2 | Shown | the nine files equal the file set before the installation, after it, at the sign-in screen, and after a session ran |
| S-3 | Not observable in the rig | no Tier 1 machine; the rig has one virtual machine |
| S-4 | Shown | F1 and Ctrl+Return: `Xsession failsafe`, one terminal, no desktop process |
| S-5 | Shown | a session that ends at once: a new X server and sign-in screen |
| S-6 | Shown | session program absent: `execution failed (err 2)`, and a terminal of the user runs |
| S-7 | Shown | with the project configuration the key combination types "+" and access control stays enabled; with the release configuration (control) it is disabled |
| S-8 | Shown | the sign-in of `root` with its correct password starts no session |
| S-9 | Shown | the window tree holds `xlogin` with one child and nothing else |
| S-10 | Shown | `wsfb` on `efifb0` (1360x768, 32 bpp), `machdep.allowaperture=0`, no setting in `/etc/sysctl.conf` |
| D-1 | Shown for the components exercised (by component after the addition, section 6.6) | the panel default, the start entry and the settings store read the directories of the profile first; Thunar and `tumbler` are not defaults of the profile (KOS-ARC-04, section 3.3) and are not configured by it |
| D-2 | Shown | six channels of the settings store read the profile; `/Net/ThemeName` is `Greybird` where `/etc/xdg` has `Adwaita` |
| D-3 | Shown | a change is in `~/.config`; no file under `/etc/xdg` or in the profile changed |
| D-4 | Shown | theme `Greybird-accessibility`, font `Sans 20` and animations off reach `gtk-query-settings` |
| V-1 a | Shown | the elements of the Xfce packages: menu, window list, two workspaces, clock, volume, notifications, keyboard layout, power |
| V-1 b | Not determined | the indicator of the network state: the Session Agent supplies it, and it does not exist yet; the row of the Handoff named it as a panel element (an error of the Handoff, corrected in the review) |
| V-2 | Not observable in the rig | the guest has no battery |
| V-3 | Shown not to hold | the popup is shown; the log has no row in every setting tried |
| V-4 | Shown | `xfce4-power-manager` runs and has its name on the session bus; no `upowerd` and no system bus; it presents an icon only |
| V-5 | Not observable in the rig | the guest has no backlight |
| V-6 | Shown | the lock is requested, a wrong password leaves it locked, the right one unlocks |
| V-7 | Shown | five entries; two launcher buttons for variant A; the entries differ from the documents (section 9) |
| V-8 | Shown | the start entry of the profile started `xidle` |
| V-9 | Shown | a status icon program is embedded in the tray; its own observer prints `embedded=True` |
| A-1 | Shown | `firefox-esr` plays 440 Hz; one `sndiod`, no other sound server |
| A-2 | Shown | `mpv` (523 Hz), `vlc` (659 Hz), `parole` (784 Hz) play; each has a stream in `sndioctl` |
| A-3 | Shown | wheel and middle button over the volume control change `output.level` and `output.mute`, and the played level follows |
| A-4 | Shown | the mixer has no device control; the USB audio device receives the playback |
| A-5 a | Shown | volume down and up change `output.level` by 1/32 a step |
| A-5 b | Not determined | the mute key had no effect; whether the key reached the kernel is not known; no further trial in the rig, it is a check on hardware |
| A-6 | Not observable in the rig | `azalia` finds no codec: there is no internal audio device |
| A-7 a | Shown | with recording off the browser receives a stream of silence and no error |
| A-7 b | Not observable in the rig | capture after an administrator turned recording on: the audio device has no recording channel, and the rig has no source of sound |
| A-8 | Not observable in the rig | no camera; the device nodes are `crw-------` `root` `wheel` |
| R-1 | Shown | memory in use after sign-in, five runs: range in section 6 |
| R-2 | Shown | 100 percent idle in every interval; 0.29 to 0.40 s of processor time in 600 s |
| R-3 | Shown | the list of the processes and the ten services |
| R-4 | Shown | none of the daemons runs; no system bus runs; the files that could start them are listed |
| R-5 | Shown | five files of packages with the bit, each with its package |
| R-6 | Shown | seven policy files and three rule files, each with its package; the grants without authentication are named |


## 3. Environment

The host, the QEMU version, the acceleration, the firmware and the guest configuration are those of VT-032 ([record](../vt-032/record.md), section 3). `30-guest.sh` of VT-032 starts every guest of this task, unchanged; each run prints its complete command line to `qemu.log` of the run, which stays in the work area. The differences of this task are these.

| Item | Value |
|---|---|
| Guest | `vt015-g`: a qcow2 image of the work area with `vt032-g.qcow2` as its backing file. The base image is not written to; its SHA-256 is `157d56f078618d07360763a326ca681dad3e879334ed84a1ee1fbfc847a3af68` before and after every run. |
| Recorded state of `vt015-g` | After the stage `install` (below): `vt015-g.qcow2` SHA-256 `3c1b9bfb1bb6e70124edc35a742c591bee9120f0a25f9637fa5dd73354092c31`, `vt015-g.vars.fd` SHA-256 `29d93748be86e359e9e356f8d99371fc2db3140b46af92ec5d4c720a807860e7`. Every run of a row starts a snapshot of this state (`-snapshot`) and compares the two checksums afterwards: the state is unchanged in every run of the record. |
| Memory, processors, display | 4096 MB, 2 virtual processors, 1360 by 768 pixels (the values of `30-guest.sh`). |
| Audio | The `usb-audio` device on the USB controller, which `30-guest.sh` selects since step 2 of VT-032 (Intel HDA gives no `audio(4)` device). In the runs of the rows A the back end writes what the guest plays to `audio.wav` of the run (`audio-out`); in every other run the back end produces no sound. |
| Network | As in VT-032: one virtio adapter with `restrict=on`; the guest reaches only the rig service at the address 10.0.2.100 (port 80). The package round reads from the local copy of the package directory (`/etc/installurl`). No other address is reachable. |
| Accounts of the guest (test data, no secret) | `root` with the password `rig-root-password`; `tester` and `tester2` with the password `rig-user-password`. `tester` is the account of every session of a row. `tester2` is made by the stage `install` for row A-8 and has the groups that `useradd(8)` gives. The groups of both accounts are listed in [`evidence/tools-job.txt`](./evidence/tools-job.txt). |
| Tools on the host | `python3 -I -B` for the procedure files. No program of the host other than QEMU, `signify`, and the tools of VT-032 touches the guest. No `sudo`, no host package. |

The runs went through the heat guard of VT-027 at the lowest priority, one guest at a time (`python3 -I -B validation/vt-027/guard.py LABEL -- COMMAND`). The pauses that the guard makes are not part of the clock of the rig and are not recorded here.

## 4. Artifacts

| Artifact | Use | Check |
|---|---|---|
| `vt032-g.qcow2`, SHA-256 `157d56f078618d07360763a326ca681dad3e879334ed84a1ee1fbfc847a3af68` | Backing file of `vt015-g`; the installed OpenBSD 8.0 with the Xfce packages of VT-032 | Made and recorded by VT-032; unchanged (checked before and after every run, section 3). |
| The package files of OpenBSD 8.0 for amd64 | The packages that the stage `packages` adds (47, [`evidence/packages-added.txt`](./evidence/packages-added.txt), with the size of each package file; 204,936,804 bytes in all) | The signed checksum list `SHA256.sig` of the package directory was verified with the release key (`signify -V`) and every package file against it, by `22-packages.sh` of VT-032 (`list` and `missing`). `pkg_add(1)` in the guest verifies the signature of each package; no option that turns it off is used. |
| `xetc.tgz` of the file sets, in the guest (`/var/sysmerge/xetc.tgz`) | The reference for row S-2 | Part of the installed system of VT-032. |

No file set and no patch is added or changed. The 47 added packages were pulled by the request `firefox-esr mpv vlc parole xfce4-power-manager xfce4-xkb`; `consolekit2` and `upower` are among them as dependencies of the power manager, not as requests of this task. (Of the packages that the Handoff names, `xfce4-power-manager` and `xfce4-xkb` were requested; `upower` and `consolekit2` were not requested by name.) The guest had 190 packages before the round and has 237 after it.

## 5. Procedure

All commands are run from the top of the repository. The work area is `.git-exclude/work/phase1/` (RFC 001, section 5.2). The guest is made, installed and operated by these files.

| File | Content |
|---|---|
| [`10-guest.py`](./10-guest.py) | `--make NAME` makes the guest image on the base; `NAME STAGE` runs a stage as a job of root (`packages`, `docs`, `install`, `tools`), records the new disk state of `packages` and `install`, and restores it when the stage fails |
| [`20-rows.py`](./20-rows.py) | `NAME RUN` starts a run from the recorded state and runs the actions of the host while the job of the guest runs: `signin-main`, `signin-failsafe`, `signin-exits`, `signin-noprog`, `defaults`, `session`, `audio`, `measure` |
| [`flows.py`](./flows.py) | The run: starts the guest, offers the job, answers the signals of the job (capture, key, pointer), compares the disk state |
| `job-*.sh`, `t-*.sh`, `t-*.py`, [`agent.sh`](./agent.sh) | The jobs of root in the guest, the tests of the session user, and the agent that runs a job at once |
| [`30-audio.py`](./30-audio.py) | Reads `audio.wav` of a run as data and states per second the level and the test tone |
| [`40-evidence.py`](./40-evidence.py), [`42-added.py`](./42-added.py) | Copy the evidence of the last runs from the work area to [`evidence/`](./evidence/) and list the added packages with their sizes |
| [`profile/`](./profile/) | The prototype of the profile configuration (WP-2): the files that the stage `install` unpacks |

Steps, in order. Every guest step is `python3 -I -B validation/vt-027/guard.py LABEL -- COMMAND`.

1. `10-guest.py --make vt015-g` makes the image. The base is not changed.
2. Stage `packages`: `pkg_add -v -I firefox-esr mpv vlc parole xfce4-power-manager xfce4-xkb`, repeated by the job until it succeeds. A package that the local copy of the rig lacks makes the job ask the host (`22-packages.sh missing`), which adds it from the verified copy. Four rounds were needed (the dependencies of the media players and the browser).
3. Stage `docs` reads the files below `/etc/xdg` and the readme files of the packages (evidence only, no change). Stage `tools` reads which tools of the audio, accessibility and window systems the guest has.
4. Stage `install` unpacks the prototype of the profile below `/` (`tar -xpf`, files of `profile/`), sets the service flags of `xenodm` (`rcctl set xenodm flags "-config /etc/kulea/xenodm/xenodm-config"`), moves the old `.xsession` of `tester` aside (`/root/rig/tester.xsession.saved`) and creates `tester2`. The checksums of the nine default files of `xenodm` are printed before and after.
5. Each run of a row: `20-rows.py vt015-g RUN`. The host waits for the sign-in screen, captures it, types the sign-in of `tester` as key events of the USB keyboard, and the job goes on inside the session (the launcher of VT-032 runs the test file as `tester` when the session is ready). Every action of the host and every wait has its end in the procedure before the run: 600 s for the sign-in screen, 300 s for the session, and a limit of the run in seconds of the rig clock (900 for the sign-in runs, 1500 for `session`, `audio` and `measure`). A run that passes its limit is stopped by the rig and recorded.
6. `40-evidence.py vt015-g RUN...` copies what the job printed, the log of the actions of the host, the files that the job returned, the captures, and for a run with sound the analysis of `audio.wav` to `evidence/`. `42-added.py` writes the list of the added packages.

The runs of this record are these. The numbers are the numbers of the runs in the work area; a run with a lower number of the same name was an exploratory run of the procedure while it was written and is not evidence.

| Run (work area) | Row or use | Evidence |
|---|---|---|
| `vt015-g-packages-2` | WP-1: the packages | [`packages-job.txt`](./evidence/packages-job.txt), [`packages-added.txt`](./evidence/packages-added.txt) |
| `vt015-g-docs-3` | The files below `/etc/xdg`, the readme files of the packages | [`docs-job.txt`](./evidence/docs-job.txt) |
| `vt015-g-install-4` | The prototype, the flags of `xenodm`, S-2 after the installation | [`install-job.txt`](./evidence/install-job.txt) |
| `vt015-g-tools-2` | The tools of the observers, the groups of the accounts, the audio and video device nodes (A-6, A-8) | [`tools-job.txt`](./evidence/tools-job.txt) |
| `vt015-g-signin-main-4` | S-1, S-2, S-7, S-8, S-9, S-10 | [`signin-main-job.txt`](./evidence/signin-main-job.txt) |
| `vt015-g-signin-failsafe-2` | S-4 | [`signin-failsafe-job.txt`](./evidence/signin-failsafe-job.txt) |
| `vt015-g-signin-exits-2` | S-5 | [`signin-exits-job.txt`](./evidence/signin-exits-job.txt) |
| `vt015-g-signin-noprog-2` | S-6 | [`signin-noprog-job.txt`](./evidence/signin-noprog-job.txt) |
| `vt015-g-defaults-2` | D-1, D-2 | [`defaults-job.txt`](./evidence/defaults-job.txt), [`defaults-test.log`](./evidence/defaults-test.log) |
| `vt015-g-session-5` | D-3, D-4, V-1, V-3, V-4, V-6, V-7, V-8, V-9, R-3 to R-6 | [`session-job.txt`](./evidence/session-job.txt), [`session-session.txt`](./evidence/session-session.txt) and the files beside them |
| `vt015-g-entries-1` | V-7: a click on each entry of variant A | [`entries-job.txt`](./evidence/entries-job.txt), [`entries-entries.txt`](./evidence/entries-entries.txt) |
| `vt015-g-audio-4` | A-1 to A-5, A-7, A-8 | [`audio-job.txt`](./evidence/audio-job.txt), [`audio-audio.txt`](./evidence/audio-audio.txt), [`audio-sound.txt`](./evidence/audio-sound.txt) |
| `vt015-g-measure-1` to `-5` | R-1, R-2 | [`measure-N-job.txt`](./evidence/) for N = 1 to 5 |

The step `20-rows.py vt015-g RUN` takes the number of the run from the work area; the evidence files keep the name of the run without the number.

Rows that no run can show (S-3, V-2, V-5, A-6, A-8) have a statement of what is missing in section 6.

## 6. Observations

Each statement is named by its row. The evidence is a file in [`evidence/`](./evidence/) (text) or a capture in [`evidence/captures/`](./evidence/captures/) where the observation rests on it. The observer of each statement is named in it: a program of the guest (named), the window tree of `xwininfo(1)`, the accessibility tree through AT-SPI (`t-atspi.py`, `t-dialog.py`, `t-mixer.py`), `sndioctl(1)`, `xfconf-query(1)`, `gtk-query-settings(1)` (a GTK 3 program of the package `gtk+3`), the system log, the process list, the checksum program `sha256(1)`, or a named capture of the display.

### 6.1 Sign-in (S)

**S-1.** `rcctl get xenodm flags` prints `-config /etc/kulea/xenodm/xenodm-config`; `/etc/rc.conf.local` holds `xenodm_flags=-config /etc/kulea/xenodm/xenodm-config` and `sshd_flags=NO`. The process list shows `xenodm -config ...`, `X :0 vt05 -auth ...` and `xenodm: :0`. The sign-in screen is the project's (capture [`signin-main-login-shown.png`](./evidence/captures/signin-main-login-shown.png): dark ground, white text, greeting "kulea OS (Return: desktop, F1 or Ctrl+Return: terminal only)"). After the sign-in of `tester` the log of `xenodm` says `executing session /etc/kulea/xenodm/Xsession` and `xfce4-session` of `tester` runs with `xfwm4`, `xfce4-panel`, `xfdesktop`, `xfsettingsd`, `xfce4-screensaver`, `xfce4-power-manager`, `xfce4-notifyd`. Evidence: [`signin-main-job.txt`](./evidence/signin-main-job.txt).

**S-2.** The nine files `GiveConsole`, `TakeConsole`, `Xreset`, `Xresources`, `Xservers`, `Xsession`, `Xsetup_0`, `Xstartup` and `xenodm-config` under `/etc/X11/xenodm` have the SHA-256 of the same files in `/var/sysmerge/xetc.tgz` at four points: before the installation of the prototype and after it ([`install-job.txt`](./evidence/install-job.txt), "equal to the file set: yes"), at the sign-in screen and after a session ran ([`signin-main-job.txt`](./evidence/signin-main-job.txt)). The checksums are in the evidence (`xenodm-config` `cc95ebd0573074b7...`). No file of `/etc/X11/xenodm` is changed. The files that this task changed outside its directories are listed in section 7.

**S-3.** Not observable in the rig: the item needs a Tier 1 reference machine, which is a computer with a graphics driver and a keyboard of its own. The rig has one virtual machine with a firmware frame buffer. The checks of S-2 that need no hardware are made (above); the check that the nine files of a machine of that kind have the checksums of its file sets is not.

**S-4.** The sign-in of `tester` with the key F1 after the password, and with Ctrl+Return after the password, starts `/bin/sh /etc/kulea/xenodm/Xsession failsafe` with one `xterm` and its shell. `ps` finds no desktop process of `tester`. The window tree has one `xterm`. Captures [`signin-failsafe-failsafe-f1.png`](./evidence/captures/signin-failsafe-failsafe-f1.png) and [`...-ctrl-return.png`](./evidence/captures/signin-failsafe-failsafe-ctrl-return.png). Evidence: [`signin-failsafe-job.txt`](./evidence/signin-failsafe-job.txt).

**S-5.** With `~tester/.xsession` made to be `exit 0`, the session ends at once. The log of `xenodm` shows `executing session`, then `sourcing .../TakeConsole`, then `Starting X server on :0`, and a new `xenodm: :0` greeter with another process number; the window tree shows `xlogin` again. Capture [`signin-exits-login-shown-again.png`](./evidence/captures/signin-exits-login-shown-again.png). Evidence: [`signin-exits-job.txt`](./evidence/signin-exits-job.txt). (An `.xsession` of the user takes the place of the session of the profile; the prototype installs none.)

**S-6.** With the session script moved aside (`Xsession.away` in the listing), the log says `Session "/etc/kulea/xenodm/Xsession" execution failed (err 2)` and an `xterm` of `tester` runs with its shell: the fail-safe client of `xenodm`. No desktop process runs. Capture [`signin-noprog-failsafe-client.png`](./evidence/captures/signin-noprog-failsafe-client.png). Evidence: [`signin-noprog-job.txt`](./evidence/signin-noprog-job.txt).

**S-7.** The key combination is Ctrl+Shift+= (the translation `Ctrl<Key>plus` of the sign-in widget). With the project configuration, `xhost` before the key and in the session after the sign-in prints `access control enabled, only authorized clients can connect`; the key puts a "+" into the field of the account (capture [`signin-main-after-key.png`](./evidence/captures/signin-main-after-key.png)) and nothing else. **Control**, in a snapshot only: with the flags of the release (`rcctl set xenodm flags ""`) the same key makes the greeting read "This is an unsecure session" (a capture in the work area; it shows artwork of OpenBSD and is not committed, [KOS-OPS-06](../../docs/src/operations/licensing.md), section 8), and `xhost` in the session prints `access control disabled, clients can connect from any host`. The control shows that the key does something where the project configuration is not used. The control is a difference from the Handoff (section 7).

**S-8.** At the sign-in screen the account `root` with its correct password (`rig-root-password`, section 3) was typed after the field was cleared. No process of root runs for a session afterwards, the window tree is the sign-in screen only, and the screen shows empty fields (capture [`signin-main-root-refused.png`](./evidence/captures/signin-main-root-refused.png)). `/var/log/authlog` has no line for the attempt. The prototype sets `xlogin.Login.allowRootLogin: false` in `Xresources`. The control is VT-032, observation O-43: the same typing of the rig gives `root` an X session with the configuration of the release. The refusal is therefore shown against a control; only its cause, the setting `allowRootLogin: false`, rests on the file.

**S-9.** `xwininfo -root -tree` at the sign-in screen: one child of the root window, `xlogin` (1219x336), with one child. No window of console messages, no other client. Evidence: [`signin-main-job.txt`](./evidence/signin-main-job.txt). (The profile's `Xsetup_0` does not start the console window of the default script.)

**S-10.** `Xorg.0.log`: `wsfb` is the driver (`Matched wsfb as autoconfigured driver 0`), `wsfb(0): using default device`, `Using "Shadow Framebuffer"`, `linear framebuffer access unavailable` with the hint `Check that you have set 'machdep.allowaperture=1'`, and `(EE) wsfb(0): error in WSDISPLAY_SVIDEO Operation not supported`. `dmesg`: `efifb0 at mainbus0: 1360x768, 32bpp`, `wsdisplay0 at efifb0`. **The aperture setting of the release: `machdep.allowaperture=0`**, `kern.securelevel=1`, and `/etc/sysctl.conf` and `/etc/rc.conf.local` have no aperture setting. The X server therefore runs on the frame buffer through the shadow frame buffer of `wsfb`, with a driver warning that the aperture is closed.

### 6.2 Defaults (D)

**D-1.** `XDG_CONFIG_DIRS=/etc/kulea/xdg:/usr/local/share/kulea/xdg:/etc/xdg` is in the environment of the session (the prototype's session start file sets it; [`defaults-test.log`](./evidence/defaults-test.log)). The files below `/etc/xdg` that the packages install are listed in [`docs-job.txt`](./evidence/docs-job.txt): the panel default (two panels), `xsettings.xml`, `xfce4-session.xml`, `xfce4-keyboard-shortcuts.xml`, five start entries, the menus, `helpers.rc`, `uca.xml` of Thunar and `tumbler.rc`. Observed with the profile ahead of them: `xfce4-panel` takes the one-panel default of the profile (`/panels` has one item; 13 plugins from the profile), `xfce4-session` starts `kulea-xidle.desktop` from `/usr/local/share/kulea/xdg/autostart` together with the entries of `/etc/xdg/autostart`, and `xfconfd` serves the channels of D-2. No component that the profile configures needed another mechanism. Thunar and `tumbler` are not defaults of the profile in KOS-ARC-04, section 3.3: this prototype does not configure them, and they are left. The other defaults of that section (file type associations, preferred applications, keyboard shortcuts, merge or replace) are tried in section 6.6.

**D-2.** `xfconf-query` before any change by the user ([`defaults-test.log`](./evidence/defaults-test.log)): `xfwm4 /general/workspace_count = 2`, `zoom_desktop = true`; `xfce4-notifyd /notification-log = true`; `xfce4-screensaver /saver/enabled = true`, `/saver/idle-activation/enabled = true`, `/saver/idle-activation/delay = 10`, `/lock/enabled = true`, `/lock/saver-activation/enabled = true`, `/lock/saver-activation/delay = 0`; `xsettings /Net/ThemeName = Greybird` and `/Gtk/FontName = Sans 12`; `xfce4-session /general/StartAssistiveTechnologies = true`; `xfce4-desktop` plain background through `monitordefault` (`rgba1 [0.0627, 0.1255, 0.1804, 1.0]`). The package's `xsettings.xml` in `/etc/xdg` has `ThemeName` `Adwaita`: the profile wins. The upstream default of `workspace_count` is not read from `/etc/xdg` (no file there sets it), so the value 2 shows the profile as the source. The first start of the session wrote these files into `~/.config/xfce4/xfconf/xfce-perchannel-xml/` (listed in `defaults-test.log`).

**D-3.** `xfconf-query -c xfwm4 -p /general/workspace_count -s 3` as `tester` gives the effective value 3 and a `xfwm4.xml` in the home directory that holds `workspace_count` 3 ([`session-session.txt`](./evidence/session-session.txt)). The checksums of all files under `/etc/xdg` and `/usr/local/share/kulea/xdg` before and after the session are equal ("no file under /etc/xdg and no default of the profile changed: yes", [`session-job.txt`](./evidence/session-job.txt)).

**D-4.** `gtk-query-settings` (one property a call, from a GTK 3 program of the package) in the session: before, `gtk-theme-name "Greybird"`, `gtk-font-name "Sans 12"`, `gtk-enable-animations TRUE`, `gtk-xft-dpi 98304`; after `xfconf-query` set `/Net/ThemeName` to `Greybird-accessibility`, `/Gtk/FontName` to `Sans 20` and `/Gtk/EnableAnimations` to `false`: `"Greybird-accessibility"`, `"Sans 20"`, `FALSE`. The settings daemon `xfsettingsd` is the only program between the store and the toolkit. Captures [`session-before-change.png`](./evidence/captures/session-before-change.png) and [`session-after-change.png`](./evidence/captures/session-after-change.png) show the larger text and the light panel. The theme variant of increased contrast is `Greybird-accessibility` of the installed theme package (the list of themes is in [`docs-job.txt`](./evidence/docs-job.txt)).

### 6.3 Session services (V)

**V-1 a (Shown).** The plugins of the panel of the profile, read from the settings store: `applicationsmenu`, `tasklist`, `separator`, `pager`, `systray`, `notification-plugin`, `mixer`, `xkb`, `power-manager-plugin`, `clock`, two `launcher`, `actions`. Capture [`session-panel.png`](./evidence/captures/session-panel.png) with one window open: the Applications menu, the window list entry, the pager with two workspaces, the status area, the bell of the notification plugin, the volume control, the keyboard layout flag, the power indicator, the clock, two white boxes (the launchers of variant A, icon names not resolved) and the session menu "Test Account". The network state item is not in the panel: the documents give it to the Session Agent ([KOS-ARC-04](../../docs/src/architecture/desktop.md), section 5.8, item 1), a component that does not exist in Phase 1.

**V-1 b (Not determined).** The indicator of the network state is supplied by the Session Agent, which does not exist yet, so the guest has nothing to show. The row of the Handoff named it as a panel element; that was an error of the Handoff, corrected in the review of 2026-12-14. No trial was made.

**V-2.** Not observable in the rig: the guest has no battery. The power indicator of the panel shows an icon in this guest (capture above); what the indicator shows for a battery at the low level, the notification at that level and the state of charge need a battery that the virtual machine does not present.

**V-3.** `notify-send` (a program of `libnotify`) ends with status 0 and `org.freedesktop.Notifications` has an owner on the session bus (`:1.22`). The popup is shown (capture [`session-notification.png`](./evidence/captures/session-notification.png)); two notifications that do not expire (`notify-send -u critical -t 0` and a call through `gdbus`) are shown in popups that AT-SPI reads ("VT-015 persistent", "VT-015 gdbus", [`session-job.txt`](./evidence/session-job.txt)). The log of the service, `~/.cache/xfce4/notifyd/log.sqlite`, exists with one table `notifications` and **has no row** after each of: the default (`/notification-log true`), `/log-max-size` 100, `/log-max-size-enabled false`, and `/log-level` and `/log-level-apps` at 1/0, 2/0, 1/1 and 0/0. The panel popups of the notification plugin show no log entries ([`session-mixer.txt`](./evidence/session-mixer.txt)). The cause was not found: it may be a default of the service, an artifact of what the observer reads, or a defect. The row is Shown not to hold for the second part, as observed.

**V-4.** The process `xfce4-power-manager` runs, and `org.xfce.PowerManager` has an owner on the session bus (`:1.21`). `upower -e` prints `Cannot connect to upowerd: Could not connect: No such file or directory`, and no system bus runs (R-4). `/xfce4-power-manager/show-tray-icon` is `false`, and the plugin of the panel shows a battery-like icon (capture above). The guest has no battery. What the power manager would offer with the system bus and the UPower daemon is not observed.

**V-5.** Not observable in the rig: the guest has no backlight device. The package installs the helper `xfce4-pm-helper` and `backlight-helper` (policy `org.xfce.power.policy`, R-6); no action of it is observable.

**V-6.** `xfce4-screensaver-command --query` prints `The screensaver is inactive`. The lock request is the signal SIGUSR1 to the `xidle` process of the session; the query then prints `active`. The screen is black until a key is pressed; then the lock dialog "Test Account" with Cancel and Unlock is shown (capture [`session-still-locked.png`](./evidence/captures/session-still-locked.png)). A wrong password typed by the host leaves the query at `active`; the right password gives `inactive` (capture [`session-unlocked.png`](./evidence/captures/session-unlocked.png)). The lock dialog is an Xfce design (the mouse of Xfce and the name of the guest on the bar). In the five measurement runs the screensaver also became active by itself (`The screensaver is active` at the end of 600 s of idle session, about eleven minutes after the start of the session; the profile sets an idle activation of 10 minutes).

**V-7.** The session menu is the plugin `actions`, with the button "Test Account". AT-SPI lists exactly **five** entries: Lock Screen, Switch User, Suspend, Shut Down, Log Out... (captures [`session-menu-1.png`](./evidence/captures/session-menu-1.png)). Suspend and Shut Down are greyed in this session; `tester` is in the groups `tester` and `wheel` and not in `_shutdown` ([`tools-job.txt`](./evidence/tools-job.txt)), and no system bus runs (R-4). The cause of the greyed entries is not determined. There is no Restart and no Hibernate, and the menu has no place for an entry of another program (the plugin knows its own names, [`docs-job.txt`](./evidence/docs-job.txt)). The entries of variant A are two launcher plugins, Suspend and Hibernate, before the session menu, from desktop entries that run `kulea-session-action`. A click on each with the pointer wrote `kulea-session-action: requested: suspend` and `requested: hibernate` to `/var/log/messages` ([`entries-job.txt`](./evidence/entries-job.txt), capture [`entries-entries-after-hibernate.png`](./evidence/captures/entries-entries-after-hibernate.png)). The action belongs to VT-013 and none is performed. A first attempt through the accessible action `click` of the launcher left no log line; the pointer did. The icon names of the two desktop entries (`system-suspend`, `system-hibernate`) are not resolved by the installed icon themes: the buttons show white boxes.

**V-8.** The start entry `kulea-xidle.desktop` of the profile (`/usr/local/share/kulea/xdg/autostart`) ran its program: `/usr/X11R6/bin/xidle` is a child of `xfce4-session` ([`session-job.txt`](./evidence/session-job.txt), V-8). The entries of `/etc/xdg/autostart` ran in the same way (`xfsettingsd`, `xfce4-screensaver`, `xfce4-power-manager`, `xfce4-notifyd`).

**V-9.** The program `t-tray.py` (a GTK 3 `StatusIcon`) prints its own state every 3 s for 30 s: `embedded=True visible=True size=22` ([`session-tray-observer.txt`](./evidence/session-tray-observer.txt)); capture [`session-tray.png`](./evidence/captures/session-tray.png) shows the icon in the tray. The StatusNotifierWatcher of the panel exists on the session bus (`:1.24`) and its list of registered items stays empty; no program that uses that interface was run.

### 6.4 Audio and capture (A)

The tones of [`audio-sound.txt`](./evidence/audio-sound.txt) come from `audio.wav` of the run, which holds what the guest played to the USB audio device of QEMU. The tests make the sound files in the guest (a sine of a stated frequency); `30-audio.py` reads the file as data and states for every second the level and which of the six test frequencies is present.

**A-1.** `firefox-esr` opens `tone-ff.html` (a file of the guest); the window title is "Mozilla Firefox" within 2 s. `sndioctl` shows the stream `app/firefoxesr.level=1.000`. `audio.wav` has 440 Hz from the second 1 to the second 12 at a level of about 10,900. The processes of the guest that deal with sound are `sndiod` and its helper; no PulseAudio, PipeWire or other sound server runs ([`session-job.txt`](./evidence/session-job.txt), R-3 list). What the browser tried to reach: the guest has no route but the rig service (section 3), and the requests that reach the rig service are the polls of the test only ([`audio-http.txt`](./evidence/audio-http.txt): no other request). Which other addresses the browser tried is not observable; no way to the network was opened. The profile of the browser, made in the guest, allows autoplay and sets no update or telemetry.

**A-2.** `mpv` plays 523 Hz, `cvlc` 659 Hz (its log says `using audio output module "sndio"`), `parole` 784 Hz: each has its tone in `audio.wav` at its time, and `sndioctl` lists `app/mpv.level`, `app/vlc.level` and `app/parole.level`. `parole` is much quieter than the others (stream level 0.126, level about 150 of 10,900 in the recording). Evidence: [`audio-job.txt`](./evidence/audio-job.txt), [`audio-sound.txt`](./evidence/audio-sound.txt).

**A-3.** The volume control of the panel (plugin `mixer`): a click with the pointer opens a slider (capture [`audio-volume-popup.png`](./evidence/captures/audio-volume-popup.png)); the wheel over the icon, 3 steps down, changes `output.level` from 0.941 to 0.788 and 3 steps up back to 0.941 (`sndioctl`); the middle button sets `output.mute=1` and again `output.mute=0`. `audio.wav` follows: the tone at 880 Hz is at level 10,888, falls to 9,119 in the seconds of the step down, returns to 10,888, is silent from the second 66 to 70 while muted, and returns at the second 71 ([`audio-sound.txt`](./evidence/audio-sound.txt)). The right button opens a menu with Mute, Run Audio Mixer and Properties (capture [`audio-volume-menu.png`](./evidence/captures/audio-volume-menu.png)). The syslog of the session start has two messages of the plugin: `could not set track to '%s', trying the default track` and `%s: muted` ([`entries-job.txt`](./evidence/entries-job.txt)): the prototype does not set the track of the plugin, and the plugin takes its default.

**A-4.** The plugin's Properties dialog has "Sound card" (one entry, `Sndio Volume Control`) and "Mixer track" (`output`) ([`audio-properties-dialog.txt`](./evidence/audio-properties-dialog.txt), capture [`audio-properties.png`](./evidence/captures/audio-properties.png)). "Run Audio Mixer" starts `xfce4-mixer`, titled "Audio Mixer - Sndio Volume Control": one sound card, the tab "Playback" and the tabs "Capture", "Switches" and "Options" not showing, and tracks for `server`, `output`, `firefoxesr`, `mpv`, `vlc`, `parole` ([`audio-run-mixer-dialog.txt`](./evidence/audio-run-mixer-dialog.txt), [`audio-select-controls.txt`](./evidence/audio-select-controls.txt), captures [`audio-run-mixer.png`](./evidence/captures/audio-run-mixer.png), [`audio-select-controls.png`](./evidence/captures/audio-select-controls.png)). The controls of the server, from `sndioctl` in the same run, are `output.level`, `output.mute`, `server.mode`, `server.device` and one level for each program. **The mixer presents no control for `server.device`**: no entry names a device, and the list of sound cards has the server as its only entry. The device that receives the playback: `server.device=0(USB Audio)`, and the recording of the output of the USB audio device holds the tones. `uaudio0` is the only audio device in the guest (`audio0` to `audio3` are the four device files of `sndiod`). A second device to select was not present, so the selection of another device is not exercised.

**A-5 a (Shown).** With the USB audio device selected, four key presses of `volumedown` change `output.level` from 0.941 to 0.816, and two of `volumeup` to 0.878 (`sndioctl`; one step is 1/32). The tone of 988 Hz follows (level 10,885 before, 9,434 after the keys down, 10,159 after the keys up).The setting `kern.audio.kbdcontrol=1` is the default of the keyboard driver (ADR-0016, section 1, fact 5); the port of the mixer has its key bindings disabled (fact 9), and the change of level is therefore the kernel's.

**A-5 b (Not determined).** The key `audiomute` left `output.mute` at 0. The host sends the key as the QEMU key code `audiomute`; whether that code reaches the kernel as the mute key is not known. No further trial in the rig: it is a check on hardware (decided in the review of 2026-12-14).

**A-6.** Not observable in the rig: the guest has no internal audio device. The Intel HDA device of QEMU, which would be the internal device, gives `azalia0: No codecs found` and no `audio(4)` device (VT-032, [record](../vt-032/record.md), observations O-24 and O-47, and the choice of `usb-audio` in `30-guest.sh`); in the guest of this task the only audio device is `uaudio0` ([`tools-job.txt`](./evidence/tools-job.txt)). No internal device exists to select, and no volume key can be tried with it.

**A-7 a (Shown).** `kern.audio.record` is 0 at the start. `firefox-esr` opens `mic.html` (a file of the guest) with `getUserMedia({audio: true})`; the window title changes to "mic-result: stream with 1 track" **before** the administrator sets `kern.audio.record=1` and again after it ([`audio-job.txt`](./evidence/audio-job.txt), captures [`audio-mic-before.png`](./evidence/captures/audio-mic-before.png), [`audio-mic-after.png`](./evidence/captures/audio-mic-after.png)). A recording of 3 s with `aucat(1)` holds no byte that is not zero after the header in both states. So the browser is not refused with recording off: it receives a stream, and the data are silence, as ADR-0016 (section 1, fact 6) says. 

**A-7 b (Not observable in the rig).** After an administrator turned recording on, no sound can be shown: `uaudio0` has no recording channel (`channels: 2 play, 0 rec`), and the rig has no way to feed sound in. The prompt of the browser for the microphone is turned off in the test profile (`media.navigator.permission.disabled`), a setting of the user profile in the home directory; the confinement of the browser package (the files of the package) is not changed, because the procedure writes no file outside the home directory and the guest list of changes (section 7). The statement of the Handoff that the capture is "refused before" does not match what ADR-0016 says and what was observed.

**A-8.** Not observable in the rig: no camera is attached. The device nodes `/dev/video0` to `/dev/video3` are `crw-------` `root` `wheel`, and `/dev/video` is a link to `video0` ([`tools-job.txt`](./evidence/tools-job.txt)), as VT-039 found; `tester` is in `wheel` but a mode 600 node of `root` is not open to its group, and `tester2` has only its own group. No capture and no access test of a second account is possible without a device.

### 6.5 Resources and privilege (R)

The figures are those of a guest of the rig: 4096 MB, 2 virtual processors, the standard variant of the rig, Greybird, one panel with 13 plugins, with the launcher of the rig (an autostart entry that polls once a second for the test). They are no typical value and no budget (RFC 003, section 5.2; H-003-02, WP-5).

**R-1.** The method: each run starts from the recorded disk state; the sign-in is typed by the host; the session is "ready" when the launcher of the session has written `~tester/.rig/ready` (an autostart entry of the session, so after the session manager started its start entries). The root job looked for that file when the host had answered the sign-in, and it was there at the first look. The reading is taken 60 s after that look, so at least 60 s after the session was ready. Readings by `top -b` (line `Memory`), `vmstat` and `ps`. Five runs:

| Run | Real memory, active/total (`top`) | Free (`top`) | Active virtual, `avm` (`vmstat`) | Resident sizes added up, processes of `tester` (31) | Resident sizes added up, all processes (71) |
|---|---|---|---|---|---|
| 1 | 260M/1750M | 2164M | 259M | 474,260 kB | 596,024 kB |
| 2 | 262M/1752M | 2162M | 261M | 477,356 kB | 597,792 kB |
| 3 | 262M/1751M | 2163M | 261M | 476,276 kB | 597,100 kB |
| 4 | 260M/1749M | 2165M | 259M | 474,880 kB | 594,484 kB |
| 5 | 259M/1749M | 2165M | 259M | 473,956 kB | 595,160 kB |
| Range | 259M to 262M / 1749M to 1752M | 2162M to 2165M | 259M to 261M | 473,956 to 477,356 kB | 594,484 to 597,792 kB |

The sum of the resident sizes counts a shared page for each process that holds it; it is an upper bound, not the memory in use. `top` shows `Cache` 662M to 663M and no swap in use in every run. Evidence: [`measure-1-job.txt`](./evidence/measure-1-job.txt) to `measure-5-job.txt`.

**R-2.** The period is 600 s, from 1 s after the reading of R-1, with nothing typed and nothing started: `vmstat 60 11` prints 11 lines, the first is the average since the start and is not used; the 10 intervals of 60 s have `us 0 sy 0 id 100` in **every interval of all five runs**. The percentages of `vmstat` are whole numbers of the two processors together. The second observer is the cumulative processor time of the processes (the `TIME` column of `ps`, 10 ms steps), summed before and after the period:

| Run | Processes of `tester` | All processes |
|---|---|---|
| 1 | 0.08 s | 0.34 s |
| 2 | 0.08 s | 0.35 s |
| 3 | 0.04 s | 0.29 s |
| 4 | 0.11 s | 0.40 s |
| 5 | 0.08 s | 0.39 s |
| Range | 0.04 to 0.11 s | 0.29 to 0.40 s |

0.29 s to 0.40 s of 1,200 s of processor capacity of two processors is 0.024 to 0.033 percent. The sum counts the processes that exist at both readings; a process that ended in the period is not in it. In the ninth interval of every run the counters of `vmstat` rise (about 1,015 faults against 410, 330 system calls against 263): this is the interval in which the screen lock and the screensaver became active (the query at the end prints `The screensaver is active`); it is inside the period. The launcher of the rig, which runs `sleep 1` in a loop, is part of the figures (its `TIME` after the period is 0.15 s).

**R-3.** [`session-job.txt`](./evidence/session-job.txt), R-3: 30 s after the test of the session, the process list of the guest. The system services started by `rc.d` are `cron`, `dhcpleased`, `ntpd`, `pflogd`, `resolvd`, `slaacd`, `smtpd`, `sndiod`, `syslogd` and `xenodm`; `rcctl ls on` also lists `check_quotas`, `library_aslr` and `pf`. The session of `tester` starts 31 processes with the launcher of the rig: `xfce4-session`, two `dbus-daemon` (one `dbus-launch` for the session bus, one for AT-SPI) with `dbus-launch`, `at-spi-bus-launcher`, `at-spi2-registryd`, `xfconfd`, `ssh-agent`, `gpg-agent`, `xfwm4`, `gvfsd` with `gvfsd-metadata` and `gvfsd-trash`, `xfsettingsd`, `dconf-service`, `xfce4-panel` with six plugin wrappers, `Thunar --daemon`, `xfdesktop`, `xidle`, `xfce4-screensaver`, `xfce4-power-manager`, `xfce4-notifyd`, and the launcher of the rig with its `sleep`. The processes of the display manager are `xenodm`, `X :0`, its privileged part and the greeter.

**R-4.** No `polkitd`, no `polkit-agent-helper`, no `console-kit-daemon`, no `upowerd`, no `messagebus` and no system `dbus-daemon` run in the default session ([`session-job.txt`](./evidence/session-job.txt), R-4); `apmd` does not run either. The only message buses are the two of `tester`. What could start each is present: the packages `polkit-127p0`, `consolekit2-1.2.7p0`, `upower-1.91.3` and `dbus-1.16.2p1v0` are installed, the `rc.d` scripts `messagebus` and `apmd` exist, and the service files `org.freedesktop.PolicyKit1.service`, `org.freedesktop.ConsoleKit.service` and `org.freedesktop.UPower.service` for the activation of the system bus exist. All three are started by the system bus when a client calls their name; **no system bus runs in this guest**, because the prototype changes only the flags of `xenodm` (Handoff, rule 2), and `messagebus` is not enabled in the base system. KOS-ARC-04, section 5.1, and KOS-ARC-07, sections 2.2 and 2.3, put the system bus and `apmd` in the default service set. Decided in the review, 2026-12-14: design rule 2 of the Handoff was wrong; a new recorded state with `messagebus` and `apmd` on is made and R-3, R-4, V-4, V-7, R-1 and R-2 are repeated in it (section 6.6). What is observed here is the guest without the two services.

**R-5.** The files below the file systems of the guest with the set-user-ID or set-group-ID bit, each with the owner of its package or "base" (the list is in [`session-job.txt`](./evidence/session-job.txt), R-5; the name of the package is printed twice by the procedure). The files of the base system are the same kind as in the file sets (`ping`, `su`, `doas`, `passwd`, `xterm`, `lock`, `crontab` and the others in the list). The files that the package set adds:

| File | Mode, owner, group | Package |
|---|---|---|
| `/usr/local/bin/pkexec` | `-rwsr-xr-x` `root` `bin` | `polkit-127p0` |
| `/usr/local/lib/polkit-1/polkit-agent-helper-1` | `-rwsr-xr-x` `root` `bin` | `polkit-127p0` |
| `/usr/local/libexec/dbus-daemon-launch-helper` | `-rwsr-x---` `root` `_dbus` | `dbus-daemon-launch-helper-1.16.2` |
| `/usr/local/libexec/libgtop_server2` | `-r-xr-sr-x` `root` `kmem` | `libgtop2-2.41.3p5` |
| `/usr/local/libexec/xfce4-screensaver-ask-pass` | `-rwxr-sr-x` `root` `auth` | `xfce4-screensaver-4.20.2p0` |

**R-6.** The authorization files of the installed packages (listing in [`session-job.txt`](./evidence/session-job.txt), R-6). `/etc/polkit-1/rules.d` is empty and `/usr/local/etc/polkit-1/rules.d` does not exist. The policy files are in `/usr/local/share/polkit-1/actions`: `org.freedesktop.consolekit.policy` (`consolekit2`), `org.freedesktop.policykit.policy` (`polkit`), `org.freedesktop.upower.policy` (`upower`), `org.xfce.mousepad.policy` (`mousepad`), `org.xfce.power.policy` (`xfce4-power-manager`), `org.xfce.session.policy` (`xfce4-session`), `org.xfce.thunar.policy` (`thunar`). The rule files are in `/usr/local/share/polkit-1/rules.d`: `10-openbsd-consolekit.rules` (`consolekit2`), `50-default.rules` (`polkit`), `org.freedesktop.upower.rules` (`upower`). Which grant an action without authentication:

| File | What it grants without authentication |
|---|---|
| `org.freedesktop.consolekit.policy` | `allow_active` yes for `system.stop`, `restart`, `suspend`, `hibernate`, `hybridsleep` (the `-multiple-users` actions need `auth_admin_keep` in the policy file; the rule file below answers them with yes for a member of the group) |
| `10-openbsd-consolekit.rules` | `YES` for stop and restart for a local, active member of `_shutdown`; `YES` for suspend, hibernate and hybridsleep for a local, active member of `wheel`; others `AUTH_ADMIN` and `AUTH_ADMIN_KEEP`. This rule file replaces the `yes` of the policy by `AUTH_ADMIN` for a user who is not in the group |
| `org.freedesktop.upower.policy` | `allow_active` yes for `enable-charging-limit` |
| `org.xfce.power.policy` | `allow_active` yes for `backlight-helper` and `xfce4-pm-helper` |
| `org.xfce.session.policy` | `allow_active` yes for `xfsm-shutdown-helper` |
| `org.freedesktop.upower.rules` | `YES` for the `login1` actions that ignore inhibitors, for the subject `root` only |
| `org.xfce.mousepad.policy`, `org.xfce.thunar.policy` | no grant: `no` for any, `auth_admin` for the active session |
| `org.freedesktop.policykit.policy` | no grant: `auth_admin` for `exec` |
| `50-default.rules` | no grant: names `unix-group:wheel` as the administrators |

Whether the program behind an action runs as root is a property of that program and is not read in this run (by the design of the packages, `pkexec` runs a helper as root, and ConsoleKit2 and UPower are daemons of the system bus). No daemon of them runs in the guest (R-4), so none of these grants takes effect in a default session of this guest.

## 7. Differences

Differences from the Handoff H-003-02, each with its reason.

1. **The stages run as jobs of root through an agent, not as typed stages on the text console.** The base guest `vt032-g` has `xenodm` enabled, so a sign-in on the console lands in an X session and typed stages cannot run. Every stage (`packages`, `docs`, `install`, `tools`) is a shell file that the host offers on a second disk and a program of the guest runs as root. The job prints its output to the serial port, and the host keeps it.
2. **The stage `install` changes more files of the guest than the profile.** All are listed in `job-install.sh` and were printed in [`install-job.txt`](./evidence/install-job.txt): (I-1) the files of `profile/` below `/`; (I-2) the flags of `xenodm` in `/etc/rc.conf.local` through `rcctl(8)`, the one change that the Handoff allows outside the assigned directories; (I-3) `~tester/.xsession` is moved to `/root/rig/tester.xsession.saved`, because a `.xsession` takes the place of the session of the profile; (I-4) the agent of this task, `/root/rig/agent15.sh`, and the line of `/etc/rc.local` that starts it in place of the agent of VT-032; (I-5) the account `tester2`. Of these, I-4 changes a file of the base system, `/etc/rc.local`, that is rig infrastructure and not a product file; no file under `/etc/X11/xenodm` is changed (S-2). The packages add their files in the way of `pkg_add(1)`.
3. **The stage `install` ran four times.** Run 1 used the agent of VT-032 (classic mode) and worked; run 2 failed, because the guest already had the agent of this task and the host waited for the signal of the old one; the rig restored the recorded state automatically; runs 3 and 4 followed the first and the second revision of the prototype (commits `510d781` and `ff89e47`). The recorded state is that of run 4. The prototype is a commit of its own before the first run that uses it (`2b498b8`).
4. **Exploratory runs preceded the final runs.** The procedure files were written and corrected in runs of `probe`, `defaults`, `panel`, `session`, `signin-*`, `audio` and `tools` from snapshots of the recorded state, some with `VT015_OVERLAY=1` (the working tree of the prototype unpacked in the snapshot of the run only, so that a revision could be tried before it was committed). They are not evidence and have a lower number than the run of the same name in section 5. The recorded state is never written by a run of a row (checked after every run).
5. **Every job clears the old settings of `tester` in its snapshot.** The home directory of `tester` in `vt032-g` holds Xfce settings of VT-032, which would hide the defaults of the profile. `fresh_home` of `job-lib.sh` removes `.config/xfce4`, `dconf`, `Thunar`, caches and the rig's marker files at the start of each job, in the snapshot of the run.
6. **A control with the release configuration (S-7).** To show that the key combination does something where the project configuration is not used, the run `signin-main` sets the flags of `xenodm` to the default (`rcctl set xenodm flags ""`) in its snapshot, signs in, and reads `xhost`. The Handoff prohibits using the release configuration in place of the prototype; the control is in addition to the observation with the prototype, in the snapshot only, and no row rests on it alone. Decided in the review, 2026-12-14: acceptable and wanted. The prohibition is against the release configuration in place of the prototype; a control beside the observation, in a snapshot, gives a row of the kind "has no effect" its meaning. Its capture stays out of the repository.
7. **Pointer events for A-3, A-4 and V-7.** The panel is operated with events of the USB tablet of the guest (`input-send-event` of QMP, a facility of VT-032); in exploratory runs the accessible action of AT-SPI did not change the volume (the slider moved, the level of `sndioctl` did not) and did not run the launcher. No file of the rig is changed.
8. **The test profile of the browser turns off the prompt for the microphone** (`media.navigator.permission.disabled`), allows autoplay, and turns off the updates and the data reporting. The Handoff says the confinement configuration of the browser package is left unchanged; it is (no package file is written), and the prompt is a preference of the user profile that the guest makes in the home directory of `tester`.
9. **Extra runs.** The stages `docs` and `tools`, and the runs `entries` (V-7) and `tools-2` (the groups), are additions to the Handoff's list of steps. They read, or click, and add no row.
10. **The packages.** The request is the one of the Handoff (`firefox-esr`, `mpv`, `vlc`, `parole`, `xfce4-power-manager`, `xfce4-xkb`); `consolekit2` and `upower` came as dependencies. The mirror of the rig lacked dependencies on the first three rounds of `pkg_add` and the host added each from the verified copy (`22-packages.sh missing`); every package that was asked for was in that copy, so no package is missing from the mirror.

### Choices that the specification leaves open

Where the documents leave a choice open, the prototype states it (RFC 003, section 5.3, rule 2).

| Choice | Made | Why |
|---|---|---|
| Name of the session start file | `/usr/local/libexec/kulea/xfce-session` | KOS-ARC-08, section 3.1, assigns the directory `/usr/local/libexec/kulea/` to the session programs, not the name; the name is proposed for KOS-ARC-08. |
| Search path of the configuration | `XDG_CONFIG_DIRS=/etc/kulea/xdg:/usr/local/share/kulea/xdg:/etc/xdg`, set by the session start file | KOS-ARC-08, section 8.1, names the directory of the administrator and the defaults of the profile; the directory of the user precedes the list by itself. |
| Steps 4 to 6 of the session script (language, keyboard layout, input method) | Not in the prototype | They belong to other tasks (VT-019); no row of this task needs them. |
| The session bus | `dbus-launch --sh-syntax --exit-with-x11`, as the readme files of the packages say | The default way on the release. |
| Variant A | No option for ConsoleKit; entries of Suspend and Hibernate as two launcher buttons | Rule 3 of the Handoff; the plugin `actions` cannot take entries of another program (V-7). |
| The lock request receiver | `xidle` as an autostart entry of the profile (`kulea-xidle.desktop`), with `-no -program "xfce4-screensaver-command --lock"` | KOS-ARC-04, section 5.2, step 1. The entry's name begins with `kulea-` for the distribution layer; the prototype puts it in the defaults directory of the profile. |
| The desktop background | A plain colour (`#10202e`), by `monitordefault` | No artwork is committed; NFR-LIC-006. |
| The sign-in screen | White text on a plain colour; the greeting names F1 and Ctrl+Return | Artwork of the project is not part of this task. |
| Account name of the guest | `tester` with the groups `tester` and `wheel`; `tester2` with its own group | The accounts of VT-032 and the second account that A-8 needs. |

## 8. Limits

- **One virtual machine.** The figures and the behavior are those of a guest of the rig: 2 virtual processors, 4096 MB, a firmware frame buffer, a USB audio device, no battery, no backlight, no camera, no internal audio device, no other network than the rig service. R-1 and R-2 are five runs of the same guest; the range is the range of those five. No typical value, no budget.
- **D-1 and D-2 cover what the prototype configures.** Panel, session start entries, and the channels `xfwm4`, `xsettings`, `xfce4-notifyd`, `xfce4-screensaver`, `xfce4-desktop` and `xfce4-session` were exercised first; the associations, the preferred application, a keyboard shortcut and the merge are in section 6.6. Thunar (`uca.xml`), `tumbler.rc` and the settings of the power manager are not configured by the prototype and not tried. The result "no component needing another mechanism" is for the components tried.
- **The first runs are of a guest without `messagebus` and `apmd`.** The documents put both in the default service set (KOS-ARC-07, sections 2.2 and 2.3); the Handoff, as issued, allowed the flags of `xenodm` only. R-4, V-4, the greyed entries of V-7, R-1 and R-2 of sections 6.1 to 6.5 are of that guest, and are named so; the figures of the default service set are in section 6.6.
- **V-3: the cause is not found.** The log of `xfce4-notifyd` stays empty in the settings that were tried; the source of the service was not read, and no other client of the service, no other setting file and no version of the package were tried.
- **V-1: the network state item** is the Session Agent's and is not in the panel; the record does not show where it will be.
- **A-3 and V-7: the tree of AT-SPI is intermittent** (a button of the panel is found in some attempts and not in others); the recorded runs found every element that a statement rests on, and the pointer events of the host do not depend on the tree. The failed attempts are not evidence.
- **A-4:** a second audio device was not present, so the selection of another device is not exercised.
- **A-5:** the mute key was sent as one QEMU key code; whether the kernel received the mute key was not checked. The volume keys up and down were.
- **A-7 and A-8:** the guest has no way to take sound or video in; no non-silent stream was produced, and no frame of a camera. The browser's requests to addresses other than the rig service cannot be seen.
- **V-9:** only the embedded tray icon (XEmbed) was run; a program that uses the StatusNotifier interface was not. The watcher of the panel exists.
- **R-2:** the sum of the processor time counts the processes that exist at both readings; the interval of `vmstat` is whole percent. The launcher of the rig is part of the figures. The idle lock became active inside the period.
- **S-8:** the refusal is shown; the setting `allowRootLogin: false` is its cause by the file only, because the attempt was not repeated with the default.
- **S-7:** the access control is read with `xhost` in the session; the key combination was typed with the host's key events (QEMU key codes for Ctrl, Shift and the equals key).
- **Captures:** the control capture of S-7 shows artwork of OpenBSD and stays in the work area. Captures that show the guest's name (`rig.my.domain`, the default name of the guest) are of the guest display only. No capture shows anything but the guest display.
- **The processes of the rig** (the agent, the launcher, `sleep`) are in the process lists; R-3 states which they are.

## 9. Proposed consequences

Each item names the statement of a document, what was observed, and the proposed correction. Rows that are Shown and agree with the documents are not repeated. No result contradicts a fact of section 1 of ADR-0009, ADR-0011 or ADR-0016: **no reason to reopen** an ADR. The statements below are in KOS-ARC-04 (desktop) unless another document is named.

1. **V-3: Shown not to hold.** Section 5.3: "The profile enables the notification log, and the panel plugin lists logged notifications until they are dismissed (FR-DSK-011). VT-015 establishes the behavior of the log." Observed: the popup is shown, and the log has no row in every setting tried; the plugin lists nothing. Correction: state that the log, as the package `xfce4-notifyd` 0.9.7p0 behaves with `/notification-log` true, does not list the notifications in the rig, and that FR-DSK-011 is open; assign the cause to a follow-up task (the source of the service, its other settings), or choose another place for the list of notifications (the Session Agent).
2. **V-7: the entries of variant A.** Section 5.1 (power paragraph): "VT-015 fixes their place in the panel layout, which presents them together with the entries of Xfce as one session menu." The plugin `actions` takes no entry of another program. Correction: the entries of variant A are two launcher buttons before the session menu (observed; each runs the session action command), or the project builds its own plugin, or variant B is adopted; the architecture role decides. The icons of the two desktop entries (`system-suspend`, `system-hibernate`) are not resolved by the installed themes (white boxes): the profile uses icon names that the installed themes have, or installs icons.
3. **V-7: the entries of the Xfce session menu.** Section 5.1: "The session menu of FR-DSK-003 offers Lock, Sign out, Suspend, Restart, and Shut down. It offers Hibernate on a computer whose installation is prepared for hibernation." Observed: five entries, Lock Screen, Switch User, Suspend, Shut Down, Log Out; no Restart; no Hibernate; Suspend and Shut Down greyed in the session. Correction: the statement describes the target menu and not the menu of the plugin `actions`; say which entries of Xfce the profile keeps, and what produces Restart and Hibernate.
4. **A-4: the mixer presents no device control.** Section 5.4: "If VT-015 shows that the mixer does not present the device control, Settings presents it." The condition is shown: the mixer and its plugin present one sound card (the server) and no device selection. Correction: Settings presents the control for `server.device` (no privilege needed). The prototype should set the track of the mixer plugin in the panel default (the plugin logs that it could not set its track and took the default).
5. **A-7: the wording of the Handoff.** ADR-0016, section 1, fact 6 and section 8.6 are consistent with the observation: with `kern.audio.record` 0 the browser receives a stream and silence, not a refusal. The user guide and Settings (OP-35) should say that "recording off" gives silence and no error, so that a user is not told that the microphone is missing. A record with a source of sound needs hardware (Q-AUDIO) or a rig that feeds sound in.
6. **R-4: the default service set.** Section 5.1: "With the system message bus running, the daemons of polkit and ConsoleKit2 are startable on demand in both variants. VT-015 records which of them run in a default session." Observed: none runs, because no system bus runs in the guest. Correction: state in the record of the default service set that `messagebus` is part of the set (KOS-ARC-04, section 5.1) and run the rows R-3, R-4, V-4 and V-7 with it, in a follow-up.
7. **R-5: the set-user-ID and set-group-ID files that the package set adds** are `pkexec` and `polkit-agent-helper-1` (`polkit`), `dbus-daemon-launch-helper` (`dbus-daemon-launch-helper`), `libgtop_server2` (`libgtop2`, group `kmem`) and `xfce4-screensaver-ask-pass` (`xfce4-screensaver`, group `auth`). The documents that list the privileged programs of the default installation (KOS-SEC-03, the deviation register) take these five.
8. **R-6: grants without authentication.** The policy files give `allow_active` yes for the stop, restart, suspend, hibernate and hybridsleep actions of ConsoleKit2, `enable-charging-limit` of UPower, `backlight-helper` and `xfce4-pm-helper` of the power manager, and `xfsm-shutdown-helper` of the session manager. The rule file `10-openbsd-consolekit.rules` gives YES to members of `_shutdown` (stop, restart) and of `wheel` (suspend, hibernate) when local and active, and AUTH_ADMIN or AUTH_ADMIN_KEEP to others. In the Xfce profile the account `tester`, a member of `wheel`, would suspend and hibernate without authentication where the daemons run. ADR-0008 (§8.10) and KOS-SEC-03 take this list; variant B relies on these rules.
9. **Artwork (NFR-LIC-006; section 3.3, "Artwork").** The lock screen of `xfce4-screensaver` shows the mouse of Xfce on its default background (capture [`session-still-locked.png`](./evidence/captures/session-still-locked.png)). The profile has to replace it, or the permission is recorded in KOS-OPS-06, section 8. The other artwork of the packages (the button of the Applications menu, the icon themes) was not examined for its origin.
10. **D-1: record the components.** Section 3.3, item 4: "VT-015 establishes that each Xfce component reads its defaults through the search path, and records the components for which another mechanism is needed." Observed for panel, session start entries and six channels of the settings store; none needed another mechanism among those; the components that the prototype does not configure were not tried (section 8). Correction: state the result for those components, and add the others when the profile configures them.
11. **V-1 b: the network state item.** Section 5.8, item 1 (the Session Agent) and FR-DSK-004: the Session Agent supplies the indicator, and it does not exist yet, so the panel of the profile has none and the part is Not determined. The row of the Handoff that named it as a panel element was an error of the Handoff (corrected in the review). Correction: none in the documents.
12. **S-10: the aperture.** KOS-PMG-04 asks for the X server on a firmware frame buffer with the aperture setting of the baseline release. It is `machdep.allowaperture=0`, and `wsfb` falls back to the shadow frame buffer with a warning; the documents may state this as the setting that the profile does not change.
13. **The session start file name** `/usr/local/libexec/kulea/xfce-session` is proposed for KOS-ARC-08, section 3.1.
14. **A-5: the mute key.** ADR-0016, section 1, fact 5, says the keyboard driver adjusts the level of the first audio device. Observed for volume up and down; the mute key had no effect in the rig. A check on hardware (HW-006) is proposed.
15. **R-1 and R-2** are measurements of one guest of the rig. For NFR-PRF-004 and VT-041 the method is stated (the moment of the reading, the period, the tools); the figures are not budgets.
