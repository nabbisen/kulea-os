# Handoff H-001-04 — Graphical session, file transfer, and fault injection in the test rig

| Field | Value |
|---|---|
| Handoff | H-001-04 |
| RFC | [RFC 001](../../accepted/001-validation-environment-and-baseline-facts.md), step 2 of section 5.3, and sections 5.1, 5.2, and 7 |
| Validation task | VT-032, second part (`docs/src/project/backlog.md`, section 3.7) |
| Issued by | Architecture role, 2026-12-10 |
| For | Implementation and testing role |
| Depends on | H-001-01: the rig and the installation. H-001-03: the delivery of checked programs to a guest, the measurement over the serial port, and the resource guard. |
| Review request | `.git-exclude/review-requests/H-001-04-review-request.md`, once after part 1 and once after part 2 |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Show whether the rig can test a graphical desktop: a guest with an Xfce session from the official packages of OpenBSD 8.0, on a display of 1366 by 768 pixels, in which a test program of the session user operates another program through the accessibility interface (AT-SPI).

ADR-0019 makes the rig the place of all graphical acceptance tests. If AT-SPI does not work in this guest, those tests move to physical machines (ADR-0019, section 8). A negative result is therefore a valid and important result. Record it as carefully as a positive one.

The Handoff has two parts. Part 1 answers the question above. Part 2 adds the removal of power, the audio device, and the four variants of the virtual reference machine. Part 1 is reviewed before part 2 starts.

## 2. Background

Read before you start:

1. RFC 001, sections 5.1, 5.2, 5.3, 7, and 11 (risks 2 and 3).
2. `validation/vt-032/record.md`, sections 3, 5, 8, and 9. This Handoff takes up its limits 1 to 5 and its proposals C-1, C-3 to C-6, C-10, and C-11.
3. `validation/vt-027/record.md`, section 8, item 10, and section 9.2, item 3, and the files `session.py` and `guard.py` there.
4. `validation/vt-039/record.md`, section 6.4 (console scripts of `xenodm`, renderer names of `glxinfo`) and proposal C-19.
5. `docs/src/operations/ci.md` (KOS-OPS-02), section 2.4, and `docs/src/operations/hardware-qualification.md` (KOS-OPS-03), section 3.1.
6. ADR-0019, sections 6 and 8.

Facts that the architecture role checked on 2026-12-10, on the mirror of H-001-01:

| Fact | Value |
|---|---|
| Package directory of the release | `pub/OpenBSD/8.0/packages/amd64/`, with a signed checksum list `SHA256.sig` for the key `openbsd-80-pkg.pub` and an unsigned `index.txt` |
| Packages named there | `xfce-4.20.0p0`, `at-spi2-core-2.60.6`, `py3-atspi-2.58.2`, `python-3.14.7p0`, `mousepad-0.7.0` |

What these packages need, and how a session is set up for accessibility, was not examined. It is part of the work.

## 3. Requirements that apply

| Source | Requirement |
|---|---|
| RFC 001, section 5.3, step 2 | The content of this Handoff |
| RFC 001, section 5.2, rules 3 to 6 | Retrieval and verification of artifacts. Packages are verified in the guest by the tools of OpenBSD. The host does not unpack or trust them. |
| RFC 001, section 7 | Security rules of the work |
| ADR-0019, section 8, items 3 and 4 | The evidence that VT-032 owes |
| KOS-OPS-02, section 2.4 | The mechanisms of the rig and its rules 1 and 2 |
| KOS-OPS-03, section 3.1 | The device classes and the four variants |

## 4. Scope

### 4.1 Change scope

| Location | What is created or changed |
|---|---|
| `.git-exclude/work/phase1/` | Packages in the local copy, guests, runs. Not tracked by git. |
| `validation/vt-032/` | New procedure files. `30-guest.sh` and `rig.py` where this Handoff requires a change. |
| `validation/vt-032/record.md` | Extended by step 2. The content of step 1 stays. The state of the record says which steps are complete. |
| `validation/vt-032/evidence/` | New evidence files |
| `validation/README.md` | The entry of VT-032 |

### 4.2 Non-change scope

1. Nothing under `docs/` and `rfcs/`. What the work shows about a document is proposed in section 9 of the record.
2. `validation/vt-027/` and `validation/vt-039/` are used as they are. `guard.py` and `session.py` may be imported.
3. The stored evidence of step 1 is not regenerated and not changed.
4. The guests of the earlier tasks are not written to.

