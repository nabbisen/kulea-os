# Handoff H-005-02 — A loss of power during a routine update, and the repair (VT-007, second part)

| Field | Value |
|---|---|
| Handoff | H-005-02 |
| RFC | [RFC 005](../../accepted/005-updates-upgrade-repository-offline-packages.md), sections 4.3, 5.1, 5.2, 5.4, 5.7, 5.8, and 7; of [RFC 001](../../done/001-validation-environment-and-baseline-facts.md) the sections 5.1, 5.2, and 7 |
| Validation task | VT-007 ([KOS-PMG-04](../../../docs/src/project/backlog.md), section 3.2), the part that [H-005-01](./H-005-01-update-tools.md) left open |
| Issued by | Architecture role, 2026-12-26 |
| For | Implementation and testing role |
| Depends on | H-005-01: the guests `vt007-s`, `vt007-d`, and `vt007-du`, the inputs, the conditions of a run, and the record of the first part. H-001-04: the removal of power on a raw disk image (record of VT-032) |
| Review request | `.git-exclude/review-requests/H-005-02-review-request.md` |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Remove the power of a guest at a fixed list of points while `syspatch(8)`, `pkg_add(1)`, `pkg_delete(1)`, and `fw_update(8)` change the system, start the guest again, and record three things for each point: the state that the tool left, what a check then reports, and what brings the system to the state of a run that was not interrupted. The record is the evidence for the detection and the repair that [KOS-ARC-06](../../../docs/src/architecture/packages-updates.md), section 10, specifies.

One row of this Handoff has nothing to do with power: the preview of an installation (row V-1). The documents state its mode since version 0.15.0, and no row has run it.

## 2. Background

1. KOS-ARC-06, section 10, specifies how an interrupted operation is found (a `partial-` package, the journal of the helper) and repaired (`pkg_check(8)`, then a new run). It rests on manual pages. KOS-SEC-04, sections 6.5 and 6.6, assumes that an interruption leaves each item not installed, installed, or recorded as partial. Nothing of this is observed for a loss of power.
2. The first part found that `syspatch -l` lists a patch by its rollback archive, and that the consistency check of KOS-ARC-06, section 10.2, item 2, does not find a patch whose files were replaced in part. Whether a loss of power leaves such a patch is a question of this Handoff.
3. The first part found that a second run of `pkg_add -u`, with the cause of a failure removed, left no `partial-` package (row K-3). KOS-ARC-06 specifies `pkg_check(8)` before the new run. Which of the two a loss of power needs is a question of this Handoff.
4. RFC 005, section 5.1, bounds this part: a fixed list of points, not a search of every point in time. A point outside the list is not covered, and the record says so.
5. Facts that I checked on 2026-12-26. Verify each before you rely on it.
   - `86-power.py` of VT-032 has the way `kill-raw`: it ends the QEMU process on a raw copy of the recorded disk image and starts the guest again on that copy. The record of VT-032 states why the copy is raw.
   - `syspatch(8)` of the release writes the rollback archive of a patch before it replaces files, lists as installed the directories that hold such an archive, and removes a patch directory without one at the start of an installation (`usr.sbin/syspatch/syspatch.sh`).
   - `pkg_check(8)` documents `-n` as the mode that performs checks only, `-f` to force the removal of bogus package information, and `-I` for a mode without interaction.
   - `pkg_add(1)` documents `-s` as the dry run that reports the changes in disk size and does not fetch complete packages.
   - In the first part each of the three installations ended within minutes, and that of the firmware package within seconds. The points lie close together.
6. `dbupdate(8)`, the kulea packages, the helper and its journal, and the release upgrade are not subjects of this Handoff.

## 3. Requirements that apply

