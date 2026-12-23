# Handoff H-005-01 — The update tools: check and installation (VT-007, first part)

| Field | Value |
|---|---|
| Handoff | H-005-01 |
| RFC | [RFC 005](../../accepted/005-updates-upgrade-repository-offline-packages.md), sections 4.3, 5.2, 5.4, 5.7, 5.8, and 7; of [RFC 001](../../done/001-validation-environment-and-baseline-facts.md) the sections 5.1, 5.2, and 7 |
| Validation task | VT-007 ([KOS-PMG-04](../../../docs/src/project/backlog.md), section 3.2), without the loss of power, which is H-005-02 |
| Issued by | Architecture role, 2026-12-23 |
| For | Implementation and testing role |
| Depends on | H-001-03: the installed state without base patches and the measurement of a system state (VT-027). H-003-02: the guest with the profile (`vt015-d`) |
| Review request | `.git-exclude/review-requests/H-005-01-review-request.md` |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Run the four update tools of OpenBSD 8.0 as a daemon would run them, `syspatch(8)`, `dbupdate(8)`, `pkg_add(1)`, and `fw_update(8)`, and record for each: how it checks without changing anything, how it installs without interaction, what it prints and with which exit status it ends under success and under each failure, and what tells that a restart is needed. The record is the evidence on which the update check and the routine update of [KOS-ARC-06](../../../docs/src/architecture/packages-updates.md), section 4, are specified.

## 2. Background

1. KOS-ARC-06, section 4, specifies the check and the installation from manual pages and sources. It names VT-007 for each statement that was not observed: sections 4.2, 4.3, 4.4, 4.5, and 9. ADR-0004 and ADR-0032 ask the task for the invocations, the outputs, and the exit statuses.
2. The product shows the result of these tools to a user. VT-012 found two tools of the release that end with status 0 when nothing happened (`zzz(8)`, `passwd(1)`). For that reason RFC 005, section 5.8, asks of every row what the result of the tool tells, and under which conditions it was run.
3. Facts that I checked on 2026-12-23. Verify each before you rely on it.
   - `syspatch(8)` of the release takes one of `-c`, `-l`, `-R`, `-r`, or no option, and has a path that ends with status 2 when the list of patches to install is empty (`usr.sbin/syspatch/syspatch.sh`).
   - `fw_update(8)` of the release takes `-a`, `-d`, `-F`, `-l`, `-n`, `-v`, `-D path`, and `-p path` (`usr.sbin/fw_update/fw_update.sh`).
   - `pkg_add(1)` documents `-n` and `-s` as two modes that install nothing, `-I` for a mode without interaction, and `-x` to turn the progress meter off.
   - The local copy holds 35 base patches of OpenBSD 8.0 with their signed patch files, and erratum 005 is the one that brings `dbupdate(8)`. The source of `dbupdate(8)` is therefore not in the release tree; read it in the guest after the patch.
   - The local copy does not hold the directory `packages-stable`, the file `index.txt` of the package directory, the package `portslist`, or the directory of `dbupdate(8)`. Of the firmware server it holds the signed list and one firmware package.
4. The loss of power during an update, the test repository, the default application set, and the release descriptor are not subjects of this Handoff.

## 3. Requirements that apply

KOS-PMG-04, exit evidence of VT-007, without the repair after a loss of power; ADR-0004, section 8; ADR-0032, section 8, the requirement on the check modes; KOS-ARC-06, sections 4.2 to 4.5 and 9; KOS-ARC-05, section 3.5, on the report of `fw_update(8)`; KOS-SEC-03, operation OP-01; KOS-SEC-04, section 6.6, assumptions A3 and A4; KOS-OPS-04, section 6.3; FR-UPD-003.

## 4. Scope

### 4.1 Change scope

`validation/vt-007/` (procedure files, the record, the evidence) and the row of VT-007 in `validation/README.md`.

### 4.2 Non-change scope

Everything else: the documents, the RFCs, the files of earlier tasks, and the recorded states of their guests. The local copy is added to and never altered; a file that a row alters is a copy (RFC 005, section 4.2, item 2).

## 5. Required work

### Design that is fixed

