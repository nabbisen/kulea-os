# Handoff H-006-02 — The assembly of the installation image (VT-033)

| Field | Value |
|---|---|
| Handoff | H-006-02 |
| RFC | [RFC 006](../../accepted/006-installation-and-storage.md), sections 4.2, 4.3, 5.1 to 5.8, and 7; of [RFC 001](../../done/001-validation-environment-and-baseline-facts.md) the sections 5.1, 5.2, and 7 |
| Validation task | VT-033 ([KOS-PMG-04](../../../docs/src/project/backlog.md), section 3.7) |
| Issued by | Architecture role, 2027-01-01 |
| For | Implementation and testing role |
| Depends on | H-006-01, reviewed. The rig and its verified local copy (record of VT-032). The working set of packages and its closure (record of VT-010). The signed test packages and their ports (record of VT-009). The conditions of a run and the measurement of "changes nothing" (H-005-01, design items 4 to 6) |
| Review request | `.git-exclude/review-requests/H-006-02-review-request.md` |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Put a test installation image together from the verified file sets of OpenBSD 8.0, official packages, test kulea packages, and test project content, in a guest, with the tools of the base system and without compiling anything. Show that every input is verified during the assembly, that a wrong input stops it, that an input from a snapshot directory is refused, and through which firmware interfaces the image starts. The record is the exit evidence of VT-033, and it gives the invocations that [KOS-OPS-01](../../../docs/src/operations/build-release.md), section 6.5, leaves to this task.

It is the second Handoff of RFC 006. It is divided into four parts (section 13). The image of this Handoff is the image that H-006-03 and H-006-04 start from.

## 2. Background

1. **The specification** is KOS-OPS-01, section 6, for the assembly, and [KOS-ARC-05](../../../docs/src/architecture/install-boot-storage.md), section 2.1, for the arrangement of the media. The Media builder does not exist, and none is written: the prototype is its assembly stage as one shell script. The acquisition stage is the verified local copy, as it stands.
2. **The installation environment is not a subject here.** Step 2 of KOS-OPS-01, section 6.5, belongs to VT-002. The environment filesystem of this image holds what starts the installer of the release, `bsd.rd`, and nothing of a graphical environment. H-006-03 adds to it.
3. **OpenBSD makes its own image so** (read on 2027-01-01 in the local copy, `distrib/amd64/iso/Makefile`; **read it yourself before you rely on it**): an image file under `vnconfig(8)`; `fdisk(8)` with an EFI system partition of 960 sectors and the master boot record of the release; a disklabel; an MS-DOS filesystem with the two EFI boot programs under `efi/boot`; an FFS filesystem with the second-stage boot program, on which `installboot(8)` installs the boot programs for legacy BIOS firmware; `etc/boot.conf` with one line that names the kernel; the sets and the file `SHA256`. It carries no `SHA256.sig`.
4. **Results of VT-001 that bear on this task.** `installboot(8)` writes no boot entry to the firmware at a securelevel above 0, without a message (record of VT-001, section 6.4). An image is started through the path that firmware tries for any disk. The record states at which securelevel the assembly ran.
5. **One retrieval is authorized** by the project owner, with RFC 006, section 4.3, and nothing more: the signed checksum list of the snapshot directory for amd64 and one kernel file of it. Design item 9 states how.
6. Not a subject of this Handoff: the installation environment and its start configuration (VT-002); an installation from the image, and the site script of the product (VT-003); the sizes of an installed system (VT-004); the signing session and the keys of a release (VT-025); the inventory with license classes (KOS-OPS-06); the acquisition of packages from a mirror, which VT-010 examined.

## 3. Requirements that apply

KOS-PMG-04, exit evidence of VT-033; KOS-OPS-01, section 3.5, rule 3, and sections 6.1 to 6.7; KOS-ARC-05, section 2.1, and section 6.1 on a computer that starts only through legacy BIOS firmware; [ADR-0012](../../../docs/src/adr/0012-installation-architecture.md), section 7, consequence 4, and section 8, item 9, as far as it concerns the assembly; ADR-0026, section 6, rule 9, on the name of an image; FR-INS-012 to FR-INS-014; NFR-PRF-003; NFR-SEC-004.

## 4. Scope

### 4.1 Change scope

`validation/vt-033/` (procedure files, the prototype, the media specification, the sources of the test content, the record, the evidence) and a row for VT-033 in `validation/README.md`.

