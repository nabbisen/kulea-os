# Verification and Testing Strategy

| Field | Value |
|---|---|
| Document ID | KOS-SEC-05 |
| Version | 1.0.6 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-29 |

## 1. Purpose

This document specifies how kulea OS components and releases are verified by testing, inspection, and demonstration: the levels and environments, the classes of tests, the verification that each component requires, the conformance suites, the fault-injection method, the adequacy criteria, the classification of defects, and the records.

It is one of six documents that share this subject, and it refers to the others instead of repeating them.

| Subject | Document |
|---|---|
| Models, bounded verification, claim vocabulary, assurance levels, evidence for release acceptance | [KOS-SEC-04](formal-methods.md) |
| Lanes, jobs, pipeline stages, and gates | [KOS-OPS-02](../operations/ci.md), ADR-0019 |
| Acceptance items, environments, and the traceability matrix | [KOS-REQ-05](../requirements/acceptance.md) |
| Reviews, severity of defects, release candidate cycle | [KOS-OPS-04](../operations/quality-assurance.md) |
| Hardware qualification | [KOS-OPS-03](../operations/hardware-qualification.md) |

**Status of the content.** No test and no suite of the product exists, because no component exists. The test rig exists (VT-032), and validation tasks have run parts of what this document specifies on OpenBSD 8.0; the sections name their records. The document states what the verification of a release requires. Where the means of a test depend on a result that does not exist yet, the document names the validation task that establishes it.

## 2. Verification levels and environments

### 2.1 Methods

The method codes are those of [KOS-REF-03](../reference/conventions.md), section 5.4. A result is reported with the term that KOS-SEC-04, section 3, assigns to its method, and with nothing stronger.

| Code | Method | Produced by |
|---|---|---|
| T | Test | The test classes of section 3 |
| R | Randomized testing | Property-based tests and fuzzing (section 3, KOS-SEC-04, sections 7.6 and 7.7) |
| D | Demonstration | Operation on a reference machine under observation (KOS-OPS-03) |
| I | Inspection | Reviews (KOS-OPS-04, section 4) |
| A | Analysis | A written analysis that the record names |
| M | Model checking | KOS-SEC-04, section 6 |
| B | Bounded verification | KOS-SEC-04, section 4.3 |
| P | Proof | Not used in the first general release |

### 2.2 Environments

The four lanes, their hosts, and their jobs are defined in KOS-OPS-02, section 2. The statements that a result of each lane supports are decided in ADR-0019, section 6. The table states which verification of this document runs in which environment.

| Environment | Subject | Verification of this document | Environment code of KOS-REQ-05 |
|---|---|---|---|
| OpenBSD native lane | Source code built on the baseline release | Unit tests, property-based tests, trace tests, integration tests without a display, replay of the fuzzing corpus, level 1 and level 2 tests of graphical programs (section 2.3), conformance suites that need no display | None |
| Linux verification lane | Source code of the platform-independent crates, compiled for the host | Fuzzing campaigns, Miri, coverage measurement. A result of this lane states nothing about the platform library or about a shipped binary. | None |
| QEMU guests of the VM graphical lane | Installation images and packages as built, unmodified | Installation tests, the automated acceptance suite, level 3 tests, accessibility tree tests, conformance suites on an installed system, fault injection, the upgrade rehearsal | E-VM, E-NET, E-OBSD |
| Reference machines of the hardware lane | The release candidate on hardware | Hardware qualification, demonstrations, the acceptance items that name hardware, performance indicators | E-REF, E-NET |

1. Graphical tests do not run in `vmd(8)` guests, which have a serial console and no display ([S-MAN-VMD], [S-OB-FAQ-VMM]). The configuration of the QEMU guests is the virtual reference machine of KOS-OPS-03, section 3.1, and the host of the rig is Linux with KVM, on which VT-032 did all of its work; it examined no other (KOS-OPS-02, section 2.4).
2. The software in a guest is the artifact under test without modification (KOS-OPS-02, section 2.4). A test that replaces a part of a component, for example a tool by a stub, runs in the OpenBSD native lane on a test build and is not a test of the release artifacts.
3. A result is valid for the source revision, the baseline release, and the environment in which it was produced. It is not transferred to another environment.

### 2.3 Levels for tests of graphical programs

A property of a graphical program is checked at one of three levels.

| Level | Subject | What is checked | Where and when |
|---|---|---|---|
| 1. Logic and state | The state and the update logic of the program, with no interface rendered | Every decision of the program: which state follows an input, what is enabled, what is sent to the Privileged Helper, which message is shown | Unit tests and property-based tests in the OpenBSD native lane, for every change |
| 2. Headless interface | The widget tree of the program, without a real screen | Interaction and layout: every control is reachable and has a name and a role, no text is truncated, no text overlaps, targets have the minimum size, and contrast meets its value, as [KOS-REQ-04](../requirements/accessibility-localization.md) specifies them | For every change, across every supported text size, every supported language, every theme, and every window size of the list of the program |
| 3. Rendered interface | The program on a display, in a guest or on a reference machine | What needs the judgment of a person, and what level 2 cannot reach: the appearance, the legibility of a rendered screen, the behavior with the real desktop, with an input method, and with the screen reader | The acceptance suite and the walkthroughs of KOS-OPS-04, sections 7 to 9 |

