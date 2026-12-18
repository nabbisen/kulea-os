# Handoff H-003-03 — Session power actions and lock before suspend (VT-013)

| Field | Value |
|---|---|
| Handoff | H-003-03 |
| RFC | [RFC 003](../../accepted/003-desktop-session-toolkit-and-privilege.md), sections 5.1 to 5.5 and 7; of [RFC 001](../../done/001-validation-environment-and-baseline-facts.md) the sections 5.1, 5.2, and 7 |
| Validation task | VT-013 ([KOS-PMG-04](../../../docs/src/project/backlog.md), section 3.3); one row is an addition to VT-015 |
| Issued by | Architecture role, 2026-12-15 |
| For | Implementation and testing role |
| Depends on | H-003-02: the guest with the default service set (`vt015-d`), the prototype of the profile, and the procedure files of VT-015 |
| Review request | `.git-exclude/review-requests/H-003-03-review-request.md` |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Show on OpenBSD 8.0, in the test rig, how the session behaves when the computer suspends, hibernates, shuts down, and restarts, in the two variants of the session that KOS-ARC-04, section 5.1, specifies; and whether the session is locked on resume on every path. The result is the evidence for the choice between the variants (ADR-0009, section 6, rule 5).

## 2. Background

The design of the lock before suspend rests on sources and manual pages: `apmd(8)` runs a hook script, the script asks the session to lock and waits, and then the computer suspends. None of it has been run.

VT-015 added three facts that this task starts from (record of VT-015, section 6.6).

1. With the default service set, ConsoleKit2, polkit, and UPower run in a session of variant A too: `xfce4-session` asks for ConsoleKit2 by itself.
2. The session menu of Xfce takes no entry of another program. Its entries Suspend and Shut Down are enabled when the system bus runs.
3. The rule file that the ConsoleKit2 package installs answers by group: `_shutdown` for stop and restart, `wheel` for suspend and hibernation.

So the two variants are closer in practice than the documents assume, and a path through ConsoleKit2 exists in both. Whether that path passes through `apmd(8)` and its hook scripts is not known.

## 3. Requirements that apply

- RFC 003, section 5.2 (one result for every row and part), 5.3 (prototypes), 5.4 (what the virtual machine cannot present, and suspend determined first), 5.5 (inputs), and 7.
- The specification: KOS-ARC-04, sections 5.1 (with the action at the critical battery level), 5.2, 7, and 9; KOS-SEC-03, sections 2 and 6.2; KOS-ARC-07, section 2; ADR-0009, section 6, rule 5, and section 8, items 3 and 4.
- The supplement of BL-012, `.git-exclude/rules/project-instructions-openbsd-hosts.md`.

ADR-0008, section 8, item 6 (suspend requested through the Privileged Helper) is not part of this Handoff. The helper exists after H-003-06, and the item is answered there (RFC 003, section 5.1).

## 4. Scope

### 4.1 Change scope

1. The new directory `validation/vt-013/`: the record, the procedure files, the prototype, and the evidence.
2. One row for VT-013 in `validation/README.md`.
3. For row N-1 only: an addition to `validation/vt-015/record.md` (a new section 6.7, and the lines of the table and of section 9 that it changes) with its evidence under `validation/vt-015/evidence/`.
4. If the rows of hibernation need it: one option of `validation/vt-032/30-guest.sh` that keeps QEMU when the guest powers off. It is shown as in H-003-01 that the command lines without the option are the same byte for byte.

### 4.2 Non-change scope

No file under `docs/`. No other file of another validation task: the procedure files of the rig and of VT-015 are imported. No recorded state of an earlier task is written to: the guests of this task are new images.

## 5. Required work

### Design that is fixed

1. **Suspend is determined first** (WP-1). If the guest does not suspend and resume, every row of the groups Z and H is "Not observable in the rig". Report that before any other work.
2. **The default service set.** The changes outside the assigned directories are the service settings of KOS-ARC-07, sections 2.2 and 2.3, through `rcctl(8)`, as in the guest `vt015-d`; and the files `/etc/apm/suspend`, `/etc/apm/hibernate`, and `/etc/apm/resume`, which are deviation DEV-06. A row that needs another setting (a group of an account, `machdep.pwraction`, a service turned off) changes it in the snapshot of its run and says so.
3. **Two variants, one difference.** Variant A is the session of VT-015. Variant B differs in the session start file alone: `startxfce4` with its ConsoleKit option. Group membership of the test account is a parameter of a row, not of a variant.
4. **The specification decides.** The hook scripts and the lock command are written from KOS-ARC-04, section 5.2, steps 1 to 5, and from nothing else. Where the section cannot be carried out as written, that is a finding: stop the row and report it.
5. **Two stand-ins, named as such.** The session record (KOS-SEC-03, section 6.2) is written by the procedure as root, at the place and in the form of that section: the programs that write it belong to VT-012. The session action command requests the suspend with `zzz(8)` or `ZZZ(8)` as the test account, which is a member of `wheel`: operation OP-05 belongs to VT-012.
6. **"Locked on resume" has three observers**, and a row is "Shown" only when all three agree.
   1. The lock was complete before the suspend: the time of the lock state file against the line of `apmd(8)` in the system log.
   2. The first capture after the wake event, before any input, shows nothing of the session.
   3. Text that the host types after the wake event does not reach a program of the session that had the focus before the suspend.
