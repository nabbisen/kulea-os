# RFC 003 — Desktop profile, session, toolkit, and privilege

**Status.** Implemented
**Tracks.** The second group of Phase 1 (KOS-PMG-04, section 4.2): validation tasks VT-015, VT-013, VT-014, VT-017, and VT-012. The item that VT-032 left open: ADR-0019, section 8, item 2 (`vmd(8)`), in its functional part. Related decisions: ADR-0009 (Accepted); ADR-0006, ADR-0007, ADR-0008, ADR-0011, ADR-0016, ADR-0019, ADR-0024, ADR-0025, ADR-0028, ADR-0030, and ADR-0031 (Proposed).
**Touches.** New directories under `validation/`, one for each task, and an addition to the record of VT-032. After the review of the records: the documents of section 14.

## 1. Summary

This RFC carries out the second group of Phase 1. It answers, on OpenBSD 8.0 in the test rig, the questions on which the decisions about the desktop depend: whether the Xfce profile operates as the documents describe, whether the session is locked on resume, which resource limits the applications need, whether a GTK 4 program written in Rust meets the requirements for accessibility, input, and confinement, and whether the Privileged Helper can be built as designed.

It also tries `vmd(8)` on the build host of VT-032, inside the rig, to replace a statement that rests on sources alone.

No product component is developed. The result is evidence.

## 2. Motivation

The decisions on the desktop at gate G1 wait for these tasks: the toolkit, the privilege model, the display manager, audio and capture, the accessibility baseline, the account model, and the handling of removable media, which depends on the session variant that VT-013 examines. ADR-0009, which is Accepted, names results of VT-013 and VT-015 that reopen it. The documents describe the session, the helper, and the toolkit from sources and manual pages; none of it has been run.

The rig of VT-032 can install a guest, run an Xfce session in it, and operate a program through the accessibility interface. That is the base for this group.

The record of VT-032 states that a `vmd(8)` guest is not shown to be adequate as a build host (O-68). On 2026-12-12 the architecture role found, with one start of a guest outside the rig, that `vmm(4)` attaches with a mode in a guest of this host when the virtualization extension and the paging feature that `vmm(4)` needs are passed to it. So the functional part of the question can be answered now.

## 3. Goals and non-goals

**Goals**

1. For each of the five tasks, a record in which every item of its exit evidence (KOS-PMG-04, section 3) and every requirement that an ADR places on the task has exactly one result (section 5.2).
2. A statement, for every item that the virtual machine cannot present, of what is missing and which later task or resource answers it.
3. The functional part of the statement on `vmd(8)`: whether a guest of `vmd(8)` on OpenBSD 8.0 is installed, started, stopped, and reached by a program, and whether it builds the test port of VT-032 under the rules of the build host.

**Non-goals**

1. No kulea OS component, package, or configuration is produced. The configuration and the two programs that the tasks write are prototypes (section 5.3).
2. No decision is taken. The records are input for the validation report (BL-010) and for the decisions at gate G1 (BL-011).
3. No reference machine is selected or qualified (VT-034).
4. Build times of a `vmd(8)` guest. A guest inside a guest does not give the times of a build host (RFC 001, section 11, risk 4).
5. Audible speech of the screen reader and the reading of the desktop and the browser (VT-018), and the niri profile (VT-016).

## 4. Scope

### 4.1 What is produced

1. `validation/vt-015/`, `vt-013/`, `vt-014/`, `vt-017/`, and `vt-012/`, each with its record, procedure files, and evidence, in the form of RFC 001, section 5.1.
2. An addition to the record of VT-032 for `vmd(8)`, as a new section, with its procedure files and evidence in `validation/vt-032/`.
3. The entries of `validation/README.md`.

### 4.2 What must not change

1. No file of `docs/src` is changed by the person who carries out a task. The record proposes corrections, and the architecture role makes them.
2. No OpenBSD artifact is modified.
3. The published evidence of VT-027, VT-032, VT-039, and VT-044 stays reproducible. Their procedure files are imported, not copied. A change to a file of the rig is made only where a Handoff names it, and the checks of the earlier records are run again after it.
4. The rule of the rig that a guest does not receive the virtualization extension holds for every guest but the one of section 5.8.

### 4.3 Resources

The host and the work area of RFC 001. The packages of the default browser, the office suite, the media player, the screen reader, the input methods, and the Rust toolchain are added to the local copy.