Rules:

1. **Lowest sufficient level.** Each property is checked at the lowest level that can establish it. A decision of the program is a level 1 property and is not tested through the interface. A layout property is a level 2 property and is not tested by looking at captures.
2. **All combinations at that level.** At the level at which a property is checked, it is checked for every combination that the requirement names. The combinations of text size, language, theme, and window size are covered at level 2 and are not sampled there.
3. **Level 3 is narrow.** Level 3 covers what the two lower levels cannot hold. A check that level 2 can perform is moved there.
4. **A defect found at level 3 becomes an automated check.** When a defect was found only at level 3, the correction adds a check at the lowest level that can detect the defect.
5. **Separation in the code.** The state and the decisions of a graphical program reside in the core library or in a module without toolkit types ([KOS-ARC-03](../architecture/languages-toolchain.md), section 9), so that level 1 needs no toolkit.
6. **Status of level 2.** VT-017 examined the means for the toolkit that ADR-0007 recommends, on the baseline release. The program runs on the X server without a screen of the base system (`Xvfb`), and a module that is compiled only for tests reads the widget tree and the render nodes. In this way the role of a control, text that is cut off, overlap, controls beyond the window, the size of a target, and the contrast of a text or a control against the window are read. The name that a program gives a control, and the contrast against a neighboring control, are not read in this way. The names are read through the accessibility interface, which works on that display without a desktop when the test starts the buses (record of VT-017, sections 4.6 and 4.10). Level 2 is established for these properties, for one program in a guest. Its operation in a lane of the pipeline is recorded when the lanes are set up (BL-020); until then its checks run in a guest.

### 2.4 Rules for a run of a graphical test

1. **Isolated directories.** A run gives the program its own empty directories for configuration, state, cache, and data, in a scratch directory that is removed after the run. No run reads or writes the directories of a person or of another run. At levels 1 and 2 the program reads the state of the system through the interface of the platform library, which the test replaces by a recorded state.
2. **One instance.** Exactly one instance of the program runs in a run. The run fails when a second instance is found.
3. **Operation through the accessibility interface.** The test operates the interface through actions of the accessibility interface: activating a control, moving the focus, and setting the content of a text field. Key input is used only where the keyboard itself is the subject of the test, for example the keyboard operation that KOS-REQ-04 requires and the input before a session exists (KOS-OPS-02, section 2.4). Where a control offers no action in the interface, the test states this and uses key input for that control: in VT-017 the check box of the toolkit had no action, and the request to move the focus failed for every element (record of VT-017, section 4.12).
4. **Assertion after each step.** After each step the test asserts the change that the specification expects, in the state of the interface and, where the step changes the system, in the state of the system.
5. **Stop at the first anomaly.** A run ends at the first assertion that fails and at the first unexpected window, message, or log record. It does not continue to collect further results from a state that is no longer the specified one.
6. **Comparable runs.** A comparison of the behavior before and after a change uses the same script, the same input, the same window size, the same theme, and the same locale for both runs.

The functional tests therefore depend on the accessibility interface that AX-002 requires. A regression in the accessibility support of a program or of the toolkit makes them fail.

A test through the accessibility interface does not establish that the window is drawn. In VT-017 a window that showed nothing passed every such check, and a window without any font had a complete tree (record of VT-017, sections 4.9 and 4.14). A run that states that a program can be used therefore includes a check of the picture of the window (section 2.5, rule 1).

### 2.5 Captures and evidence

1. **Recorded state before pictures.** The evidence for a property is, in this order of preference, the result of a machine comparison, the recorded state of the interface or of the system, and a capture of the screen. A capture is evidence only for a property that a person has to judge.
2. **Worst case.** Captures are taken for the worst case of the property: the largest text size, the language with the longest labels, and the narrowest window. Where a capture is compared with an earlier state, one capture of the baseline configuration is added.
3. **A question for every capture.** Every capture that is kept answers a question that the evidence plan states. A capture without a question is not kept.

### 2.6 Evidence plan

Every task states its evidence plan before the work starts: the questions that the evidence has to answer, the level and the environment at which each question is checked, and the captures that remain as records. The plan is part of the change (KOS-OPS-04, section 3) and is reviewed with it. Evidence that the plan does not name is not produced for its own sake.

### 2.7 Expensive passes

An expensive pass is a pass that occupies a guest for a complete workflow: the complete installation from the image to the first session, and the release upgrade from the preceding release. Such a pass runs when the code that it exercises changed, and at least once for each release on the commit of the release. KOS-OPS-02, section 3.3, sets the schedule. Where that schedule runs a pass more often, the schedule applies.