KOS-PMG-04, exit evidence of VT-007: the repair of a package operation that a loss of power interrupted. KOS-ARC-06, sections 9, 10.1, and 10.2. KOS-SEC-04, section 6.5, assumptions A3 and A4, and section 6.6, assumption A2. KOS-SEC-05, section 6.3, as far as it applies to tools without the product, and section 6.4, rows WF-04 and WF-05. ADR-0032, section 8, item 8. RFC 005, section 5.8.

## 4. Scope

### 4.1 Change scope

`validation/vt-007/` (procedure files, the record, the evidence) and the row of VT-007 in `validation/README.md`.

### 4.2 Non-change scope

Everything else: the documents, the RFCs, the files of earlier tasks, the procedure files of VT-032, and the recorded states of the guests, those of the first part included. The local copy is not added to and not altered.

## 5. Required work

### Design that is fixed

1. **A point** is named by an event that the rig observes, and a delay after it: a request that the service of the rig receives, or a line that the tool prints and that the rig reads at the console. The procedure states both for every point before the run. A point is not named by a time since the start of the tool alone.
2. **The removal of power** is the end of the QEMU process on a raw copy of a recorded disk image, as VT-032 established it. The recorded states are never written. A copy is deleted when its row has its evidence.
3. **Three repetitions of every point.** Their outcomes can differ. Every outcome is recorded, and the result of the row is that of the worst.
4. **The conditions of a run** are those of the first part (record of VT-007, section 3.2): the tool runs as a daemon runs it.
5. **What is recorded for each repetition**, in this order:
   1. where the run was: the last line of the tool and the last request before the removal;
   2. the start afterwards: whether the guest reaches the login prompt without an input, and the messages of the repair of the filesystems;
   3. the state as the tools read it back: `syspatch -l` and `syspatch -c`; the installed packages, every name that begins with `partial-`, and `pkg_check(8)` in the mode that changes nothing; `fw_update -n` and the entry of the package database;
   4. the state as the measurement of VT-027 gives it: every path that the interrupted item replaces is the old one, the new one, or neither. The two references are the measurements of the state before, and of the state after a run that was not interrupted;
   5. what a check reports in this state: the check commands of KOS-ARC-06, section 4.2, for the tool of the row;
   6. the repair, by the means of design item 6, and the state after it against the state of a run that was not interrupted, with every path that differs.
6. **The means of repair are fixed, and they are tried in this order.** Each is tried on its own copy of the state after the start, so that one does not hide what the next would have done. No other means is used.

   | Tool | First | Second |
   |---|---|---|
   | `syspatch(8)` | a new run of `syspatch` | `syspatch -r` until the interrupted patch is reverted, then `syspatch` |
   | `pkg_add(1)`, `pkg_delete(1)` | a new run of the same command | `pkg_check -f -I`, then the same command |
   | `fw_update(8)` | a new run of the same command | none |

   Where neither brings the state of a run that was not interrupted, the row says so, with what remained. That is a finding, and you do not look for a third means.
7. **The statement of every row X** is the same, so that its result has a meaning:
   - a. the guest starts without an input;
   - b. every item of the interrupted step is not installed, installed, or recorded as partial, and no file is neither the old nor the new one;
   - c. no read-back and no check reports an item as installed that is not completely installed;
   - d. the first means of repair brings the state of a run that was not interrupted.

   "Shown" means that all four hold in all three repetitions. Otherwise the row is "Shown not to hold", and it names the clause and the repetition.

### WP-1 The means

1. How each point of WP-2 is hit: the event, the delay, and how the rig reads the event. Try the means with one control run for each tool, in which the power is not removed, and with one point of each tool.
2. The two reference measurements for each tool, and how a path is classified as old, new, or neither.
3. The mount options of the filesystems of the guests, stated in the record.
4. The space that a row needs in the work area, stated before the series starts.

### WP-2 The rows

"The middle patch" and "the middle package" are fixed by name in the procedure before the first run: one with many files, so that the point can be hit.