7. **No authorization is tried by doing.** What polkit answers is read with `pkcheck(1)`, which performs nothing.
8. **The rows are those of WP-3.** Do not add a row, and do not leave one out.

### WP-1 Does the guest suspend, hibernate, and resume

From a snapshot of `vt015-d`, as root on the guest, with no hook script installed:

| Row | What is shown |
|---|---|
| P-1 | `zzz(8)` suspends the guest; a wake event of the rig resumes it; the processes of the session and the display are as before |
| P-2 | `ZZZ(8)` writes the image and powers the guest off; the next start resumes it; the processes of the session and the display are as before. State the size of the swap area and of the memory of the guest. If the installed state is not prepared for hibernation, say what is missing and stop the rows of group H |
| P-3 | The power button event of the rig with `machdep.pwraction` at its default, and at the value for suspend |

Report the three results at the top of the review request before WP-2, and continue with the rows that they allow.

### WP-2 The prototype and the guests

Under `validation/vt-013/profile/`, with a script that installs it on top of the profile of VT-015:

1. the three hook scripts and the lock command of KOS-ARC-04, sections 5.2 and 9;
2. the session action command with the stand-in of design rule 5;
3. the session start file of variant B.

Two recorded states on the base of `vt015-d`: one for each variant. The second account `tester2`, a member of its own group only, exists already. The prototype is a commit of its own before the first run that uses it. Rule 6 of RFC 001, section 5.1, applies: these files are evidence, not components.

### WP-3 The rows

Each row of the groups Z, H, O, and C has part a (variant A) and part b (variant B), with one result each.

**The mechanism of the lock**

| Row | What is shown | Asked by |
|---|---|---|
| L-1 | `apmd(8)` runs the hook script, waits for its end, and then suspends: the order from the system log | KOS-ARC-04 §5.1, fact 4 |
| L-2 | The lock command locks, returns when the locker is active, and writes the lock state file; the hook ends when the file is newer than its signal | §5.2, steps 3 and 4 |
| L-3 | With no session record (the sign-in screen), the hook ends at once and the guest suspends and resumes to the sign-in screen | §5.2, step 5 |
| L-4 | With the lock request receiver stopped: the hook writes its record after five seconds, the guest suspends, the resume hook repeats the request; and the state of the session on resume, with the three observers | §5.2; ADR-0009 §8.3 |
| L-5 | With `apmd(8)` turned off: what each of the paths Z-1 to Z-5 does | KOS-PMG-04 |
| L-6 | The hook scripts read the session record, send one signal, and compare the time of one file: a listing of what they open and run, from the scripts and from a trace of one run | §5.2 |

**The suspend paths: is the session locked on resume**

| Row | Path | Asked by |
|---|---|---|
| Z-1 | `zzz(8)` in a terminal of the session | ADR-0009 §8.3 |
| Z-2 | The Suspend entry of the profile (the session action command) | ADR-0009 §8.3 |
| Z-3 | The Suspend entry of the Xfce session menu, and the Suspend button of its Log Out dialog. State what carries the request, and whether it passes through `apmd(8)` and the hook | ADR-0009 §8.3 |
| Z-4 | The idle suspend setting of the power manager, set to its shortest period. State what carries the request | ADR-0009 §8.3 |
| Z-5 | The power button configured for suspend | ADR-0009 §8.3 |
| Z-6 | The lid | ADR-0009 §8.3 |
| Z-7 | The automatic action of `apmd(8)` at the critical battery level | KOS-ARC-04 §5.1 |

**Hibernation**

| Row | What is shown | Asked by |
|---|---|---|
| H-1 | `ZZZ(8)`: the hibernation hook runs, and the session is locked on resume | KOS-PMG-04 |
| H-2 | The Hibernate entry of the profile: the same | KOS-ARC-04 §5.1 |

**Shut down and restart**