1. **Two guests.** `vt007-s`: OpenBSD 8.0 as installed, without base patches and without packages, from the installed state of VT-027 or installed anew with its procedure. `vt007-d`: a copy of the recorded state of `vt015-d`. Each row starts from a recorded state and names it.
2. **The source.** A guest reaches the service of the rig and nothing else. `syspatch(8)` and `pkg_add(1)` are pointed to it through `/etc/installurl`, `fw_update(8)` through `-p`. For `dbupdate(8)` read its source first and state the means (row B-1).
3. **A failure is made on the side of the source**, not in the tool: the service serves a second directory in the work area in which one file is a changed, shortened, or missing copy, or the service is stopped. A full or read-only filesystem is made in the guest.
4. **The conditions of a run** (RFC 005, section 5.8, rule 1). Each invocation runs as `root` without a controlling terminal, with standard input from `/dev/null`, standard output and standard error into two files, and the environment of a daemon that `rc.d(8)` starts; the record states that environment once. Each invocation that succeeds is also run once at the console, and the record states what differs.
5. **What is recorded for each outcome**: the command line, the exit status, both outputs complete, the requests that the service received with their sizes, and the state afterwards as the tool's own read-back gives it.
6. **"Changes nothing" is measured**, not read from the output: the system is measured before and after with the measurement of VT-027, and the record lists every path that differs.
7. **The table of outcomes** (RFC 005, section 5.8, rule 2). The result of the record has, for each tool, one line for each outcome: installed, nothing to install, failed with nothing changed, failed with a part installed, restart required. Each line states the exit status, the text that marks the outcome, and whether status and text together tell it apart from every other line. A line that cannot be told apart is a finding.

### WP-1 Inputs

1. The list and the size of what is to be added to the local copy, before anything is retrieved: `index.txt` of the package directory; the package `portslist`; from `packages-stable`, the packages that are an update of a package installed in `vt007-d`, with what they need; the directory of `dbupdate(8)`.
2. Retrieval under RFC 001, section 5.2: from a mirror that OpenBSD lists, over HTTPS, verified. Go on without waiting when the sum is below 3 GB and every file is on such a mirror.
3. The directory of `dbupdate(8)`: if no listed mirror carries it, do not retrieve it from the fixed host. Report it; the rows B-2 to B-4 wait (section 12, item 2).
4. Nothing is retrieved from the firmware server.

### WP-2 The guests

The two guests of design item 1, with the stages and the checksums of their states in the record.

### WP-3 The rows

Every row follows the design items 4 and 5. "Each failure" in a row is the list of that row and no other.