## 5. Required work

Each step is one command, run from the top directory of the repository.

### Design that is fixed

1. **Nothing with an effect is typed in full.** A program or a list of commands reaches the guest as a file, through the service of the rig or the second disk. The guest prints its SHA-256, the host compares, and only then it runs, as in VT-027. Typed text is limited to a sign-in and to one short line that starts such a file. A sign-in is confirmed by a signal of the guest, never assumed.
2. **What a guest sends back is untrusted data.** The host reads a result archive as data with `python3 -I`. It does not extract it with the names of its members. It accepts regular files only, with names from a fixed set of characters, below a stated size, and stores them under names that the host chooses.
3. **The host never unpacks a package** and never runs anything that came from one.
4. **The guest verifies its packages as a user system does.** No option of `pkg_add(1)` that weakens the signature check is used, and no trust setting of the guest is changed.
5. **The software under test is unmodified.** Content that exists only for the test enters the guest after the installation, as files of the test account or as stated system settings, and the record lists every such file and setting (KOS-OPS-02, section 2.4, rule 1).

### Decision of the architecture role: language of the test program

RFC 001, section 5.1, rule 7, allows `sh(1)`, `ksh(1)`, and the tools of the base system in a guest. No tool of the base system speaks AT-SPI, so step 2 of the same RFC cannot be met under that rule. For the test program of WP-5, and only for it, Python 3 with the package `py3-atspi` of the release is allowed in the guest. The record states this as a difference from the RFC. It sets no precedent for the product (ADR-0006).

## Part 1

### WP-1 Packages in the local copy

1. Retrieve `SHA256.sig` of the package directory and verify it with `openbsd-80-pkg.pub` from the extracted release sources.
2. A package enters the local copy only when its checksum agrees with the signed list. Offer the directory to the guest below `served/pub/OpenBSD/8.0/packages/amd64/`.
3. Do not guess the set of packages. Let `pkg_add(1)` in the guest decide what it needs: a package that the guest asks for and that the local copy lacks is retrieved, verified, and added, until an installation completes. The record states the final list with sizes and checksums, and the total size. If the total exceeds 4 GB, stop (section 12).
4. The guest names the local copy as in VT-027 (`/etc/installurl`). State what `pkg_add` printed about the verification of signatures.

### WP-2 Display of 1366 by 768 pixels

1. Find the guest definition with which the firmware passes a frame buffer of 1366 by 768 pixels to the kernel. State what was tried.
2. Evidence: the size that the kernel reports for `efifb(4)`, the size of a capture, and later the size that the X server reports.
3. The size becomes part of `30-guest.sh`. After the change, show once that the unattended installation of step 1 still completes, and run `65-reach.py` (C-11).
4. If the size cannot be reached, record the nearest sizes that can, continue with the nearest larger one, and report it (RFC 001, risk 2). The architecture role decides.

### WP-3 Graphical session

1. A new guest: the standard installation, then the packages of WP-1, then a sign-in of the test user through `xenodm(1)` into an Xfce session.
2. Set the session up from the documentation that the packages install in the guest (their readme files and manual pages). Quote what you followed. Do not use instructions from other places.
3. Record every change of the guest that the session and the accessibility interface needed.
4. Observe and record, in the session: the X server driver in use, the display size, the output of `glxinfo -B` if the program exists, the owner, group, and mode of the device nodes that `GiveConsole` names, and the groups of the session user (VT-039, proposal C-19). A node that does not exist is an observation too.
5. One capture of the desktop is evidence. Look at it before it is committed: it must show nothing of the host.

### WP-4 Transfer of files with a second disk

1. A second virtual disk carries files into the guest and results out of it. The host has no administrator rights, so it cannot mount a filesystem. Write an archive to the raw image and read it back from the raw image.
2. Into the guest: the host writes the archive, the guest reads it, prints the SHA-256 of each file, and the host compares.
3. Out of the guest: the guest writes an archive of result files and prints their SHA-256 on the serial port. The host reads the archive under design rule 2 and compares.
4. Show both directions with text and with one binary file. Show that the host rejects an archive with a member that breaks design rule 2. Build that archive on the host.
5. State which account in the guest can read and write the device, and how a file reaches the test user.

### WP-5 A test through AT-SPI