| Row | Guest and command | The power is removed | Source |
|---|---|---|---|
| XP-1 | `vt007-s`, `syspatch` | while the archive of the first patch is retrieved | KOS-SEC-04 §6.6 A2; KOS-SEC-05 §6.4 WF-05 |
| XP-2 | the same | while the files of the middle patch are replaced, after its rollback archive is written | the same; KOS-ARC-06 §10.2 item 2 |
| XP-3 | the same | between two patches: after the line of one patch, before the files of the next are replaced | the same |
| XP-4 | the same | during the relink of the kernel that ends the run | the same; KOS-ARC-06 §4.5 item 1 |
| XP-5 | the same | within one second after `syspatch` has ended | KOS-SEC-05 §6.3 item 1 |
| XK-1 | `vt007-d`, `pkg_add -u -I -x` | while the first package is retrieved | KOS-SEC-04 §6.5 A4, §6.6 A2; KOS-SEC-05 §6.4 WF-05 |
| XK-2 | the same | while the files of the middle package are replaced | the same; KOS-ARC-06 §10.1 |
| XK-3 | the same | between two packages | the same |
| XK-4 | the same | after the last package is replaced and before the command has ended | the same |
| XK-5 | the same | within one second after the command has ended | KOS-SEC-05 §6.3 item 1 |
| XK-6 | a state made from `vt007-du` for the row, in which one package and at least two that only it needs are removed; `pkg_add -I -x` of that package | while the files of the second package are written | KOS-PMG-04; KOS-SEC-05 §6.4 WF-04 |
| XK-7 | `vt007-du`, `pkg_delete -I -v` of one package with many files that no other needs | while its files are removed | the same |
| XK-8 | `vt007-d`, `pkg_add -u -I -x`, then `sync` | within one second after `sync` has ended | KOS-ARC-06 §4.4; KOS-SEC-04 §6.6 A2 |
| XK-9 | `vt007-d`, `pkg_add -u -I -x` | 60 seconds after the command has ended, with nothing run in between | the same |
| XS-1 | `vt007-d`; every file system that the command writes to is mounted with the option `sync` (`mount -u -o sync`) before `pkg_add -u -I -x` | the point of XK-2 | KOS-ARC-06 §4.4, §10.1; KOS-SEC-05 §6.3 |
| XS-2 | the same | the point of XK-4 | the same |
| XF-1 | the guest and the command of row F-2 of the first part | while the firmware package is retrieved | KOS-SEC-04 §6.6 A2; KOS-SEC-05 §6.4 WF-05 |
| XF-2 | the same | while the firmware package is installed | the same |
| XF-3 | the same | within one second after the command has ended | KOS-SEC-05 §6.3 item 1 |
| XR-1 | the state of XR-3 after its start; if that guest does not start, the first repetition of XK-3, else of XK-4, that starts; one repetition | once more, while the second means of repair runs (`pkg_check -f -I`) | KOS-SEC-05 §6.3 item 3; KOS-SEC-04 §6.5 A3 |
| XR-2 | the state that XR-1 uses, and the state of XK-6 after the start | no removal. `pkg_check -n -I` and `pkg_check -f -I`: outputs, exit statuses, whether `-n` changes a path, and whether the package database passes the check afterwards | KOS-ARC-06 §10.2 items 1 and 3; KOS-SEC-04 §6.5 A3 |
| XR-3 | the first repetition of XK-2 in which the guest does not start without an input | no removal. At the prompt of the failed start: a shell, `fsck -y`, and a restart, and nothing else. Recorded: the output of `fsck`, whether the guest then starts without an input, and the clauses b to d of design item 7 | KOS-SEC-05 §6.3 items 5 and 6 |
| V-1 | `vt007-du`, as the user `tester`: `pkg_add -s` and `pkg_add -n` of the package of XK-6 in the state of that row, and of one package of more than 50 MB that is removed for the purpose | no removal. For each mode: output, exit status, the requests with their sizes, every path that changes, `/tmp` included, and whether the output names the additional packages and the change in disk use | KOS-ARC-06 §9, row "Preview" |

