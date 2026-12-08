# Handoff H-001-01 — Work area, verified copy of OpenBSD 8.0, and unattended installation in the test rig

| Field | Value |
|---|---|
| Handoff | H-001-01 |
| RFC | [RFC 001](../../accepted/001-validation-environment-and-baseline-facts.md), step 1 of section 5.3, and sections 5.1 and 5.2 |
| Validation task | VT-032, first part (`docs/src/project/backlog.md`, section 3.7) |
| Issued by | Architecture role |
| For | Implementation and testing role |
| Review request | `.git-exclude/review-requests/H-001-01-review-request.md` |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Create the base on which all Phase 1 validation runs: a work area with a verified local copy of OpenBSD 8.0, and a QEMU guest in which OpenBSD 8.0 is installed without manual input, observed, operated with key events, and started again from a recorded disk state.

The result is evidence in a validation record. It is not a product component.

## 2. Background

kulea OS is a desktop distribution on an unmodified OpenBSD release. Its specification is approved, and none of it has run on OpenBSD yet. Phase 1 replaces assumptions with observations. This Handoff is its first unit.

Read before you start, in this order:

1. The preparation task `.git-exclude/tasks/dev-team/001-prepare.md`, if you have not completed it.
2. RFC 001, complete.
3. `docs/src/operations/hardware-qualification.md`, section 3.1 (virtual reference machine).
4. `docs/src/operations/ci.md`, section 2.4 (mechanisms and rules of the rig).
5. `docs/src/adr/0019-build-ci-and-verification-environments.md`, sections 6 and 8.
6. `docs/src/project/backlog.md`, section 2 (rules for validation tasks).
7. `autoinstall(8)` and `install.site(5)` in `.git-exclude/projects/openbsd/src/share/man/`.

## 3. Requirements that apply

| Source | Requirement |
|---|---|
| RFC 001, section 5.1 | Form and rules of the validation record |
| RFC 001, section 5.2 | Work area, local copy, trust in the base key, verification |
| RFC 001, section 5.3, step 1 | Unattended installation and the three mechanisms |
| RFC 001, section 7 | Security rules of the work |
| KOS-OPS-03, section 3.1 | Device classes of the virtual reference machine |
| KOS-OPS-02, section 2.4, rule 1 | The software under test is unmodified |

## 4. Scope

### 4.1 Change scope

| Location | What you create |
|---|---|
| `.git-exclude/work/phase1/` | The work area. Not tracked by git. |
| `validation/README.md` | The index of validation records (RFC 001, section 5.1) |
| `validation/vt-032/record.md` | The record of VT-032, state In progress, with the content of this Handoff |
| `validation/vt-032/` | The procedure files and the evidence files that the record cites |

### 4.2 Non-change scope

1. Nothing under `docs/`, `rfcs/`, and no file at the top of the repository. Where you find an error in a document, write it in section 9 of the record.
2. Nothing under `.git-exclude/` except the work area, your review request, and your questions (section 12).
3. The trees under `.git-exclude/projects/` are read only. Do not update, pull, or check out anything in them.
4. No system file and no system setting of the host.

## 5. Required work

### WP-1 Work area

Create `.git-exclude/work/phase1/` with these directories: `mirror/` (the local copy, in the directory layout of the OpenBSD mirrors below `pub/OpenBSD/`), `keys/`, `guests/` (disk images), and `runs/` (output of each run).

### WP-2 Trust in the base key

1. Obtain `openbsd-80-base.pub` in three copies: the file in `.git-exclude/projects/openbsd/src/etc/signify/`, the value on the release page `.git-exclude/projects/openbsd/www/80.html`, and the file retrieved from the mirror.
2. Compare the three. Use the key only when all three are equal. When they differ, stop and report (section 12).
3. Record the comparison with the key value.

### WP-3 Verified local copy

