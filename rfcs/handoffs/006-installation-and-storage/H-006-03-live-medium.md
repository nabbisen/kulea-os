# Handoff H-006-03 — The installation environment on the image (VT-002)

| Field | Value |
|---|---|
| Handoff | H-006-03 |
| RFC | [RFC 006](../../accepted/006-installation-and-storage.md), sections 4.2, 5.1 to 5.8, and 7; of [RFC 001](../../done/001-validation-environment-and-baseline-facts.md) the sections 5.1, 5.2, and 7 |
| Validation task | VT-002 ([KOS-PMG-04](../../../docs/src/project/backlog.md), section 3.1) |
| Issued by | Architecture role, 2027-01-02 |
| For | Implementation and testing role |
| Depends on | H-006-02, reviewed and closed. The prototype of the assembly and the image of the case `good` (record of VT-033). The prototype of the installation back end (record of VT-001). The program `vt017-proto` and its port (record of VT-017). The rig and its verified local copy (record of VT-032) |
| Review request | `.git-exclude/review-requests/H-006-03-review-request.md` |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Add an installation environment to the test image of VT-033: the standard kernel of OpenBSD 8.0, started from a filesystem that is not written to, with a start configuration of the project, showing one graphical program. Show how the environment is put together from verified file sets and packages, which of its files differ from them and why, that the image starts into the program without input, that the installer of the release is still started from the same image by the documented selection, and that a session leaves the image unchanged, also when it includes an installation and when it ends by a loss of power. Measure the size, the start time, and the memory in use. The record is the exit evidence of VT-002, and it gives the invocations that [KOS-OPS-01](../../../docs/src/operations/build-release.md), section 6.5, step 2, leaves to this task.

It is the third Handoff of RFC 006. It is divided into four parts (section 13). The prototype of the assembly is extended first, by what the record of VT-033 says that it does not see.

## 2. Background

1. **The specification** is [KOS-ARC-05](../../../docs/src/architecture/install-boot-storage.md), sections 2.2 and 2.3, and KOS-OPS-01, section 6.5, step 2, and section 6.6, check 6. [ADR-0012](../../../docs/src/adr/0012-installation-architecture.md), section 8, items 9 to 13, says what this task must show.
2. **No Installer exists, and none is written.** The one graphical program is `vt017-proto`, the program of VT-017, as it is published. It stands for "a program of the GUI toolkit". Nothing of this task judges that program.
3. **The start script of OpenBSD** (read on 2027-01-02 in the local copy, `etc/rc`, revision 1.596; **read it yourself before you rely on it**): it remounts the root filesystem for writing (line 453), writes the random seed (from line 78), reorders the libraries (line 535) and the kernel (line 708), makes host keys (line 571), writes `/var/run/dmesg.boot` (line 569), and raises the securelevel from 0 to 1 (line 639). A start configuration that does not write to the root filesystem leaves some of this out. What it leaves out, and what follows from each omission, is a result of this task.
4. **Results of the earlier tasks that bear on this one.** The environment filesystem is partition `a` of the image and the content filesystem partition `d`; the boot loader reads `etc/boot.conf` of partition `a`; it asks for `/etc/random.seed`, which the image does not hold (record of VT-033, section 10). The installation script completes in a changed root only with one program of its file tree replaced, and after a completed installation the volume of the target stays assembled (record of VT-001). `installboot(8)` writes no boot entry to the firmware at a securelevel above 0 (record of VT-001, section 6.4). `halt -p` does not turn the machine of the rig off.
5. **The prototype of VT-033 has limits that were read from its source** (record of VT-033, section 8, "What the prototype does not see"). WP-1 closes them before anything is added.
6. Not a subject of this Handoff: the Installer and its screens; the accessibility services and the speech output in the environment, whose packages are counted in the size and are not started (section 5, design item 6); the site script of the product and the installation of packages from it, under either kernel (VT-003, H-006-04); an installation with the text installer (VT-003); the sizes of an installed system and the minimum memory size (VT-004); a physical computer (RFC 006, section 5.4); arm64.

## 3. Requirements that apply

