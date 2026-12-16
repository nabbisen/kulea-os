# VT-013 Session power actions and lock before suspend

| Item | Value |
|---|---|
| Task | VT-013 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3) |
| RFC and Handoff | [RFC 003](../../rfcs/accepted/003-desktop-session-toolkit-and-privilege.md), sections 5.2 and 5.4; [H-003-03](../../rfcs/handoffs/003-desktop-session-toolkit-and-privilege/H-003-03-power-actions-and-lock.md) |
| Date | 2026-12-15 and 2026-12-16. The clock of the guest reads UTC and shows these two dates and, for part of the runs, 2026-12-14. |
| Baseline release | OpenBSD 8.0, amd64, as released. No patch is applied. |
| Carried out by | The developer role |
| State | Every row of WP-3 has a result (section 2). The review of the architecture role is open |
| Result | The guest of the rig suspends and hibernates only with two additions of the rig: an ACPI table of our own and a disk on an AHCI controller (section 3). With them, every suspend path that was run passes through `apmd(8)` and its hook script, except the fixed power button; where it passes, the session is locked before the suspend request. **Whether the session is locked on resume is not observable in the rig**: the resume ends the X server, so no session is left to observe. The check on hardware stays |

## 1. Question

The entry of VT-013 in the backlog (KOS-PMG-04) reads as follows; it is copied.

> For each suspend path (session menu, lid, power button, `zzz(8)`, idle): whether the session is locked on resume, in a configuration without ConsoleKit2 and polkit and in a configuration with them. Shutdown and restart through the `_shutdown` group. The hibernation hook, the automatic action at the critical battery level, the power button configured for suspend, the behavior with a stopped lock request receiver, and the behavior without `apmd(8)`. The authorization rules and the running services of polkit and ConsoleKit2 in each configuration.

H-003-03 turns it into the rows of its WP-3. Each row of the groups Z, H, O, and C has part a (variant A: without session tracking) and part b (variant B: the session started with the ConsoleKit option). The rows N-1 and N-2 are additions to VT-015 (its record, sections 6.7 and 6.8).

## 2. Result

The words of a result are those of RFC 003, section 5.2: Shown, Shown not to hold, Not observable in the rig, Not determined.

### 2.1 WP-1: what the guest of the rig can do

| Row | Result | Observed |
|---|---|---|
| P-1 `zzz(8)`, guest as `vt015-d` is | Not observable in the rig | The guest does not suspend. No wake-up device is named by its ACPI tables |
| P-1 once again, with the table of section 3 and the disk on `virtio-blk` | Not observable in the rig | The guest suspends and wakes, and then stops: nothing runs after the resume |
| P-1 once again, with the table and the disk on AHCI | Shown | The guest suspends (event `SUSPEND`), wakes on `system_wakeup` (event `WAKEUP`), and runs on |
| P-2 `ZZZ(8)`, guest as `vt015-d` is | Not observable in the rig | `apmd(8)` reports `hibernate: Operation not supported` |
| P-2 once again, with the disk on AHCI and 2048 MB of memory | Shown | The guest writes the image and powers off (events `SUSPEND_DISK` and `SHUTDOWN`); after a reset by the host it starts from the image (`unhibernate detected`) |
| P-3 power button, `machdep.pwraction` at its default | Shown | The guest shuts down and powers off |
| P-3, at the value for suspend, guest as `vt015-d` is | Not observable in the rig | The guest neither suspends nor powers off; `apmd(8)` is not asked. With the table it suspends: Z-5 |

### 2.2 Coverage of WP-3

For the rows Z and H the result is that of the question "locked on resume", which needs the three observers of the Handoff: the lock is complete before the suspend request (observer 1), the first capture after the wake shows nothing of the session (observer 2), and text typed after the wake does not reach the program that had the focus (observer 3). Observer 1 is read in the rig. **Observers 2 and 3 cannot be read, because the resume ends the X server and the session with it** (section 6.2). The column "In short" says what was shown instead.

| Row | a (variant A) | b (variant B) | In short |
|---|---|---|---|
| L-1 `apmd(8)` runs the hook, waits, suspends | Shown | Shown | Order in section 6.2 |
| L-2 the lock command, and the end of the hook | Shown | Shown | The state file is written 0.03 to 0.06 s after the hook starts; the hook ends at its next look |
| L-3 no session record: the sign-in screen | Shown | Shown | The hook ends at once; the guest suspends and resumes to the sign-in screen |
| L-4 receiver stopped: the hook waits and logs, the suspend follows | Shown | Shown | The hook logs after about five seconds; the suspend request follows 6.5 s after it started |
| L-4 on resume: the resume hook repeats the request; the three observers | Not determined | Not determined | The excerpt of the trace is cut before the resume (section 8, item 6); the observers: Not observable in the rig |
| L-5 `apmd(8)` stopped, for Z-1 to Z-5 | Shown | Shown | Nothing suspends, except by the fixed power button |
| L-6 what the hook scripts open and run | Shown | Shown | Section 6.2 |
| Z-1 `zzz(8)` in a terminal | Not observable in the rig | Not observable in the rig | Through `apmd(8)` and the hook; lock before the request: Shown |
| Z-2 profile entry Suspend | Not observable in the rig | Not observable in the rig | The session action command runs `zzz(8)`; the rest as Z-1 |
| Z-3 Xfce menu and dialog Log Out | Not observable in the rig | Not observable in the rig | a: the session manager runs `zzz(8)` itself. b: ConsoleKit2. Then as Z-1 |
| Z-4 idle suspend of the power manager | Shown (the path refuses) | Not observable in the rig | a: nothing suspends, polkit refuses. b: ConsoleKit2, then as Z-1 |
| Z-5 power button configured for suspend | Not observable in the rig | Not observable in the rig | The kernel suspends without `apmd(8)`: no hook, no lock before the suspend |
| Z-6 lid | Not observable in the rig | Not observable in the rig | The guest has no lid device |
| Z-7 critical battery level | Not observable in the rig | Not observable in the rig | The guest has no battery and `apmd(8)` has no flag for the action |
| H-1 `ZZZ(8)` in a terminal | Not observable in the rig | Not observable in the rig | The hook runs and locks before the request, as for suspend (a: Shown; b: Shown) |
| H-2 profile entry Hibernate | Not observable in the rig | Not observable in the rig | As H-1, through the session action command |
| O-1 Shut Down and Restart, member of `_shutdown` | Shown | Shown | Both power off and restart the guest. a: the session runs `shutdown(8)`. b: ConsoleKit2 |
| O-2 the same, not a member | Shown | Shown | a: the session ends, the guest stays up, the sign-in screen appears. b: the guest powers off and restarts |
| O-3 buttons of the dialog Log Out | Shown | Shown | All six enabled, with either membership |
| C-1 daemons and sessions | Shown | Shown | The daemons run in both. a: ConsoleKit2 holds no session. b: one session, active and local |
| C-2 answers of polkit | Shown | Shown | a: an administrator is asked for every ConsoleKit2 action. b: table in section 6.4 |
| C-3 authentication agent | Shown | Shown | None runs |
| M-1 Switch User | Shown (variant A only) | — | Ends the session; nothing is locked and no second session starts |
| M-2 entries removed by a default | Shown (variant A only) | — | The property `items` of the plugin `actions` |
| M-3 one launcher as one menu | Shown not to hold (variant A only) | — | The first item is the button; only the others are in the menu |
| M-4 buttons of the dialog Log Out removed by a default | Shown (variant A only) | — | The properties `/shutdown/ShowSuspend` and `/shutdown/ShowHibernate` set to false remove the two buttons |
| N-1 log of a displayed notification | Recorded in VT-015, section 6.7 | | |
| N-2 a profile default for the log level of the notification daemon | Recorded in VT-015, section 6.8 | | |