1. Retrieve from `https://cdn.openbsd.org/pub/OpenBSD/8.0/` what this Handoff needs: from `amd64/` the files `SHA256`, `SHA256.sig`, `install80.img`, `BUILDINFO`, and the file sets and kernels; from the top directory of the release the signed checksum list of the source archives and the archives `src.tar.gz`, `sys.tar.gz`, `xenocara.tar.gz`, and `ports.tar.gz`. Later Handoffs use the source archives.
2. Use `curl` over HTTPS with the client identification `curl/8 (research-client)`. Send no header and no parameter that names the project, the repository, or a person.
3. Verify every retrieved file with `signify` against the signed checksum list and the key of WP-2. Record for each file its size, its SHA-256, and the result.
4. A file that fails verification is not used. Record the failure and stop.
5. Do not retrieve packages in this Handoff.

### WP-4 Guest definition

Define the guest as one command line of `qemu-system-x86_64`, kept in a procedure file, with these properties:

| Property | Value |
|---|---|
| Acceleration | KVM |
| Firmware | The UEFI firmware image for QEMU that the host provides, with its own copy of the variable store in the work area. Secure Boot is not enabled. |
| Processor, memory, target disk | 2 virtual processors, 4 GB of memory, one disk of 40 GB. These are provisional values. The final ones are fixed in a later Handoff. |
| Target disk | A virtio block device |
| Installation medium | The unmodified `install80.img`, read only, attached as a USB storage device |
| Network | One virtio network adapter in user-mode networking, restricted so that the guest reaches no host other than the services that the rig provides for it |
| Entropy | A virtio entropy device |
| Display | A graphics adapter whose frame buffer the firmware passes to the kernel |
| Input | USB keyboard and USB pointing device on a USB 3 host controller |
| Audio | A High Definition Audio device |
| Control | A QEMU Machine Protocol socket in the work area. No network listener that is reachable from another host. |

Record the complete command line, the QEMU version, and the name, package version, and SHA-256 of the firmware image.

### WP-5 Unattended installation

1. Install OpenBSD 8.0 from the installation medium on the target disk with no manual input from the start of QEMU to the first start of the installed system.
2. Use only mechanisms of the unmodified release. `autoinstall(8)` documents two that need no modified file: the choice of automatic installation at the installer prompt with a response file that the installer retrieves over HTTP, and the answer of the installer's question for the location of the response file. The input that the installer needs before it reads the response file is sent as key events (WP-6).
3. Do not modify the installation image, the ramdisk kernel, or a file set. A response file inside the ramdisk is therefore excluded.
4. The response file selects: the default set selection, the automatic disk layout on the whole target disk without encryption, one administrator account besides root, no start of `sshd(8)`, and the X Window System not started by `xenodm(1)`. State the passwords of the test accounts in the record. They are not secrets.
5. The file sets come from the installation medium. Record what the installer reports about the verification of the sets.
6. Run the complete installation three times from an empty target disk. Record the duration of each run and whether the three installed systems report the same kernel and the same set of installed sets.

### WP-6 The three mechanisms

Show each mechanism of KOS-OPS-02, section 2.4, on this guest, with evidence:

1. **Input as key events.** Send key events through the QEMU Machine Protocol to the installer and to the installed system on the graphical console. Show that the input arrived, by a capture of the display or by its effect on the system.
2. **Capture of the display.** Capture the display through the QEMU Machine Protocol at three points: the installer prompt, the login prompt of the installed system, and one point of your choice. Store the captures in a common image format and keep each file small.
3. **Start from a recorded disk state.** Start the installed guest twice from the same recorded disk state, with writes that do not reach the recorded image. Show that the recorded image has the same SHA-256 before and after both runs.

### WP-7 Devices

On the installed system, record the complete kernel message buffer of the first start. For each device class of KOS-OPS-03, section 3.1, state whether the driver that the table names attached, with the line of the buffer. State every device that the kernel reports as not configured.

### WP-8 Record

Write `validation/vt-032/record.md` in the form of RFC 001, section 5.1, with state In progress, and `validation/README.md` with its entry. The later Handoffs for VT-032 extend the same record.

## 6. Required evidence

