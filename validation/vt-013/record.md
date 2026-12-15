# VT-013 Session power actions and lock before suspend

| Item | Value |
|---|---|
| Task | VT-013 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3) |
| RFC and Handoff | [RFC 003](../../rfcs/accepted/003-desktop-session-toolkit-and-privilege.md), sections 5.2 and 5.4; [H-003-03](../../rfcs/handoffs/003-desktop-session-toolkit-and-privilege/H-003-03-power-actions-and-lock.md) |
| Date | 2026-12-15. The clock of the guest reads UTC and shows 2026-12-14 for part of the runs. |
| Baseline release | OpenBSD 8.0, amd64, as released. No patch is applied. |
| Carried out by | The developer role |
| State | In progress. WP-1 and the rows O, C, M, and N-1 have results. The rows of the groups L, Z, and H are open: they wait for a decision of the architecture role on questions that WP-1 raised (section 7) |
| Result | None yet for the task. The rig guest does not suspend and does not hibernate |

## 1. Question

KOS-PMG-04 states the exit evidence of the task as follows.

> For each suspend path (session menu, lid, power button, `zzz(8)`, idle): whether the session is locked on resume, in a configuration without ConsoleKit2 and polkit and in a configuration with them. Shutdown and restart through the `_shutdown` group. The hibernation hook, the automatic action at the critical battery level, and the battery case where the test machine has a battery. The authentication and authorization that each variant requires.

H-003-03 turns it into the rows of its WP-3. Each row of the groups Z, H, O, and C has part a (variant A: without session tracking) and part b (variant B: the session started with the ConsoleKit option).

## 2. Result

### 2.1 WP-1: what the guest of the rig can do

| Row | Result | Observed |
|---|---|---|
| P-1 `zzz(8)` | Not observable in the rig | The guest does not suspend. No wake-up device is named by its ACPI tables |
| P-2 `ZZZ(8)` | Not observable in the rig | `apmd(8)` reports `hibernate: Operation not supported` |
| P-3 power button, `machdep.pwraction` at its default | Shown | The guest shuts down and powers off |
| P-3, at the value for suspend | Not observable in the rig | The guest neither suspends nor powers off; `apmd(8)` is not asked |

### 2.2 Coverage of WP-3

| Row | a (variant A) | b (variant B) | In short |
|---|---|---|---|
| L-1 to L-6 | Open | Open | Section 7 |
| Z-1 to Z-7 | Open | Open | Section 7. Z-6 and Z-7 need a lid and a battery |
| H-1, H-2 | Open | Open | Section 7 |
| O-1 Shut Down and Restart, member of `_shutdown` | Shown | Shown | Both power off and restart the guest. a: the session runs `shutdown(8)`. b: ConsoleKit2 |
| O-2 the same, not a member | Shown | Shown | a: the session ends, the guest stays up, the sign-in screen appears. b: the guest powers off and restarts |
| O-3 buttons of the dialog Log Out | Shown | Shown | All six enabled, with either membership |
| C-1 daemons and sessions | Shown | Shown | The daemons run in both. a: ConsoleKit2 holds no session. b: one session, active and local |
| C-2 answers of polkit | Shown | Shown | a: an administrator is asked for every ConsoleKit2 action. b: table in section 6.4 |
| C-3 authentication agent | Shown | Shown | None runs |
| M-1 Switch User | Shown (variant A only) | — | Ends the session; nothing is locked and no second session starts |
| M-2 entries removed by a default | Shown (variant A only) | — | The property `items` of the plugin `actions` |
| M-3 one launcher as one menu | Shown not to hold (variant A only) | — | The first item is the button; only the others are in the menu |
| N-1 log of a displayed notification | Recorded in VT-015, section 6.7 | | |

### 2.3 What carries each request

"Lock" is whether the session is locked on resume. A path that is open has no entry.

