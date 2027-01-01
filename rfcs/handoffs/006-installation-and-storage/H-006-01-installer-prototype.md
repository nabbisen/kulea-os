# Handoff H-006-01 — The installer prototype (VT-001)

| Field | Value |
|---|---|
| Handoff | H-006-01 |
| RFC | [RFC 006](../../accepted/006-installation-and-storage.md), sections 4.2, 5.1 to 5.8, and 7; of [RFC 001](../../done/001-validation-environment-and-baseline-facts.md) the sections 5.1, 5.2, and 7 |
| Validation task | VT-001 ([KOS-PMG-04](../../../docs/src/project/backlog.md), section 3.1) |
| Issued by | Architecture role, 2026-12-30 |
| For | Implementation and testing role |
| Depends on | The rig and its unattended installation (record of VT-032). The comparison of an installed system with the file sets (records of VT-027 and VT-044). The conditions of a run and the measurement of "changes nothing" (H-005-01, design items 4 to 6). The means for an encrypted guest and for its passphrase at the boot loader (record of VT-008, rows E-1 and E-2) |
| Review request | `.git-exclude/review-requests/H-006-01-review-request.md` |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Run the installation script of OpenBSD 8.0, unchanged, in a changed root under the standard kernel of a running system, with a response file on a memory filesystem, and install a second disk with it, without and with disk encryption. The record is the evidence that [ADR-0012](../../../docs/src/adr/0012-installation-architecture.md), section 8, asks of VT-001 in its items 1 to 8, and it decides whether the graphical installation path can exist: when an item cannot be met without changing the script, the text installer becomes the installation path of the first general release (ADR-0012, section 6, item 12).

It is the first Handoff of RFC 006. It is divided into five parts (section 13).

## 2. Background

1. **The specification** is [KOS-ARC-05](../../../docs/src/architecture/install-boot-storage.md), section 3.4, with the parties of section 3.1. The Installer does not exist, and none is written: the prototype is the part of the back end that prepares the changed root, runs the script, supervises it, and releases the disk. It has no user interface and no channel. A job of the rig stands for the Installer and gives the prototype its values.
2. **The installation environment does not exist.** An installed guest of OpenBSD 8.0 stands in its place: it runs the standard kernel, as the environment will. It differs in that its root filesystem is a disk that is written to. The record says so with every row on what the script changes around it.
3. Facts that I checked on 2026-12-30 in the sources of OpenBSD 8.0 of the local copy (`install.sub` revision 1.1292, `dot.profile` revision 1.52). **Read them yourself before you rely on any of this.**
   - The script is started under the name `install` or `upgrade`. Its options are `-a`, `-f filename`, and `-x`.
   - With `-a` and `-f` it copies the named file to `/tmp/ai/ai.conf`, carries out the installation, creates `/tmp/ai/ai.done` at its end, and exits. The restart of an unattended installation is in another function, which this form does not reach.
   - It runs `umount -af` when it starts, before anything else.
   - It writes the answers that it used to `/tmp/i/install.resp`.
   - The profile of the RAM disk, which is not run here, creates `/tmp/ai` and `/tmp/i` with access for the owner and reading for others, remounts the root filesystem for writing, replaces `/etc/rc`, and starts three network daemons before it starts the script.
4. **The target is a disk of the guest, never a disk of the host** (RFC 006, section 5.6, item 3).
5. **The guest that runs the prototype can be lost.** The script unmounts filesystems and changes the running system. A recorded disk state of the environment guest is made before the first run, and every run starts from it.
6. Not a subject of this Handoff: a loss of power during an installation (VT-006); the image and the installation environment (VT-033, VT-002); the site script of the product and the text installer (VT-003); the layout template of the product (VT-004); the passphrase operations (VT-005); the screens, the plan, and the channel of the Installer.

## 3. Requirements that apply