KOS-PMG-04, exit evidence of VT-002; ADR-0012, section 6, rule 12, and section 8, items 9 to 13; ADR-0023; KOS-ARC-05, sections 2.2 and 2.3; KOS-OPS-01, section 6.5, step 2, and section 6.6; KOS-SEC-04, section 6.2, assumption A4; FR-INS-011 and FR-INS-020; NFR-PRF-003; NFR-SEC-004; the matters 16 and 17 of KOS-PMG-02, section 7, as questions that this task observes and does not decide.

## 4. Scope

### 4.1 Change scope

`validation/vt-002/` (procedure files, the prototype of the assembly as extended, the media specification, the start configuration, the port of the test package, the sources of the test content, the record, the evidence) and a row for VT-002 in `validation/README.md`.

No change of a file of the rig is expected. The memory of a guest is set with `KULEA_RIG_MEMORY`, and the options `raw`, `bios`, `second-disk`, and `further-disks` of `validation/vt-032/30-guest.sh` exist.

### 4.2 Non-change scope

Everything else. The files of the rig and of the earlier tasks are imported and not changed: the prototype of VT-033 is copied into `validation/vt-002/` and extended there, and the record lists what was changed against `validation/vt-033/assemble.sh`. The local copy is not changed, and nothing is retrieved. No document under `docs/` is changed. If a row needs a change of a file of the rig, stop (section 12).

## 5. Required work

### Design that is fixed

1. **The image is the test image of VT-033 with an installation environment.** Design items 1, 2, 4, 8, 10, 11, and 12 of H-006-02 apply unchanged: the assembly machine, the inputs on disks from the local copy, the prototype as one shell script without a trust decision of its own, test keys, refusals on copies, a test image, the conditions of a run. The keys are the test keys of `vt033-b`. The set directory is as section 14 of H-006-02 corrects it.
2. **The environment filesystem holds an extracted system**, made by the prototype in the assembly machine from the verified inputs alone: the file sets that the environment needs, extracted; the packages that it needs, installed with `pkg_add(1)` from the verified package directory; the test package of the program; the firmware in installed form; and the start configuration. Which sets and packages these are is stated in the media specification. Nothing is copied from the running system of the assembly machine.
3. **The kernel is a standard kernel of the release, unchanged**, and the start configuration is project content: files of the repository, stored under `validation/vt-002/`, each with a head that says what it is. No program of OpenBSD is built, changed, or replaced for the start. A file of a set that the start configuration replaces or that is left out is named in the record with its reason.
4. **The root filesystem is the environment filesystem, and it is never mounted for writing** while the image is started. What must be writable is a memory filesystem that the start configuration makes. The content filesystem is not mounted by the environment.
5. **The program** is `vt017-proto`, built as a package by the imported procedure files of VT-017 in a build guest and signed with the test package key of the series. Its port is a copy of the port of VT-017 in which only the name and the version of the package differ: the name begins with `kulea-test-`, so that the prototype asks the key of the series for it, and the version is that of the media specification. The source is unchanged. It runs as an unprivileged account, without a sign-in.
6. **What the environment holds besides.** The packages of the screen reader and of the speech output that VT-017 used, with their dependencies, are installed in the environment and are not started: the size of the image is then one that the design can be judged by. The record states their share of the size.
7. **A test means, on this test image only.** The start configuration runs one script as `root` from a disk other than the medium when the guest has such a disk and the disk carries the label that the procedure names. Jobs of the task reach the environment in this way. The file that does it says in its head that it is a test means and no part of the product, the record lists it among the project content, and one row shows that a start without that disk runs nothing of it. The rows on the start, the start time, and the memory are taken without that disk.
8. **An installation in a session** is made by the prototype of the back end of VT-001, imported, with the replacement that the project owner agreed to try (record of VT-001), started through the test means of item 7. Its sets come from the set directory of the content filesystem. Whether the design takes the replacement over is matter 15 and is not decided here.
9. **"Unchanged" is measured.** After a session the copy of the image that the guest started from is compared bit for bit with the assembled image (RFC 006, section 5.6, item 4).
10. **Measurements** follow RFC 006, section 5.7: sizes in bytes and in MiB, durations as ranges with the number of values, each a value of the rig. The start time is taken from screens and from the clock of the guest, and the record states how.