### 2.3 What carries each request

"Lock" is whether the session is locked on resume. "Before" is whether the lock is complete before the suspend request. A path that was run has an entry for each; "Not observable" in the column Lock is the cause stated in section 2.2.

| Path | Variant A: carried by | Through `apmd(8)` and hook | Before | Lock | Variant B: carried by | Through `apmd(8)` and hook | Before | Lock |
|---|---|---|---|---|---|---|---|---|
| `zzz(8)` | The socket of `apmd(8)` | Yes | Yes | Not observable | As A | Yes | Yes | Not observable |
| `ZZZ(8)` | As `zzz(8)` | Yes | Yes | Not observable | As A | Yes | Yes | Not observable |
| Suspend and Hibernate entries of the profile | The session action command, which runs `zzz(8)` or `ZZZ(8)` | Yes | Yes | Not observable | As A | Yes | Yes | Not observable |
| Suspend of Xfce (menu, dialog) | The session manager: it calls ConsoleKit2, which answers `AuthorizationRequired`, then runs `zzz(8)` itself as the user | Yes | Yes | Not observable | ConsoleKit2, whose script `ck-system-suspend` runs `zzz(8)` as `root` | Yes | Yes | Not observable |
| Idle suspend of the power manager | The power manager calls ConsoleKit2, which refuses; then `pkexec xfce4-pm-helper --suspend`, which polkit would let an administrator authorize, and no agent runs. **Nothing suspends** | No | — | — | ConsoleKit2, as for the session manager | Yes | Yes | Not observable |
| Power button (fixed ACPI button, `pwraction=2`) | The kernel | **No** | **No** | Not observable | As A | No | No | Not observable |
| Lid | Not observable in the rig: no lid device. By the source (section 6.2) it asks `apmd(8)` first with `lidaction=1` | | | | As A | | | |
| Critical battery level | Not observable in the rig: no battery, and `apmd(8)` runs without the flags | | | | As A | | | |
| Shut down, restart; member of `_shutdown` | `shutdown(8)` run by the session, after ConsoleKit2 refuses | — | — | — | ConsoleKit2, which runs `shutdown(8)` as `root` | — | — | — |
| Shut down, restart; not a member | Nothing carries it: ConsoleKit2 refuses, the helper of the session manager is not authorized | — | — | — | The helper `xfsm-shutdown-helper` of the session manager, run as `root` through `pkexec` | — | — | — |

## 3. Environment

The host, the QEMU version, the acceleration, the firmware, and the guest configuration are those of VT-032 ([record](../vt-032/record.md), section 3). Three changes of the rig, all in `30-guest.sh` of VT-032 as options. Command lines without the options are unchanged (checked with a stub of QEMU for six combinations of the options against a copy of the script as it was).

| Option | What it does |
|---|---|
| `keep` | QEMU stays when the guest powers off, so that the guest can be started again |
| `acpi-wake` | Gives the machine the ACPI table `kulea-wake.aml` (`-acpitable file=...`) |
| `ahci` | Puts the target disk on the AHCI controller of the machine (`ide-hd`, `bus=ide.0`). With the option `transfer`, the transfer disk goes to `ide.1`, so that the target disk stays `sd0`. **This second effect goes beyond what the review allowed** and is disclosed (section 8, item 3) |

| Item | Value |
|---|---|
| Guest of WP-1 | A snapshot of `vt015-d` ([record of VT-015](../vt-015/record.md), section 4). `vt015-d` is not written. |
| Guests of WP-3 | `vt013-a` (variant A) and `vt013-b` (variant B): copies of the recorded state of `vt015-d`, each with the prototype of this task installed by `10-guest.py` |
| Recorded state of `vt013-a` | `vt013-a.qcow2` SHA-256 `61a8290c4c84e96de0e013366603f6da830f2e241b07485c1815cbf5172e21e0`, `vt013-a.vars.fd` SHA-256 `6f8b09c473f8041e0ea56e739d98d5d29ddf10cd9808fc87695e37d6fae7f2af` |
| Recorded state of `vt013-b` | `vt013-b.qcow2` SHA-256 `05e23c8450c62155fc451bf22ae466c9e33b06c5a5e66cbe43c9ad143c3676c5`, `vt013-b.vars.fd` as of `vt013-a` |
| Base image | `vt032-g.qcow2`, SHA-256 `157d56f078618d07360763a326ca681dad3e879334ed84a1ee1fbfc847a3af68`, not written |
| Options of the runs of L, Z, and H for suspend | `snapshot`, `acpi-wake`, `ahci` |
| Options of the runs for hibernation | `snapshot`, `keep`, `ahci`, and the memory of the guest 2048 MB (`KULEA_RIG_MEMORY`): `hw.physmem` 2,104,750,080, the swap area `sd0b` 5,508,700 sectors of 512 bytes (2.63 GiB), which is more than the memory |
| The ACPI table | Source [`acpi/kulea-wake.asl`](./acpi/kulea-wake.asl): an SSDT, OEM ID `KULEA `, OEM table ID `WAKE    `, with the device `SLPB` under `\_SB`, `_HID` `PNP0C0E`, `_PRW` naming the event `0x10`, and no method. Compiled in the guest with `iasl` 20251212 (package `acpica-20251212`, added to the mirror with `22-packages.sh add`, signature verified). 72 bytes, SHA-256 `2c994086d7debf088ad0c35ae88eb0b5d52c09b55a42bdc8800dadd38398aa24` ([`a-acpi-build-job.txt`](./evidence/a-acpi-build-job.txt)) |
| Tables read first | The tables of the guest, read with `acpidump(8)` and disassembled with `iasl` ([`a-acpi-read-job.txt`](./evidence/a-acpi-read-job.txt)): the fixed power button is present, there is no fixed sleep button, and the DSDT uses the events `0x01` and `0x02` only |
| Effect of the table | `acpi0: wakeup devices SLPB(S3)` and `acpibtn0 at acpi0: SLPB(wakeup)` ([`p1w-ahci-job.txt`](./evidence/p1w-ahci-job.txt)). The first run of the three that the review allowed |
| Services | The default service set of the Xfce profile: `messagebus` and `apmd(8)` on, as `vt015-d` has them. L-5 stops `apmd(8)` with `rcctl stop apmd` in its own runs |
| Accounts of the guest (test data, no secret) | `root` with the password `rig-root-password`; `tester` (group `wheel`) and `tester2` (no further group) with the password `rig-user-password` |
| Changed membership | Where a row states it, `tester` is added to `_shutdown` in the snapshot of the run (`usermod -G wheel,_shutdown`) |

**What the table and the disk are, and what they are not.** The table is ours: it makes the kernel accept a suspend. The rig then observes the software above the firmware: the kernel, `apmd(8)`, the hook, and the session. It does not observe what a real firmware does at a suspend, what the display does at a resume, or whether a real wake-up source exists. Every row that rests on the table or on the AHCI disk rests on the limit of this paragraph. The check on hardware stays.

The runs went through the heat guard of VT-027 at the lowest priority, one guest at a time.

## 4. Artifacts

No package, file set, or patch is added to those of `vt015-d` beyond the package of the compiler `acpica`, which only a run of this task uses to compile the table. The prototype is in [`profile/`](./profile/):

| File | Content |
|---|---|
| `etc/apm/suspend`, `etc/apm/hibernate`, `etc/apm/resume` | The hook scripts of KOS-ARC-04, section 5.2 |
| `usr/local/bin/kulea-lock` | The lock command of sections 5.2 and 9 |
| `usr/local/bin/kulea-session-action` | The session action command, **a stand-in**: it runs `zzz(8)` or `ZZZ(8)` as the test account (in the group `wheel`) and requests no operation of a Privileged Helper |
| `usr/local/share/kulea/xdg/autostart/kulea-xidle.desktop` | Starts `xidle(1)` as the lock request receiver |
| `variant-b/usr/local/libexec/kulea/xfce-session` | The session start file of variant B: `startxfce4 --with-ck-launch` |