KOS-PMG-04, exit evidence of VT-001; ADR-0012, section 6 (rules 3, 4, 8, and 9, and item 12) and section 8, items 1 to 8; [ADR-0013](../../../docs/src/adr/0013-storage-layout-and-disk-encryption.md), section 6, rule 11; KOS-ARC-05, sections 3.1, 3.4, and 5.5; [KOS-ARC-02](../../../docs/src/architecture/openbsd-integration.md), section 7.2 (entries UI-01 to UI-04) and section 3.2; [KOS-SEC-03](../../../docs/src/security/privilege-trust.md), section 7, item 5; [KOS-SEC-04](../../../docs/src/security/formal-methods.md), section 6.2 (assumptions A1, A2, A3, and A5 of workflow WF-01); FR-INS-016 to FR-INS-018; NFR-SEC-007; NFR-REL-006.

## 4. Scope

### 4.1 Change scope

`validation/vt-001/` (procedure files, the prototype, the test site set as its source, the record, the evidence) and a row for VT-001 in `validation/README.md`.

One change of a file of the rig is named here: if `validation/vt-032/30-guest.sh` cannot give a guest the disks of design item 2, add one option that attaches further disk images in the way the option `second-disk` attaches one. Nothing else of the file changes. Report the change in Part 1, and run the checks of the earlier records again after it (RFC 006, section 4.2, item 3).

### 4.2 Non-change scope

Everything else. The other files of the rig and of the earlier tasks are imported and not changed. The recorded states of the earlier guests are copied and not changed. No document under `docs/` is changed. If a row needs another change of a file of the rig, stop (section 12).

## 5. Required work

### Design that is fixed

1. **The environment guest** `vt001-env` is an installed system of OpenBSD 8.0 as the rig installs it, with the standard kernel, no packages, and no route. The prototype runs in it as `root`.
2. **The disks of a run.** Beside the disk of the environment guest: the target disk, of the size of the earlier guests; the source of the sets, a disk with a filesystem that holds the set directory of OpenBSD 8.0 for amd64 with its signed list, made from the verified local copy; and one further disk that no answer names, with a disklabel, a filesystem, and files, made before the run. The sets are named to the script as KOS-ARC-05, section 3.4, item 3, writes: `disk`, not mounted, the device and partition, and the directory.
3. **The file tree** is taken from the `bsd.rd` of the local copy after its checksum has been compared in the guest with the signed list, as KOS-ARC-05, section 3.4, item 1, writes. The prototype adds the two working directories, the response file, and the template, and changes no file of the tree.
4. **The response file** answers every question of the table of KOS-ARC-05, section 3.4, item 3, with test values that the record states. It holds no answer for the questions of item 5 of that section.
5. **The test site set** holds one script `install.site` that writes one line to one file of the installed system and ends with the status that the row gives it. It is built in the guest from a source file of this task. It is not the site script of the product.
6. **The layout template** is a test template that the record states, the same for every run and for the reference installations of row C-1. It is no proposal for the product.
7. **Supervision.** The prototype captures the output of the script, names the current step from it, and treats a run as completed only when the script has ended, its completion marker exists, and the read-back holds: the filesystems that the script left mounted equal the template, and with encryption selected the root filesystem is on a CRYPTO volume whose chunk is on the target disk (ADR-0013, section 6, rule 11). When a run ends without the marker, it reports the step that failed and whether the target disk was written (ADR-0012, section 6, rule 9). On a request of the job it ends the script and its child processes. It does not end a running script on its own.
8. **The release of the disk.** After every run, in every outcome, the prototype leaves no filesystem of the target mounted, no swap partition of the target in use, and no volume of the target assembled, and it overwrites and removes the response file and the template, in both copies, and unmounts the memory filesystem. The record states what it had to do in each outcome.
9. **Test values for secrets.** The passphrase, the account password, and the password hash are marker values that occur nowhere else. The response file holds the hash and never the password.
10. **The conditions of a run, what is recorded, and "changes nothing"** are the design items 4, 5, and 6 of H-005-01, applied to the environment guest outside the changed root, to the further disk, and to the source of the sets. A disk is compared as a whole, bit for bit, before and after.
11. **Durations** follow RFC 006, section 5.7: values of the rig, with the number of runs and the range.

### WP-1 The file tree and the means

