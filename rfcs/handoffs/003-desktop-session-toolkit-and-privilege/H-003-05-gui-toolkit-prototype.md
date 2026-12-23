# Handoff H-003-05 — GUI toolkit prototype (VT-017)

| Field | Value |
|---|---|
| Handoff | H-003-05 |
| RFC | [RFC 003](../../accepted/003-desktop-session-toolkit-and-privilege.md), sections 5.2, 5.3, 5.5, 5.7, and 7; of [RFC 001](../../done/001-validation-environment-and-baseline-facts.md) the sections 5.1, 5.2, and 7 |
| Validation task | VT-017 ([KOS-PMG-04](../../../docs/src/project/backlog.md), section 3.4) |
| Issued by | Architecture role, 2026-12-21 |
| For | Implementation and testing role |
| Depends on | H-003-02: the guest with the default service set (`vt015-d`) and the procedure files of VT-015. H-001-05: the build host (`vt032-build`) and its procedure files |
| Review request | `.git-exclude/review-requests/H-003-05-review-request.md` |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Build a small GTK 4 program in Rust on OpenBSD 8.0 without a network, run it in the Xfce session of the profile, and record what ADR-0007, section 8, asks for: the accessibility tree, the screen reader, the input methods, the confinement with `pledge(2)` and `unveil(2)`, the display without acceleration, the settings of the desktop, the memory, and the automated test. The record is the evidence with which gate G1 decides the toolkit.

## 2. Background

1. ADR-0007 recommends GTK 4 through the gtk4-rs bindings and is Proposed. Its items 2, 3, and 4 (screen reader, input method, confinement) are each necessary: a failure of one that configuration does not resolve leads to another toolkit.
2. VT-032 operated the editor `mousepad`, a GTK 3 program, through AT-SPI. GTK 4 holds its own implementation of that interface. Whether a GTK 4 program is presented in the same way is not known (RFC 003, section 11, risk 7).
3. KOS-SEC-05, section 2.3, plans three levels of tests for a graphical program. Rule 6 says that the means of level 2, the widget tree examined without a screen, was not examined, and that VT-017 records it.
4. Facts that I checked on 2026-12-21. Verify each before you rely on it.
   - Eight ports of the release tree record the crate `gtk4` in a `distinfo` file, in the versions 0.9.5 to 0.11.4. `multimedia/pipewire/helvum` has the shortest list (108 crates, `gtk4` 0.11.3).
   - No port with `gtk4` records the crates `pledge` and `unveil`. Five other ports record `pledge` 0.4.2 and `unveil` 0.3.2 (among them `net/wstunnel` and `security/pizauth`).
   - The archives of the crates are in the directory `distfiles/cargo/` of `https://ftp.openbsd.org/pub/OpenBSD/`, which is on the mirror list of OpenBSD and is the first server that `infrastructure/db/network.conf` of the release tree names. The server of the rig's local copy (`cdn.openbsd.org`) does not hold that directory. Two archives had the size that their `distinfo` records.
   - The checksums of a `distinfo` file are SHA-256 values in base64.
   - The ports tree has Rust 1.98.1. The local copy holds `gtk+4`, `at-spi2-core`, and `py3-atspi`, and does not yet hold the Rust toolchain, the screen reader, or an input method.
5. Audible speech, the reading of the desktop and the browser, and the choice of an input method and an engine are not subjects of this task (VT-018, VT-019).

## 3. Requirements that apply

- RFC 003, section 5.2 (one result for every row), 5.3 (prototypes), 5.5 (inputs, crates), 5.7 (measurements), and 7.
- ADR-0007, sections 6 and 8, items 1 to 8; ADR-0024 and ADR-0025 for the services of the rows A and I; KOS-SEC-05, sections 2.3 and 2.4; KOS-ARC-03, section 9; NFR-SEC-006, NFR-SEC-015, AX-002, AX-003, AX-004, AX-011, LN-005, HW-015.
- The rules of the build host that VT-032 established (record of VT-032).
- The corrections that VT-032 drew for tests through AT-SPI: every call is bounded, a timeout is a failure, and a value that was read is confirmed by a second means.

## 4. Scope

### 4.1 Change scope

1. The new directory `validation/vt-017/`: the record, the source of the prototype, its port directory, the procedure files, the tests, and the evidence.
2. One row for VT-017 in `validation/README.md`.

### 4.2 Non-change scope

No file under `docs/`. No file of another validation task: the procedure files of the rig, of VT-015, and of the build host are imported. No recorded state of an earlier task is written to. No archive of a crate and no build directory is committed.