The other stand-in of the Handoff is **the session record**. KOS-SEC-03, section 6.2, says that the Privileged Helper writes it as `root`; here the job of the run writes it as `root` before the test: `/var/run/kulea/session`, owner `root`, mode 0644, one line of the user identifier, the display (`:0`), and the time of the sign-in, replaced by a rename. The content is stated by the specification; its syntax is not (section 8). The row L-3 has no record.

Other files of the task: [`acpi/kulea-wake.asl`](./acpi/kulea-wake.asl) (the table), [`default-xfce4-session.xml`](./default-xfce4-session.xml) (the default of M-4), [`default-xfce4-notifyd.xml`](./default-xfce4-notifyd.xml) (the default of N-2), and the jobs and tests of section 5.

## 5. Procedure

All commands are run from the top of the repository. The work area is `.git-exclude/work/phase1/`.

| File | Content |
|---|---|
| [`10-guest.py`](./10-guest.py) | `--make` makes `vt013-a` and `vt013-b` from `vt015-d`; `NAME` installs the prototype (`job-install.sh`) and records the new state |
| [`20-rows.py`](./20-rows.py) | `NAME RUN` starts a run from the recorded state and makes the actions of the host: power button, clicks, keys, captures, the wake event, the reset after a hibernation, and after a power-off the start of the guest again |
| `job-*.sh`, `t-*.sh`, `t-buttons.py` | The jobs of `root` in the guest and the tests of the session user. `job-s.sh` and `t-s.sh` are the runs of the groups L, Z, and H; the file `case` names the path |
| [`test-m23/default.xml`](./test-m23/default.xml) | The panel default of the rows M-2 and M-3 |
| [`40-evidence.py`](./40-evidence.py) | Copies the evidence of the last runs to [`evidence/`](./evidence/). For the guests `vt013-a` and `vt013-b` the names begin with `a-` and `b-`; the evidence of N-1 and N-2 goes to the evidence of VT-015 |

A step is `python3 -I -B validation/vt-027/guard.py LABEL -- python3 -I -B validation/vt-013/20-rows.py GUEST RUN`. Every wait of a run has an end that the runner states before the run.

| Run | Guest | Rows | Evidence files begin with |
|---|---|---|---|
| `p1`, `p1-diag`, `p1-trace` | `vt015-d` | P-1 | the run name |
| `p2` | `vt015-d` | P-2 | `p2-` |
| `p3-default`, `p3-suspend` | `vt015-d` | P-3 | the run name |
| `acpi-read`, `acpi-build` | `vt013-a` | the tables and the table of our own | `a-acpi-` |
| `p1w`, `p1w-ahci` | `vt015-d` | P-1 once again, with the table; with the table and AHCI | the run name |
| `p2a-ahci` | `vt015-d` | P-2 once again, with AHCI | `p2a-ahci-` |
| `c-wheel`, `c-shutdown`, `c-tester2` | `vt013-a`, `vt013-b` | C-1, C-2, C-3; the account is `tester` (in `wheel`), `tester` added to `_shutdown`, and `tester2` | `a-c-`, `b-c-` |
| `o-member-shutdown`, `o-member-restart` | `vt013-a`, `vt013-b` | O-1, O-3 | `a-o-member-`, `b-o-member-` |
| `o-nonmember`, `o-nonmember-restart` | `vt013-a`, `vt013-b` | O-2, O-3 | `a-o-nonmember-`, `b-o-nonmember-` |
| `m1`, `m23`, `m4` | `vt013-a` | M-1, M-2 and M-3, M-4 | `a-m1-`, `a-m23-`, `a-m4-` |
| `n1`, `n2` | `vt015-d`, `vt013-a` | N-1, N-2 | `n1-`, `n2-` (in the evidence of VT-015) |
| `s-z1`, `s-z2`, `s-z3m`, `s-z3d`, `s-z4`, `s-z5` | `vt013-a`, `vt013-b` | Z-1 to Z-5, with L-1, L-2, L-6. z3m is the menu, z3d the dialog | `a-s-`, `b-s-` |
| `s-l3`, `s-l4` | `vt013-a`, `vt013-b` | L-3, L-4 | `a-s-`, `b-s-` |
| `s-l5-z1` to `s-l5-z5` | `vt013-a` (not z4), `vt013-b` | L-5 for Z-1 to Z-5 | `a-s-l5-`, `b-s-l5-` |
| `s-h1`, `s-h2` | `vt013-a`, `vt013-b` | H-1, H-2 | `a-s-`, `b-s-` |
| `z67` | `vt013-a` | Z-6, Z-7 (readings only) | `a-z67-` |

In the runs of the groups O, C, L, Z, and H a bus monitor of `root` records the system message bus, a list of processes is taken every 0.2 s, and process accounting is on. In the runs of L, Z, and H `ktrace(1)` follows `apmd(8)` and its children (not in L-5, where `apmd(8)` is stopped). These are observers; they change no setting that a row reads. The trace is binary; the listing of the calls that name the order is in the file `-job.txt` of the run, and the trace stays in the work area.

A run of the groups L, Z, and H goes so: the guest starts from the recorded state with the options of section 3; the user signs in; the job writes the session record (not in L-3); the job takes a first reading (processes, the state of the screen saver, the lock state file, the text typed into a program with the focus); the host makes the action of the row (a click, a key, the power button, the stop of the receiver); the job writes `path starts` to the log of the system; the host waits for the event `SUSPEND` for at most 120 s; at the event it captures the display, sends `system_wakeup` after ten seconds (a reset after a hibernation), captures the display at 0, 3, 6, and 12 s, types `kulea1` and captures again; the job, which runs on after the resume, takes a second reading 75 s after the first. Between the resume and the end the network device of the guest does not work, so the job tells the host nothing by the network; the times of the steps are stated waits.

## 6. Observations

### 6.1 Suspend and hibernation (P)

**P-1.** `zzz(8)` prints `Suspending system...` and returns after one second. QEMU reports no `SUSPEND` event, the kernel writes no line, and the processes and the display stay as they were ([`p1-job.txt`](./evidence/p1-job.txt), [`p1-host.txt`](./evidence/p1-host.txt), captures [before](./evidence/captures/p1-p1-before.png) and [after](./evidence/captures/p1-p1-after.png)). `apmd(8)` logs `system suspending` and no failure. In a trace of `apmd(8)` it looks for `/etc/apm/suspend`, which this guest does not have, and then makes the suspend request, which returns without an error ([`p1-trace-job.txt`](./evidence/p1-trace-job.txt)). **The refusal is silent: the caller of `zzz(8)` is told of no failure.** `dmesg` of this guest names the sleep states `S3 S4 S5` and no wake-up device ([`p3-suspend-job.txt`](./evidence/p3-suspend-job.txt)).

**P-1 with the table.** The tables of the guest have no sleep button and no wake-up device ([`a-acpi-read-job.txt`](./evidence/a-acpi-read-job.txt)). With the table of section 3 the guest names `acpi0: wakeup devices SLPB(S3)` and `zzz(8)` suspends it: QEMU reports `SUSPEND`, and `system_wakeup` gives `WAKEUP` ([`p1w-job.txt`](./evidence/p1w-job.txt), [`p1w-host.txt`](./evidence/p1w-host.txt)). **With the disk on `virtio-blk` the guest then stops**: nothing runs after the resume; the captures after the wake stay black ([wake 3](./evidence/captures/p1w-zzz-p1w-wake-3.png), [wake 12](./evidence/captures/p1w-zzz-p1w-wake-12.png)). The reason is in the source of the release: `virtio.c`, `virtio_pci.c`, and `vioblk.c` have no handler for the resume, and `ahci.c` has one (section 6.2, table of sources). With the disk on AHCI the guest runs on after the resume ([`p1w-ahci-job.txt`](./evidence/p1w-ahci-job.txt), [`p1w-ahci-host.txt`](./evidence/p1w-ahci-host.txt), captures [suspended](./evidence/captures/p1w-ahci-zzz-p1w-suspended.png) and [wake 12](./evidence/captures/p1w-ahci-zzz-p1w-wake-12.png)).