| Row | What is observed | For |
|---|---|---|
| T-1 | The `bsd.rd`: its checksum against the signed list, in the guest. How the RAM disk image is taken out with `rdsetroot(8)`, and what must precede that. How the tree is copied with its device nodes, and the memory filesystem with its options | ADR-0012 §8 item 1; KOS-ARC-05 §3.4 item 1 |
| T-2 | The list of the files of the tree, and the list of what the prototype adds. After each run of WP-2 and WP-3: every file of the tree that differs from the extracted image, and what changed it | ADR-0012 §8 item 1; UI-03 |
| T-3 | What the tree lacks or holds differently for a run under the standard kernel and outside the profile of the RAM disk: device nodes, working directories, and what the profile does and the prototype does not. Each thing that the prototype does in place of the profile | KOS-ARC-05 §3.4 item 1; UI-02 |

### WP-2 Installation without disk encryption

| Row | What is observed | For |
|---|---|---|
| N-1 | The run: the invocation as it is written in the prototype, the exit status, and both outputs. That the script copies the response file to its working directory, creates its completion marker, and returns to the caller, and that nothing restarts | ADR-0012 §8 item 2; KOS-ARC-05 §3.4 item 2; UI-02 |
| N-2 | The steps that the prototype names from the output, and the duration of each | ADR-0012 §8 item 2 and §6 rule 9; KOS-ARC-05 §3.4 item 7; WF-01 A5 |
| N-3 | Every question that the script asked, from its answer log, with the answer that it took, against the table of KOS-ARC-05, section 3.4, item 3: a question that the table does not hold, a line of the table that no question used, and an answer that the script did not take from the file. Whether the question on the X Window System was asked | KOS-ARC-05 §3.4 items 3 and 4; UI-01 |
| N-4 | The site set: that it is extracted after the other sets, that `install.site` ran once in the installed system, and which questions the two answers for the site set matched | KOS-ARC-05 §3.4 items 3 and 5; UI-04 |
| N-5 | **Every point at which the script assumes the RAM disk environment**, with its observed effect: at least the unmount of all filesystems, the fixed paths, the host name, the keyboard encoding of the console, the loopback interface, the device nodes, the hardware information from the messages of the kernel, and the swap partition of the target. For each: what it changed inside the changed root, and what outside it | ADR-0012 §8 item 4; KOS-ARC-05 §3.4 item 9; KOS-PMG-04; UI-02 |
| N-6 | Outside the changed root: the list of mounted filesystems before, during, and after the run; the paths of the environment guest that differ, with what wrote each; the further disk and the source of the sets, compared as wholes | ADR-0012 §8 item 4; WF-01 A1 |
| N-7 | The release of the disk: what was mounted, in use as swap, or assembled when the script had ended; what the prototype did; the state afterwards | KOS-ARC-05 §3.1 and §3.4 item 8 |
| N-8 | The read-back of design item 7: what the prototype read, and its result. Then the installed system starts from the target disk without input, to the sign-in prompt of the console. What its first start runs | ADR-0012 §8 item 2; ADR-0013 §6 rule 11; NFR-REL-006 |

### WP-3 Installation with disk encryption

| Row | What is observed | For |
|---|---|---|
| E-1 | The run with encryption selected: the rows N-1, N-2, N-3, and the read-back of N-8 for it. How the passphrase reaches `bioctl(8)`: the argument list of that process and where its input comes from. The disklabel of the disk and of the volume | ADR-0012 §8 item 2; KOS-ARC-05 §3.4 item 8; KOS-SEC-03 |
| E-2 | The rows N-5, N-6, and N-7 for this run: among them the volume that stays assembled in the environment guest when the script has ended, and its release | ADR-0012 §8 item 4 |
| E-3 | The installed system starts with the passphrase. It does not start with a wrong one, and not without one | ADR-0012 §8 item 2 |
| E-4 | A `softraid(4)` volume is assembled before the run and encryption is selected: the prototype finds it and does not start the script. Once, on a state that is thrown away, the script is started all the same: whether it asks for the encryption, what it installs, and what the read-back says | ADR-0012 §8 item 8; ADR-0013 §6 rule 11; KOS-ARC-05 §5.5 |
| E-5 | The environment guest is started with a target disk that holds the volume of an earlier installation: whether the volume is assembled when the system has started, for a volume with a passphrase and for a volume with a key disk. For each, an installation on that disk with encryption selected | KOS-ARC-05 §5.5 |