For XR-1 the statement is that of design item 7 with the second means in clause d. For XR-2 and V-1 the record states what was observed against the sentence of the document that the row names. XR-3 is the one exception to section 9, item 2: its three steps are fixed here, and it applies to that row only. If no repetition of XK-2 fails to start, XR-3 is "Not observable in the rig".

For XS-1 and XS-2 the statement is that of design item 7. The references are two starts without the tool and two runs that are not interrupted, each with the mount; the means of repair run with the same mount. The record states besides: which file systems were mounted so and what `mount(8)` then reports for them; the duration of the run that is not interrupted, with the mount and without it; and whether `mount -u -o nosync` after the step brings back the options of before. One trial of XS-1 comes first. If the run with the mount takes more than ten times as long as without it, stop and report before the repetitions (section 12).

### WP-3 The record

`validation/vt-007/record.md` is completed, not replaced. The sections of the first part stay as they are, with their section 11. The second part is added as new sections after them: its result table, the means of WP-1, the observations, the differences, the limits, and the proposed consequences. The header then has the state "Complete", and the coverage table names the rows X for the repair after a loss of power. The limits name what the list of points does not cover: every other point in time, `dbupdate(8)`, an update under the helper, and hardware.

## 6. Required evidence

1. For each repetition, the files of design item 5 under `validation/vt-007/evidence/`.
2. For each row, the list of the paths that differ from the state of a run that was not interrupted, after the repair, also when it is empty.
3. For WP-1, the control runs.

## 7. Document updates

None by this Handoff. The architecture role decides the proposed consequences and changes the documents.

## 8. Acceptance criteria

1. Every row of WP-2 has one result of RFC 003, section 5.2, and each that is not "Shown" names the clause, the repetition, and what remained.
2. Every repetition names its point by event and delay, and the evidence shows where the run was when the power was removed.
3. Another person can repeat each row from the record, the committed files, and the local copy.
4. `sh validation/vt-032/90-check.sh` passes; `sh validation/vt-044/98-evidence.sh` gives the result that it gave before; the recorded states of all guests are unchanged.

## 9. Prohibited shortcuts

1. Do not alter a tool, and do not turn off a verification.
2. Do not use a means of repair that design item 6 does not list. Do not repair a filesystem by hand: a guest that does not start without an input is the observation of clause a, and the repetition ends there.
3. Do not take the output of a tool as the state. The state is what the read-back and the measurement show.
4. Do not replace a point that you could not hit by a reading of the source. The row is then "Not determined", with what was tried.
5. Do not run a repetition again because its outcome differs from the others. A repetition is run again only when the point was not hit, and the record says how often that was.
6. Do not give a guest a route, a name service, or a certificate authority. The exception of the first part was for its rows B-2 to B-4 and does not extend to this Handoff.
7. Do not change a procedure file of VT-032. Use it, or write a file of VT-007 that uses it.
8. Do not commit a package, a patch archive, a firmware file, or a disk image.

## 10. Security, privacy, and resource constraints

1. `sh validation/vt-032/90-check.sh` before each commit. Output that describes a processor is not copied.
2. No number of processors or threads of the host is written in a file.
3. No program of the host outside rule 7 of RFC 001, section 5.1. Ask before you use one.
4. Every run of a guest goes through the heat guard, at the lowest priority. The resource rules are not relaxed. One guest at a time. The copy of a disk image runs at the lowest priority too.
5. Every wait has an end, stated in the procedure before the run.
6. Figures of the host stay in the work area. **No published file marks where a pause of the guard was** (review of H-005-01, sections 4 and 5): no pause line, no list of the repetitions that were left out, and no times in a log from which a repetition is missing. A repetition in which a pause fell between the event and the removal counts as "the point was not hit". The repetitions that are used are stored under the numbers 1 to 3 of their order.
7. Accounts and passwords of the guest are test data and are stated in the record. No key and no checksum of a key is committed.
8. **The work can be stopped within two hours.** A stopping point at least every two hours; the state of a series of runs is kept in the work area; one command starts the series again and skips the repetitions that have a result.
9. **A finding that looks like a vulnerability of a tool of OpenBSD** is reported in the review request and nowhere else (KOS-OPS-05, section 5.6). Stop and ask before you go on with that row.