**P-2.** `apmd(8)` logs `system hibernating`, and `ZZZ(8)` prints `hibernate: Operation not supported`. The guest does not power off ([`p2-job.txt`](./evidence/p2-job.txt), [capture before](./evidence/captures/p2-p2-before.png)). The swap area is `sd0b`, 5,508,700 sectors of 512 bytes (2.63 GiB). The memory of the guest is 4096 MB, so the swap area is smaller than the memory.

**P-2 with AHCI.** With the disk on AHCI and 2048 MB of memory the swap area is larger than the memory. `ZZZ(8)` writes the image and the guest powers off with the events `SUSPEND_DISK` and `SHUTDOWN`. The host then resets the machine and continues it, which starts the guest from the written image: the guest names `unhibernate detected: switching to /bsd.booted`, goes on with its job, and `apmd(8)` logs the resume ([`p2a-ahci-job.txt`](./evidence/p2a-ahci-job.txt), [`p2a-ahci-host.txt`](./evidence/p2a-ahci-host.txt)).

**P-3.** With `machdep.pwraction` at its default, 1, the button event of the rig shuts the guest down and powers it off ([`p3-default-host.txt`](./evidence/p3-default-host.txt)). At the value for suspend, 2, and a guest that cannot suspend, nothing happens and nothing is printed or logged ([`p3-suspend-job.txt`](./evidence/p3-suspend-job.txt)). A trace of `apmd(8)` over the event shows only a reading of the power status: it does not look for `/etc/apm/suspend` and logs no `system suspending`. With the table the same value suspends the guest: Z-5.

### 6.2 Lock mechanism (L), suspend paths (Z), hibernation (H)

**What the resume leaves in the rig.** After the wake the display first shows the console of the guest (the text console, with the lines of the USB devices that were detached; capture [a, Z-1, wake 0](./evidence/captures/a-s-z1-sleep-z1-wake-0.png)). Twelve seconds after the wake it shows the sign-in screen ([wake 12](./evidence/captures/a-s-z1-sleep-z1-wake-12.png)). The USB devices (keyboard, tablet, audio) are detached and attached again; the network device (`virtio`) does not work after the resume; and **the X server ends**: its old log has `wsfb(0): error in WSDISPLAY_SVIDEO Operation not supported`, `can't switch keyboard to raw mode`, and `Server terminated with error (1)`, after which `xenodm` starts a new server and the sign-in screen ([`a-s-z1-job.txt`](./evidence/a-s-z1-job.txt), section "Xorg.0.log.old"). The processes of the session are gone at the first reading after the wake; only the system message bus is left ([`a-s-z1-s.txt`](./evidence/a-s-z1-s.txt); in two runs the first reading was made while the session was still ending: [`b-s-z5-s.txt`](./evidence/b-s-z5-s.txt), [`b-s-l5-z5-s.txt`](./evidence/b-s-l5-z5-s.txt), and 75 s later it was gone too). Text typed after the wake produces nothing visible on the sign-in screen (captures `typed-3`). The same holds after the resume from hibernation. **So the observers 2 and 3 have no session to observe: "locked on resume" is Not observable in the rig for every path that suspends.** Whether the cause is the virtual display, the USB re-enumeration, or the rig's missing firmware behavior is not determined; none of them was changed.

**Order (L-1).** Every run of a path through `apmd(8)` has the same order in the trace of `apmd(8)` and its children (the listing in the file `-job.txt` of the run, section "trace of apmd and its children"): `apmd(8)` looks for and runs `/etc/apm/suspend` (`/etc/apm/hibernate`); the hook opens `/var/run/kulea/session`, creates `/var/run/kulea/lock-request`, and runs `pkill`, which sends `SIGUSR1` to `xidle`; the hook looks for `/tmp/run/user/UID/kulea-lock-state` every 0.1 s; the hook ends; `apmd(8)` calls `sync()` and makes the suspend request (`ioctl` `_IO('A',2)`; for hibernation `_IO('A',9)`). After the resume `apmd(8)` runs `/etc/apm/resume`, which sends `SIGUSR1` to `xidle` again. The system log has `apmd: system suspending` (`system hibernating`) and `apmd: system resumed from sleep`.

| Run | State file written after the hook started | Request after the state file |
|---|---|---|
| `a-s-z1` (Z-1) | 0.048 s | 1.08 s |
| `a-s-z2` (Z-2) | 0.035 s | 1.08 s |
| `a-s-z3m`, `a-s-z3d` (Z-3) | 0.043 s, 0.045 s | 1.08 s, 1.07 s |
| `a-s-h1`, `a-s-h2` (H-1, H-2) | 0.048 s, 0.045 s | 1.07 s, 1.10 s |
| `b-s-z1`, `b-s-z2` | 0.057 s, 0.049 s | 1.06 s, 1.07 s |
| `b-s-z3m`, `b-s-z3d` | 0.037 s, 0.053 s | 1.08 s, 1.07 s |
| `b-s-z4` (Z-4) | 0.027 s | 1.09 s |
| `b-s-h1`, `b-s-h2` | 0.038 s, 0.042 s | 1.08 s, 1.08 s |

The times are from the trace and from the modification time of the state file, both the clock of the guest. **Observer 1 holds in every one of these runs**: the state file is newer than the mark of the hook and older than the suspend request. The hook ends at its next look after 0.1 s; the second between the end of the hook and the request is `sync()` and `sleep(1)` of `apmd(8)`. The state file is written by `kulea-lock --record` after the screen locker has reported that it is active; **that report is not taken as "locked": the file tells observer 1 only.**

**L-2.** The lock command (`kulea-lock --record`) is started by `xidle` on the signal and is seen in the list of processes ([`b-s-z4-job.txt`](./evidence/b-s-z4-job.txt), "processes seen"). It runs `xfce4-screensaver-command --lock`, asks `--query` until the answer holds "is active", writes the state file, and ends; the hook sees the file newer than its mark at its next look and ends. In all the runs above the file appeared 0.03 to 0.06 s after the hook started.

**L-3.** Without a session record (the sign-in screen) the hook reads no record and ends at once: `apmd(8)` makes the suspend request 1.0 s after the hook started in b and 4.7 s after in a (the call after `sync()` came later in a; why is not determined) ([`a-s-l3-job.txt`](./evidence/a-s-l3-job.txt), [`b-s-l3-job.txt`](./evidence/b-s-l3-job.txt)). The guest suspends and resumes to the sign-in screen ([captures a](./evidence/captures/a-s-l3-sleep-l3-wake-12.png), [b](./evidence/captures/b-s-l3-sleep-l3-wake-12.png)).

**L-4.** The receiver `xidle` is stopped by the job with `SIGSTOP` before `zzz(8)`. The hook sends its signal, looks for the state file 50 times at 0.1 s, logs `kulea-lock-hook: session of user 1000 not locked within five seconds`, and ends; the suspend request follows 6.5 s after the hook started ([`a-s-l4-job.txt`](./evidence/a-s-l4-job.txt), [`b-s-l4-job.txt`](./evidence/b-s-l4-job.txt)). **The computer suspends although the session is not locked.** No state file exists after the wake in either run. The stopped `xidle` is the one process of `tester` left at both readings after the wake. The part "the resume hook repeats the request" is not determined: the listing of the trace is cut at 150 lines, because the 50 looks of the hook fill it, and the resume is after the cut. The trace itself, which stays in the work area, holds the call of `/etc/apm/resume` after the request. The run was repeated once with a filter that did not remove those lines either (section 8, item 6). **The three observers on resume: Not observable in the rig.**