## 3. Test classes

### 3.1 Classes

| Class | Subject | Derived from | Environment | Method |
|---|---|---|---|---|
| Unit tests | One module. Includes level 1 of graphical programs. | The requirement, the workflow specification, or the interface description of the module | OpenBSD native | T |
| Property-based tests | Parsers, validators, generators, and state machines | The properties of the specification (KOS-SEC-04, sections 4.3 and 6) | OpenBSD native, in both build profiles | R |
| Fuzzing | Parsers of untrusted input | The grammar and the properties of the parser | Linux verification. The corpus is replayed in the OpenBSD native lane. | R |
| Trace tests | The implemented state machine of a workflow | Transition sequences of the workflow model (KOS-SEC-04, section 8) | OpenBSD native | T |
| Integration tests | A component with the tools and files of the baseline release: the helper with its socket, its processes, and the tools that it starts | The component specification | OpenBSD native without a display. QEMU guests for an installed system. | T |
| Fault injection | An implemented workflow under loss of power and under failures of its tools | Section 6 | QEMU guests. Stub tests in the OpenBSD native lane. | T |
| Conformance suites | An installed system, compared with an independent statement | Section 5 | QEMU guests, OpenBSD native | T |
| Acceptance tests | The release as a person uses it | KOS-REQ-05, sections 4 and 5 | QEMU guests, reference machines | T, D |
| Hardware qualification | One hardware model | KOS-OPS-03, section 4 | Reference machines | T, D |
| Accessibility tests | The accessibility tree, keyboard operation, and operation with the screen reader | KOS-REQ-04, and KOS-OPS-04, section 8 | Level 2, QEMU guests, reference machines | T, I |
| Localization tests | Completeness and layout of translations, input of text, formats | KOS-REQ-04, and KOS-OPS-04, section 9 | Level 2, QEMU guests | T, I |
| Security tests | The behavior at each trust boundary under input that the specification rejects | [KOS-SEC-03](privilege-trust.md), [KOS-SEC-06](supply-chain.md), KOS-SEC-04, section 6 | OpenBSD native, QEMU guests | T, R |

### 3.2 Rules for the classes

1. **Tests are derived from the specification.** A test states the specified behavior that it checks. Unit tests of a module `src/name.rs` reside in `src/name/tests.rs` (KOS-ARC-03, section 9.3).
2. **Logic without a display.** The logic of every graphical program is tested at level 1. A unit test opens no window and needs no display.
3. **Both build profiles.** Unit, property-based, and trace tests run in the development profile and in the profile of the package build (KOS-ARC-03, section 6.3), because the package build disables overflow checks and debug assertions.
4. **Integration tests use the real tools.** An integration test runs the tools of the baseline release. A test with a stub replaces exactly one tool, in a test build, to produce a failure that the real tool does not produce on request: a tool that ends successfully without a change (NFR-REL-006), a tool that ends with a stated exit status, and a tool that does not end within its time limit.
5. **Security tests are negative tests.** For each check of a trust boundary there is a test in which the check has to refuse: a peer that is not the local session user, a request that violates the grammar, a parameter outside its rule, a requester who is not an administrator, a wrong password, an artifact that was altered, an artifact signed with a key that is not a trust anchor, and a release descriptor that the acceptance rules reject. Each test asserts the refusal, the unchanged state of the system, and the log record.
6. **Accessibility through function.** The acceptance suite operates the programs through the accessibility interface (section 2.4). The accessibility tree tests additionally compare the name, the role, and the state of every control with the specification of the screen.
7. **No test depends on the network outside the rig.** A test reaches only the local copies and the test repository of the rig (KOS-REQ-05, section 3.2).

### 3.3 Marked parts of the acceptance suite

Three procedures run a part of the automated acceptance suite instead of the complete suite. Each part is defined by a rule over the fields of the items of KOS-REQ-05, and not by a list of items. The suite (KC-19) records for each case the fields that the rules need and computes the parts from them, so that a part follows every change of the cases.

A case of the thirteen groups of KOS-REQ-05, section 4, or a verification item of its section 5, is **eligible** when all of the following hold:

1. It names the environment E-VM, alone or together with E-NET (KOS-REQ-05, section 3.1).
2. Its method is T, and the automated suite executes it without a person.
3. It uses no means of section 6.2 other than the start of a guest from a recorded image: no loss of power, no altered artifact, no added or removed device, and no capture of traffic.
4. It is not a release upgrade case (KOS-REQ-05, section 2.8).