### WP-4 The comparison with the standard installer

| Row | What is observed | For |
|---|---|---|
| C-1 | Two reference installations by the installer of the release as the rig runs it, without and with encryption, with the same answers. Every answer that could not be the same, and why | ADR-0012 §8 item 3 |
| C-2 | The base conformance comparison of VT-027, as it is, of each result of WP-2 and WP-3 with its reference: the differences, and for each the class of KOS-ARC-02, section 3.2, or none. No rule is written for them | ADR-0012 §8 item 3; KOS-PMG-04 |
| C-3 | The configuration files that an installation generates, compared file by file with the reference: the list of the files, and every difference, as an identifier, a key, a time stamp, or something else | ADR-0012 §8 item 3 |
| C-4 | The network interfaces that the kernel of the environment guest attaches, against those of each installed system at its first start. The interface files that the script wrote | KOS-PMG-04 |

### WP-5 Refusals, failures, and secrets

| Row | What is observed | For |
|---|---|---|
| V-1 | One byte of an official set changed, in a copy of the source of the sets: the run stops before that set is extracted. What was extracted and written before, the output, the exit status, the marker | ADR-0012 §8 item 6; WF-01 A2; KOS-ARC-05 §3.4 item 5 |
| V-2 | The signed list changed, and the signed list absent, each once: the run stops before any set is extracted. The same observations | ADR-0012 §8 item 6 |
| F-1 to F-5 | A run that fails in each phase: partitioning, creation of the volume, extraction, the site script, and the installation of the boot loader. In each phase once by the request to stop (design item 7), and for the site script once more by an `install.site` that ends with a status other than zero. The cases are run with encryption selected, which holds the phase of the volume and leaves the more states; the case of the extraction once more without it. For each: the marker is absent; the step that the prototype reports, and whether it reports the target as written; the state of the target and of the environment guest; the release by the prototype alone; and a second run on the same disk that completes, with a start of the result | ADR-0012 §8 item 7 and §6 rule 9; WF-01 A3; FR-INS-016; FR-INS-017; UI-04 |
| S-1 | The three marker values of design item 9, for the run of WP-2 and the run of WP-3: where each is found, and where not. Searched: the target disk as a whole, the source of the sets and the further disk, the files of the changed root while the script runs and after the release, the answer log of the script, the captured output, and the argument list and the environment of every process during the run, with the means of that recording and what it can miss | ADR-0012 §8 item 5; KOS-ARC-05 §3.4 item 8; FR-INS-018; NFR-SEC-007 |
| S-2 | What the script prints, and what it writes to its answer log, in place of the passphrase and of the password hash | KOS-ARC-05 §3.4 item 6 |
| O-1 | One table of the outcomes of a run as the prototype sees them: completed; stopped before anything was written to the target; failed with the target written in part; stopped by request. For each the exit status, the marker, and the output, and whether they tell the outcomes apart | RFC 006 §5.8 |

The phases of the rows F-1 to F-5 are a fixed list. The record says that a point outside the list is not covered, and that a loss of power is not among them.

### WP-6 The record

`validation/vt-001/record.md`, in the form of the earlier records, with the state "In progress" until the last part. Its result contains: the list of row N-5, as one table for both runs; the list of questions of row N-3, in the form that entry UI-01 can keep; the table of the steps with their durations; the table of row O-1; every place where the prototype does something that KOS-ARC-05 does not say, as a finding; and the proposed consequences, each with the section that it changes. The coverage table has the rows above.

## 6. Required evidence