## 11. Known risks

1. **A point may be too short to hit.** `fw_update(8)` ended within seconds in the first part. State what was tried; the row is then "Not determined".
2. **The outcomes of one point may differ** between repetitions, because the filesystem decides what of the last writes is on the disk. Design item 3 covers it.
3. **A guest may stop in single-user mode after a removal.** That is an observation of this task and not a fault of the rig, as long as the disk is a raw copy. Record the messages.
4. **The measurement of a state takes longer than the run.** Measure only the paths that the two references show as different, and say so.
5. **The first means of repair may succeed everywhere.** Then the second means is still run for XR-1 and XR-2, which ask about it by themselves.

## 12. Questions and stop conditions

Stop and write a question when:

1. a point of WP-2 cannot be named by an event that the rig observes;
2. a row needs a change of a file of VT-032 or anything of the host;
3. the work area would grow by more than 40 GB at one time, or a row needs a file that the local copy does not hold;
4. a guest does not start after a removal and the cause may lie in the rig and not in the guest;
5. constraint 9 of section 10 applies;
6. an instruction of this Handoff contradicts RFC 005, RFC 001, or a document. Check the rows against KOS-ARC-06, section 10, and KOS-SEC-05, section 6.3, before the first run, and ask at once if they differ.

Write the question at the top of the review request, with: what you were doing, what you found, the options you see, and what you need. The answer is a numbered section of `.git-exclude/reviewed/H-005-02-review.md`. Continue only with work that does not depend on the answer.

## 13. Commit, review, and push

1. Commit only files of section 4.1, on the branch `main`, with messages of the form `validation: VT-007 <what>`.
2. Before each commit, run the check of section 10, item 1, and confirm with `git status` that no other file is staged.
3. **Do not push.** The architecture role reviews the local commits and pushes after it has accepted them. The branch `embargo/vt-017-a6` is not touched.
4. Write the review request at the path in the header: a summary, the files, the decisions you took and why, every difference from this Handoff, the commands with their results, and what you want the review to look at.
5. **Report in five parts,** each at the top of the review request, each small enough to be reviewed in one sitting:
   - Part 1 after WP-1: the means, the control runs, and one point of each tool. **Wait for the review of Part 1** before the series.
   - Part 2: the rows XP-1 to XP-5.
   - Part 3: the rows XK-1 to XK-5, XK-8, XK-9, and XR-1 to XR-3.
   - Part 4: the rows XK-6, XK-7, XF-1 to XF-3, and V-1.
   - Part 5: the rows XS-1 and XS-2, with the record complete.
6. Delete files by name. `git clean` is not used in the shared working tree.

## 14. Amendments

| Date | Change |
|---|---|
| 2026-12-26 | After Part 1 (the means, with one trial of a point of each tool). XK-7: the command has `-v`; without it `pkg_delete(1)` prints nothing, and the row had no event. XK-8 and XK-9 are added: a trial of XK-5 left files that were neither old nor new after the command had ended with status 0, and the two rows ask what makes the result of an update durable. XR-3 is added: in two trials of XK-2 the guest did not start without an input, and the row asks what the documented step of `fsck(8)` then gives. XR-1 and XR-2 name the state they use. The other rows are unchanged |
| 2026-12-27 | After Parts 3 and 4. XS-1 and XS-2 are added as Part 5: in the rows XK-2 to XK-5 a loss of power left a state that no means repaired, and in XK-8 a `sync` after the command kept the result of the run. The two rows ask whether a mount with the option `sync` during the step keeps the state repairable at the points of XK-2 and XK-4. The other rows are unchanged |