| Part | Used by | Rule | Limit |
|---|---|---|---|
| Part for every commit | KOS-OPS-02, section 3.3, stage S2 for every commit, after the installation of the test image through both installation paths | The eligible cases that verify a requirement of priority P1, that run on the standard variant of the virtual reference machine, and that follow the main path of their use case without a failure branch. The cases of the group AT-INS are not in the part, because the stage performs the installation itself. | The part completes within 60 minutes on the rig. When the eligible cases exceed the limit, the cases with the longest duration move to the daily run by a reviewed change of the suite. |
| Part for the erratum test | [KOS-OPS-05](../operations/maintenance-support.md), section 3.3, step 5, after a base patch was installed in a guest | The eligible cases whose procedure contains a start of the system to the sign-in screen, a sign-in to a graphical session, a check for updates or an installation of updates (group AT-UPD), or a request to the Privileged Helper that requires authentication, in whichever group the case resides. In addition, the eligible verification items of KOS-REQ-05, sections 5.1 and 5.6. | No time limit. The part runs after the restart that the patch requires. The base conformance test of section 5 is run by the same step and is not a part of the acceptance suite. |
| Part for the package update test | KOS-OPS-05, section 4, group C, after the update of a library package that a kulea program links | The eligible cases whose procedure operates a graphical program of the component inventory that is installed on the system (KC-03 to KC-07), in whichever group the case resides. In addition, the eligible accessibility and localization items of KOS-REQ-05, sections 5.10 and 5.11, that concern these programs. | No time limit. The same procedure checks the start of every kulea program before the part runs. |

Rules:

1. A case that lacks a field that a rule needs fails the review of the suite.
2. The parts are subsets. The complete automated suite runs once a day and for every release candidate (KOS-OPS-02, section 3.3; KOS-OPS-04, section 10.2), and no part replaces it.
3. The limit of the part for every commit is a value of this specification. It is reviewed when the duration of the cases has been measured on the rig. VT-032 measured none, because the suite does not exist yet.

## 4. Required verification per component

The matrix states the methods that a release requires for each component of the inventory ([KOS-ARC-01](../architecture/system.md), section 6). It follows from the assurance target of the component. The evidence for each level is listed in KOS-SEC-04, section 9. A workflow in the column M has one model-checking record for the workflow, which counts for every component that takes part in it (KOS-SEC-04, section 4.2).

| Component | Target | T | R | M | B | I | D |
|---|---|---|---|---|---|---|---|
| KC-01 Installer | AL2 | Levels 1 to 3, AT-INS | Plan validation and state logic | WF-01 | None | Review, accessibility | Installation on each reference machine |
| KC-02 Installation back end | AL3, AL4 for parts | Unit, trace, integration, fault injection | Plan validation, layout arithmetic, response-file generation | WF-01 | Layout arithmetic, response-file generation | Review of code against the model, review of privileged code | Installation on each reference machine |
| KC-03 Setup Assistant | AL1 | Levels 1 to 3, AT-FBS | None | None | None | Review | None |
| KC-04 Update Manager | AL2, workflows at AL3 | Levels 1 to 3, AT-SWM, AT-UPD, fault injection | Interpretation of tool output, descriptor acceptance | WF-04, WF-05, WF-06, WF-07 | None | Review | Upgrade rehearsal on each reference machine |
| KC-05 Settings | AL2 | Levels 1 to 3, AT-NET, AT-SEC, AT-ACC | State logic, recognition of configuration files | WF-02, WF-10 | None | Review | The hardware-dependent settings |
| KC-06 Backup | AL2, workflow at AL3 | Levels 1 to 3, AT-BKP, fault injection | Interpretation of engine output | WF-09 | None | Review | Restore on an installation without kulea packages |
| KC-07 Hardware Report | AL2 | Levels 1 to 3, AT-TRB | Redaction, parsers of system information | None | None | Review of the redaction rules | Report on each reference machine |
| KC-08 Privileged Helper | AL3, AL4 for parts | Unit, trace, integration, security tests, fault injection | Request parser with fuzzing, validators, executor state machine | WF-08, and its part in WF-02, WF-04, WF-05, WF-06, WF-10 | Request parser, parameter validators | Review of code against the model, invocation table, absence of a command interpreter | None |
| KC-09 Session Agent | AL1 | Unit, integration, AT-UPD | None | None | None | Review | None |
| KC-10 Core library | AL2, AL4 for parts | Unit, corpus replay, Miri in the Linux verification lane | All parsers, validators, generators, writers. Fuzzing of parsers. | None | The designated functions | Review | None |
| KC-11 Platform library | AL2 | Unit and integration, on OpenBSD only. Binding conformance tests. | Functions without side effects | None | None | Every `unsafe` block against its justification (NFR-SEC-015) | None |
| KC-12 Default configuration | AL1 | Conformance suites, tests of the apply script and of the completion script in a guest, syntax checks | None | Its part in WF-06 and WF-07 | None | Every file against the deviation register | None |
| KC-13 Desktop profile packages | AL1 | Package conformance, session start, AT-DSK, AT-APP | None | None | None | Review | Session on each reference machine |
| KC-14 User guide | AL0 | The documented procedures that AT-DOC executes | None | None | None | Review against the behavior of the release | None |
| KC-15 Artwork | AL0 | Contrast at level 2 | None | None | None | Review, license review | None |
| KC-16 Release descriptor | AL2, AL4 for its parser | Unit, security tests of acceptance | Parser with fuzzing, acceptance function | WF-07 | Parser | Review of the content at signing | None |
| KC-17 Media builder | AL1 | Build of a test image, comparison of the image content with the inventory, installation test | None | None | None | Review | None |
| KC-18 Ports directory | AL1 | Offline package build, the checks of the ports framework, package conformance | None | None | None | Review | None |
| KC-19 Conformance and test suites | None | Each suite fails on a seeded deviation (section 7) | None | None | None | Review against the specification that the suite checks | None |
| KC-20 Formal models and harnesses | None | The checks against vacuous results (KOS-SEC-04, sections 7.1 and 7.4) | None | None | None | Review of each model against its workflow specification | None |