| Row | What is observed | For |
|---|---|---|
| P-1 | `syspatch -c` on `vt007-s`: the output and the exit status with 35 patches missing; the same as a user who is not `root`; `syspatch -l` | ADR-0032 §8; KOS-ARC-06 §4.2; KOS-SEC-03 OP-01 |
| P-2 | `syspatch` without an option: the output and the exit status; whether it must be run more than once and what tells so; the same command while the kernel relink after a start is running; afterwards `syspatch -c` and `syspatch -l`, and a second run of `syspatch` | KOS-ARC-06 §4.4, notes 1, 2, 4; KOS-SEC-04 A3 |
| P-3 | Each failure of `syspatch`: the source cannot be reached; the signed list is changed; one patch archive is changed; one archive is shortened; a filesystem that a patch writes to is full; it is read-only. For each: the outputs, the exit status, the time until the tool ends, which patches are installed afterwards, and what a run after the cause is removed does | KOS-PMG-04; ADR-0032 §8; KOS-ARC-06 §4.4 |
| P-4 | What tells that a restart is needed after `syspatch`: the output; the patch directories under `/var/syspatch` against the start time of the system; which of the 35 patches relink the kernel | KOS-PMG-04; KOS-ARC-06 §4.5, item 1 |
| P-5 | The description of a base patch: for an identifier that `syspatch -c` prints, the signed patch file of the erratum, where it is on the mirror, its verification in the guest with `signify(1)`, and the lines of it that describe the patch. For all 35: whether the identifier leads to exactly one file | FR-UPD-003; KOS-ARC-06 §4.2, item 5 |
| B-1 | `dbupdate(8)`: absent before erratum 005 and present after it. From its source: the options, the host and the paths it uses, whether it can be pointed to another source, and whether it requires `root`. `dbupdate -n` | KOS-PMG-04; KOS-ARC-06 §2.2, fact 7, and §4.2 |
| B-2 | `dbupdate -n` and `dbupdate` with an update present and with none: the outputs, the exit statuses, the files that change, and the read-back | ADR-0032 §8; KOS-ARC-06 §4.4, step 1b |
| B-3 | Each failure of `dbupdate`: the source cannot be reached; the signed list is changed; the archive is changed. As in P-3 | KOS-PMG-04; ADR-0032 §8 |
| B-4 | What a change by `dbupdate` asks of running programs: whether the output names a restart, and whether a program that was started before reads the new certificate file | KOS-PMG-04 (conditions that require a restart) |
| K-1 | `pkg_add -u` with `-n` and with `-s` on `vt007-d`, with an update present and with none: the output of each mode, the exit status, and what each retrieves (the requests and their sizes). Which mode lists the candidate versions without retrieving complete packages | KOS-ARC-06 §4.2, step 3; ADR-0004 §8 |
| K-2 | `pkg_add -u` without interaction: the options that are needed so that nothing is asked and no progress meter is written; the output and the exit status; the line with the signature date of `quirks`; afterwards the dry run of K-1, and how the signer of an installed package is read | ADR-0004 §8; KOS-ARC-06 §4.4, step 2 |
| K-3 | Each failure of `pkg_add -u`: the source cannot be reached; one package of several is changed; one is shortened; a package that another needs is missing; `/usr/local` is full; it is read-only. For each: the outputs, the exit status, which packages are updated afterwards, and what a second run does | ADR-0004 §8; KOS-ARC-06 §4.4; KOS-SEC-04 A3 |
| K-4 | A package whose sample configuration file was changed by the administrator, and one whose file was not: what the update does with each and what it prints | KOS-ARC-06 §4.4, note 3 |
| K-5 | The applications to restart: after an update of a package while programs of it run in the session, the comparison of KOS-ARC-06, section 4.5, item 2, carried out by hand for three cases: a compiled program, a program that an interpreter runs, and a library that a running program of another package uses. For each: found, missed, or found wrongly | KOS-PMG-04; KOS-ARC-06 §4.5, item 2 |
| K-6 | `pkg_add -n` of a package that is not installed, started by a user without privilege: the output, the exit status, the requests, and every path that the run wrote | KOS-PMG-04; KOS-ARC-06 §9 |
| K-7 | The package `portslist`: its size, and its index compared with `index.txt` of the package directory, by name and version: equal, only in one, different version | KOS-PMG-04; KOS-ARC-06 §9 |
| F-1 | `fw_update -n` on `vt007-s`, without a driver and with the driver of the firmware package in the local copy; the same as a user who is not `root`; `fw_update -l` | ADR-0032 §8; KOS-ARC-06 §4.2, step 5; KOS-SEC-03 OP-01 |
| F-2 | `fw_update -p` with the directory of the local copy: the installation of the firmware package; the outputs and the exit status; the entry of the package database; a second run | KOS-PMG-04; KOS-ARC-06 §4.4, step 4 |
| F-3 | Each failure of `fw_update`: without `-p`, where its host cannot be reached; the signed list is changed; the firmware package is changed; it is missing. For each: how the tool reports it, the exit status, the time until it ends, and what is installed | KOS-PMG-04; KOS-ARC-05 §3.5 |
| F-4 | `fw_update` with an update present, if the local copy holds two signed versions of one firmware package; otherwise "Not observable in the rig" | ADR-0032 §8 |
| F-5 | What tells that a restart is needed after `fw_update`: the output, and the entry of the package database against the start time of the system | KOS-PMG-04; KOS-ARC-06 §4.5, item 1 |
| M-1 | The complete check, steps 1 to 5 of KOS-ARC-06, section 4.2, with the commands that the rows above selected, on `vt007-d`: once with updates present for every tool that has one, once with none. The amount of data for each tool with the list of the requests, and the duration (RFC 005, section 5.7): five runs each. The amounts are those of the service of the rig, over HTTP; the record says that the transport of the product adds to them. The record states the number of installed packages; the figure for the default application set is taken again in H-005-04 | ADR-0032 §8; KOS-ARC-06 §4.3 |
| M-2 | The complete check changes nothing: the measurement of design item 6 before and after M-1, in both states | KOS-SEC-04 A4 |
| M-3 | The commands that an administrator times for the performance indicator: one for base patches, one for packages, one for firmware, each as it is typed in a terminal, with what it requires | KOS-OPS-04 §6.3 |

### WP-4 The record

`validation/vt-007/record.md`, in the form of the earlier records, with the state "First part" until H-005-02 completes it. Its result contains the table of outcomes of design item 7 and, for KOS-ARC-06, section 4.2 and section 4.4, the two command sequences as they were run. The coverage table has the rows above and names H-005-02 for the repair after a loss of power.

## 6. Required evidence

1. For each row, the files of design item 5 under `validation/vt-007/evidence/`.
2. For the rows on "changes nothing", the list of the paths that differ, also when it is empty.
3. For P-5, of each patch file only the lines that describe the patch. The patch itself is not committed.
4. The log of the service of the rig for M-1, from which the amounts are computed.

## 7. Document updates

None by this Handoff. The architecture role decides the proposed consequences and changes the documents.

## 8. Acceptance criteria

1. Every row of WP-3 has one result of RFC 003, section 5.2, and each that is not "Shown" names what is missing or what was tried.
2. Every result names the conditions of its run, and the table of outcomes has a line for every outcome of every tool, also where the line says that the outcome was not produced.
3. Another person can repeat each row from the record, the committed files, and the local copy.
4. `sh validation/vt-032/90-check.sh` passes; `sh validation/vt-044/98-evidence.sh` gives the result that it gave before; the recorded states of earlier tasks are unchanged.