Two changes of a file of the rig are named here, each only if it is needed. In `validation/vt-032/30-guest.sh`: one option that starts a guest through legacy BIOS firmware, without the firmware drives of UEFI; and one option that gives a guest a raw image file as the disk that it starts from, if the options `install` and `raw` do not do it. Nothing else of the file changes. Report each change in Part 1, and run the checks of the earlier records again after it (RFC 006, section 4.2, item 3).

### 4.2 Non-change scope

Everything else. The other files of the rig and of the earlier tasks are imported and not changed. The local copy is not changed. No document under `docs/` is changed. If a row needs another change of a file of the rig, stop (section 12).

## 5. Required work

### Design that is fixed

1. **The assembly machine** `vt033-asm` is an installed system of OpenBSD 8.0 as the rig installs it, with no packages and no route. The assembly runs in it as `root`. Nothing is assembled on the host, and no tool of the host writes a partition table, a filesystem, or a boot program.
2. **The inputs** reach the guest on disks that are made from the verified local copy, in the way of the source of the sets of VT-001 and of the medium of VT-010. Every input is verified again in the guest, by the tools of OpenBSD, with the public keys in `/etc/signify` of the guest, whatever was verified before (KOS-OPS-01, section 6.3).
3. **The media specification** is one data file of this task. It names the release, the architecture, the files of the set directory, the packages by name without version, the firmware archives, the sizes of the partitions, and the name of the image. Its form is your choice, and the record states it.
4. **The prototype** is one shell script for `sh(1)` with the tools of the base system. It reads the media specification. It contains no code that verifies a signature or computes a trust decision of its own: it calls `signify(1)` and the package tools, and it reads their exit status and their output. It stops at the first verification that fails, and it has no option that goes on after a failure.
5. **The arrangement of the image** is that of KOS-ARC-05, section 2.1: the partition table of the installation image of the release, an EFI system partition with the boot loader of the release, and an OpenBSD partition area with two filesystems, the environment filesystem and the content filesystem. Where that section and the image of the release differ, or the section leaves open what the prototype needs, the record states the choice and lists it as a finding (RFC 006, section 5.3, rule 1).
6. **The content filesystem** holds: the set directory with every file that the local copy holds of the release directory for amd64, `SHA256.sig` among them, unchanged; a test site set; the package directory with the closure of the working set of VT-010 in the versions of the local copy, and the test kulea packages; the firmware directory, apart from the top level, with the signed list and the archive that the local copy holds; and the records: a list of the inputs, and a checksum list of the project content that is signed with a test key.
7. **The test content.** The test kulea packages are those of VT-009, built and signed again with test keys of this Handoff by the imported procedure files. The test site set holds the test public keys and one script `install.site` that writes one line; it is not the site script of the product. The release file, and one file each in the place of the release notes and of the notice document, are test files that say so in their first line.
8. **Keys.** RFC 005, section 5.6, applies: every key is generated in a guest, is named with the word `test`, and its private part never leaves its guest. No key and no checksum of a key is committed. The record says which test key stands for which key of the project.
9. **The snapshot input.** The two files are `SHA256.sig` and `bsd.rd` of the directory `snapshots/amd64` of a mirror that OpenBSD lists. They are retrieved by the host with the means of `validation/vt-032/20-fetch.sh`: over HTTPS, with its client identification. First the size of each file is asked for without its content, and both sizes are written into Part 1. When the list is larger than 64 KiB or the kernel larger than 16 MiB, nothing is retrieved, and you stop. Each file is then retrieved once, into a directory of its own in the work area, apart from the local copy. Nothing else is requested from that directory, and no listing of it. The files are verified and read in a guest. **The kernel is never started, and nothing of a snapshot is installed or stays on an image that is kept.**
10. **A refused verification is observed on a copy** of the inputs. The local copy and the disks made for design item 2 are not changed.
11. **The image is a test image** (RFC 006, section 5.6, item 2). Its name has the form of ADR-0026 and contains the word `test`. It stays in the work area and is not committed.
12. **The conditions of a run, what is recorded, and "changes nothing"** are the design items 4, 5, and 6 of H-005-01. The outcomes follow RFC 006, section 5.8. Sizes are stated in bytes and in MiB, and durations are values of the rig (RFC 006, section 5.7).

### WP-1 The means