Analysis (method A) is required for no component as such. It is used where a requirement names it and for the adversary configurations of WF-07.

## 5. Conformance suites

A conformance suite compares an installed system or a set of artifacts with a statement that was written independently of the implementation: a document of this baseline, a reference installation of OpenBSD, or the package index of OpenBSD. The suites are part of KC-19 and are specified in backlog item BL-027.

| Suite | Requirement | Compares | With | Environment | First run |
|---|---|---|---|---|---|
| Baseline conformance suite | NFR-MNT-002 | The behavior of the baseline release | Each platform constraint of [KOS-FND-04](../foundation/principles.md), section 3, and each upstream interface of [KOS-ARC-02](../architecture/openbsd-integration.md), section 7 | OpenBSD native, QEMU guests | VT-039 for the constraints, VT-031 for the toolchain |
| Base conformance test | NFR-CMP-001 | Every file that the official file sets install, and every object that no file set holds, on an installed kulea OS system | The content of the sets, with the exceptions of the requirement | QEMU guests | VT-027 and VT-044, on a standard installation of OpenBSD 8.0 |
| Package conformance test | NFR-CMP-004 | The names and packing lists of all kulea packages. The signer of every installed package. | The names in the package index of the baseline release, and the paths in the database of the official package `pkglocatedb` (KOS-ARC-06, section 6.4). The package key expected for the name of the package. | OpenBSD native at every build. QEMU guests. | VT-009 (rows R-7 and R-8) |
| Protection inventory test | NFR-SEC-010 | The protections that the requirement lists, on an installed kulea OS system | The same values on a reference installation of the baseline release (E-OBSD) | QEMU guests | Not run. VT-027 examined the base conformance test only |
| Socket inventory conformance suite | NFR-SEC-001 | The sockets on which a process of the installed system accepts connections or datagrams, and the result of a scan from a second host | The inventory of [KOS-ARC-07](../architecture/network-services.md), section 3 | QEMU guests with the test network | VT-026 |

### 5.1 Content

1. **Baseline conformance suite.** One test for each platform constraint and one for each upstream interface. An upstream interface test executes the tool of the baseline release and compares the form of its output, its exit status, or its file format with what the kulea OS component expects, which includes the output formats that the helper interprets (KOS-ARC-06, section 10.4). The suite contains the toolchain checks: the compiler version, the settings that the ports cargo module applies, and the other constraints of KOS-ARC-03, section 3.4. It contains the binding conformance tests of the platform library, which compare each declaration of an OpenBSD interface that the library uses with the headers of the release. It also observes the assumptions of the workflow specifications that concern documented behavior of the baseline release (KOS-SEC-04, section 9).
2. **Base conformance test.** The files that the baseline release changes by its own mechanisms after installation are excluded by the requirement. VT-027 established the list of these files and the means of the comparison, and VT-044 the judgment of the objects that no file set holds (KOS-ARC-02, section 3.2). Every other difference is an entry of the deviation register or a failure.
3. **Package conformance test.** At every build, the test fails when a kulea package has the name of an official package or installs a file at a path that an official package installs. On an installed system, it fails when a package whose name does not begin with `kulea-` carries a signer other than the package key of OpenBSD for the release, and when `pkg_check(8)` reports an error ([S-MAN-PKG-CHECK]).
4. **Protection inventory test.** The test reads each protection of NFR-SEC-010 on both systems and fails on a value that is weaker on the kulea OS system. The reference installation uses the same disk layout choice, so that mount options are comparable. For kernel relinking the test also requires that the relinking of the last start succeeded on the kulea OS system, on the standard variant and on the minimum resources variant of the virtual reference machine. Two systems on which the relinking fails would otherwise compare as equal: on a disk whose `/usr` filesystem cannot hold the kernel objects, the relinking of the baseline release fails at the installation and at every start, and the display shows only the word `failed` (record of VT-032).
5. **Socket inventory conformance suite.** The suite lists the listening sockets of the default configuration after installation, after first start, and after every setting of Settings that the inventory names, and it scans the guest from a second host of the test network. It includes the ruleset test: the behavior of the default packet filter ruleset that ADR-0015 specifies, observed from the second host.