| Path | Variant A: carried by | Through `apmd(8)` and hook | Lock | Variant B: carried by | Through `apmd(8)` and hook | Lock |
|---|---|---|---|---|---|---|
| `zzz(8)` | The socket of `apmd(8)` | Yes: `apmd(8)` looks for the hook, then asks the kernel (trace of P-1, no hook installed) | Not observed | As A | As A | Not observed |
| Power button (fixed ACPI button, `pwraction=2`) | The kernel | No (P-3) | Not observed | As A | As A | Not observed |
| Suspend entry of the profile | Open | | | Open | | |
| Suspend of Xfce (menu, dialog) | Open | | | Open | | |
| Idle suspend of the power manager | Open | | | Open | | |
| Lid | Open | | | Open | | |
| Critical battery level | Open | | | Open | | |
| Shut down, restart; member of `_shutdown` | `shutdown(8)` run by the session, after ConsoleKit2 refuses | — | — | ConsoleKit2, which runs `shutdown(8)` as `root` | — | — |
| Shut down, restart; not a member | Nothing carries it: ConsoleKit2 refuses, the helper of the session manager is not authorized | — | — | The helper `xfsm-shutdown-helper` of the session manager, run as `root` through `pkexec` | — | — |

## 3. Environment

The host, the QEMU version, the acceleration, the firmware, and the guest configuration are those of VT-032 ([record](../vt-032/record.md), section 3). One change of the rig: `30-guest.sh` of VT-032 has a new option `keep`, with which QEMU stays when the guest powers off, so that the guest can be started again. Command lines without the option are unchanged.

| Item | Value |
|---|---|
| Guest of WP-1 | A snapshot of `vt015-d` ([record of VT-015](../vt-015/record.md), section 4). `vt015-d` is not written. |
| Guests of WP-3 | `vt013-a` (variant A) and `vt013-b` (variant B): copies of the recorded state of `vt015-d`, each with the prototype of this task installed by `10-guest.py` |
| Recorded state of `vt013-a` | `vt013-a.qcow2` SHA-256 `61a8290c4c84e96de0e013366603f6da830f2e241b07485c1815cbf5172e21e0`, `vt013-a.vars.fd` SHA-256 `6f8b09c473f8041e0ea56e739d98d5d29ddf10cd9808fc87695e37d6fae7f2af` |
| Recorded state of `vt013-b` | `vt013-b.qcow2` SHA-256 `05e23c8450c62155fc451bf22ae466c9e33b06c5a5e66cbe43c9ad143c3676c5`, `vt013-b.vars.fd` as of `vt013-a` |
| Base image | `vt032-g.qcow2`, SHA-256 `157d56f078618d07360763a326ca681dad3e879334ed84a1ee1fbfc847a3af68`, not written |
| Services | The default service set of the Xfce profile: `messagebus` and `apmd(8)` on, as `vt015-d` has them |
| Accounts of the guest (test data, no secret) | `root` with the password `rig-root-password`; `tester` (group `wheel`) and `tester2` (no further group) with the password `rig-user-password` |
| Changed membership | Where a row states it, `tester` is added to `_shutdown` in the snapshot of the run (`usermod -G wheel,_shutdown`) |

The runs went through the heat guard of VT-027 at the lowest priority, one guest at a time.

## 4. Artifacts

No package, file set, or patch is added to those of `vt015-d`. The prototype is in [`profile/`](./profile/):

| File | Content |
|---|---|
| `etc/apm/suspend`, `etc/apm/hibernate`, `etc/apm/resume` | The hook scripts of KOS-ARC-04, section 5.2 |
| `usr/local/bin/kulea-lock` | The lock command of sections 5.2 and 9 |
| `usr/local/bin/kulea-session-action` | The session action command, **a stand-in**: it runs `zzz(8)` or `ZZZ(8)` and requests no operation of a Privileged Helper |
| `usr/local/share/kulea/xdg/autostart/kulea-xidle.desktop` | Starts `xidle(1)` as the lock request receiver |
| `variant-b/usr/local/libexec/kulea/xfce-session` | The session start file of variant B: `startxfce4 --with-ck-launch` |

The other stand-in of the Handoff, the session record that a procedure writes as `root`, belongs to the rows of the groups L and Z, which are open.

## 5. Procedure

All commands are run from the top of the repository. The work area is `.git-exclude/work/phase1/`.