| No. | Evidence | File |
|---|---|---|
| E-1 | Comparison of the three copies of the base key | Record, section 4 |
| E-2 | List of retrieved files with size, SHA-256, and verification result | `artifacts.txt` |
| E-3 | QEMU command line, QEMU version, firmware image | `guest.sh` or equivalent, and record, section 3 |
| E-4 | Response file and the procedure file that runs the installation | Procedure files |
| E-5 | Log of each of the three installation runs, with durations | `runs/` copied as text into the record directory |
| E-6 | Captures of the display at three points | Image files |
| E-7 | SHA-256 of the recorded disk image before and after two runs | Text file |
| E-8 | Kernel message buffer of the first start, and the table of device classes | Text file, and record, section 6 |

## 7. Document updates

`validation/README.md` and `validation/vt-032/record.md` only.

## 8. Acceptance criteria

1. A person with the record, the procedure files, and the host of RFC 001, section 4.3, can rebuild the work area and repeat the installation with one command per step.
2. The three installation runs completed without manual input, or the record states exactly which input could not be automated, what was tried, and the output.
3. Every artifact used is listed with a successful verification.
4. Evidence E-1 to E-8 exists, and every observation in section 6 of the record refers to it.
5. Section 8 of the record states the limits, among them every device class whose driver did not attach.
6. The committed files contain no OpenBSD artifact, no disk image, and none of the private information named in RFC 001, section 5.1, rule 5.

## 9. Prohibited shortcuts

1. Do not use `sudo`, `doas`, or `su` on the host. Do not install host packages. When a tool is missing, report it (section 12).
2. Do not use an artifact before it is verified. Do not skip verification because a download is slow or a tool is missing.
3. Do not modify any OpenBSD artifact.
4. Do not give a guest a route to the internet or to the local network.
5. Do not use development snapshots, another release, or another architecture.
6. Do not write an observation that you did not make. A step that was not run is written as not run.
7. Do not repeat a failing step until it passes without recording the failures. An installation that succeeds only sometimes is a finding.
8. Do not add third-party Python packages or other dependencies. The languages are those of RFC 001, section 5.1, rule 7.
9. Do not extend the work to packages, a graphical session, disk encryption, or a build host. Those are later Handoffs.

## 10. Security and compatibility constraints

1. RFC 001, section 7, applies completely.
2. Control sockets and disk images are created with access for your account only.
3. Before each commit, search the files under `validation/` for the host name, the account name, home directory paths, network and hardware addresses of the host, and serial numbers. Remove them or replace them with a placeholder, and say so in the record. The repository is public.
4. Captures of the display show only the guest.

## 11. Known risks

| Risk | What to do |
|---|---|
| The restricted user-mode network may not let the installer retrieve the response file from the rig. | Try the documented alternative of WP-5, item 2. Record both. |
| The firmware may not start the installation image from a USB storage device without input. | Record the firmware behavior. Input to the firmware as key events is allowed. |
| The graphical console may not show the installer, because the installer uses another console by default. | Record which console the unmodified installer uses on this guest, and how the rig reads it. |
| The size of the downloads and images | The work area may use up to 100 GB. |

## 12. Questions and stop conditions

Stop and write a question when: an instruction of this Handoff contradicts RFC 001 or a document; a step needs a decision on the design; a verification fails; the three copies of the key differ; a tool is missing on the host; or the work would need something that section 9 forbids.

Write the question as `.git-exclude/tasks/architect/H-001-01-question-NN.md` with: what you were doing, what you found, the options you see, and what you need. Continue only with work that does not depend on the answer.

## 13. Commit, push, and review request

1. Commit only files under `validation/`. Use one commit for each completed work package where that is practical, with a message of the form `validation: VT-032 <what>`.
2. Before a push, run the check of section 10, item 3, and confirm with `git status` that no file outside `validation/` is staged.
3. Push to `main`.
4. When the work is complete, write the review request at the path in the header. It contains: the Handoff and RFC; a summary of what was done; the files created; the decisions you took and why; every difference from this Handoff; the commands run with their results; the checks that failed, were skipped, or were not run; the known limitations; the open questions; and what you want the review to look at.