### WP-1 The prototype, extended

Each point of the record of VT-033, section 8, "What the prototype does not see". For each: the change of the prototype, and a case in which the check is seen to fail.

| Row | What is observed | For |
|---|---|---|
| P-1 | **The files of OpenBSD on the image are bound by checksum.** The list of inputs is written, besides its present form, in a form that `sha256(1)` checks; the signed list of the project content covers it; and after that signed list is verified, the prototype has `sha256(1)` compare every file of OpenBSD on the image with it. The prototype computes no comparison itself. Cases: on a finished image, and between the two invocations, a package is replaced by another package that OpenBSD signed, copied under the file name of the first. The local copy holds such packages | Matter 17; KOS-OPS-01 §6.6 check 8 |
| P-2 | **Nothing that the signed list covers is unpacked or read before that list is verified,** in `assemble` and in `check`. Case: a finished image whose signed list does not verify stops before the site set is opened | KOS-OPS-01 §6.3 |
| P-3 | **Every kind of file is seen:** a symbolic link, a directory, and a special file that is added to a filesystem of a finished image each stop the check | KOS-OPS-01 §6.6 |
| P-4 | **Outside the filesystems:** the checks read the boot code of sector 0, the partition table, and the disklabel, and compare them with the verified file of the base set and with the media specification. For the first sector of the OpenBSD partition, which `installboot(8)` writes, the record says what can be compared and what cannot. One case for each that is compared | KOS-OPS-01 §6.6 |
| P-5 | The package set is checked against the specification in the second invocation too. Case: an official package added between the two invocations stops before an image file exists | KOS-OPS-01 §6.4 |
| P-6 | A package that no name of the specification needs is refused. Case | KOS-OPS-01 §6.4 |
| P-7 | `check` compares the specification that it is given with the one on the image. Case | KOS-OPS-01 §6.6 |
| P-8 | The cases of the record of VT-033, sections 6.4 to 6.6, run again with the extended prototype, as one series. A result that differs from the record of VT-033 is a finding | RFC 006 §5.8 |

### WP-2 The environment

| Row | What is observed | For |
|---|---|---|
| E-1 | The media specification, extended: the sets and the packages of the environment by name, the files of the start configuration, and the sizes. Which kernel starts the environment, `bsd` or `bsd.mp`: each is started once, and the record states the choice and what KOS-ARC-05, section 2.2, would have to say | KOS-ARC-05 §2.2; RFC 006 §5.3 rule 1 |
| E-2 | **The construction, step 2 of KOS-OPS-01, section 6.5:** every invocation as it is written in the prototype, with its output. How `pkg_add(1)` installs into a filesystem that is not the root of the running system, what the scripts of the packages ran and wrote, and what could not be done in that way | KOS-OPS-01 §6.5 step 2 |
| E-3 | **The list of files that differ.** Every file of the environment filesystem, of any kind, is of one of these classes, and the record gives the number of each class and the list of every class but the first two: a file of a verified set, unchanged; a file of a verified package, unchanged; a file that a tool wrote during the construction, with the tool; project content, with the reason of each file; a file of a set or a package that was left out or replaced, with the reason | ADR-0012 §8 item 9; KOS-PMG-04 |
| E-4 | **Check 6 on the finished image:** the prototype makes a list of the files of the environment filesystem during the construction, in a form that a tool of the base system checks against a file tree (`mtree(8)` was read for this and not tried), the signed list covers it, and the check has that tool compare the environment filesystem of the finished image with it. Cases: a file changed, a file added, a file removed, a mode changed | KOS-OPS-01 §6.6 check 6 |
| E-5 | **The start configuration against the start script of the release:** for each thing that `etc/rc` does at a start, whether the start configuration does it, does it otherwise, or leaves it out, and what follows from each omission. Named at least: the random seed, the reordering of the libraries and of the kernel, the host keys, the securelevel, `dmesg.boot`, the daemons of the base system, the network | KOS-ARC-05 §2.2; ADR-0012 §5 |
| E-6 | The firmware: the archive of the firmware directory of the image, installed into the environment with verification, and how. No graphics firmware is on the image, because the local copy holds none; the record says so | KOS-ARC-05 §2.2 |
| E-7 | The sizes: the image against 7,000 MiB; each partition and filesystem with the space used and free; the environment filesystem by class of row E-3, and the share of the packages of design item 6. The sizes of the partitions that the record proposes, with the measurement and the margin of each | ADR-0012 §8 item 12; NFR-PRF-003 |