**Not required, and a decision of the project owner:** a physical computer on which OpenBSD 8.0 may be installed. It would answer the items of section 5.4 before VT-034, and it would give the build times of `vmd(8)`. Without it these items stay open, and the records say so. If one is provided, its use is planned by an amendment of this RFC, because the rules of section 7 are written for guests.

## 5. Design

Sections 5.1 and 5.2 of RFC 001 apply: the form of a record, the work area, and the verified local copy. The supplement of BL-012 applies to every run.

### 5.1 The tasks and their order

| Handoff | Task | Guest | Depends on |
|---|---|---|---|
| H-003-01 | `vmd(8)`, functional part (addition to VT-032) | The build host of VT-032, with the variant of section 5.8 | Acceptance of this RFC |
| H-003-02 | VT-015 Xfce profile integration | The session guest of VT-032 | Acceptance of this RFC |
| H-003-03 | VT-013 power actions and lock before suspend, in both variants of the session (KOS-ARC-04, section 5.1) | The guest of VT-015 | H-003-02 |
| H-003-04 | VT-014 login class and resource limits | The guest of VT-015 | H-003-02 |
| H-003-05 | VT-017 GUI toolkit prototype | The guest of VT-015, and the build host | H-003-02 |
| H-003-06 | VT-012 Privileged Helper prototype | The guest of VT-015, and the build host | H-003-02, H-003-05 |

The Handoffs are carried out one after another, because one heavy run at a time is allowed on the host. A Handoff is issued when the one before it is reviewed.

ADR-0008, section 8, item 6, asks VT-013 for suspend and hibernation requested through the helper. The helper exists only after H-003-06. That item is answered there, as an addition to the record of VT-013.

### 5.2 One result for every item

Each record has a coverage table. It has one row for every item of the exit evidence of the task and for every numbered requirement that an ADR places on the task. The Handoff lists the rows; the person who carries out the task does not choose them.

| Result | Meaning |
|---|---|
| Shown | Observed in the rig, with the evidence |
| Shown not to hold | Observed, and the documents say otherwise |
| Not observable in the rig | The virtual machine cannot present what the item needs. The row names what is missing (section 5.4) |
| Not determined | Tried and without a result, with what was tried |

No item is left out, and no row is empty. A record is "Confirmed" only when every row is "Shown".

### 5.3 Prototypes

Three things are written for the tasks, each from the specification and only as far as its task needs:

1. **The profile configuration** (VT-015): the configuration directory of `xenodm(1)`, the session script, the defaults of the profile, and the login class, as KOS-ARC-04 and KOS-ARC-08 specify them.
2. **A GTK 4 program** (VT-017), written in Rust with gtk4-rs.
3. **A two-process daemon** (VT-012), as ADR-0008 and KOS-SEC-03 describe the Privileged Helper, written in Rust, the language that KOS-ARC-03 assigns to the component.

Rules:

1. Rule 6 of RFC 001, section 5.1, applies. The files are kept with the record so that an observation can be repeated. Nothing of them is built into, shipped with, or used as the start of a product component.
2. Where the specification leaves a choice open, the record states the choice that was made and why. Where the specification cannot be carried out as written, that is a finding, and the work on that item stops until the architecture role answers.
3. A prototype shows the mechanism in question and nothing more. It has no feature that no row of the coverage table needs.
4. The prototypes are built through the ports infrastructure on the build host, under the rules that VT-032 established, with the network blocked.

### 5.4 What the virtual machine cannot present

The following are known before the work, from the record of VT-032 and from the device list of QEMU. The Handoffs mark the rows that depend on them.

| Missing | Rows that depend on it |
|---|---|
| A lid, a battery, and a power button of a laptop | Suspend by the lid, the action at the critical battery level (VT-013) |
| A display with a backlight | Brightness control (VT-015) |
| A camera | Camera capture in the browser, and the access of a second account to the camera (VT-015) |
| An internal audio device that operates (`azalia(4)` finds no codec) | The volume keys with the internal device selected (VT-015). The USB audio device of the rig is used for the other rows |
| A Tier 1 reference machine | The sign-in screen and the session on such a machine (ADR-0011, section 8, item 1) |

Whether a guest of the rig suspends and resumes at all is not known. H-003-03 determines it first. If it does not, every suspend path of VT-013 is "not observable in the rig", and the task reports this before any other work on it.

An item of this section is not replaced by an argument from sources. It stays open for VT-034, or for a computer of section 4.3.

### 5.5 Inputs