| File | Content |
|---|---|
| [`10-guest.py`](./10-guest.py) | `--make` makes `vt013-a` and `vt013-b` from `vt015-d`; `NAME` installs the prototype (`job-install.sh`) and records the new state |
| [`20-rows.py`](./20-rows.py) | `NAME RUN` starts a run from the recorded state and makes the actions of the host: power button, clicks, keys, captures, and after a power-off the start of the guest again |
| `job-*.sh`, `t-*.sh`, `t-buttons.py` | The jobs of `root` in the guest and the tests of the session user |
| [`test-m23/default.xml`](./test-m23/default.xml) | The panel default of the rows M-2 and M-3 |
| [`40-evidence.py`](./40-evidence.py) | Copies the evidence of the last runs to [`evidence/`](./evidence/). For the guests `vt013-a` and `vt013-b` the names begin with `a-` and `b-` |

A step is `python3 -I -B validation/vt-027/guard.py LABEL -- python3 -I -B validation/vt-013/20-rows.py GUEST RUN`. Every wait of a run has an end that the runner states before the run.

| Run | Guest | Rows | Evidence files begin with |
|---|---|---|---|
| `p1`, `p1-diag`, `p1-trace` | `vt015-d` | P-1 | the run name |
| `p2` | `vt015-d` | P-2 | `p2-` |
| `p3-default`, `p3-suspend` | `vt015-d` | P-3 | the run name |
| `c-wheel`, `c-shutdown`, `c-tester2` | `vt013-a`, `vt013-b` | C-1, C-2, C-3; the account is `tester` (in `wheel`), `tester` added to `_shutdown`, and `tester2` | `a-c-`, `b-c-` |
| `o-member-shutdown`, `o-member-restart` | `vt013-a`, `vt013-b` | O-1, O-3 | `a-o-member-`, `b-o-member-` |
| `o-nonmember`, `o-nonmember-restart` | `vt013-a`, `vt013-b` | O-2, O-3 | `a-o-nonmember-`, `b-o-nonmember-` |
| `m1` | `vt013-a` | M-1 | `a-m1-` |
| `m23` | `vt013-a` | M-2, M-3 | `a-m23-` |

In the runs of the group O a bus monitor of `root` records the system message bus, a list of processes is taken every 0.2 s, and process accounting is on. These are observers; they change no setting that a row reads.

## 6. Observations

### 6.1 Suspend and hibernation (P)

**P-1.** `zzz(8)` prints `Suspending system...` and returns after one second. QEMU reports no `SUSPEND` event, the kernel writes no line, and the processes and the display stay as they were ([`p1-job.txt`](./evidence/p1-job.txt), [`p1-host.txt`](./evidence/p1-host.txt), captures [before](./evidence/captures/p1-p1-before.png) and [after](./evidence/captures/p1-p1-after.png)). `apmd(8)` logs `system suspending` and no failure. In a trace of `apmd(8)` it looks for `/etc/apm/suspend`, which this guest does not have, and then makes the suspend request, which returns without an error ([`p1-trace-job.txt`](./evidence/p1-trace-job.txt)). **The refusal is silent: the caller of `zzz(8)` is told of no failure.** `dmesg` of this guest names the sleep states `S3 S4 S5` and no wake-up device (printed by the job of P-3, [`p3-suspend-job.txt`](./evidence/p3-suspend-job.txt)).

**P-2.** `apmd(8)` logs `system hibernating`, and `ZZZ(8)` prints `hibernate: Operation not supported`. The guest does not power off ([`p2-job.txt`](./evidence/p2-job.txt), [capture before](./evidence/captures/p2-p2-before.png)). The swap area is `sd0b`, 5,508,700 sectors of 512 bytes (2.63 GiB). The memory of the guest is 4096 MB, so the swap area is smaller than the memory. Whether an image would fit was not reached.

**P-3.** With `machdep.pwraction` at its default, 1, the button event of the rig shuts the guest down and powers it off ([`p3-default-host.txt`](./evidence/p3-default-host.txt)). At the value for suspend, 2, nothing happens and nothing is printed or logged ([`p3-suspend-job.txt`](./evidence/p3-suspend-job.txt)). A trace of `apmd(8)` over the event shows only a reading of the power status: it does not look for `/etc/apm/suspend` and logs no `system suspending`.