**L-5, `apmd(8)` stopped by `rcctl stop apmd`.** In no run of Z-1 to Z-4 does the guest suspend: there is no event `SUSPEND` within 120 s of the watch of the host, and none until the wait of the job ended (`a-s-l5-z1`, `b-s-l5-z1`, and the others). `zzz(8)` in a terminal prints `zzz: cannot connect to apmd: Connection refused` ([`a-s-l5-z1-s.txt`](./evidence/a-s-l5-z1-s.txt)). In the other paths `zzz(8)` runs as the same user as with `apmd(8)`, the accounting shows it, and nothing follows: no message reaches the user, no hook runs, and no state file is written. Z-2: the session action command logs `requested: suspend`. Z-3: ConsoleKit2 (b) or the session manager (a) starts `zzz(8)`. Z-4 b: the power manager calls ConsoleKit2 and `zzz(8)` runs ([`b-s-l5-z4-job.txt`](./evidence/b-s-l5-z4-job.txt)). Z-4 a was not run with `apmd(8)` stopped: its path ends before `apmd(8)` (Z-4). **Z-5 suspends the guest without `apmd(8)`** ([`a-s-l5-z5-job.txt`](./evidence/a-s-l5-z5-job.txt), [`b-s-l5-z5-job.txt`](./evidence/b-s-l5-z5-job.txt)): the event `SUSPEND` follows the button, and the wake gives the sign-in screen. The line "resume line of apmd seen after N s" in the test log of these runs is the end message of a wait that watches the clock of the guest for a jump; with `apmd(8)` stopped it is not a resume line (section 8, item 5).

**L-6.** What the scripts of the hook open and run, read from the scripts ([`profile/etc/apm/suspend`](./profile/etc/apm/suspend), [`resume`](./profile/etc/apm/resume), [`profile/usr/local/bin/kulea-lock`](./profile/usr/local/bin/kulea-lock)) and found in the trace: `/var/run/kulea/session` (read), `/var/run/kulea/lock-request` (created), `/usr/bin/pkill`, `/tmp/run/user/UID/kulea-lock-state` (looked for), `/bin/sleep`, `logger` on a failure. The lock command runs `xfce4-screensaver-command`, `grep`, `sleep`, `date`, and `logger` on a failure. Nothing else is opened or run: no network, no other file of the user, no start of a daemon.

**Z-1, `zzz(8)` in a terminal.** Through the socket of `apmd(8)`; the hook runs; the lock is complete before the request (observer 1); then the order above. Locked on resume: Not observable in the rig. [`a-s-z1-job.txt`](./evidence/a-s-z1-job.txt), [`b-s-z1-job.txt`](./evidence/b-s-z1-job.txt).

**Z-2, the Suspend entry of the profile.** A click on the launcher runs the session action command, which logs `kulea-session-action: requested: suspend` and runs `zzz(8)` as `tester`. The rest as Z-1 ([`a-s-z2-job.txt`](./evidence/a-s-z2-job.txt), [`b-s-z2-job.txt`](./evidence/b-s-z2-job.txt)). The command is a stand-in: no Privileged Helper takes part.

**Z-3, the menu and the dialog.** *a*: the session manager calls `Suspend` of ConsoleKit2, which answers `AuthorizationRequired`, and then the session manager starts `zzz(8)` itself as `tester`; `apmd(8)` runs the hook ([`a-s-z3m-job.txt`](./evidence/a-s-z3m-job.txt), [bus](./evidence/a-s-z3m-bus.log), and for the dialog [`a-s-z3d-job.txt`](./evidence/a-s-z3d-job.txt)). *b*: ConsoleKit2 carries it out: its script `ck-system-suspend` runs `zzz(8)` as `root`; the hook runs ([`b-s-z3m-job.txt`](./evidence/b-s-z3m-job.txt), [`b-s-z3d-job.txt`](./evidence/b-s-z3d-job.txt)). **In every run the property `/shutdown/LockScreen` of the channel `xfce4-session` does not exist**: the session manager is not told to lock the screen before it suspends, and the lock before the suspend is the work of the hook only ([`a-s-z3m-s.txt`](./evidence/a-s-z3m-s.txt) and the others, "LockScreen of channel"). A path of `zzz(8)` as `tester` needs the account to be in `wheel`: the socket of `apmd(8)` is `srw-rw---- root wheel` ([`p1-job.txt`](./evidence/p1-job.txt)). An account that is not in `wheel` was not tried.

**Z-4, idle suspend.** In both variants the properties `inactivity-on-ac` and `inactivity-sleep-mode-on-ac` of the channel `xfce4-power-manager` were set to 1 (they did not exist before), the shortest period the setting has. *a*: the power manager asks ConsoleKit2 `CanSuspend` (polkit: authentication of an administrator, kept) and then `Suspend`, which answers `AuthorizationRequired`; it then runs `pkexec xfce4-pm-helper --suspend`, for which polkit requires authentication and no agent runs. **Nothing suspends**: no event `SUSPEND` within 600 s; the screen saver is active and the display black ([`a-s-z4-job.txt`](./evidence/a-s-z4-job.txt), [bus](./evidence/a-s-z4-bus.log), [capture](./evidence/captures/a-s-z4-sleep-z4-nosuspend.png)). ConsoleKit2 logs that it cannot find a session for the process. *b*: 36 s after the path started (the system log) the power manager calls `CanSuspend` and `Suspend`; ConsoleKit2 runs `ck-system-suspend`, `zzz(8)` runs as `root`, and `apmd(8)` runs the hook, as in Z-3 ([`b-s-z4-job.txt`](./evidence/b-s-z4-job.txt), [`b-s-z4-s.txt`](./evidence/b-s-z4-s.txt)).

**Z-5, the power button configured for suspend.** The job sets `machdep.pwraction=2`, and the host sends the power button event. The guest suspends about four seconds after (event `SUSPEND`) **without `apmd: system suspending` in the system log, without a run of `/etc/apm/suspend`, and without a state file**. After the wake only `apmd: system resumed from sleep` and a run of `/etc/apm/resume` follow. The session is gone after the resume as in the other paths; captures: [a, suspended](./evidence/captures/a-s-z5-sleep-z5-suspended.png), [a, wake 12](./evidence/captures/a-s-z5-sleep-z5-wake-12.png). The first reading after the wake in b was taken while the session was still ending ([`b-s-z5-s.txt`](./evidence/b-s-z5-s.txt)); 75 s later nothing of it was left. **Observed: the session is not locked before the suspend by this path.** Whether it is locked after the resume, and what the display shows before that, is the part that is not observable in the rig: the display shows the console and then the sign-in screen. The job puts `pwraction` back to 1 at its end; without that the powering down of the run would suspend the guest again (section 8, item 4).

**Z-6, lid and Z-7, critical battery level.** The guest has no lid device, no battery, and no AC adapter device: `dmesg` names only the sleep button; `apm` reports `Battery state: absent`, `apm -b` 4 (absent), `apm -a` 255; `hw.sensors` has none; `apmd(8)` logs `battery status: absent. external power status: not known`; `rcctl get apmd flags` is empty, so the options `-z` and `-Z` for the automatic action are not set; `machdep.lidaction` is 1 and `machdep.pwraction` is 1 ([`a-z67-job.txt`](./evidence/a-z67-job.txt)). **Not observable in the rig.** What is missing: a lid device and a battery device with a level, which the guest does not have; the table of section 3 has only a sleep button.