### 5.2 Rules

1. A suite fails on every difference that its statement does not list. A difference is resolved by a correction or by a reviewed change of the statement, never by an exception inside the suite.
2. A statement that a protection mechanism is in effect on an installed kulea OS system is made only from the result of a suite ([KOS-SEC-02](security-architecture.md)).
3. The suites run once a day on the main branch, for every release candidate, and for every baseline tracking job (KOS-OPS-02, sections 3.3 and 5). A failure for a new baseline release is resolved before a kulea OS release on that baseline.
4. A suite result names the baseline release, its patch level, and the artifacts that were installed.

## 6. Fault-injection method

### 6.1 Purpose and scope

The method produces the test evidence that NFR-REL-001 requires for each workflow of KOS-SEC-04, section 5: power is removed from a virtual machine at each step boundary of the implemented workflow, and after the documented recovery procedure the system starts and passes the consistency check of the workflow. The method also injects the other failures of the failure tables of KOS-SEC-04, section 6. Its records are the evidence of criterion RRC-29 of [KOS-PMG-05](../project/release-readiness.md).

### 6.2 Means of the rig

The test rig supplies what the product does not contain (KOS-REQ-05, section 2.2).

| Means | Use |
|---|---|
| Ending a guest without shutdown | Loss of power. The mechanisms are those of KOS-OPS-02, section 2.4. |
| Comparing disk images | The statement that a disk, or the data outside the stated target of a workflow, is unchanged |
| Attaching and removing virtual devices | Removal of the backup storage during a run. A second disk that an installation is not allowed to change. |
| Altering artifacts | A file set, a package, a patch, a firmware file, or a release descriptor that fails verification, in the local copies of the rig |
| Capturing the network traffic of the guest | The statement of what a workflow transmits, and of what it does not transmit |
| Test builds with a stub | A tool that ends successfully without a change, or that fails on request (section 3.2). OpenBSD native lane only. |

VT-032 established the procedure that ends a guest at a chosen step and starts it again, and the configuration of the virtual disk under which the image holds the writes that the guest has completed (record of VT-032). The disk is a raw image, and the command line states its format. With a copy-on-write image of the format qcow2, the end of the QEMU process lost writes that the guest had completed, and the guest then stopped in single-user mode for a reason that lay in the rig. With a raw image, the end of the process gave the result of a hard reset: the automatic repair of the filesystem, and the data that the guest had written and synchronized. The harness recognizes the prompt of single-user mode and types no sign-in into it.

### 6.3 Procedure

1. **Injection points.** The step boundaries of a workflow are the transitions of its table in KOS-SEC-04, section 6, that change persistent state. Each boundary yields two points: before the transition has started, and after it has completed. A step that one tool of the baseline release performs yields three further points, at one quarter, one half, and three quarters of the duration that the step had in an uninterrupted run.
2. **Preparation.** The guest starts from a recorded disk image. The test home directory of KOS-REQ-05, section 3.4, is in place and is written to storage before the workflow starts.
3. **Injection.** The workflow runs to the injection point, and the guest is ended without shutdown. Each run has one injection. A separate series injects a second loss of power during the recovery.
4. **Restart.** The guest is started again with the same disk image.
5. **Recovery.** The harness performs the recovery procedure that the user guide documents for the workflow, and nothing else. A step that the documentation does not contain is a failure of the test.
6. **Evaluation.** The run passes when the system starts, the consistency check of the workflow passes, the test home directory is unchanged outside the stated target of the workflow, the interrupted operation is not reported as completed, and the state is either the state that preceded the workflow or the state that the recovery procedure specifies.

### 6.4 Workflows