## 5. Required work

### Design that is fixed

1. **One program, `vt017-proto`**, written in Rust with the crate `gtk4`. It does not use libadwaita: ADR-0007 decides on GTK 4, and a further library is a further decision. It runs on X11.
2. **Two parts.** A module `core` holds the state and every decision of the program and names no type of the toolkit. A module `ui` builds the window from that state. Both forbid `unsafe` code.
3. **The window** has exactly these controls, each with a label: one single-line text field; a button "Save"; a button "Clear", which asks in a dialog of the toolkit before it clears the field; one check box; one drop-down list with three entries; one status line. It has no menu, no file chooser, no settings, and no second window besides the dialog.
4. **"Save"** writes the text of the field, in UTF-8, to one file in the data directory of the program below the home directory. The status line then reports the result. The file is the second means by which a test confirms the text.
5. **The status message** is given in two ways, each with its own trigger, so that the rows A-3 and A-4 can tell them apart: by the announce call of the accessibility interface of GTK 4, and by a label with the role of a status whose text changes.
6. **Confinement.** After its initialization the program calls `unveil(2)` and then `pledge(2)`, through the crates `unveil` and `pledge`. The sets are found by trial, from the smallest set upward. Every addition is recorded with the operation that failed without it. For the trials the sets may be given at the start of the program. The results of all rows are those of the final package, in which the sets are fixed in the source.
7. **Probes.** With an argument the program performs one operation that its sets must refuse, after the same two calls: read a file outside its paths, write a file outside them, start another program, open a network connection. Row S-5 uses them. The program has no other argument that changes what it does.
8. **Interface text is English** and is fixed in the source. Message catalogs are not part of this task.
9. **Tests through AT-SPI** are written in Python with the package `py3-atspi`, as in VT-032, under the rules of KOS-SEC-05, section 2.4.
10. **The transcript of the screen reader** is the text that Orca hands to the speech service, taken from a log of Orca or of the speech service. State which. No row needs sound.
11. **The rows are those of WP-3.** Do not add a row, and do not leave one out.

### WP-1 Inputs

1. **The crate list.** Settle the list of crates before any build: each crate with its version and the `distinfo` file that records it. Take the crates of `gtk4` from the list of one port. `pledge` and `unveil` come from another list; show that the two lists agree on every crate that both name, or state the difference. A crate, or a version, that no `distinfo` file records is not retrieved: stop and report (section 12).
2. **The archives.** The host retrieves each archive from the directory of section 2, item 4, under the rules of RFC 001, section 5.2, item 3, and checks it against the checksum of the `distinfo` file. An archive that fails is not used. Nothing is retrieved from the registry of Rust. The service of the rig offers the archives to the build host, and the ports infrastructure checks them again.
3. **The packages.** Add to the local copy, by the procedure of the rig: the Rust toolchain; Orca with the speech service; IBus and fcitx5, each with its module for GTK 4 where the tree has one and with the engine `anthy`; and their dependencies. State the list with sizes.

### WP-2 The guests

1. **The build host `vt017-b`**: a new image on the base of `vt032-build`, with the toolchain and the packages that the build needs. If its disk is too small, use the second disk of the rig and state it; do not change a file of the rig.
2. **The session guest `vt017-g`**: a new image on the base of `vt015-d`, with the packages of WP-1 and the package of the prototype. The package is carried by the transfer disk of the rig. It is not signed, and the record says so.
3. Record the disk state of each. Every row runs from a recorded state, on a snapshot.

### WP-3 The rows

**The build** (on `vt017-b`)

| Row | What is shown | Asked by |
|---|---|---|
| B-1 | The crate list of WP-1, complete, and every archive verified on the host and in the guest | ADR-0007 §8.1; RFC 003 §5.5 |
| B-2 | The package of the prototype is built through the module `devel/cargo`, under the separate accounts and with the network blocked as in VT-032. The record states the versions of the compiler, of GTK, and of the binding crates, the time of the build in the clock of the rig, and the attempts to reach a network that the packet filter counted | ADR-0007 §8.1 |
| B-3 | The code of the prototype holds no `unsafe`: the build refuses a line of `unsafe` code that a trial adds | NFR-SEC-015 |
| B-4 | Level 1: the tests of the module `core` run through the test target of the port, with no X server | KOS-SEC-05 §2.3; ADR-0007 §6.3 |
| B-5 | Level 2: a means by which the widget tree of the program is built and examined without a real screen on the release. The record names the means, and for each property of level 2 (name and role of a control, text that is cut off, overlap, the size of a target, contrast) whether the means can read it | KOS-SEC-05 §2.3, rule 6 |