1. The test program runs as the session user inside the session. State how it is started.
2. It starts one program of the installed desktop, finds its window in the accessibility tree, and makes the program do something through AT-SPI alone: no key event and no pointer event of the rig.
3. The effect is confirmed by a second observation that does not come from AT-SPI, for example the content of a file that the program saved. A capture is added.
4. The test must be able to fail. Show it with a second test that looks for an element that does not exist: it ends with a failure status in a bounded time.
5. Run the test five times, each from the recorded disk state. Report every run. Five runs show no failure rate; say so.
6. Results leave the guest through WP-4.
7. If the accessibility tree is empty, or the action has no effect, stop after you have recorded what was tried and what the guest reported (RFC 001, risk 3). Do not look for a way around AT-SPI.

### WP-6 Signals of the guest and typed input

1. Replace "the display did not change for 12 seconds" where a signal of the guest can show the same thing: the end of the start, a completed sign-in, a session that is ready (VT-032, limit 5 and proposal C-6). Keep the old method where no signal exists, and say where.
2. `rig.py` gets what design rule 1 needs. Typed lines that remain are listed in the record.
3. Test the hypothesis of the VT-027 record: stop and continue the process group of a run, as the heat guard does, while a long line is typed, ten times, and compare what the guest received. Record the result either way.
4. Send pointer events once (`input-send-event`) and record what the session received (VT-032, limit 2).

### WP-7 Record of part 1

Extend `validation/vt-032/record.md` in the form of RFC 001, section 5.1. Then write the review request and wait for the review.

## Part 2

Starts after the review of part 1. If part 1 ended with a negative result for AT-SPI, the architecture role decides first what remains of part 2.

### WP-8 Removal of power at a chosen step

1. "A chosen step" is a signal of the guest, for example a line on the serial port that a running script prints between two writes.
2. Two ways: end of the QEMU process, and `system_reset`. After each, start the guest again and record what the start reported: the check of the filesystems, and the state of the file that was being written.
3. Three repetitions for each way, each from the recorded disk state.

### WP-9 Audio device

1. Select the audio device of the guest definition (VT-032, limit 1 and proposal C-1) among the devices that gave an `audio(4)` device in step 1.
2. Evidence that sound is played: the guest plays a tone of a stated frequency with the tools of the base system, QEMU writes the output of the device to a file, and the host finds that frequency in the file with Python's standard library.
3. For recording, state what could be shown and what could not.

### WP-10 The four variants

1. **Standard.** Fix processor count, memory, disk size, and processor model (C-3). State whether an installed package needed a processor feature that `qemu64` lacks.
2. **Minimum resources.** Memory and disk size become parameters of the guest definition. The minimums of the release are not measured yet. Show one installation with smaller values that you choose and state.
3. **Two disks.** A second target disk at installation. Record how the installer names the two disks.
4. **Unknown devices.** Find device models of QEMU that give each case of KOS-OPS-03, section 3.1: a wireless adapter without a driver, one more device without a driver on the PCI bus and one on the USB bus, and a network adapter whose firmware is missing. No device of the host is passed to a guest. Record what the kernel and `usbdevs` report for each. A case that QEMU cannot present is recorded as such.

### WP-11 Record of part 2

Extend the record, update the review request, and wait for the review.

## 6. Required evidence

| No. | Evidence |
|---|---|
| E-1 | The packages of the local copy: name, size, SHA-256, result of the host check, date; what `pkg_add` reported in the guest |
| E-2 | The guest definition for 1366 by 768, and the three sizes of WP-2 |
| E-3 | Every change of the guest for the session, with the quoted documentation |
| E-4 | The observations of WP-3, item 4, as text, and one capture of the desktop |
| E-5 | The transfer in both directions, and the rejected archive |
| E-6 | The test program, its five runs, the failing test, and the second observation of each run |
| E-7 | The signals that replace the unchanged display, the remaining typed lines, and the result of the pause test |
| E-8 | Part 2: the six power removals with the report of each restart |
| E-9 | Part 2: the audio device, the played tone, and the frequency that the host found |
| E-10 | Part 2: the definition of each variant and what the guest reported |

## 7. Document updates

`validation/README.md` and the files under `validation/vt-032/` only.

## 8. Acceptance criteria

Part 1:

1. The packages of the session were installed by `pkg_add` from the local copy with its signature check, and every package of the local copy agrees with the signed list.
2. The display size is 1366 by 768 in all three observations, or the record states the nearest size and why.
3. The test of WP-5 operated a program through AT-SPI in five of five runs with a confirmed effect, and the failing test failed; or the record shows what was tried and what the guest reported.
4. Files were transferred in both directions with agreeing checksums, and the bad archive was rejected.
5. The record lists every change of the guest and every typed line that remains.
6. A person with the record, the procedure files, and the work area can repeat every step with one command.
7. The committed files contain no file of OpenBSD, no package, and none of the private information of section 10.

Part 2:

8. Each power removal and each restart is recorded.
9. The audio device is selected on evidence of a played tone, or the record states why none could be shown.
10. Each of the four variants has a definition and an observation, or a recorded reason.

## 9. Prohibited shortcuts

1. Do not weaken the signature check of `pkg_add`, and do not install a package from another place than the local copy.
2. Do not replace AT-SPI with key events, pointer events, or a tool that drives the X server, and do not call the result an AT-SPI test.
3. Do not confirm an effect with the interface that caused it.
4. Do not set a session up from instructions outside the installed packages without saying so.
5. Do not give a guest a route beyond the service of the rig, and do not pass a device of the host to a guest.
6. Do not extract an archive from a guest on the host.
7. Do not repeat a run until it passes and report only the pass. Every run is reported.
8. Do not write an observation that was not made.

## 10. Security, privacy, and resource constraints

1. RFC 001, section 7, applies completely. No `sudo`, no host package, one guest at a time.
2. Before each commit, run `sh validation/vt-032/90-check.sh`. The repository is public.
3. **Nothing that describes the host is committed**: no processor name or count, no sensor or chip name, no temperature, no load figure, no remark on other use of the host. The record says that the resource rules were kept. The figures stay in the work area.
4. **Captures.** A capture of a graphical session can show more than text. Each committed capture is looked at first, and the record names who looked. Commit as few as the observations need.
5. **Resource rules.** Guest runs are heavy runs and run under `validation/vt-027/guard.py`. The rules are those of the project owner. They are not relaxed. If a rule blocks the work, write a question.
6. The passwords of the guest are those of the committed response file. No other secret enters a guest. The test user has no rights beyond those the installation gave it, unless the record states the change and the reason.

## 11. Known risks

| Risk | What to do |
|---|---|
| The firmware offers no frame buffer of 1366 by 768. | WP-2, item 4. |
| The accessibility tree is empty on the unaccelerated display, or the session bus of AT-SPI does not start. | WP-5, item 7. This is the main question of the task. |
| The package set is large. | WP-1, item 3. |
| A package needs a processor feature that `qemu64` lacks. | Record the message. Changing the processor model is a change of the guest definition: ask first (section 12). |
| The heat guard pauses a run while the rig types. | Design rule 1 and WP-6, item 3. |
| A capture shows something that must not be published. | Section 10, item 4. |

## 12. Questions and stop conditions

Stop and write a question when:

1. a verification fails;
2. the packages exceed 4 GB;
3. AT-SPI does not work (after the record of WP-5, item 7);
4. the work would need a change of the processor model, a route for a guest beyond the service of the rig, a host package, or something that section 9 forbids;
5. a resource rule blocks the work;
6. an instruction of this Handoff contradicts RFC 001 or a document.

Write the question at the top of the review request, `.git-exclude/review-requests/H-001-04-review-request.md`, with: what you were doing, what you found, the options you see, and what you need. The answer is a numbered section of `.git-exclude/reviewed/H-001-04-review.md`. Continue only with work that does not depend on the answer.

## 13. Commit, review, and push

1. Commit only files under `validation/`, one commit for each completed work package where that is practical, with messages of the form `validation: VT-032 <what>`.
2. Before each commit, run the check of section 10, item 2, and confirm with `git status` that no file outside `validation/` is staged.
3. **Do not push.** The architecture role reviews the local commits and pushes after it has accepted them. If a review removes something from a commit, the architecture role decides how the local history is changed before the push.
4. After each part, write or update the review request at the path in the header. It contains: the Handoff and RFC; a summary of what was done; the files created or changed; the decisions you took and why; every difference from this Handoff; the commands run with their results; the checks that failed, were skipped, or were not run; the known limitations; the open questions; and what you want the review to look at.
5. The review is answered in `.git-exclude/reviewed/H-001-04-review.md`.