## 9. Prohibited shortcuts

1. Do not alter a tool, and do not turn off a verification to make a row pass: no option, variable, or setting that accepts an unsigned or a changed file.
2. Do not change a file of the local copy. A changed file is a copy in a directory of its own.
3. Do not retrieve anything from the firmware server or from the fixed host of `dbupdate(8)`.
4. Do not give a guest a route, a name service, or a certificate authority. No row of this Handoff needs one.
5. Do not take an exit status of 0 as the result of a row. The result is what the state after the run shows.
6. Do not replace a failure that you could not produce by a reading of the source. The row is then "Not determined", with what was tried.
7. Do not commit a package, a patch archive, a firmware file, or a patch.

## 10. Security, privacy, and resource constraints

1. `sh validation/vt-032/90-check.sh` before each commit. Output that describes a processor is not copied.
2. No number of processors or threads of the host is written in a file.
3. No program of the host outside rule 7 of RFC 001, section 5.1. Ask before you use one.
4. Every run of a guest goes through the heat guard, at the lowest priority. The resource rules are not relaxed. One guest at a time. A retrieval runs at the lowest priority too.
5. Every wait has an end, stated in the procedure before the run. A tool that does not end within its wait is stopped, and that is the observation of the row.
6. Figures of the host stay in the work area. Lines on a pause of the guard are not copied; one neutral note stands in their place. A duration is stated without the pauses.
7. Accounts and passwords of the guest are test data and are stated in the record. No key and no checksum of a key is committed.
8. **The work can be stopped within two hours.** A stopping point at least every two hours; the state of a series of runs is kept in the work area; one command starts the series again and skips the runs that have a result.
9. **A finding that looks like a vulnerability of a tool of OpenBSD** is reported in the review request and nowhere else. It is not committed, and it is not described outside the working copy, which includes a query to a search service (KOS-OPS-05, section 5.6). Stop and ask before you go on with that row. Whether anything is reported to OpenBSD is decided by the project owner.

## 11. Known risks

1. **`packages-stable` may hold no update for a package of `vt007-d`.** Then the rows K-1 to K-5 with an update present wait for the test package of H-005-03; report it with Part 1 and run the rows without an update.
2. **No patch of the list may update `syspatch(8)` itself.** Then that case of P-2 is "Not observable in the rig".
3. **`dbupdate(8)` may have no means to name another source.** Then state what was read, and ask (section 12, item 2).
4. **A failure may leave a guest in a state that the next row must not start from.** Each row starts from a recorded state.
5. **A pause of the guard may fall into a timed step.** A duration that a pause touched is taken again.
6. **The amount of data of a check depends on the number of installed packages.** M-1 states the number and makes no statement for another.

## 12. Questions and stop conditions

Stop and write a question when:

1. the sum of WP-1 is 3 GB or more, or a file is on no listed mirror;
2. the directory of `dbupdate(8)` is on its fixed host only, or the tool cannot be pointed to the service of the rig without a change that section 9 forbids;
3. a row needs a change of a file of the rig or anything of the host;
4. a guest stops answering;
5. constraint 9 of section 10 applies;
6. an instruction of this Handoff contradicts RFC 005, RFC 001, or a document. Check the rows against KOS-ARC-06, section 4, before the first run, and ask at once if they differ.

Write the question at the top of the review request, with: what you were doing, what you found, the options you see, and what you need. The answer is a numbered section of `.git-exclude/reviewed/H-005-01-review.md`. Continue only with work that does not depend on the answer.

## 13. Commit, review, and push

1. Commit only files of section 4.1, on the branch `main`, with messages of the form `validation: VT-007 <what>`.
2. Before each commit, run the check of section 10, item 1, and confirm with `git status` that no other file is staged.
3. **Do not push.** The architecture role reviews the local commits and pushes after it has accepted them. The branch `embargo/vt-017-a6` is not touched.
4. Write the review request at the path in the header: a summary, the files, the decisions you took and why, every difference from this Handoff, the commands with their results, and what you want the review to look at.
5. **Report in four parts,** each at the top of the review request, each small enough to be reviewed in one sitting:
   - Part 1 after WP-1 and WP-2: the inputs with their sizes, the guests, the environment of a run, and the means for `dbupdate(8)`. Go on without waiting when no stop condition applies.
   - Part 2: the rows P-1 to P-5 and B-1 to B-4.
   - Part 3: the rows K-1 to K-7.
   - Part 4: the rows F-1 to F-5 and M-1 to M-3, with the record of the first part complete.
6. Delete files by name. `git clean` is not used in the shared working tree.