**The program in the session** (on `vt017-g`, in the Xfce session of the profile, account `tester`)

| Row | What is shown | Asked by |
|---|---|---|
| R-1 | The program starts and is operated on the display without acceleration, with the renderer that GTK selects and with the Cairo renderer. The record names the renderer in use, the time from the start to the window, and the processor time that the program uses in ten minutes at rest | ADR-0007 §8.5; HW-015 |
| A-1 | The accessibility tree as AT-SPI presents it: every control with its role, name, states, and interfaces. Every control that a user operates has a role and a name. The dialog and the open list are in the tree while they are shown | ADR-0007 §8.2; AX-002 |
| A-2 | With Orca running, the focus is moved through every control by the keyboard, and the transcript holds what Orca says for each | ADR-0007 §8.2 |
| A-3 | The status message that is given by the announce call is in the transcript, with the focus unmoved | ADR-0007 §8.2 |
| A-4 | The status message that is given by the label with the role of a status is in the transcript, with the focus unmoved | ADR-0007 §8.2 |
| T-1 | A test that acts only through AT-SPI operates every control, asserts after each step, and confirms the saved text by the file. Five runs, each from the recorded state | ADR-0007 §8.8; KOS-SEC-05 §2.4 |
| S-1 | The promises and the paths with which the program runs, with each renderer of R-1; the place of the two calls in the program, and the earliest place at which it still works; every operation that failed in the trials | ADR-0007 §8.4; NFR-SEC-006 |
| S-2 | The same with Orca reading the program: what the sets need more | ADR-0007 §8.4 |
| S-3 | The same with IBus in use: what the sets need more | ADR-0007 §8.4 |
| S-4 | The same with fcitx5 in use: what the sets need more | ADR-0007 §8.4 |
| S-5 | Each probe of the fixed design is refused. The record states how each refusal appears: the error that the program receives or the signal that ends it, and what the system logs | NFR-SEC-006 |
| I-1 | With IBus and its engine, Japanese text is entered into the text field with the keyboard of the rig: text in hiragana, and text converted to kanji. The record states the environment, the module of GTK that carried the input, and the text that arrived, read through AT-SPI and from the saved file | ADR-0007 §8.3; LN-005 |
| I-2 | The same with fcitx5 and its engine | ADR-0007 §8.3; LN-005 |
| V-1 | A larger text size, set through the settings of the Xfce profile, before the start and while the program runs: what the program shows | ADR-0007 §8.6; AX-003 |
| V-2 | The same for a high contrast theme | ADR-0007 §8.6; AX-004 |
| V-3 | The same for animations switched off | ADR-0007 §8.6; AX-011 |
| M-1 | The resident memory of the program, with each renderer of R-1, and the memory of the session with and without the program. Three runs each, with the range | ADR-0007 §8.7 |

The final sets of S-1 to S-4 are stated as one table: each promise and each path, with the row that needs it.

### WP-4 The record

`validation/vt-017/record.md`, in the form of RFC 001, section 5.1, with the coverage table of WP-3. Where the specification left a choice open, the record states the choice and why (RFC 003, section 5.3, rule 2). The section of limits states what the rows cannot show: a program with one window and a few controls is not a component of the product. The proposed consequences name the statement of a document and the correction.

## 6. Required evidence

| Evidence | Content |
|---|---|
| The prototype | Its source, the lock file of the crates, and its port directory |
| The crate list | Name, version, size, checksum, and the `distinfo` file of each crate |
| For each row | The commands or the test program with their output |
| The tree of A-1 | As a text file |
| The transcripts of A-2 to A-4 | As text files |
| The trials of S-1 to S-4 | One line for each trial: the sets, the operation, the result |
| Captures | Only where a person has to judge: R-1, V-1 to V-3, and the candidate window of I-1 and I-2 |
| The record | Coverage table, observations, choices, differences, limits, proposed consequences |

## 7. Document updates

None by this Handoff. The architecture role decides the proposed consequences and changes the documents.

## 8. Acceptance criteria

1. Every row of WP-3 has one result of RFC 003, section 5.2, and each that is not "Shown" names what is missing or what was tried.
2. Another person can build the package again from the record, the committed files, and the local copy.
3. Every crate of the build is in the list of B-1, and the list names no crate that the build does not use.
4. The rows of the session ran with the final package. A row that ran with an earlier build is run again.
5. `sh validation/vt-032/90-check.sh` passes; the evidence of VT-032 and `sh validation/vt-044/98-evidence.sh` give the results that they gave before; the recorded states of earlier tasks are unchanged.