1. For each row, the files of H-005-01, design item 5, under `validation/vt-001/evidence/`.
2. For each run of the script: its captured output, its answer log, the response file as the job gave it with the marker values, and the lists of mounted filesystems.
3. For each refusal and each failure, the list of the paths that differ, also when it is empty, and the result of the comparison of each disk.
4. The prototype, the source of the test site set, and the test template, as they were run.

Four rules for the wording of the record, from the review of VT-008:

1. A proposed consequence names a section only after that section has been read in the present state of the trunk. If the section already says the thing, there is no proposal.
2. A statement rests on a committed file. A file that stays in the work area is no basis: commit it, or say that the statement is not shown.
3. "The procedure does it so" and "a stored file shows it" are two statements. The record says which one it makes.
4. Where the prototype does less than a rule of a document, or something else, the record lists a difference, also when the head of the prototype calls it a choice.

## 7. Document updates

None by this Handoff. The architecture role decides the proposed consequences and changes the documents.

## 8. Acceptance criteria

1. Every row has one result of RFC 003, section 5.2, for each of its cases, and each that is not "Shown" names what is missing or what was tried.
2. The record says of every duration that it is a value of the rig, and no figure is called a requirement of the product.
3. Each place where the prototype does something that the specification does not say is listed as a finding.
4. Another person can repeat each row from the record, the committed files, and the local copy.
5. `sh validation/vt-032/90-check.sh` passes; `sh validation/vt-044/98-evidence.sh` gives the result that it gave before; the recorded states of earlier tasks are unchanged.

## 9. Prohibited shortcuts

1. Do not alter the installation script, a program of the tree, or a file of OpenBSD. Do not wrap a program of the tree by another of the same name, and do not set a variable that the script reads so that a step is left out.
2. Do not answer a question of the script that KOS-ARC-05, section 3.4, item 5, leaves without an answer.
3. Do not run the prototype on the host, and do not name a disk of the host to anything.
4. Do not help a run by hand and leave it out of the record. An action by hand between the start of the prototype and the start of the installed system is a finding.
5. Do not take the exit status or the completion marker as the result of a row. The result is what the disks and the started system show.
6. Do not replace a case that you could not produce by a reading of the source. The case is then "Not determined", with what was tried.
7. Do not write a rule for the conformance comparison so that row C-2 passes.
8. Do not commit a file of OpenBSD, a set, a disk state, or a copy of the memory of a guest.

## 10. Security, privacy, and resource constraints

1. `sh validation/vt-032/90-check.sh` before each commit. The script reads the messages of the kernel, and its output and the files that it writes may repeat them. Output that describes a processor is not copied.
2. No number of processors or threads of the host is written in a file.
3. No program of the host outside rule 7 of RFC 001, section 5.1. Ask before you use one.
4. Every run of a guest goes through the heat guard, at the lowest priority. The resource rules are not relaxed. One guest at a time.
5. Every wait has an end, stated in the procedure before the run. A step that does not end within its wait is stopped, and that is the observation of the row.
6. Figures of the host stay in the work area. Lines on a pause of the guard are not copied; one neutral note stands in their place. A duration is stated without the pauses, and a timed step that a pause touched is taken again.
7. **Secrets.** The marker values, the passphrase, and the accounts of the guests are test data and are stated in the record. No passphrase and no password of a person is used.
8. **The work can be stopped within two hours.** A stopping point at least every two hours; the state of a series of runs and the recorded disk states are kept in the work area; one command starts a series again and skips the runs that have a result. A step that would take longer than one hour is reported before it is started.
9. **A finding that looks like a vulnerability of a tool of OpenBSD** is reported in the review request and nowhere else. It is not committed, and it is not described outside the working copy, which includes a query to a search service (KOS-OPS-05, section 5.6). Stop and ask before you go on with that row.
10. **Nothing is retrieved** for this Handoff.
11. **The closing of H-005-05 comes first.** No guest of this Handoff is made before the guests, the test keys, and the test packages of VT-008 are deleted and the report of the closing is written (`.git-exclude/reviewed/H-005-05-review.md`, section 4.5).

## 11. Known risks