**Explanation, from the source and not from the rig** (tree of commit `9720849d`, 8.0-current). A suspend is refused when no device has registered as a wake-up device (`sleep_state` in `kern/subr_suspend.c`), and `acpi0` of this virtual machine names none. Hibernation needs a hibernate function of the disk of the swap area (`get_hibernate_io_function`), which exists for `wd` and for `sd` on `ahci`, `nvme`, `softraid`, `sdmmc`, and `ufshci`; the disk of the guest is `virtio-blk`. The fixed ACPI power button, which this virtual machine has, is handled by `acpi_pbtn_task` in `dev/acpi/acpi.c`, which starts the suspend of the kernel itself. A control-method power button (`acpibtn`), the lid, and the sleep button hand the request to `apmd(8)`.

### 6.2 Lock mechanism (L), suspend paths (Z), hibernation (H)

Open. See section 7.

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

The rule file of the ConsoleKit2 package gives `yes` for stop and restart to an active local session of a member of `_shutdown`, and for suspend and hibernation to one of a member of `wheel` (VT-015, row R-6). The three helpers of Xfce are allowed to every active local session by their policy files, whatever the groups of the account.

**C-3.** No authentication agent of polkit runs in either variant. `pkcheck -u` for an action that needs authentication ends with status 2 and `Authorization requires authentication but no agent is available.` ([`a-c-wheel-job.txt`](./evidence/a-c-wheel-job.txt), [`b-c-wheel-job.txt`](./evidence/b-c-wheel-job.txt)).

### 6.5 The session menu (M, variant A)

**M-1.** Switch User ([the menu](./evidence/captures/a-m1-try-switch-menu.png)) ends the session without asking. Two seconds after the click the sign-in screen is shown ([capture](./evidence/captures/a-m1-try-switch-2.png)). Afterwards no process of `tester` runs and there is one X server. Nothing is locked and no second session starts ([`a-m1-job.txt`](./evidence/a-m1-job.txt)).

**M-2.** A panel default that names the entries in the property `items` of the plugin `actions` is applied. With `+lock-screen`, `+shutdown`, `+restart`, `+logout`, and the others marked `-`, the menu is Lock Screen, Shut Down, Restart, Log Out ([capture](./evidence/captures/a-m23-m23-actions.png), [`a-m23-job.txt`](./evidence/a-m23-job.txt)). A default can remove entries and add Restart.

**M-3.** One launcher with the two entries Suspend and Hibernate shows a button that is the first item, with its name as label, and an arrow. The menu behind the arrow holds only the other item, Hibernate, with its icon ([panel](./evidence/captures/a-m23-m23-panel.png), [menu](./evidence/captures/a-m23-m23-launcher.png)). It does not present the items as one menu, and it has no label of its own. The icon names that the prototype of VT-015 gave the entries, `system-suspend` and `system-hibernate`, are in no installed theme; the run used `xfsm-suspend` and `xfsm-hibernate`, which the theme `hicolor` holds.

## 7. Open rows

The groups L, Z, and H have no result. WP-1 shows that the guest neither suspends nor hibernates (stop conditions 1 and 4 of the Handoff). Three decisions are asked of the architecture role: whether the rig may put the disk of the guest on an AHCI controller, to try hibernation; whether the rig may try to give the virtual machine a wake-up device, to try suspend; and whether the parts of the group L that do not need a resume are to be read now.

## 8. Differences

1. **P-1 was run four times.** Run 1 was a fault of the procedure: the job did not signal the host before `zzz(8)`, so the host did not watch for the event. Run 2 is the repeat for that cause. `p1-diag` and `p1-trace` are two further runs that add readings, beyond the one repeat that the Handoff allows. All showed the same.
2. **One run of O-1, variant B, was cut off** when the session of the developer role ended, before the guest reached the click (a cause of the rig). The guest ran a snapshot, so its recorded state did not change. The run was repeated once.
3. **O-2 has a run of its own for Restart.** In `o-nonmember` the session ends with Shut Down in variant A, so the click for Restart that follows lands on the sign-in screen and shows nothing. `o-nonmember-restart` was added.
4. **A log of the bus monitor is reduced** to the calls that ask for a power action or an authorization, their replies, and every error ([`40-evidence.py`](./40-evidence.py)).
5. **M-3 changes the icon names** of the two entries in the snapshot of its run (section 6.5).
6. **Lines of the log of the rig that say that a run was paused** are not copied.
7. Exploratory runs, which are not evidence, were used to find the places that the host clicks and the property names (`job-explore*.sh`, `t-explore*.sh`, and a first pass of `m23`).