## 9. Prohibited shortcuts

1. Do not retrieve a crate from the registry of Rust or from any server that section 2 does not name. Do not let the build reach a network.
2. Do not widen the sets to make a row pass without recording the operation that needed it. A promise or a path that seems too wide for a graphical program is a finding; record it and go on.
3. Do not switch the accessibility interface, the screen reader, or an input method to a mode of test that a user would not have.
4. Do not replace an action through AT-SPI by key input or by the pointer in T-1.
5. Do not add a feature to the program that no row needs (RFC 003, section 5.3, rule 3).
6. Do not build or run the prototype on the host.

## 10. Security, privacy, and resource constraints

1. `sh validation/vt-032/90-check.sh` before each commit. Output of the kernel, of the compiler, or of the graphics library that describes a processor is not copied.
2. No number of processors or threads of the host is written in a file. A number of parallel jobs is a fixed number, and its comment does not relate it to the host. The compiler is not told to build for the processor it runs on.
3. No program of the host outside rule 7 of RFC 001, section 5.1. Ask before you use one.
4. Every run of a guest goes through the heat guard, at the lowest priority. The resource rules are not relaxed. One guest at a time. The build of the crates is heavy: expect pauses.
5. Every wait has an end, stated in the procedure before the run. A run that passes it is stopped and recorded; it is repeated once at most, and only for a cause of the rig. A guest that stops answering is stopped at once and reported.
6. Figures of the host stay in the work area.
7. Accounts and passwords of the guest are test data and are stated in the record. No hash of a password is committed.
8. **The work can be stopped within two hours** (project owner, 2026-12-16). A stopping point at least every two hours: what is done is in the work area or committed, and a short note at the top of the review request says where the work stands. The state of a series of runs is kept in the work area, not under `/tmp`, and one command starts the series again and skips the runs that have a result. No single wait is longer than two hours. A run that a reboot of the host cuts off is deleted and run again; that is not a repeat.

## 11. Known risks

1. **The build may take longer than two hours** in a guest that the guard pauses. Measure a first build before you plan the others. If one build cannot end within two hours, stop and report; do not split it by a means that the ports infrastructure does not have.
2. **The two crate lists may not fit together.** WP-1, item 1, shows it before any build.
3. **GTK 4 may need a promise for its renderer** that a confined program should not hold. R-1 has two renderers for this reason, and S-1 states the sets for each.
4. **The announce call may need a newer GTK or a feature of the crate** than the list of the port gives. Then A-3 is "Not determined", with what was tried, and A-4 stands alone.
5. **An input method may reach the program by more than one way** (a module of GTK, or the protocol of the X server). The rows I state which one carried the input; they do not select one.
6. **Orca may read nothing without a running speech service.** The speech service may run without a sound device that operates; the transcript is what the row needs.
7. **The readings of memory are those of a first start**, because every run starts from the recorded state. The record says so.

## 12. Questions and stop conditions

Stop and write a question when:

1. the build needs a crate, or a version of a crate, that no `distinfo` file of the release records;
2. the screen reader, an input method, or the confinement (the rows A-2, I-1, I-2, S-1) fails in a way that configuration does not resolve: report it at once, because ADR-0007 then asks for another toolkit, and that is not decided in this Handoff;
3. a row needs a change of a file of the rig, a package that the mirror does not hold, or anything of the host;
4. one build cannot end within two hours;
5. a guest stops answering;
6. an instruction of this Handoff contradicts RFC 003, RFC 001, or a document. Check the fixed design against ADR-0007 and KOS-SEC-05 before the first build, and ask at once if they differ.

Write the question at the top of the review request, with: what you were doing, what you found, the options you see, and what you need. The answer is a numbered section of `.git-exclude/reviewed/H-003-05-review.md`. Continue only with work that does not depend on the answer.

## 13. Commit, review, and push