**H-1, `ZZZ(8)` in a terminal, and H-2, the Hibernate entry of the profile.** The hook `/etc/apm/hibernate` runs and the lock is complete before the request (observer 1, table above); `apmd(8)` logs `system hibernating` and makes the request `_IO('A',9)`; the guest powers off (`SUSPEND_DISK`, `SHUTDOWN`); the host resets and continues it; the guest starts from the image, `apmd(8)` runs `/etc/apm/resume`, and the display shows the sign-in screen ([`a-s-h1-job.txt`](./evidence/a-s-h1-job.txt), [`a-s-h2-job.txt`](./evidence/a-s-h2-job.txt), [`b-s-h1-job.txt`](./evidence/b-s-h1-job.txt), [`b-s-h2-job.txt`](./evidence/b-s-h2-job.txt), captures [a, off](./evidence/captures/a-s-h1-hib-h1-off.png) and [a, wake 12](./evidence/captures/a-s-h1-hib-h1-wake-12.png)). The processes of the session are gone after the resume. Locked on resume: Not observable in the rig. These rows rest on the option `ahci` and on 2048 MB of memory (section 3).

**Sources, read in the tree of the release (`.git-exclude/work/phase1/release/src`). These are readings and not observations.**

| Statement | Place |
|---|---|
| A suspend is refused when no device has registered as a wake-up device | `sys/kern/subr_suspend.c`, `sleep_state`, line 75 |
| The fixed power button with `pwraction` 2 starts the sleep task without asking `apmd(8)` | `sys/dev/acpi/acpi.c`, `acpi_pbtn_task`, lines 2138 to 2147 |
| The power button of a control method, the sleep button, and the lid with `lidaction` 1 ask `apmd(8)` first: the kernel starts the sleep task only when no process has the power device open | `sys/dev/acpi/acpibtn.c`, lines 257 to 260, 283, and 290 to 303; `acpi_record_event`, `sys/dev/acpi/acpi.c`, line 3545 |
| Hibernation needs a disk-driver function for the swap disk | `sys/arch/amd64/amd64/hibernate_machdep.c`, `get_hibernate_io_function`, line 75 |
| `apmd(8)` runs the hook, waits for it, and only logs its exit status; it then calls `sync()`, `sleep(1)`, and makes the request | `usr.sbin/apmd/apmd.c`, `suspend` (line 345) and `do_etc_file` |
| The kernel reports the resume to `apmd(8)` on every path; `apmd(8)` logs it and runs the resume hook | `sys/dev/acpi/acpi_x86.c`, line 192; `usr.sbin/apmd/apmd.c`, lines 405 and 602 |
| `virtio`, `virtio_pci`, and `vioblk` have no handler for the resume; `ahci` has one (`DVACT_RESUME`) | `sys/dev/virtio.c`, `sys/dev/pv/virtio.c`, `sys/dev/pv/vioblk.c`; `sys/dev/ic/ahci.c`, line 369 |

### 6.3 Shut down and restart (O)

The session menu of the profile has the entries Lock Screen, Switch User, Suspend, Shut Down, and Log Out (VT-015, row V-7). **It has no entry Restart.** Restart is offered by the dialog Log Out, which the entry Log Out opens.

**O-3.** The dialog has six buttons: Log Out, Restart, Shut Down, Suspend, Hibernate, and Cancel. All six are drawn as enabled, with and without the membership, in both variants (captures [a, member](./evidence/captures/a-o-member-shutdown-o3-dialog.png), [a, not a member](./evidence/captures/a-o-nonmember-o3-dialog.png), [b, member](./evidence/captures/b-o-member-shutdown-o3-dialog.png), [b, not a member](./evidence/captures/b-o-nonmember-o3-dialog.png)). The reading through AT-SPI returned no button, so the state rests on the captures. Hibernate is offered on a guest that cannot hibernate (P-2).

**O-1, variant A** (`tester` added to `_shutdown`). Shut Down of the session menu asks for confirmation, and the guest powers off; the host starts it again and it comes up. The session manager first calls `PowerOff` of ConsoleKit2, which answers `AuthorizationRequired`. Then `shutdown -p now` runs; process accounting names `tester` ([`a-o-member-shutdown-job.txt`](./evidence/a-o-member-shutdown-job.txt), [bus](./evidence/a-o-member-shutdown-o-bus.log)). Restart of the dialog Log Out behaves the same way with `Reboot` and `shutdown -r now`, and the guest restarts by itself ([`a-o-member-restart-job.txt`](./evidence/a-o-member-restart-job.txt)).

**O-1, variant B.** The session manager calls `PowerOff` or `Reboot` of ConsoleKit2, which carries it out: `shutdown(8)` runs as `root` (`-hp now`, `-r now`), and the guest powers off or restarts ([`b-o-member-shutdown-job.txt`](./evidence/b-o-member-shutdown-job.txt), [`b-o-member-restart-job.txt`](./evidence/b-o-member-restart-job.txt)).

**O-2, variant A** (`tester` in `wheel`, not in `_shutdown`). After the confirmation of Shut Down, ConsoleKit2 refuses; the session manager asks polkit for `org.xfce.session.xfsm-shutdown-helper`, and polkit answers that authentication is needed; `pkexec` runs and ends. **The session ends, the guest stays up, and after 30 s the sign-in screen is shown** ([`a-o-nonmember-job.txt`](./evidence/a-o-nonmember-job.txt), [bus](./evidence/a-o-nonmember-o-bus.log), [capture](./evidence/captures/a-o-nonmember-try-shutdown-after.png)). No capture was taken between the click and the sign-in screen, so whether a message was shown for a moment is not determined. Restart, in a run of its own, ends the session in the same way, and the guest is still up after 300 s ([`a-o-nonmember-restart-job.txt`](./evidence/a-o-nonmember-restart-job.txt), [capture](./evidence/captures/a-o-nonmember-restart-go-restart-after.png)).

**O-2, variant B.** ConsoleKit2 refuses `PowerOff` and `Reboot` (`AuthorizationRequired`): its rule asks for the group `_shutdown`. The session manager then asks for `org.xfce.session.xfsm-shutdown-helper`, polkit authorizes it, `xfsm-shutdown-helper` runs as `root`, and **the guest powers off, or restarts, although the account is not in `_shutdown`** ([`b-o-nonmember-job.txt`](./evidence/b-o-nonmember-job.txt), [bus](./evidence/b-o-nonmember-o-bus.log), [`b-o-nonmember-restart-job.txt`](./evidence/b-o-nonmember-restart-job.txt)). No capture shows a message: Shut Down asks for confirmation, and the next capture shows the powered-off guest.

### 6.4 Services and authorization (C)

**C-1.** In both variants the system message bus (`_dbus`) and `apmd(8)` run from the start of the guest. `console-kit-daemon` (`root`) and `polkitd` (`_polkitd`) start when the session starts, and `upowerd` (`root`) three to four seconds later.

- Variant A: `ck-list-sessions` prints nothing for all three accounts, and the session manager has no `XDG_SESSION_COOKIE`. **ConsoleKit2 holds no session** ([`a-c-wheel-job.txt`](./evidence/a-c-wheel-job.txt)).
- Variant B: the session runs as `ck-launch-session xfce4-session`. ConsoleKit2 holds one session with `session-state = 'active'`, `active = TRUE`, `is-local = TRUE`, `seat0`, and the display `:0`, for `tester` and for `tester2` ([`b-c-wheel-job.txt`](./evidence/b-c-wheel-job.txt), [`b-c-tester2-job.txt`](./evidence/b-c-tester2-job.txt)).

**C-2.** Read with `pkcheck(1)` for the process of the session; no action is tried. `yes` and `no` are the answers; `admin` is `auth_admin` and `admin, kept` is `auth_admin_keep` (an administrator has to authenticate). The files are `a-c-*-pkcheck-*.txt` and `b-c-*-pkcheck-*.txt` in [`evidence/`](./evidence/).