### Choices that the specification leaves open

| Choice | Made |
|---|---|
| The content of the session record is stated (KOS-SEC-03, section 6.2); its syntax is not | One line: user identifier, display, time |
| The run-time directory of the session, as a hook script of `root` finds it | `/tmp/run/user/UID`, from the user identifier of the record |
| How long the lock command waits for the locker | At most 10 s; then it logs and ends with a failure |

## 9. Limits

1. A virtual machine. It does not suspend and does not hibernate, and it has no lid and no battery.
2. "Enabled" for the buttons of the dialog is read from their drawing (O-3).
3. The answers of polkit are those of `pkcheck(1)` for the process of the session. The actions of the group C were not tried; those that the menu uses are tried in the group O.
4. Why the session manager takes each way in the group O was not read in its source: the observations are the calls on the bus and the processes.

## 10. Proposed consequences

The architecture role decides. None of the results contradicts a fact of section 1 of ADR-0009.

| No. | Statement of a document | What the rig shows | Proposed correction |
|---|---|---|---|
| 1 | KOS-ARC-04, section 5.1: "Lid, power button: ... with the suspend performed by `apmd(8)`" and "Every suspend path of the default configuration therefore passes through `apmd(8)` and its hook scripts" | With the fixed ACPI power button and `pwraction=2`, `apmd(8)` is not asked (P-3; the suspend itself was not observed) | State that the kernel starts the suspend itself for this button, so no hook runs and nothing is locked. Keep `pwraction` at 1 and offer no suspend by the power button where the button is the fixed one |
| 2 | KOS-ARC-04, section 7: the session action command reports a refusal to the user | A refused suspend gives the caller of `zzz(8)` no error (P-1) | The Privileged Helper cannot learn of a refusal from the request. Say what it reports, or how it determines that the computer did not suspend |
| 3 | KOS-ARC-04, section 5.1, variant A: the session dialog runs `shutdown(8)` | It does so after ConsoleKit2 refuses (O-1a) | State the order: the dialog runs `shutdown(8)` where ConsoleKit2 does not authorize |
| 4 | FR-DSK-003; KOS-SEC-03, section 2.2, variant A: membership of `_shutdown` | For an account that is not a member, Shut Down and Restart are offered, end the session, and leave the computer on (O-2a) | Require the membership of every account that may sign in to the desktop, also of one that an administrator creates with the tools of the base system, or remove the entries for an account without it |
| 5 | KOS-ARC-04, section 5.1, variant B: polkit authorizes the active local session, and accounts are not members of `_shutdown` | It holds through the helper of the session manager, run through `pkexec`; the rule of ConsoleKit2 asks for `_shutdown` and refuses (O-2b, C-2b) | State that two authorizations apply and disagree, and that the helpers of Xfce are allowed to every active local session. The inspection of NFR-SEC-011 covers them |
| 6 | KOS-ARC-04, section 5.1: the menu offers Lock, Sign out, Suspend, Restart, and Shut down | The default menu has no Restart, and has Switch User, which ends the session (M-1) | The profile names the entries: add Restart, remove Switch User (M-2) |
| 7 | KOS-ARC-04, section 5.1: "one session menu" with the entries of the profile in variant A | A launcher with two items is a button and a menu of one (M-3); the menu of Xfce takes no foreign entry (VT-015, V-7) | Do not promise one menu with the packaged plugins. State the layout that results, or name the component that provides one menu |
| 8 | KOS-ARC-04, section 5.1: Hibernate is offered on a computer whose installation is prepared | The dialog Log Out offers Suspend and Hibernate enabled, on a computer that cannot hibernate and, in variant A, where polkit does not authorize (O-3) | The profile has to hide the buttons that do not apply. How was not examined |
| 9 | KOS-SEC-03, section 6.2, and KOS-ARC-04, section 5.2 | Neither states the syntax of the session record, or where a hook of `root` finds the run-time directory | State both |

## 11. Decisions

None yet.