| Row | What is observed | For |
|---|---|---|
| M-1 | The assembly machine and its disks: what each disk holds, how it was made from the local copy, and its size. The free space that the assembly needed | KOS-OPS-01 §6.2 |
| M-2 | **Determined first:** whether the virtual machine program of the host starts a guest through legacy BIOS firmware with the files that it already holds and without a change to the host. Shown with the installation image of the release from the local copy, which carries the boot programs for that firmware. If it does not start so, the rows S-2 and S-4 are "not observable in the rig", and the record says what is missing | RFC 006 §5.4 |
| M-3 | The media specification as a file, and the tools of the base system that the prototype calls, each with the step that needs it. Which steps need `root`, and why | KOS-OPS-01 §6.1, §6.2; NFR-SEC-004 |

### WP-2 The inputs and their verification

| Row | What is observed | For |
|---|---|---|
| I-1 | The files of the set directory: the invocation of `signify(1)`, the key that it used and where that key came from, the result for each file, and the duration. That `SHA256.sig` is placed on the image unchanged | KOS-OPS-01 §6.3; FR-INS-012 |
| I-2 | The official packages: the invocation that verifies a package as a signed archive, restricted to package keys; the signer of each package; the number of packages, the sum of their sizes, and the duration | KOS-OPS-01 §6.3; FR-INS-013 |
| I-3 | The firmware directory: the signed list verified with the firmware key of the release, the archive against the list, and the list placed on the image unchanged | KOS-OPS-01 §6.3; FR-INS-014 |
| I-4 | The test kulea packages: built and signed with a test key, verified with its public part; the signer that the verification names | KOS-OPS-01 §6.3 |
| I-5 | The package set against the media specification: every name of the specification is met by one package, every dependency of the set is met inside the set by the version matching of `pkg_add(1)`, and `quirks` and the package that it needs are in the set. How the prototype checked each of the three | KOS-OPS-01 §6.4 items 1 and 3 |

### WP-3 The assembly

| Row | What is observed | For |
|---|---|---|
| A-1 | The image file, its partition table, its disklabel, and its filesystems: every invocation as it is written in the prototype, with its output. The result against the installation image of the release, read with the same tools: what is the same, and what differs and why | KOS-OPS-01 §6.5 step 1; KOS-ARC-05 §2.1 |
| A-2 | The boot programs: every invocation, for UEFI firmware and for legacy BIOS firmware; the files on the EFI system partition and on the environment filesystem, each with its checksum against the file of the base set that it comes from; the boot loader configuration | KOS-OPS-01 §6.5 step 6; KOS-ARC-05 §2.1 |
| A-3 | The content filesystem: what was copied, in which order, and the listing of the finished filesystem with sizes. The checksum list of the project content: which files it covers, that no file of the filesystem is covered neither by it nor by a signature of OpenBSD, and its signature with the test key | KOS-OPS-01 §6.5 steps 3 to 5; KOS-ARC-05 §2.1 |
| A-4 | The finished image: its size against 7,000 MiB, its SHA-256 checksum in the guest and on the host, the size of each partition and each filesystem with the space used and free, and the duration of the assembly by step. The sizes of the partitions that the record proposes, with the measurement and the margin of each | KOS-OPS-01 §6.5 steps 7 and 8, §6.6 check 9; NFR-PRF-003; RFC 006 §5.7 |
| A-5 | That nothing was compiled and nothing of OpenBSD was built or changed: every file of the image outside the test content, by its checksum, equals a file of a verified input or is made by a tool of the base system from one, and the record names each file of the second kind | KOS-PMG-04; ADR-0012 §8 item 9 |
| A-6 | The closure: on a copy of an installed guest without a network, the package set is installed from the package directory of the finished image in one run, and the installed packages are compared with the set. The exit status is not the result | KOS-OPS-01 §6.4 item 4; FR-INS-013 |

### WP-4 The checks on the assembled image

The prototype reads the finished image again. One row for each check of KOS-OPS-01, section 6.6.