| Row | What is shown | Asked by |
|---|---|---|
| O-1 | With the test account a member of `_shutdown`: Shut Down from the session menu powers the guest off, and Restart starts it again. State where Restart is offered, and what carries each request (`shutdown(8)` run by the session, or ConsoleKit2) | ADR-0009 §8.4 |
| O-2 | With the test account not a member of `_shutdown`: what the same entries do, and what the user is shown | KOS-ARC-04 §5.1 |
| O-3 | The buttons of the Log Out dialog of Xfce and which of them are enabled, for both memberships | FR-DSK-003 |

**Services and authorization**

| Row | What is shown | Asked by |
|---|---|---|
| C-1 | Which of the daemons of ConsoleKit2, polkit, and UPower run, and whether ConsoleKit2 holds a session for the test account, with its properties (active, local) | KOS-PMG-04; KOS-SEC-03 §2 |
| C-2 | What polkit answers, read with `pkcheck(1)`, for the actions of the ConsoleKit2, session manager, and power manager policy files that the record of VT-015 lists (R-6), for three accounts: a member of `wheel`, a member of `wheel` and `_shutdown`, and `tester2` | KOS-PMG-04; ADR-0008 §8.10 |
| C-3 | Whether an authentication agent of polkit runs in the session, and what a request that needs authentication leads to | KOS-SEC-03 §2 |

**The session menu (variant A only; evidence for the layout)**

| Row | What is shown | Asked by |
|---|---|---|
| M-1 | What the entry Switch User does | FR-DSK-003 |
| M-2 | Whether a default of the profile can remove entries from the plugin `actions` (its property for the list of entries): a panel default that names the entries, and the menu that results | KOS-ARC-04 §5.1 |
| M-3 | Whether one launcher with several items presents them as one menu, with a label and with icons that the installed themes hold | KOS-ARC-04 §5.1 |

**The log of notifications (addition to VT-015, row V-3)**

| Row | What is shown | Asked by |
|---|---|---|
| N-1 | The setting with which a displayed notification is logged. Set "log always", or what the dialog calls it, in the settings dialog of the notification service, and read which property it writes, with its type and value. Then one notification with the default period of the popup, and readings of the log 6 s after it and 15 s after the popup has closed; then the plugin of the panel. If the dialog cannot be operated, set `/log-level` with the type `uint` to 1, to 2, and to 0, with the same two readings for each | FR-DSK-011 |

Known before the work (RFC 003, section 5.4): Z-6 and Z-7 need a lid and a battery. Their result is "Not observable in the rig", with what is missing and what the guest does show (for Z-7: the flags of `apmd(8)` that the specification names, and the line with which the daemon reports the battery). Do not answer them from sources.

### WP-4 The record

`validation/vt-013/record.md`, in the form of RFC 001, section 5.1, with the coverage table of WP-3. It contains one table that the choice between the variants can be read from: for each path, in each variant, what carries the request, whether it passes through `apmd(8)` and the hook, and whether the session is locked on resume. The proposed consequences name the statement of a document and the correction. A result that contradicts a fact of section 1 of ADR-0009 is marked as such.

The record does not choose the variant. It states what each variant does.

## 6. Required evidence

| Evidence | Content |
|---|---|
| For each row and part | The commands or the test program with their output; the lines of the system log with their times; a capture where a row rests on what the display shows |
| `profile/` | The prototype, as installed |
| The answers of `pkcheck(1)` | As a text file, one line for each action and account |
| The record | Coverage table, the table of the paths, observations, differences, limits, proposed consequences |

## 7. Document updates

None by this Handoff. The architecture role decides the proposed consequences and changes the documents.

## 8. Acceptance criteria

1. Every row and part of WP-3 has one result of RFC 003, section 5.2, and each that is not "Shown" names what is missing or what was tried.
2. Every row of group Z and H that is "Shown" rests on the three observers of design rule 6. A path on which the session is not locked on resume is "Shown not to hold", with the observer that failed.
3. Every reading that depends on an event names its moment.
4. The two stand-ins are named wherever a row rests on them.
5. `sh validation/vt-032/90-check.sh` passes; the evidence of VT-032 and `sh validation/vt-044/98-evidence.sh` give the results that they gave before; the recorded states of `vt015-g` and `vt015-d` are unchanged.
6. No capture shows anything but the display of the guest.

## 9. Prohibited shortcuts

1. Do not call a session locked because the locker reports that it is active. The display and the input are the property.
2. Do not lengthen the five seconds of the hook, and do not add a wait to a script to make a row pass. A lock that comes late is a result.
3. Do not add the test account to a group, write a polkit rule, or start a daemon by hand to make an entry work. What the default gives is the observation; a changed membership is a stated parameter of a row.
4. Do not run a power action, a hook script, or the prototype on the host.
5. Do not answer a row from sources.

## 10. Security, privacy, and resource constraints