| Action | A, all three accounts | B, `wheel` | B, `wheel` and `_shutdown` | B, `tester2` |
|---|---|---|---|---|
| `org.freedesktop.consolekit.system.stop`, `.restart`, and their `-multiple-users` | admin | admin | yes | admin |
| `...suspend`, `...hibernate`, `...hybridsleep`, and their `-multiple-users` | admin, kept | yes | yes | admin, kept |
| `org.xfce.session.xfsm-shutdown-helper` | admin | yes | yes | yes |
| `org.xfce.power.xfce4-pm-helper` | admin | yes | yes | yes |
| `org.xfce.power.backlight-helper` | no | yes | yes | yes |

The rule file of the ConsoleKit2 package gives `yes` for stop and restart to an active local session of a member of `_shutdown`, and for suspend and hibernation to one of a member of `wheel` (VT-015, row R-6). The three helpers of Xfce are allowed to every active local session by their policy files, whatever the groups of the account. **In variant A, where ConsoleKit2 holds no session, polkit answers `no` for the backlight helper and "an administrator" for the helper of the power manager, and no agent runs (C-3). So in variant A the power manager cannot suspend (Z-4) and its backlight helper is refused.** Whether the brightness keys work in variant A is not examined: it is a check on hardware, because the guest has no backlight.

**C-3.** No authentication agent of polkit runs in either variant. `pkcheck -u` for an action that needs authentication ends with status 2 and `Authorization requires authentication but no agent is available.` ([`a-c-wheel-job.txt`](./evidence/a-c-wheel-job.txt), [`b-c-wheel-job.txt`](./evidence/b-c-wheel-job.txt)).

### 6.5 The session menu (M, variant A)

**M-1.** Switch User ([the menu](./evidence/captures/a-m1-try-switch-menu.png)) ends the session without asking. Two seconds after the click the sign-in screen is shown ([capture](./evidence/captures/a-m1-try-switch-2.png)). Afterwards no process of `tester` runs and there is one X server. Nothing is locked and no second session starts ([`a-m1-job.txt`](./evidence/a-m1-job.txt)).

**M-2.** A panel default that names the entries in the property `items` of the plugin `actions` is applied. With `+lock-screen`, `+shutdown`, `+restart`, `+logout`, and the others marked `-`, the menu is Lock Screen, Shut Down, Restart, Log Out ([capture](./evidence/captures/a-m23-m23-actions.png), [`a-m23-job.txt`](./evidence/a-m23-job.txt)). A default can remove entries and add Restart.

**M-3.** One launcher with the two entries Suspend and Hibernate shows a button that is the first item, with its name as label, and an arrow. The menu behind the arrow holds only the other item, Hibernate, with its icon ([panel](./evidence/captures/a-m23-m23-panel.png), [menu](./evidence/captures/a-m23-m23-launcher.png)). It does not present the items as one menu, and it has no label of its own. The icon names that the prototype of VT-015 gave the entries, `system-suspend` and `system-hibernate`, are in no installed theme; the run used `xfsm-suspend` and `xfsm-hibernate`, which the theme `hicolor` holds.

**M-4.** A default of the channel `xfce4-session` ([`default-xfce4-session.xml`](./default-xfce4-session.xml)) sets `/shutdown/ShowSuspend` and `/shutdown/ShowHibernate` to false. In a new session, after the user has set nothing, `xfconf-query` shows both properties false, and **the dialog Log Out shows the buttons Log Out, Restart, Shut Down, and Cancel, with no Suspend and no Hibernate button** ([capture](./evidence/captures/a-m4-m4-dialog.png), [`a-m4-m4.txt`](./evidence/a-m4-m4.txt), [`a-m4-job.txt`](./evidence/a-m4-job.txt)). The properties `/shutdown/ShowHybridSleep` and `/shutdown/ShowSwitchUser` do not exist in the channel; the dialog shows no button for either. A default can therefore remove the two buttons that do not apply (O-3).

## 7. Rows that are not Shown

| Row | Result | What is missing or was tried |
|---|---|---|
| Z-1, Z-2, Z-3, Z-4 b, H-1, H-2 "locked on resume", both variants | Not observable in the rig | The resume ends the X server and the session. Tried: the three observers, with captures at 0, 3, 6, and 12 s and typed text. The two observers on the session cannot be read. What is missing: a resume that leaves the session running, as on hardware with a display driver that survives it |
| Z-5 "locked on resume" | Not observable in the rig | The same. Observer 1 is "No": no lock before the suspend |
| Z-6, Z-7 | Not observable in the rig | No lid device, no battery device, no flag of `apmd(8)` for the automatic action (section 6.2) |
| L-4 on resume | Not determined for the resume hook; the observers Not observable in the rig | The listing of the trace is cut (section 8, item 6) |
| Z-4 a | Shown (the path refuses) | The result is that nothing suspends. The case of the lock does not arise |

## 8. Differences

1. **P-1 was run four times.** Run 1 was a fault of the procedure: the job did not signal the host before `zzz(8)`, so the host did not watch for the event. Run 2 is the repeat for that cause. `p1-diag` and `p1-trace` are two further runs that add readings, beyond the one repeat that the Handoff allows. All showed the same. The review accepted the four runs.
2. **The run of P-1 with the table and `virtio-blk` did not come back after the resume** (cause in section 6.1). The one repeat that the review allows for a cause of the rig was made with the option `ahci`. That repeat first failed to start, because the agent of the rig takes the disk that is not `sd0` as the transfer disk and the transfer disk was `sd0`; the option `ahci` with `transfer` therefore puts the transfer disk on the second port (item 3).
3. **The option `ahci` goes beyond what the review allowed**: it also moves the transfer disk to `ide.1` when `transfer` is given. Command lines without the options are unchanged. The architecture role may refuse it.
4. **The first run of Z-5 ended in a fault of the job.** The end of every run powers the guest down by the power button; with `pwraction` 2 that suspended the guest, which ended the run with `no event SHUTDOWN after 180 s`, and the results were not read out. The job now sets `pwraction` to 1 before its end. The run was repeated once for each variant.
5. **The wording "resume line of apmd seen" in the test log of the runs of L-5** is the end message of the wait for the clock jump of the guest, written by `t-s.sh` for the case that `apmd(8)` is stopped. In those runs it is not a resume (no event `WAKEUP`, except in Z-5). The waits ended at their limit of 600 s, or earlier when the host paused the run and the clock of the guest jumped. The files are as the runs wrote them.
6. **The listing of the trace of `apmd(8)` of the runs of L-4 is cut before the resume.** The first run printed 150 lines of a longer list. The job was changed to remove the lines of `nanosleep`, `fork`, and the loader; the second run (the repeat for a cause of the job) was cut in the same place, because the 50 looks of the hook for the state file fill the 150 lines. I did not run a third time, which is beyond the bound that the review states; a run with a filter that keeps one line of the look is asked for in the review request.
7. **The runs of Z-3 of variant A (menu and dialog) were run twice**: the first runs did not read `/shutdown/LockScreen`, which the review asked for. The files are those of the second runs. The run of N-2 was repeated once, because the first run did not press the confirmation of "Clear log".
8. **A run of L-5 Z-5 of variant A was cut off by a reboot of the host** and was deleted; it was run again once. The reboot of the host also removed the scratch files of the series of runs; the series was started again from the list of the runs that had no result.
9. **The network device does not work after a resume**, so a job cannot ask the host for an acknowledgement. The jobs use `say` and stated waits. A stand-in that restores the device after the wake was not tried: it would go beyond the bound.
10. **A log of the bus monitor is reduced** to the calls that ask for a power action or an authorization, their replies, and every error ([`40-evidence.py`](./40-evidence.py)).
11. **M-3 changes the icon names** of the two entries in the snapshot of its run (section 6.5).
12. **Lines of the log of the rig that say that a run was paused** are not copied; one note stands in the place of each. A line with a clock rate of the processor of the host is not copied either (`a-z67-job.txt`).
13. **Captures that are not copied**: the captures at 3 and 6 s after the wake, and the first two after typing, add nothing to those at 0 and 12 s and at typing. Captures of the sign-in screen at the start of a run are not copied.
14. Exploratory runs, which are not evidence, were used to find the places that the host clicks and the property names (`job-explore*.sh`, `t-explore*.sh`, a first pass of `m23`, and a first run of Z-1 whose pattern for the list of processes missed the paths).