1. Commit only files of section 4.1, with messages of the form `validation: VT-017 <what>`. The source of the prototype and its port directory are a commit of their own, before the first build that uses them.
2. Before each commit, run the check of section 10, item 1, and confirm with `git status` that no other file is staged.
3. **Do not push.** The architecture role reviews the local commits and pushes after it has accepted them.
4. Write the review request at the path in the header: a summary, the files, the decisions you took and why, every difference from this Handoff, the commands with their results, and what you want the review to look at.
5. The review is answered in `.git-exclude/reviewed/H-003-05-review.md`.
6. **Report in five parts**, each at the top of the review request. Part 1 after WP-1: the crate list and the packages, before any build. Go on without waiting when every crate is recorded and the lists fit together. Part 2 after WP-2 and the rows B. Part 3 after R-1, S-1, S-5, A-1, and T-1. Part 4 after A-2 to A-4, I-1, I-2, and S-2 to S-4. Part 5 after V-1 to V-3 and M-1, with the record complete.
7. Delete files by name. `git clean` is not used in the shared working tree.

## 14. Additions after the reviews

Added by the architecture role on 2026-12-21, after the review of Parts 1 and 2.

### 14.1 Row B-6: the accessibility interface without a real screen

Row B-5 shows that the toolkit itself does not return the accessible name that a program sets, so that level 2 reads the name of two controls only through AT-SPI. Whether AT-SPI works without a real screen and without a desktop session is not known.

| Row | What is shown | Asked by |
|---|---|---|
| B-6 | The program runs on `Xvfb` with a session bus and the accessibility bus that the test starts, with no real screen and no desktop session, and the reading of the tree of row A-1 runs against it. The record states what was started and how, whether the tree is the same as in the session of A-1, and what the test needs that a build host does not have | KOS-SEC-05 §2.3, rule 6 |

It runs in the session guest, without a sign-in at the sign-in screen, from a recorded state, after row A-1. One run. It is reported with Part 3.

### 14.2 Answers that change how a row is read

1. Acceptance criterion 3: the crate list of B-1 is the lock file. The record states which crates of it are compiled.
2. The package `noto-cjk` is added to the session guest before the rows I, so that a person can judge the captures of the candidate window.
3. V-2 also states the theme that GTK 4 used, and the contrast values that the means of B-5 reads under the default and the high contrast theme.

### 14.3 After the review of Part 3 (2026-12-21)

| Row | What is shown | Asked by |
|---|---|---|
| S-6 | The promises that the program still needs once its window is shown, found by a second call of `pledge(2)` at that place that reduces the first set: for the operations of T-1, and with the screen reader and each input method in use. If a smaller set holds, the final package makes the second call | ADR-0007 §8.4; NFR-SEC-006 |

Changes of rows:

1. **S-5** also states what remains of a refusal by `pledge(2)` when the program was started without a terminal, by a start entry of the session.
2. **T-1** keeps its rule and its result. One step of its own follows it and is reported with it: the check box is set by the key Space after the focus was moved through AT-SPI, and the append path of "Save" is asserted.
3. **The fixed design, item 3:** the text field and the drop-down each have a visible label, related to the control as its label.
4. **The sets of the package** name the directory of a kind (themes, fonts, icons) where a search kept one member of it. The record states what the search found and what the package fixes.
5. **The package forces the Cairo renderer.** The renderer that GTK selects on the display of the rig calls `shmget(2)`, which no promise allows.
6. **The order:** every search is made with the trial program first; then the sets are fixed, the final package is built once, and every row runs with it once.
7. **The parts:** Part 4 is reported as Part 4a (the searches, the final sets, the final package) and Part 4b (every row with the final package).

### 14.4 After the review of Parts 4a and 4b (2026-12-22)

With the final package of Part 4, Orca did not speak the status message of the label (A-4), and the announce call could not be judged, because the fixed design placed it behind a dialog (A-3). ADR-0007, section 8, names the reading of a status message as necessary. The rows below are found with the trial program first.

| Row | What is shown | Asked by |
|---|---|---|
| A-5 | With Orca running and the focus unmoved on "Save": for each means of giving a status message, whether an event of AT-SPI arrives at a listener of the test, and whether the message is in the transcript. The means: the label with the role of a status; the announce call with medium and with high priority; a label with the role of an alert; one further means that the documentation in the guest names. Confined with the final sets, and once without confinement. The settings of Orca that concern such messages are stated | ADR-0007 §8.2; AX-002 |
| S-7 | With the window shown and the second call of `pledge(2)` made: Orca is started; the daemon of each input method is stopped and started again. For each, whether the program lives and whether the service works for it afterwards, and what the second set or the paths need to keep it | ADR-0007 §8.4; NFR-SEC-006 |

Changes of rows:

1. **A-3 and A-4** take their results from the variants of A-5 with the focus unmoved. The run of the final package states whether the message of "Save" is in the transcript.
2. **The fixed design, item 5:** "Save" changes the label and also gives its message by the first means of A-5 that is spoken, if the label alone is not. "Clear" stays as it is.
3. **S-5** has one more variant: the network probe with the promise `error` in the set.
4. **The build under the limit of the class:** one build of the program as `tester` in the class `staff` as it is. The output is kept, whether it passes or fails.
5. **If no means of A-5 is spoken,** the work stops and is reported at once (section 12, item 2).
6. **The parts:** Part 5a holds the trials of this section and the final package. Part 5b holds every row once with the final package, V-1 to V-3 and M-1 among them. If the program of the final package has the checksum of the one of Part 4, the rows of Part 4b stand.

### 14.5 After the review of Part 5a (2026-12-22)

1. **The final package keeps the sets of Part 4.** Row S-7 showed that the program survives a restart of the daemon of IBus only with `proc` and `unix` in the second set and with either all of `/tmp` or a fixed directory for the socket of the daemon. Neither is taken into the prototype. The record states the three ways and what each costs.
2. **S-7 has one more variant,** with the trial program: the daemon of IBus is stopped and started again with the promise `error` in the second set. The record states whether the program lives, what the client library does with the refusal, whether the window still takes text, and whether a core file is written. The final package does not use `error`.
3. **A-3 is Shown** with the package of Part 4: the message of the announce call is in the transcript after the dialog. The report of Part 4b had read the line in part.

### 14.6 After the review of Part 5b (2026-12-23)

ADR-0024, section 8, item 4, asks VT-017 to show that a GTK 4 component does not expose the content of a password field. This Handoff named ADR-0024 in section 3 and had no row for it. The row is added.

| Row | What is shown | Asked by |
|---|---|---|
| A-6 | A window with a password field of GTK 4 and, for comparison, an ordinary text field, in the Xfce session with Orca running. The record states the role, name, states, and interfaces of the password field; what AT-SPI returns for its content through every interface and event that carries text; and the transcript of Orca while a test text is typed and when the focus returns to the field. The test searches all of its output for the test text: it is found for the ordinary field and not for the password field while its text is hidden. What is exposed while the text is shown is stated | ADR-0024 §8.4; AX-002 |

The window is compiled only with a feature. The package of Part 5b is not changed: one build of the port shows that its program keeps its checksum. The row is reported as Part 6.

For the rows of Part 5b: the session rows ran with a package whose program is byte for byte the program of the final package, and they stand.

### 14.7 After the review of Part 6 (2026-12-23)

Row A-6 is Shown not to hold: a hidden password field of GTK 4 exposes its content to a client of the accessibility bus of the session. The fault is one of GTK. The project owner decided on 2026-12-23 that it is reported to the maintainers of GTK in private, and that the project does not publish how the content is obtained before they have dealt with it.

**What is published and what is withheld.**

1. The record states the result of the row and not the way. The full section of the record, the procedures of the row, and the evidence of the row are withheld.
2. The withheld part is kept in the working copy on the branch `embargo/vt-017-a6`. That branch is not pushed. Work on row A-6 is committed there, and only there.
3. At each review the architecture role writes the published form from the full one and brings it to `main`. `main` is merged into the branch, never the branch into `main`, until the withheld part is published. Then the branch is merged, and the full record, the procedures, and the evidence stand where the shortened ones stood.
4. Nobody describes the way outside the working copy: not in a commit of `main`, a message to another project, or a question to a search service.

**Two variants of the row (Part 7).** A second finding of Part 6 is published in full: a program under `pledge(2)` ends at the first character typed into the password field, because the toolkit calls `mlock(2)`, which no promise allows. The question behind the row is therefore whether a GTK 4 program can take a password at all, confined, and without exposing it.

| Row | What is shown | Asked by |
|---|---|---|
| A-6, variant 1 | The window of A-6 with a `GtkEntry` whose visibility is off and whose input purpose is a password, in place of the password field: its role, what the row found for the password field, and whether the program, with the sets of the package and both calls of `pledge(2)`, lives when a text is typed into it | ADR-0024 §8.4; NFR-SEC-006 |
| A-6, variant 2 | The password field of A-6 with the promise `error` in both sets of the package: whether the program lives through the typing, what `mlock(2)` returns, whether the field takes and holds the text, and what message appears | NFR-SEC-006; ADR-0007 §8.4 |

One run each from the recorded state, with the trial program. The package is not changed (one build of the port and the checksum, as in Part 6). The variants are reported as Part 7.