### WP-3 The start

A guest starts from a copy of the finished image as its only disk, through UEFI firmware unless a row says otherwise.

| Row | What is observed | For |
|---|---|---|
| B-1 | With no input, the boot loader starts the kernel of the environment, and the window of the program is on the screen. The screens; which driver shows the picture. In the rig that is the frame buffer of the firmware; a mode setting driver is not observable in the rig | ADR-0012 §8 item 10; KOS-ARC-05 §2.2 |
| B-2 | The state of the started environment, read through the test means in a further start: the mounted filesystems with their options and sizes; the processes, against the list of KOS-ARC-05, section 2.2; the account of the program; the network interfaces; the swap, and what the kernel did about a partition `b` that is not there; the securelevel | KOS-ARC-05 §2.2; FR-INS-011; ADR-0023 |
| B-3 | **The documented selection:** `bsd.rd`, typed at the prompt of the boot loader, starts the installer of the release from the same image. How long the boot loader waits, and what sets that time. The checksum of that `bsd.rd` against the entry of the signed list | ADR-0012 §8 item 13; KOS-ARC-05 §2.3; FR-INS-020 |
| B-4 | Through legacy BIOS firmware: what the same image does with no input. The graphical path is specified for UEFI firmware alone, so this row has no expected result; it is recorded | KOS-ARC-05 §6.1 |
| B-5 | The start time, from the line of the boot loader that names the kernel to the window of the program: at least five starts, each of a guest that was off | ADR-0012 §8 item 12; KOS-PMG-04 |
| B-6 | The memory in use with the window shown, and the way of reading it. The memory filesystems and what each holds after the start. Starts with 4,096, 2,048, and 1,024 MB of memory: whether the window is reached. No minimum is proposed here; the row is closed in H-006-05 | ADR-0012 §8 item 12; RFC 006 §5.1 |
| B-7 | **What a person at the keyboard can reach besides the program:** the keys that switch the virtual terminal, that end the X server, and that enter the kernel debugger; what is on the screen when the program ends and when the X server ends; whether a shell or a sign-in is reachable, and as which account | ADR-0023; KOS-ARC-05 §2.2 |
| B-8 | A start without the disk of the test means runs nothing of it (design item 7) | this Handoff |

### WP-4 The session and the medium

| Row | What is observed | For |
|---|---|---|
| S-1 | After a session without an installation, ended in the way that the start configuration provides: the image is unchanged. How the environment is shut down, and whether the machine turns itself off | ADR-0012 §8 item 11; KOS-SEC-04 A4 |
| S-2 | After a session that is ended by a loss of power, with the window shown: the image is unchanged | ADR-0012 §8 item 11 |
| S-3 | **A session that includes an installation** (design item 8), to a second disk, without and with disk encryption, once each. That the back end finds in the environment every tool that it needs; where its files lie; that the content filesystem is mounted read-only while it is read and is not mounted afterwards; what the script did with the swap of the target. The installed disk starts, as in the record of VT-001. The image is unchanged after each | ADR-0012 §8 item 11; KOS-ARC-05 §2.2, §3.3 |
| S-4 | A session of row S-3 that is ended by a loss of power while the script writes the sets: the image is unchanged | ADR-0012 §8 item 11 |
| S-5 | **The securelevel and the boot entry.** At the securelevel of row B-2: whether the installation of row S-3 wrote a boot entry to the firmware, read from the variable store of the guest before and after. If the start configuration can run the environment at a securelevel at which `installboot(8)` writes one, the installation without encryption is repeated there once: the entry, and that the installed disk starts. Which securelevel the product uses is not decided here | Matter 16; KOS-ARC-05 §6.1 |

### WP-5 The record