1. `sh validation/vt-032/90-check.sh` before each commit. A capture is looked at before it is committed. Output of `apm(8)` and of the kernel holds a clock rate of the host: such a line is not copied.
2. Every run of a guest goes through the heat guard, at the lowest priority. The resource rules are not relaxed. One guest at a time.
3. Every wait has an end, stated in the procedure before the run: for a guest that is suspended, the wait for the wake; for a guest that hibernates, the wait for the power-off and for the resume. A run that passes its end is stopped and recorded; it is repeated once at most, and only for a cause of the rig. A guest that does not come back is stopped at once and reported.
4. Figures of the host stay in the work area.
5. Accounts and passwords of the guest are test data and are stated in the record.

## 11. Known risks

1. **The guest may not resume**, or may resume with a display that the X server does not restore. WP-1 determines it. A display that stays black after resume is a result of P-1, with the state of the processes, and the rows that need the display are then "Not observable in the rig".
2. **The clock of a resumed guest** may jump. The order of events is taken from one log of the guest, not from the clock of the host.
3. **A wake event may arrive as input** in the session. Observer 3 types its text after the first capture, and the record says what the wake event was.
4. **The power manager may act on its own** at the idle period or at a level, beside `apmd(8)`. That is what Z-4 asks; two mechanisms that both act are a finding.
5. **The Log Out dialog saves a session.** A saved session of an earlier run changes what the next run starts. Each run starts from the recorded state.

## 12. Questions and stop conditions

Stop and write a question when:

1. WP-1 shows that the guest does not suspend or does not resume: report, and continue with the groups O, C, M, and N;
2. the specification cannot be carried out as written (design rule 4);
3. a result contradicts a fact of section 1 of ADR-0009: report it at once;
4. a row needs a change of a file of the rig other than the one of section 4.1, a package that the mirror does not hold, or anything of the host;
5. a guest does not come back;
6. an instruction of this Handoff contradicts RFC 003, RFC 001, or a document. Check the fixed design against KOS-ARC-04 and KOS-ARC-07 before the first run, and ask at once if they differ.

Write the question at the top of the review request, with: what you were doing, what you found, the options you see, and what you need. The answer is a numbered section of `.git-exclude/reviewed/H-003-03-review.md`. Continue only with work that does not depend on the answer.

## 13. Commit, review, and push

1. Commit only files of section 4.1, with messages of the form `validation: VT-013 <what>`; for row N-1, `validation: VT-015 <what>`. The prototype is a commit of its own, before the first run that uses it.
2. Before each commit, run the check of section 10, item 1, and confirm with `git status` that no other file is staged.
3. **Do not push.** The architecture role reviews the local commits and pushes after it has accepted them.
4. Write the review request at the path in the header: a summary, the files, the decisions you took and why, every difference from this Handoff, the commands with their results, and what you want the review to look at.
5. The review is answered in `.git-exclude/reviewed/H-003-03-review.md`.

## 14. Additions and corrections after the reviews

The reviews of 2026-12-15 and 2026-12-16 added to this Handoff and corrected it. The text above is left as it was issued. The record of VT-013 holds what followed.

1. **The guest of the rig neither suspended nor hibernated (WP-1).** The Handoff allowed one option of `30-guest.sh` (section 4.1, item 4). The reviews allowed three more, each after a question and each bounded: `ahci` (the target disk on the AHCI controller, for hibernation and for a resume that the disk survives), `acpi-wake` (an ACPI table of the task with one wake-up device, compiled in a guest), and `ps2-kbd` (a PS/2 keyboard and no USB keyboard). Command lines without the options are unchanged. Every row that rests on an option says so.
2. **Group L when the guest does not suspend.** The Handoff said nothing. The group was run after the attempts, in the state they gave.
3. **Rows added:** N-2 (a profile default for the log level of the notification daemon; recorded in VT-015), M-4 (the buttons of the dialog Log Out removed by a default), and Z-8 (the Suspend entry of the Xfce session menu for an account that is not in `wheel`). Row Z-3 also reads the property `/shutdown/LockScreen` of the session manager.
4. **The observers of "locked on resume"** (design rule 6). Observer 1 is read from the test of the hook in the trace of `apmd(8)` and not from the time of the lock state file: the resume hook makes the locker write the file again. The series adds the unlock: after the readings the password of the test account is typed, and the processes of the session are compared with those before the suspend.
5. **Lines of the log of the rig that say that a run was paused** are not copied into evidence, by a decision of the project owner of 2026-12-15. One note stands in the place of each.
6. **The work can be stopped within two hours**, as the project owner expects (2026-12-16): a stopping point at least every two hours, the state of a series of runs in the work area, one command that starts a series again, and no single wait longer than two hours.