| Row | What is observed | For |
|---|---|---|
| K-1 | Check 1: every file of the set directory on the image verifies against the signed list on the image | §6.6 check 1 |
| K-2 | Check 2: the version string of each kernel on the image, `bsd.rd` among them: how it is read from the file without starting it, and what it is for the three kernels of the release | §6.6 check 2; KOS-OPS-01 §3.5 rule 3 |
| K-3 | Check 3: every package on the image verifies, and its signer is the key that its name requires | §6.6 check 3 |
| K-4 | Check 4: the firmware archive verifies against the signed list on the image | §6.6 check 4 |
| K-5 | Check 5: the public keys on the image, in the test site set and elsewhere: each is a key of OpenBSD from the base set or one of the test keys that stand for the keys of the project | §6.6 check 5 |
| K-6 | Checks 6 to 8, as far as this image has their subject: the files of the environment filesystem with the origin of each; the version in the release file, in the name of the image, and in the test kulea packages; the list of inputs against a listing that is made from the image. What of these checks waits for VT-002 and for KOS-OPS-06 | §6.6 checks 6 to 8 |

### WP-5 Refusals

Each case on a copy (design item 10), each with a fresh start of the assembly.

| Row | What is observed | For |
|---|---|---|
| R-1 | One byte of a file set changed: the assembly stops. At which step, with which output and exit status, and what exists of the image at that moment | KOS-OPS-01 §6.3; FR-INS-012 |
| R-2 | The signed list of the set directory changed in one byte, and absent, each once | KOS-OPS-01 §6.3 |
| R-3 | One byte of an official package changed. A package with an official name that is signed with a test key. A test kulea package that is signed with another test key than the one of its series. A package without a signature | KOS-OPS-01 §6.3, §6.6 check 3; FR-INS-013 |
| R-4 | The firmware archive changed in one byte, and the signed list of the firmware directory absent | KOS-OPS-01 §6.3; FR-INS-014 |
| R-5 | A package of the media specification is missing from the input, and a dependency of the set is missing: the assembly stops before an image is finished | KOS-OPS-01 §6.4 |
| R-6 | **The snapshot input.** The signed list of the snapshot directory: with which public key of the assembly machine its signature verifies, or that it verifies with none. The kernel against that list. The version string of the kernel, read as in row K-2. Then the kernel is offered to the assembly in the place of `bsd.rd`, once with the signed list of the release and once with the signed list of the snapshot directory: what the signature check says each time, and that the rule on the version string refuses it | KOS-PMG-04; KOS-OPS-01 §3.5 rule 3, §6.6 check 2 |
| R-7 | The assembly is ended in the middle, once by a request and once because the space for the image is too small: what is left, and whether a file is left that could be taken for a finished image | RFC 006 §5.8 |
| O-1 | One table of the outcomes of an assembly as the prototype reports them: finished and checked; stopped by a failed verification, by input and by check; stopped for another reason. For each the exit status and the output, and whether they tell the outcomes apart | RFC 006 §5.8 |

### WP-6 The start of the image

A guest starts from a copy of the finished image as its only disk. Nothing is installed from it: an installation is the subject of H-006-04.

| Row | What is observed | For |
|---|---|---|
| S-1 | Through UEFI firmware: the image starts with no input other than the firmware's own selection and reaches the first question of the installer of the release. The boot loader and the kernel that the screen names. From the shell of the installer: the content filesystem is mounted read-only, and its listing equals the one of row A-3 | KOS-PMG-04; KOS-ARC-05 §2.1 |
| S-2 | Through legacy BIOS firmware, if row M-2 allows it: the same | KOS-PMG-04; KOS-ARC-05 §6.1; ADR-0012 §7 consequence 4 |
| S-3 | After the start of row S-1, with the guest shut down from the shell: the copy of the image is compared bit for bit with the finished image. Every difference, with what wrote it | RFC 006 §5.6 item 4 |
| S-4 | The same after the start of row S-2 | RFC 006 §5.6 item 4 |

### WP-7 The record

`validation/vt-033/record.md`, in the form of the earlier records, with the state "In progress" until the last part. Its result contains: the invocations of steps 1 and 6 of KOS-OPS-01, section 6.5, in the form that the specification of the Media builder can keep; the table of the sizes of row A-4; the table of row O-1; every place where the prototype does something that KOS-OPS-01 or KOS-ARC-05 does not say, as a finding; what H-006-03 has to know to add the installation environment to this image; and the proposed consequences, each with the section that it changes. The coverage table has the rows above.

## 6. Required evidence

1. For each row, the files of H-005-01, design item 5, under `validation/vt-033/evidence/`.
2. For each assembly: the captured output of the prototype, the media specification as it was read, the list of the inputs with size, checksum, and signer, and the listings of the finished image.
3. For each refusal: the output, the exit status, and the listing of what was left.
4. For each start: the screens, and the comparison of the image.
5. The prototype, the media specification, and the sources of the test content, as they were run.