`validation/vt-002/record.md`, in the form of the earlier records, with the state "In progress" until the last part. Its result contains: the invocations of step 2 of KOS-OPS-01, section 6.5, in the form that the specification of the Media builder can keep; the start configuration with the table of row E-5; the list of row E-3; the tables of the sizes, of the start time, and of the memory; what the rig could not present, each with what would answer it (RFC 006, section 5.4); every place where the prototype or the start configuration does something that the documents do not say, as a finding; what H-006-04 has to know; and the proposed consequences, each with the section that it changes. The coverage table has the rows above.

## 6. Required evidence

1. For each row, the files of H-005-01, design item 5, under `validation/vt-002/evidence/`.
2. For each assembly: the captured output of the prototype, the media specification as it was read, the list of the inputs, the list of the environment of row E-4, and the listings of the finished image.
3. For each case of WP-1 and of row E-4: what was changed, the output, and the exit status.
4. For each start: the screens. For each session: the comparison of the image.
5. The prototype, the media specification, the start configuration, the port of the test package, and the sources of the test content, as they were run.

The rules for the wording of a record of H-006-01, section 6, and the two of H-006-02, section 6, apply. Three more, from the review of VT-033:

1. A check that only passed is not "Shown". The record says for each check in which case it was seen to fail, or that it was not.
2. A sentence on what the prototype does is compared with its source before it is written, and a statement that rests on reading is marked as read.
3. The record does not say which values of a duration are missing, or why. A whole is stated as the sum of its steps when no value of the whole exists.

## 7. Document updates

None by this Handoff. The architecture role decides the proposed consequences and changes the documents.

## 8. Acceptance criteria

1. Every row has one result of RFC 003, section 5.2, for each of its cases, and each that is not "Shown" names what is missing or what was tried. Row B-4 has an observation and no result word.
2. The record says of every size that it is one of the working set and of the test content, and of every duration and memory figure that it is a value of the rig. No figure is called a requirement of the product.
3. Each place where the prototype or the start configuration does something that the specification does not say is listed as a finding.
4. Another person can repeat each row from the record, the committed files, and the local copy.
5. `sh validation/vt-032/90-check.sh` passes; `sh validation/vt-044/98-evidence.sh` gives the result that it gave before; the recorded states of earlier tasks are unchanged.

## 9. Prohibited shortcuts

1. Do not build a kernel, and do not build, change, or replace a program of OpenBSD for the start of the environment. The replacement of the back end of VT-001 is the only one, and only inside the file tree that the back end makes.
2. Do not mount the environment filesystem for writing in a started guest, also not for a moment and not by the test means.
3. Do not copy files from the running system of the assembly machine into the environment.
4. Do not put a comparison of checksums or a check of a signature into the prototype that stands in the place of a tool of the base system, and give it no option, variable, or file that lets it go on after a failed verification.
5. Do not let the test means of design item 7 do anything without its disk, and do not use it in a row that measures the start.
6. Do not take a picture of the screen as the only evidence of a state that a tool can read.
7. Do not replace a case that you could not produce by a reading of the source. The case is then "Not determined", with what was tried. An item of RFC 006, section 5.4, is not replaced by an argument from sources.
8. Do not retrieve anything. Do not start the snapshot kernel.
9. Do not commit a file of OpenBSD, a set, a package, a key, an image, or a disk state.

## 10. Security, privacy, and resource constraints

1. `sh validation/vt-032/90-check.sh` before each commit. The screens of a start and the logs of the X server show messages of a kernel and of devices. Output that describes a processor is not copied, and a capture is looked at before it is committed.
2. No number of processors or threads of the host is written in a file.
3. No program of the host outside rule 7 of RFC 001, section 5.1. Ask before you use one.
4. Every run of a guest goes through the heat guard, at the lowest priority. The resource rules are not relaxed. One guest at a time.
5. Every wait has an end, stated in the procedure before the run. A step that does not end within its wait is stopped, and that is the observation of the row.
6. Figures of the host stay in the work area. No committed file says where the guard held a run: one neutral sentence on the durations stands in the record, and a timed start that was held is taken again. The stored evidence holds no time of a step and no duration.
7. **Keys are test keys.** The accounts of the guests and of the environment are test data and are stated in the record. The passphrase of the encrypted installation is a test value.
8. **The work can be stopped within two hours.** A stopping point at least every two hours; the state of a series of runs is kept in the work area; one command starts a series again and skips the runs that have a result. A step that would take longer than one hour is reported before it is started. A step that took longer than one hour because of the guard is reported at the next stopping point.
9. **A finding that looks like a vulnerability of a tool of OpenBSD** is reported in the review request and nowhere else. It is not committed, and it is not described outside the working copy, which includes a query to a search service (KOS-OPS-05, section 5.6). Stop and ask before you go on with that row. What the record of VT-017 withholds stays withheld: no row of this task reads the content of the window through the accessibility interface.
10. **The closing of H-006-02 comes first** (`.git-exclude/reviewed/H-006-02-review.md`, section 3.4). No guest of this Handoff is made before its report is written.