1. **The script may not run in a changed root at all**, or only with a change. That is the result of the task. Record how far it came and what stopped it, try nothing that section 9 excludes, and report (section 12).
2. **The script may unmount or change what the environment guest needs**, so that the guest stops answering. Each run starts from the recorded state, and the console of the guest is the evidence.
3. **The environment guest is no read-only medium.** What the script writes outside the changed root is told apart from what the running system writes by itself with a run of the same length in which the script is not started.
4. **A recording of the processes of a run can miss a short one.** The record states the means and its limit. A value that was not found is "not found by this means".
5. **A failure in a phase may be hard to place**, because a phase is short. A case that was stopped in another phase than intended is repeated, and the record states how the phase was met.
6. **A pause of the guard may fall into a run.** The run is judged from its output and from the disks. A run in which a wait of the procedure ended because of a pause counts for nothing and is repeated.
7. **The specification may leave more open than the prototype can fill** (RFC 006, section 5.3, rule 1). Each such place is a finding with a proposed consequence, and the work goes on with the choice that the prototype states.

## 12. Questions and stop conditions

Stop and write a question when:

1. the script cannot be started in the changed root, or cannot reach its completion marker, without something that section 9 excludes;
2. a run writes to a disk that no answer names;
3. a row needs a change of a file of the rig other than the one of section 4.1, or anything of the host;
4. a guest stops answering and the row did not intend it, and a second run from the recorded state does the same;
5. constraint 9 of section 10 applies;
6. an instruction of this Handoff contradicts RFC 006, RFC 001, or a document.

Write the question at the top of the review request, with: what you were doing, what you found, the options you see, and what you need. The answer is a numbered section of `.git-exclude/reviewed/H-006-01-review.md`. Continue only with work that does not depend on the answer.

## 13. Commit, review, and push

1. Commit only files of section 4.1, on the branch `main`, with messages of the form `validation: VT-001 <what>`.
2. Before each commit, run the check of section 10, item 1, and confirm with `git status` that no other file is staged.
3. **Do not push.** The architecture role reviews the local commits and pushes after it has accepted them. The branch `embargo/vt-017-a6` is not touched.
4. Write the review request at the path in the header: a summary, the files, the decisions you took and why, every difference from this Handoff, the commands with their results, and what you want the review to look at. Questions, suggestions, and reports go into that file and nowhere else.
5. **Report in five parts,** each at the top of the review request, each small enough to be reviewed in one sitting:
   - Part 1: the disks of a run and the change of the rig, if one was needed; the rows T-1 to T-3; your reading of the script for row N-5, as a list of the points that you expect. Go on without waiting when no stop condition applies.
   - Part 2: WP-2, with the prototype as a file.
   - Part 3: WP-3.
   - Part 4: WP-4.
   - Part 5: WP-5, with the record complete.
6. Delete files by name. `git clean` is not used in the shared working tree.

## 14. Changes after the review

Two instructions of this Handoff were changed during the task. The text above is left as it was issued.

1. **Section 9, item 1, and design item 3** (section 5): no file of the tree is changed, and no program of the tree is replaced. With the tree unchanged the installation script cannot complete in a changed root: the kernel refuses a device node to a process whose root directory was changed (record of VT-001, sections 2, 6.1, and 6.2). The Handoff had taken over from ADR-0012 that it completes. The project owner decided on 2026-12-30 that one replacement is tried. The name `sbin/mknod` of the tree is a stand-in that passes each call to the prototype outside the changed root; the prototype makes a node only in `/dev` and `/mnt/dev` of the tree and records every request. Nothing else of the tree is changed, and the rest of item 1 stands. The rows A-1 to A-4 were added for it.
2. **Design item 8** (section 5), the release of the disk. After a completed installation, that is, when the completion marker exists and the read-back holds, the release leaves the volume of the target assembled for the restart. After every other outcome it detaches the volume as before. A detach clears the flag by which the boot loader starts from the volume, and an encrypted system that was released with a detach did not start by itself.

The record of VT-001 holds what followed: its section 2, sections 6.3 and 6.13, and section 7, items 1 and 17. Whether the design keeps the stand-in is decided with the text of ADR-0012, and not by this Handoff.