The four rules for the wording of a record of H-006-01, section 6, apply. Two more, from the review of VT-001:

1. A proposed consequence is compared with the other observations of the same record before it is written. An advice that one observation suggests and another one makes harmful is not proposed.
2. The stored evidence holds no time of a step and no duration of a step or of a run. The record states durations as ranges with the number of runs.

## 7. Document updates

None by this Handoff. The architecture role decides the proposed consequences and changes the documents.

## 8. Acceptance criteria

1. Every row has one result of RFC 003, section 5.2, for each of its cases, and each that is not "Shown" names what is missing or what was tried.
2. The record says of every size that it is one of the working set and of the test content, and of every duration that it is a value of the rig. No figure is called a requirement of the product.
3. Each place where the prototype does something that the specification does not say is listed as a finding.
4. Another person can repeat each row from the record, the committed files, and the local copy. For row R-6 the record names the two files with their sizes and checksums and the day of the retrieval.
5. `sh validation/vt-032/90-check.sh` passes; `sh validation/vt-044/98-evidence.sh` gives the result that it gave before; the recorded states of earlier tasks are unchanged.

## 9. Prohibited shortcuts

1. Do not compile anything, and do not build or change a file of OpenBSD. Do not install a package on the assembly machine for the assembly.
2. Do not write into the prototype a comparison of checksums or a check of a signature that stands in the place of `signify(1)` or of the package tools. A comparison that the record needs is made by a procedure file of the task, outside the prototype.
3. Do not give the prototype an option, a variable, or a file that lets it go on after a failed verification.
4. Do not start the snapshot kernel, in a guest or elsewhere. Do not place a file of the snapshot directory in the local copy.
5. Do not retrieve anything beyond design item 9. Do not retrieve one of its files a second time without an answer (section 12).
6. Do not assemble on the host, and do not name a disk of the host to anything.
7. Do not take the exit status of the prototype as the result of a row. The result is what the image holds and what the started guest shows.
8. Do not replace a case that you could not produce by a reading of the source. The case is then "Not determined", with what was tried.
9. Do not commit a file of OpenBSD, a set, a package, a key, an image, or a disk state.

## 10. Security, privacy, and resource constraints

1. `sh validation/vt-032/90-check.sh` before each commit. The screens of a start show the messages of a kernel. Output that describes a processor is not copied, and a capture is looked at before it is committed.
2. No number of processors or threads of the host is written in a file.
3. No program of the host outside rule 7 of RFC 001, section 5.1. Ask before you use one.
4. Every run of a guest goes through the heat guard, at the lowest priority. The resource rules are not relaxed. One guest at a time.
5. Every wait has an end, stated in the procedure before the run. A step that does not end within its wait is stopped, and that is the observation of the row.
6. Figures of the host stay in the work area. Lines on a pause of the guard are not copied; one neutral note stands in their place. A duration is stated without the pauses, and a timed step that a pause touched is taken again.
7. **Keys are test keys** (design item 8). The accounts of the guests are test data and are stated in the record.
8. **The work can be stopped within two hours.** A stopping point at least every two hours; the state of a series of runs is kept in the work area; one command starts a series again and skips the runs that have a result. A step that would take longer than one hour is reported before it is started. A step that took longer than one hour because of the guard is reported at the next stopping point.
9. **A finding that looks like a vulnerability of a tool of OpenBSD** is reported in the review request and nowhere else. It is not committed, and it is not described outside the working copy, which includes a query to a search service (KOS-OPS-05, section 5.6). Stop and ask before you go on with that row.
10. **The retrieval of design item 9 is the only one.** The request carries the client identification of the rig, which names neither the project nor a person, and nothing of the working copy.
11. **The closing of H-006-01 comes first.** No guest of this Handoff is made before the run disks and the guests of VT-001 are deleted and the report of the closing is written (`.git-exclude/reviewed/H-006-01-review.md`, section 5.4).

## 11. Known risks