| Workflow | Steps with injection points | Recovery procedure | Consistency check | First run |
|---|---|---|---|---|
| WF-01 Installation | Every state from the summary to the release of the disk, and the phases of the installation script | A new installation from the media | Before the confirmation, the image of every disk is unchanged. Afterward, the new installation completes and passes its read-back. A disk that was not selected is unchanged in every run. | VT-006, BL-057 |
| WF-02 Disk passphrase change | The change of the passphrase | A start with the previous or with the new passphrase | The volume opens with exactly one of the two, and the system starts. | VT-005 |
| WF-03 Boot and recovery | Every stage of a start, including the first start after installation and after an upgrade | A restart | The system reaches the sign-in screen, and the work scheduled for the first start is complete. | VT-006 |
| WF-04 Package installation and removal | The journal records, the run of the tool, the signer check | The repair that the software view offers | The consistency check of [KOS-ARC-06](../architecture/packages-updates.md), section 10.2 | VT-007, second part: the run does not pass for an installation. After a loss of power during one, the repair and a new run did not complete the installation, and files stayed that were neither the old nor the new ones and that the check does not see (rows XK-6 and XR-2). After one during a removal a new run completed it, with two generated files that differ (row XK-7). The points at a quarter, a half, and three quarters of a step were not run, and no test home directory was in place |
| WF-05 Routine update | Every step from base patches to firmware | The repair and a new run | The same check. Every approved item is installed after the new run. | VT-007, second part: the run does not pass for the package steps and the firmware step. It passes where the tool had replaced nothing yet, and after `sync(8)` (rows XK-1 to XK-9, XF-1 to XF-3, XR-3). The rows of VT-007 on a loss of power during `syspatch(8)` are run; their results are withheld for now ([KOS-OPS-05](../operations/maintenance-support.md), section 5.6). The same limits as for WF-04 |
| WF-06 Release upgrade | The steps U2 to U9, without and with disk encryption | KOS-ARC-06, section 5.6 | The running release is the target release, and the check of step U9 passes. | VT-006, VT-008 |
| WF-07 Trust anchor management | The package operation that replaces the key files, within the runs of WF-05 and WF-06 | The recovery of that workflow | The key files are those of KOS-SEC-06, section 3.1, for the series, and an altered artifact is rejected. | VT-009, with test keys: the package operations replace unchanged key files as specified, and an altered, an unsigned, and a wrongly signed package are rejected (rows S-2, T-1, T-2). A changed key file of the previous series stays trusted, and the removal of the package removes the keys (rows T-2, T-3). No run interrupted the replacement, and the recovery is not designed yet (KOS-SEC-06, section 3.1) |
| WF-08 Privileged operation request | An authentication in progress, and one operation of each class in execution | A restart | No authorization period is active, no pending request was performed, and the next class B request requires authentication. | VT-012, for a restart while a request waits for its password and for a restart during an active period. Not yet run: a restart while a password is checked, and during an operation in execution (record of VT-012, section 9) |
| WF-09 Backup and restore | Every stage of a run, by removal of the storage and by loss of power | Removal of stale locks and a new run | The earlier completed backup restores completely and equals the reference data set. The interrupted run is not presented as complete. | VT-040 |
| WF-10 Configuration change | Every step of the write sequence of [KOS-ARC-08](../architecture/configuration.md), section 4.2, for every file of its section 4.1 | A restart | The file holds the complete previous or the complete new content, the system applies it, and no temporary file remains after the helper has started. | VT-006 |

### 6.5 Limits

1. The injection points sample the moments at which power can be lost. They do not enumerate them.
2. A virtual disk does not reproduce a storage device that loses or reorders writes which it has acknowledged.
3. The tests are not repeated on reference machines (KOS-REQ-05, section 2.5).
4. A result is reported as tested for the stated injection points, and with no stronger term.

## 7. Coverage and adequacy criteria

The criteria state when the tests of a component are sufficient for its assurance target. A percentage of executed lines is not one of them.

| Criterion | Required state | Applies to |
|---|---|---|
| Requirement coverage | Every requirement of priority P1 is traced to at least one verification item (NFR-MNT-007, KOS-REQ-05, section 6). | The release |
| Specification coverage | A table maps every specified behavior of a component to the tests that check it. No behavior is without a test. | AL1 and above |
| Transition coverage | Every transition and every row of the failure table of a workflow specification is executed by a trace test and by an integration or fault-injection test. | The workflows of KOS-SEC-04, section 5 |
| Operation coverage | Every operation of the helper catalog has a test of its effect, a refusal test for each of its rules, and a test with each parameter outside its rule. Every result code is produced by a test. | KC-08 |
| Boundary coverage | For every parameter rule there are tests at each limit, beyond each limit, with the empty value, and with a character of each excluded class. | Validators |
| Negative coverage | Every check of a trust boundary has a test in which it refuses (section 3.2). | TB-2, TB-3, TB-6 |
| Combination coverage | Every screen is checked at level 2 for every combination of section 2.3. | Graphical programs |
| Mutation testing | No mutant of a parser, a validator, or a designated function survives without a recorded review. A surviving mutant is removed by a new test or recorded as equivalent with its reason. | KC-10, and the parsers and validators of KC-08 and KC-16 |
| Fuzzing | Each campaign states its number of executions and has no unresolved finding. | Parsers of untrusted input |
| Seeded faults | Each conformance suite, each fault-injection test, and each harness is shown once to fail on a deliberately introduced deviation. A check that cannot fail is not counted. | KC-19, KC-20 |

Rules:

1. **Tests that restate the implementation are not counted.** A test whose expected value was computed by the code under test, or copied from its output without a source in the specification, counts toward no criterion.
2. **Mutation testing measures the tests.** The documentation of the mutation tool states that coverage measurements "really tell you what code is _reached_ by a test, and not whether the test really _checks_ anything" ([S-CARGO-MUTANTS]). The tool has no port, and its operation on OpenBSD was not examined. The lane in which it runs is fixed with the pilot of VT-030, which evaluates such a tool.
3. **Line coverage is a diagnostic.** Coverage is measured in the Linux verification lane for the platform-independent crates, because coverage instrumentation with the packaged compiler was not examined. A function of a parser, a validator, or a workflow that no test executes is a finding. No release criterion names a percentage.
4. **Adequacy is reviewed.** The adequacy review of a release candidate examines the tables of this section and the reviews of surviving mutants (KOS-OPS-04, section 4).

## 8. Defect classification

Verification classifies a defect by its kind. The kind decides what a correction has to change. The severity of a defect, and its effect on a release, are decided by KOS-OPS-04, section 5.2.

| Kind | Meaning | Typically found by | A correction changes |
|---|---|---|---|
| Specification defect | The specified behavior violates a requirement or an invariant. | Model checking, review, acceptance tests | The specification, the model, the tests, and the code, in one change (NFR-MNT-006) |
| Model defect | The model differs from the workflow specification. | Review of the model, the checks against vacuous results | The model. Every record that was produced with the model is produced again. |
| Implementation defect | The code differs from its specification. | Every test class, bounded verification | The code, with a test that fails without the correction |
| Conformance drift | The baseline release behaves differently from an assumption or from a recorded upstream interface. | Conformance suites, baseline tracking jobs | The assumption or the interface record, and every design that depends on it. Claims that rest on the assumption are withdrawn until it is observed again. |
| Dependency defect | A defect or an advisory in a library that a component links. | Miri, fuzzing, the advisory check | The dependency version or the use of the dependency (KOS-SEC-06, section 6) |
| Test defect | A test, a suite, or a harness is wrong, or a test fails intermittently. | Seeded faults, review, pipeline results | The test. An intermittent test is a defect and is not repeated until it passes (KOS-OPS-02, section 3.5). |
| Environment defect | A lane or the rig does not behave as its configuration states. | Pipeline results | The environment. Results produced during the defect are produced again. |
| Documentation defect | The user guide or a documented procedure differs from the behavior of the release. | Acceptance tests, fault-injection recovery | The document or the behavior, as the specification decides |

Rules:

1. A counterexample of a model check, an input that a fuzzer found, and a failing case of a property-based test are kept as tests.
2. A defect that was found only by a person at level 3 gets an automated check at the lowest level that can detect it (section 2.3).
3. A violated invariant is a specification defect until the analysis shows a model defect.
4. A defect record names the kind, and the kind is reviewed when the cause is known (KOS-OPS-04, section 5.1).

## 9. Records

Every verification activity produces a record. The common fields are those of KOS-OPS-02, section 7: the source revision, the lane or environment, the baseline release and its patch level, the versions of the tools, and the result.

| Record | Additional content | Defined in |
|---|---|---|
| Test record | The tests executed, both build profiles, each failure | KOS-OPS-02, section 7 |
| Property-based test record | The number of cases and the seed of each suite | KOS-SEC-04, section 9 |
| Fuzzing campaign record | The target, the number of executions, the corpus revision, each finding | KOS-SEC-04, section 9 |
| Model-checking and harness records | The configuration or the bounds, the assumptions, the properties | KOS-SEC-04, sections 3 and 9 |
| Conformance suite record | The statement compared with, the artifacts installed, each difference | Section 5 |
| Fault-injection record | The workflow, the disk image, each injection point with its time, the recovery steps performed, the output of the consistency check, the result for each point | Section 6 |
| Acceptance record | The item, the environment, the operator and the verifier, the result | KOS-REQ-05, section 2.9 |
| Qualification record | The model, the items, the results | KOS-OPS-03, section 5 |
| Inspection record | The artifact, the criterion, the reviewer, the findings and their resolution | KOS-OPS-04, section 4 |
| Evidence plan and captures | The questions, the level of each check, the captures kept with the question that each answers | Sections 2.5 and 2.6 |
| Adequacy review | The tables of section 7 and the reviews of surviving mutants | Section 7 |

Rules:

1. A record states what was executed. A check that was planned and not executed is recorded as not executed, with its reason.
2. The records of a release candidate are release evidence and are kept with the release (KOS-PMG-05).
3. A statement about verification in a published document is supported by a record and uses the vocabulary of KOS-SEC-04, section 3.
4. No record contains a secret. Test keys and test passphrases are those of KOS-REQ-05, section 3.3.

<!-- source-links -->
[S-CARGO-MUTANTS]: ../reference/sources.md#s-cargo-mutants
[S-MAN-PKG-CHECK]: ../reference/sources.md#s-man-pkg-check
[S-MAN-VMD]: ../reference/sources.md#s-man-vmd
[S-OB-FAQ-VMM]: ../reference/sources.md#s-ob-faq-vmm