1. Packages come from the package directory of OpenBSD 8.0 in the local copy and are verified in the guest by `pkg_add(1)` (RFC 001, section 5.2, rule 6).
2. **Crates.** A Rust program needs crates, which are not files of OpenBSD. A crate is used only when its archive has the checksum that a `distinfo` file of the release ports tree records. The ports tree is verified against the signed checksum list, so the trust in a crate rests on the base key of OpenBSD 8.0 like every other input. The archive is retrieved by the host, checked against that checksum, and served to the guest by the service of the rig. The guest checks it again through the ports infrastructure.
3. Eight ports of the release ports tree record the crate `gtk4`, in the versions 0.10.3, 0.11.3, and 0.11.4, each with the crates that it needs (searched on 2026-12-12; `x11/gnome/snapshot` is one of them). The crates of one port fit together, so a prototype takes its crates from the list of one port where it can.
4. A crate, or a version of a crate, that no `distinfo` file of the release records is not retrieved. The need is reported. Its retrieval from the registry would be a new source of trust and is a decision of the project owner.
5. The browser in a guest has no network. Pages, sound, and video for a test are files that the task makes and that the service of the rig or the transfer disk delivers.

### 5.6 The reference workload

VT-014 measures "under the reference workload". VT-004 and KOS-ARC-05 use the same term. No document defines it.

The Handoff H-003-04 defines a workload for the task: the programs that run, the documents and pages they have open, and the duration. The record states it completely. After the review the architecture role proposes the definition for the documents (section 14), and VT-004 uses the same one.

### 5.7 Measurements

1. A measured value is stated with the number of runs and the range. A single run shows no rate and no typical value, and the record says so.
2. Memory and processor use are read with the tools of the base system in the guest, from a recorded disk state.
3. Values that describe the host are not recorded (section 7, item 6).

### 5.8 `vmd(8)` in a guest

1. The guest definition of the rig gets one variant that passes the virtualization extension of the host, with its paging feature, to the guest. The processor stays a model that QEMU defines. No other guest uses the variant.
2. In that guest, the build host of VT-032 is started, `vmd(8)` is enabled, and an inner guest with OpenBSD 8.0 is installed from the local copy.
3. The rows of the addition are the needs of the table of O-68 in the record of VT-032, each observed in place of read, and one more: the inner guest builds the test port of VT-032 under the separate accounts with the network blocked.
4. The inner guest reaches only the outer guest. The outer guest reaches only the service of the rig, as before.
5. The statement of the record on `vmd(8)` is rewritten from the observations. It stays without build times, and it says so.

## 6. Compatibility and migration

Not applicable. No product and no installation exists.

## 7. Security

Section 7 of RFC 001 applies completely: no administrator rights on the host, isolated guests, verified inputs, no secret in a guest, nothing private published. Section 7 of RFC 002 applies to keys and password files of a guest. In addition:

1. **A program of a task runs in a guest only.** The helper prototype runs as root. It is never built for the host and never started on it.
2. **No device of the host is given to a guest.** No camera, microphone, USB device, or disk of the host is attached. A guest has the devices that QEMU emulates. Sound that a guest records comes from a file.
3. **Accounts and passwords of a guest are test data.** The record states them. No account name or password of a person is used.
4. **Crates are inputs under section 5.5.** Nothing is retrieved from the registry of Rust.
5. **A guest inside a guest is isolated like a guest** (section 5.8, item 4).
6. **The processor of the host stays unpublished.** The variant of section 5.8 passes a feature of the host processor to a guest, and the name of that feature shows the maker of the processor. The procedure files select the feature from what the host offers without naming it, and the evidence that leaves the work area does not contain the name of the mode that `vmm(4)` reports, nor any other value that depends on the host processor. The record states that the value is withheld. The publication check of the rig searches for these names before every commit.

The threat model of the product does not change. The tasks test three of its controls: the lock on resume, the confinement of a graphical program, and the boundary of the helper.

## 8. Operation

No effect. The work area stays temporary.

## 9. Verification

The evidence is the records. The architecture role reviews each one against its coverage table, with checks of its own: values recomputed from the evidence, at least one observation repeated from the recorded disk state, and for the two programs a reading of the source against the promises and paths that the record states.

## 10. Alternatives