## 11. Known risks

1. **The standard kernel may not start from a filesystem that is not written to with a start configuration alone** (RFC 006, risk 2). The record lists what was needed. If it needs a change of a program of OpenBSD or a kernel that is built, stop: that is the case of ADR-0012, section 6, rule 12.
2. **`pkg_add(1)` may not install into another root as the environment needs it,** or the scripts of a package may need a running system. Each such place is a finding, and the record states what the prototype did in its place. If the packages cannot be installed without a running copy of the environment that is written to, stop and report the options.
3. **The image may exceed 7,000 MiB,** or the environment may not fit the room that KOS-ARC-05, section 2.1, computes. Report the figures and go on (RFC 006, risk 4).
4. **The X server may need more than the frame buffer of the firmware gives,** or a device node that a read-only `/dev` cannot serve. What was needed is a result.
5. **The test means may change what it measures.** The rows on the start are taken without its disk; a row that needs it says so.
6. **A loss of power in the rig is the end of the process of the guest.** It is not the loss of power of a removable medium, which the rig cannot present (RFC 006, section 5.4). The record says so.
7. **A pause of the guard may fall into a timed start.** Such a start counts for nothing and is repeated.
8. **The specification may leave more open than the start configuration can fill** (RFC 006, section 5.3, rule 1). Each such place is a finding with a proposed consequence, and the work goes on with the choice that the record states.

## 12. Questions and stop conditions

Stop and write a question when:

1. the environment cannot be started without building a kernel, or without building, changing, or replacing a program of OpenBSD;
2. the environment cannot be put together in the assembly machine with the tools of the base system and `pkg_add(1)`, or needs a package on the assembly machine;
3. a started guest writes to the image, and you cannot name what writes;
4. a row needs a change of a file of the rig, anything of the host, or anything from a network;
5. the package of the program cannot be built with the imported procedure files of VT-017;
6. constraint 9 of section 10 applies;
7. an instruction of this Handoff contradicts RFC 006, RFC 001, or a document.

Write the question at the top of the review request, with: what you were doing, what you found, the options you see, and what you need. The answer is a numbered section of `.git-exclude/reviewed/H-006-03-review.md`. Continue only with work that does not depend on the answer.

## 13. Commit, review, and push

1. Commit only files of section 4.1, on the branch `main`, with messages of the form `validation: VT-002 <what>`.
2. Before each commit, run the check of section 10, item 1, and confirm with `git status` that no other file is staged.
3. **Do not push.** The architecture role reviews the local commits and pushes after it has accepted them. The branch `embargo/vt-017-a6` is not touched.
4. Write the review request at the path in the header: a summary, the files, the decisions you took and why, every difference from this Handoff, the commands with their results, and what you want the review to look at. Questions, suggestions, and reports go into that file and nowhere else.
5. **Report in four parts,** each at the top of the review request, each small enough to be reviewed in one sitting. **Wait for the review after Part 1 and after Part 2**; go on after Part 3 without waiting when no stop condition applies.
   - Part 1: WP-1, with the extended prototype as a file.
   - Part 2: the rows E-1 to E-5 and B-1, with the start configuration as files: the environment is put together and starts.
   - Part 3: the rest of WP-2 and WP-3.
   - Part 4: WP-4, with the record complete.
6. Delete files by name. `git clean` is not used in the shared working tree.