### Choices that the specification leaves open

| Choice | Made |
|---|---|
| The content of the session record is stated (KOS-SEC-03, section 6.2); its syntax is not | One line: user identifier, display, time |
| The run-time directory of the session, as a hook script of `root` finds it | `/tmp/run/user/UID`, from the user identifier of the record |
| How long the lock command waits for the locker | At most 10 s; then it logs and ends with a failure |
| How long the hook waits for the state file | At most 5 s (50 looks at 0.1 s); then it logs and ends |

## 9. Limits

1. A virtual machine with a table of our own and an AHCI disk. It observes the software above the firmware. It has no lid and no battery. **The check on hardware stays**: what a real firmware and a real display do at a resume, and whether the session is locked then.
2. "Locked on resume" is not observed for any path (section 6.2). Observer 1 and the order are.
3. "Enabled" for the buttons of the dialog is read from their drawing (O-3).
4. The answers of polkit are those of `pkcheck(1)` for the process of the session. The actions of the group C were not tried; those that the menu and the power manager use are tried in the groups O and Z.
5. Why the session manager takes each way was not read in its source: the observations are the calls on the bus and the processes.
6. The paths of `zzz(8)` as `tester` were run for an account in `wheel`. An account that is not in `wheel` cannot reach the socket of `apmd(8)`; it was not tried.
7. The idle suspend was run with the shortest period of the setting, and with the power manager's properties set by the job in the snapshot. The defaults of the profile were not changed.
8. The hibernation was run with 2048 MB of memory, not the 4096 MB of the other runs.
9. The readings of the source are of the tree of the release and name the places (section 6.2).

## 10. Proposed consequences

The architecture role decides. None of the results contradicts a fact of section 1 of ADR-0009.

| No. | Statement of a document | What the rig shows | Proposed correction |
|---|---|---|---|
| 1 | KOS-ARC-04, section 5.1: "Lid, power button: ... with the suspend performed by `apmd(8)`" and "Every suspend path of the default configuration therefore passes through `apmd(8)` and its hook scripts" | With the fixed ACPI power button and `pwraction=2`, the kernel starts the suspend without asking `apmd(8)`: no `apmd: system suspending`, no hook, no state file (Z-5, in both variants, also with `apmd(8)` stopped). Only the resume reaches `apmd(8)` | State that the kernel starts the suspend itself for the fixed button, so the session is not locked before the suspend; whether it is locked after the resume, and what the display shows before that, is what Z-5 observes: the display shows the console, then the sign-in screen, and the session is gone. Keep `pwraction` at 1. The control-method button, the sleep button, and the lid with `lidaction` 1 ask `apmd(8)` first (a reading, not an observation) |
| 2 | KOS-ARC-04, section 7: the session action command reports a refusal to the user | A refused suspend gives the caller of `zzz(8)` no error (P-1); with `apmd(8)` stopped `zzz(8)` reports `cannot connect`, but the session manager, ConsoleKit2, and the session action command show the user nothing (L-5) | The Privileged Helper cannot learn of a refusal from the request. Say what it reports, or how it determines that the computer did not suspend |
| 3 | KOS-ARC-04, section 5.1, variant A: the session dialog runs `shutdown(8)` | It does so after ConsoleKit2 refuses (O-1a) | State the order: the dialog runs `shutdown(8)` where ConsoleKit2 does not authorize |
| 4 | FR-DSK-003; KOS-SEC-03, section 2.2, variant A: membership of `_shutdown` | For an account that is not a member, Shut Down and Restart are offered, end the session, and leave the computer on (O-2a) | Require the membership of every account that may sign in to the desktop, also of one that an administrator creates with the tools of the base system, or remove the entries for an account without it |
| 5 | KOS-ARC-04, section 5.1, variant B: polkit authorizes the active local session, and accounts are not members of `_shutdown` | It holds through the helper of the session manager, run through `pkexec`; the rule of ConsoleKit2 asks for `_shutdown` and refuses (O-2b, C-2b) | State that two authorizations apply and disagree, and that the helpers of Xfce are allowed to every active local session. The inspection of NFR-SEC-011 covers them |
| 6 | KOS-ARC-04, section 5.1: the menu offers Lock, Sign out, Suspend, Restart, and Shut down | The default menu has no Restart, and has Switch User, which ends the session (M-1) | The profile names the entries: add Restart, remove Switch User (M-2) |
| 7 | KOS-ARC-04, section 5.1: "one session menu" with the entries of the profile in variant A | A launcher with two items is a button and a menu of one (M-3); the menu of Xfce takes no foreign entry (VT-015, V-7) | Do not promise one menu with the packaged plugins. State the layout that results, or name the component that provides one menu |
| 8 | KOS-ARC-04, section 5.1: Hibernate is offered on a computer whose installation is prepared | The dialog Log Out offers Suspend and Hibernate enabled, on a computer that cannot hibernate and, in variant A, where polkit does not authorize (O-3) | The profile hides the buttons that do not apply with a default of the channel `xfce4-session`: `/shutdown/ShowSuspend` and `/shutdown/ShowHibernate` set to false (M-4) |
| 9 | KOS-SEC-03, section 6.2, and KOS-ARC-04, section 5.2 | Neither states the syntax of the session record, or where a hook of `root` finds the run-time directory | State both |
| 10 | KOS-ARC-04, section 5.1: the table names for variant A the session menu entry and no other request; for variant B it names the power manager | In variant A the power manager asks ConsoleKit2, which refuses, and then `pkexec xfce4-pm-helper --suspend`, which needs an administrator while no agent runs: **the idle suspend does nothing** (Z-4a). Polkit also answers `no` for the backlight helper and "an administrator" for the helper of the power manager (C-2a); no agent runs (C-3). Whether brightness works in variant A is for the check on hardware | State that the power manager does not suspend in variant A, and decide whether the profile switches the idle suspend off or routes it through the session action command. Add the check of the brightness keys to the check on hardware |
| 11 | KOS-ARC-04, section 5.1, variant A: the session menu entry runs the session action command | The Suspend of the Xfce menu and dialog also works in variant A, because the session manager runs `zzz(8)` itself as the user when ConsoleKit2 refuses; it needs the membership of `wheel` for the socket of `apmd(8)` (Z-3a) | State that this second way exists, and that the operation catalog of the helper (OP-05) does not govern it |
| 12 | KOS-ARC-04, section 5.2: the lock before the suspend is the work of the hook | The session manager has no property `/shutdown/LockScreen` in any run (Z-3), so nothing else locks before the suspend; the hook does, in 0.03 to 0.06 s, with about one second before the request (observer 1) | Keep the hook as the only place of the lock. The comparison of the time of the state file with the request is the check that the lock was complete |
| 13 | KOS-ARC-04, section 5.2: the hook waits for the lock | With a stopped receiver the hook waits five seconds, logs, and the computer suspends with the session not locked (L-4) | State that this is the behavior, or decide that a failure to lock stops the suspend; the hook cannot stop it, because `apmd(8)` only logs the exit status of the script and makes the request (`apmd.c`, `do_etc_file`) |

## 11. Decisions

None yet.