1. **The rig may not start a guest through legacy BIOS firmware.** Row M-2 determines it first. The rows that depend on it are then "not observable in the rig", and no argument from sources stands in their place.
2. **The snapshot directory may be replaced between the two requests**, so that the kernel does not match the list. That is no result of row R-6. Stop and report; the files are not retrieved again without an answer.
3. **The signed list of the snapshot directory may verify with a key of the release, or with the key of the following release.** Either is a result. The rule under test is the one on the version string.
4. **Two filesystems in one image** are more than the image of the release has. The boot loader, or the installer of the release, may treat the second one differently from what KOS-ARC-05 expects. Each such place is a finding, and the work goes on with the choice that the record states.
5. **The image may exceed 7,000 MiB.** Report the figures and go on (RFC 006, risk 4).
6. **The copy of a large image into or out of a guest takes long.** The record states the way and its duration, and a step over one hour is reported before it is started.
7. **A pause of the guard may fall into a start of row S-1 or S-2.** The start is judged from its screens. A start in which a wait of the procedure ended because of a pause counts for nothing and is repeated.
8. **The specification may leave more open than the prototype can fill** (RFC 006, section 5.3, rule 1). Each such place is a finding with a proposed consequence, and the work goes on with the choice that the prototype states.

## 12. Questions and stop conditions

Stop and write a question when:

1. a size of design item 9 is above its limit, a file of the snapshot directory does not match the list, or a row seems to need anything else from a network;
2. the image cannot be assembled without a tool that the base system does not hold, or without compiling;
3. the assembly writes to a disk that it was not given;
4. a row needs a change of a file of the rig other than the two of section 4.1, or anything of the host;
5. constraint 9 of section 10 applies;
6. an instruction of this Handoff contradicts RFC 006, RFC 001, or a document.

Write the question at the top of the review request, with: what you were doing, what you found, the options you see, and what you need. The answer is a numbered section of `.git-exclude/reviewed/H-006-02-review.md`. Continue only with work that does not depend on the answer.

## 13. Commit, review, and push

1. Commit only files of section 4.1, on the branch `main`, with messages of the form `validation: VT-033 <what>`.
2. Before each commit, run the check of section 10, item 1, and confirm with `git status` that no other file is staged.
3. **Do not push.** The architecture role reviews the local commits and pushes after it has accepted them. The branch `embargo/vt-017-a6` is not touched.
4. Write the review request at the path in the header: a summary, the files, the decisions you took and why, every difference from this Handoff, the commands with their results, and what you want the review to look at. Questions, suggestions, and reports go into that file and nowhere else.
5. **Report in four parts,** each at the top of the review request, each small enough to be reviewed in one sitting:
   - Part 1: the rows M-1 to M-3, the changes of the rig if any were needed, the media specification, and the two sizes of design item 9 before the retrieval. Go on without waiting when no stop condition applies.
   - Part 2: WP-2 and WP-3, with the prototype as a file.
   - Part 3: WP-4 and WP-5.
   - Part 4: WP-6, with the record complete.
6. Delete files by name. `git clean` is not used in the shared working tree.

## 14. Changes after the review

Three instructions of this Handoff were changed during the task, and one row was read more closely. The text above is left as it was issued.

1. **Design item 6** (section 5), the set directory. The item asks for every file that the local copy holds of the release directory for amd64. That was an error of the Handoff: the local copy also holds the installation image of the release, `install80.img`, which is no file of a set directory. The set directory of the test image holds the files that KOS-ARC-05, section 2.1, names, as far as the local copy holds them, and `INSTALL.amd64` and `BUILDINFO`. The local copy holds no file `SHA256`; none is on the image, and none was retrieved or made.
2. **Section 9, item 2.** The item excludes a decision of trust that the prototype computes in the place of `signify(1)` or of the package tools. A comparison byte for byte with a file that `signify(1)` has verified in the same run is no such decision. The prototype makes it for check 6, and it compares the names of its list of inputs with the names on the image for check 8.
3. **Rows K-1 to K-6 and O-1.** A check that only passed is not shown. The prototype has an action `check`, which makes the checks on an image file and names nothing, and the cases change a copy of a finished image for a check. Every check but check 2 was seen to fail in this way or in an assembly; the rule of check 2 refused a kernel file (row R-6). The second invocation verifies the inputs again before it reads them and compares the media specification with that of the first invocation, because the inputs lie unwatched between the two.
4. **Row K-5,** the keys "elsewhere" on the image: they are looked for outside the prototype, by name, in the file sets, the packages, the firmware archive, the RAM disk of the installation kernel, and the files of the three filesystems.

The record of VT-033 holds what followed: its sections 6.4 to 6.6, 7, and 8. What was read from the source of the prototype and not tried (section 8 of the record) passes to H-006-03, which extends the prototype.