| Alternative | Why not |
|---|---|
| Wait for a reference machine before the tasks of the session. | Most rows need no hardware. The rows that need it are few and known (section 5.4), and the decisions at G1 need the others. |
| Answer the rows of section 5.4 from sources and manual pages. | That is what the documents already do. The task exists to replace it by an observation. |
| Retrieve crates from the registry, with the checksums of a lock file. | A lock file that the task itself writes verifies nothing. The registry would be trusted without a key of the project or of OpenBSD. |
| Write the prototypes in C or in a shell script. | The tasks ask whether the chosen language and toolkit meet the requirements. Another language answers another question. |
| Leave `vmd(8)` until a physical OpenBSD host exists. | The functional part can be answered now. Only the times need the host. |
| One RFC for each task. | The tasks share the guest, the prototypes, and the rules. One RFC with six Handoffs keeps them in one place. |

## 11. Risks and open questions

| No. | Risk or question | Effect | Handling |
|---|---|---|---|
| 1 | A guest of the rig may not suspend or resume. | Most of VT-013 is "not observable in the rig", and ADR-0009 keeps an open condition | Determined first in H-003-03 and reported at once. The rows wait for VT-034 or for a computer of section 4.3. |
| 2 | A prototype may need a crate that no `distinfo` file of the release records. The crates of gtk4-rs are recorded (section 5.5, item 3); those of the helper prototype have not been looked for. | The prototype cannot be built under section 5.5 | The crate list is settled and reported before any build. The project owner decides on the registry as a source. |
| 3 | The rows of section 5.4 stay open at gate G1. | Decisions on ADR-0011 and ADR-0016 with a recorded condition, or later | Stated in each record and in BL-010. The project owner decides at the gate. |
| 4 | A guest inside a guest may not start, or may be too slow for a build. | The statement on `vmd(8)` stays provisional | The record states what was tried. |
| 5 | The builds of the Rust programs and of the browser workload are heavy for the host. | Long runs with pauses of the heat guard | The resource rules are not relaxed. The architecture role reports the duration after each Handoff. |
| 6 | The specification may leave more open than a prototype can fill. | Findings in place of observations | Section 5.3, rule 2. Each finding is a proposed consequence. |
| 7 | The accessibility interface may present a GTK 4 program differently from the editor that VT-032 operated. | The test method of VT-017 changes | Recorded in H-003-05. |
| 8 | The amount of work is not estimated. | No date for the end of the group | The architecture role reports after each Handoff. |

## 12. Acceptance criteria

1. The five records exist in the form of RFC 001, section 5.1, each with the state Complete, and the record of VT-032 has the addition of section 5.8.
2. Every coverage table has a result in every row, and every row that is not "Shown" names what is missing or what was tried.
3. Every proposed consequence of the records is decided: the document is corrected, or the reason for no change is recorded.
4. The evidence of VT-027, VT-032, VT-039, and VT-044 is unchanged when their own checks are run again.
5. The committed files contain no private information of the host, no OpenBSD artifact, no crate, and nothing that section 7 excludes.

## 13. Work breakdown

The Handoffs of section 5.1, in `handoffs/003-desktop-session-toolkit-and-privilege/`. After the review of each record, the architecture role updates the documents of section 14. When the criteria of section 12 are met, it moves the RFC to `done/`.

## 14. Effect on documents and releases

| Document | Change |
|---|---|
| ADR-0007, ADR-0008, ADR-0009, ADR-0011, ADR-0016, ADR-0019, ADR-0024, ADR-0028 | The results that their section 8 asks of these tasks. In an Accepted ADR, in the header (KOS-PMG-02, section 2) |
| KOS-ARC-04, KOS-ARC-08, KOS-SEC-03 | Statements on the session, the defaults, and the helper that an observation confirms or contradicts |
| KOS-OPS-01, section 4.2 | The statement on `vmd(8)` |
| The documents that use "reference workload" | Its definition (section 5.6) |
| `rfcs/README.md` | The state of this RFC |

A change to an Approved document is shown to the project owner before it is made. No release is affected.

## History

| Date | Change |
|---|---|
| 2026-12-12 | Proposed. |
| 2026-12-12 | Accepted by the project owner. Moved to `accepted/`. Sections 2 and 5.8: wording of the paging feature that `vmm(4)` needs. |
| 2026-12-23 | Implemented. The records of VT-015, VT-013, VT-014, VT-017, and VT-012 and the addition to the record of VT-032 are complete and reviewed, and their consequences are decided with the versions 0.7.0, 0.8.0, 0.10.0, 0.12.0, 0.13.0, and 0.14.0 of the project (section 12). Of the record of VT-017, the way of one row is withheld by a decision of the project owner (its section 4.15) and is published later. Moved to `done/`. |
