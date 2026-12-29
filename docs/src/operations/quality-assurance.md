# Quality Assurance

| Field | Value |
|---|---|
| Document ID | KOS-OPS-04 |
| Version | 1.0.2 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-29 |

## 1. Purpose

This document defines how the project keeps the quality of kulea OS measurable: the quality objectives, the process from specification to test, the reviews, the handling of defects and their effect on a release, the performance indicators and how each is measured, the usability walkthroughs, the accessibility evaluation, the localization checks, and the release candidate cycle.

The document specifies activities and their records. No kulea OS component exists, and no measurement of an indicator, walkthrough, or evaluation of the product has been performed. Section 6.3 states one figure that VT-007 measured for tools of the baseline release in the test rig.

The methods of verification and the test classes are defined in [KOS-SEC-05](../security/verification-testing.md). The acceptance items are defined in [KOS-REQ-05](../requirements/acceptance.md). The criteria for a release are defined in [KOS-PMG-05](../project/release-readiness.md). This document does not repeat them.

## 2. Quality objectives

1. **Every requirement is verified.** Each requirement of priority P1 has at least one acceptance item, and every item is executed for a general release (NFR-MNT-007).
2. **Statements rest on evidence.** No statement about a function, a property, or supported hardware is published without the evidence that it names (DP-10). A result that was obtained by testing is reported as tested, never as proven.
3. **Defects are found at the earliest stage.** A defect of a specification is found in its review, a defect of code by the static checks, the tests, and the code review before the change is merged, and a defect of integration by the automated suites that run on every change ([KOS-OPS-02](ci.md)). The evaluation by people on release candidates is the last stage, not the first.
4. **The base system stays as released.** Conformance with the official file sets and packages is measured for every release (NFR-CMP-001, NFR-CMP-004).
5. **Resource use, accessibility, and localization are measured.** Each release records its performance indicators, its accessibility evaluation, and the completeness of its translations, and states every gap.
6. **A corrected defect stays corrected.** A defect is closed only when a test exists that fails without the correction.
7. **The effort fits a small team.** A check that a program can decide is automated (RC-1). The work of people is reserved for reviews, walkthroughs, the accessibility evaluation, and hardware qualification.

## 3. Process

Work on a kulea OS component passes through four stages in this order (DP-9). A stage is entered only when the exit condition of the preceding stage is met.

| Stage | Input | Activity | Output | Exit condition |
|---|---|---|---|---|
| Specify | Requirements of the KOS-REQ documents and the architecture of the KOS-ARC and KOS-SEC documents | The external behavior, the interfaces, the states, the errors, and the messages of the component are written down. For a workflow of [KOS-SEC-04](../security/formal-methods.md), section 5, the state machine and its invariants are specified. The tests are designed from the specification. | Component specification and test design | The specification names the requirements that it implements and the tests that verify each specified behavior. |
| Review | Component specification and test design | Specification review (section 4) | Reviewed specification | The review record shows the result "approved". |
| Implement | Reviewed specification | The code is written against the specification, together with its unit tests and property-based tests. | A change with code, tests, and message catalogs | The static checks pass (NFR-MNT-005), the tests pass, and the code review is approved. |
| Test | The merged change | Integration tests in virtual machines, conformance suites, acceptance items, and, on release candidates, qualification and the evaluations of sections 6 to 9 | Test records | Every item that the change affects has a result, and every failure is a defect record. |

Rules that apply to all stages:

1. A change to a specified behavior or interface updates the specification and the tests in the same change (NFR-MNT-006).
2. A requirement that proves wrong or unverifiable is changed in its KOS-REQ document through review. It is not bypassed in the implementation.
3. Prototypes that are written for the validation tasks of [KOS-PMG-04](../project/backlog.md) answer a question. They are not merged into a deliverable. A component that follows a prototype starts at the stage "Specify".
4. The gates that enforce the exit conditions for a change are those of the continuous integration pipeline ([KOS-OPS-02](ci.md), section 3).

## 4. Reviews

Every review has a reviewer who did not produce the object under review, and every review leaves a record: the object and its revision, the reviewer, the date, the findings, and the result "approved" or "changes required". A change without an approved review record is not merged.

| Review | Object | Reviewer | Criteria |
|---|---|---|---|
| Specification review | A component specification, a workflow specification, or a change of one | A person other than the author. For a workflow of [KOS-SEC-04](../security/formal-methods.md), section 5, a member of the architecture role. | Every behavior is traceable to a requirement. Every state, error, and message is specified. The design principles of [KOS-FND-04](../foundation/principles.md) are answered. The test design covers each specified behavior. |
| Code review | Every change to a kulea OS component, to a package description, and to the build and test tooling | A person other than the author | The change implements the reviewed specification. The tests derived from the specification are part of the change. The coding rules that no tool checks are met ([KOS-ARC-03](../architecture/languages-toolchain.md), sections 3.5 and 4). Interface text follows NFR-USA-002 and is held in the message catalogs (LN-002). No dependency is added outside the dependency review ([KOS-SEC-06](../security/supply-chain.md), section 6). |
| Review of a security-relevant change | A change that affects the Privileged Helper or its operation catalog, the installation back end, a parser of data that crosses a trust boundary, the verification of signatures or checksums, the handling of secrets, the restrictions that a component places on itself, the unsafe-code inventory, the default service set, the packet filter ruleset, or the build and signing procedure | Two people other than the author, one of whom holds the architecture role | The criteria of the code review. In addition: the change is compared with the threat model ([KOS-SEC-01](../security/threat-model.md)) and the controls of [KOS-SEC-02](../security/security-architecture.md), and the review record states whether a threat, a control, or an assurance target changes. |
| Documentation review | The user guide, the release notes, the interface text, and the project site | A person other than the author | The text agrees with the specification and with the behavior of the release candidate. Every statement about security, verification, or hardware is supported by the evidence that it names ([KOS-REF-03](../reference/conventions.md), section 8). |
| Translation review | Each translated message | A second person fluent in the language (LN-009) | Section 9. |
| Review of a qualification record | A hardware qualification record | [KOS-OPS-03](hardware-qualification.md), section 2 | KOS-OPS-03, sections 5 and 6. |
| Release readiness review | A release candidate with its evidence | [KOS-PMG-05](../project/release-readiness.md), section 3 | KOS-PMG-05, section 4. |

When the team has too few members to provide the reviewers that a review requires, the change waits. The rule is not relaxed for a release.

## 5. Defect management and severity

### 5.1 Defect records

A defect is a deviation of the product, of its documentation, or of a published statement from a requirement or a specification. A wish for a function that no requirement contains is a change request and is handled as a change to the requirements.

Defects are recorded from every source: tests, reviews, hardware qualification, walkthroughs, the accessibility evaluation, the localization checks, and reports from users ([KOS-OPS-05](maintenance-support.md), section 6). A vulnerability is a defect that is, in addition, handled under KOS-OPS-05, section 5, and it is not disclosed in the public defect list before its advisory.

| Field | Content |
|---|---|
| Identification | Number, title, date, reporter role |
| Description | Observed behavior, expected behavior with the requirement or specification that states it, and the steps that reproduce the defect |
| Environment | kulea OS version, baseline release with patch level, machine model or virtual reference machine variant, desktop profile, language |
| Component | The component of the inventory ([KOS-ARC-01](../architecture/system.md), section 6), or "baseline release", or the name of the packaged software |
| Severity | One class of section 5.2, with the reason |
| State | New, confirmed, in correction, corrected, closed, or declined with the reason |
| Upstream | For a defect in the baseline release or in packaged software: the reference to the report made to that project |
| Correction | The change that corrects the defect and the test that fails without it |
| Release effect | The release candidates and releases that contain the defect, and the text for the release notes while it is open |

[KOS-SEC-05](../security/verification-testing.md), section 8, classifies the defects that verification finds by their kind. The severity of this section decides the effect on a release.

### 5.2 Severity classes

| Class | Name | Criteria (one is sufficient) | Effect on a release |
|---|---|---|---|
| S1 | Critical | User data are lost, damaged, or disclosed. The system does not start, does not install, or cannot be updated. A security control specified in [KOS-SEC-02](../security/security-architecture.md) is bypassed or absent. A destructive action is performed without its confirmation (NFR-USA-003). A workflow reports success although it failed, or installs software whose verification failed. | Blocks every release candidate and every release. The architecture role proposes no waiver. The candidate is withdrawn. |
| S2 | Major | A requirement of priority P1 is not met on a Tier 1 reference machine or on the virtual reference machine. The main flow of a use case cannot be completed through the graphical workflow. A qualification item with a MUST requirement fails on a Tier 1 reference machine. A published statement is not supported by its evidence. | Blocks a general release unless the defect is corrected or the project owner approves a waiver with a published limitation ([KOS-PMG-05](../project/release-readiness.md), section 5). A statement that the evidence does not support is corrected or removed and is never waived. |
| S3 | Moderate | An alternate flow fails, a requirement of priority P2 is not met, or a P1 function operates only with a documented workaround in the graphical interface. | Does not block a release. The defect is listed in the release notes with its workaround. |
| S4 | Minor | A defect of presentation or wording that does not change the meaning of a message and does not prevent a task. | Does not block a release. The defect is listed in the release notes. |

The classes that block a release in the sense of RRC-03 of KOS-PMG-05 are S1 and S2. The criterion is met when no defect of these classes is open. A release with an open defect of class S2 requires a waiver of the project owner. Every open defect of a release is listed in its release notes.

### 5.3 Rules

1. **Assignment.** The person who confirms a defect assigns the severity. The architecture role decides a disputed assignment. A defect that affects a security control is assigned a class below S2 only with the agreement of the architecture role, which is recorded with its reason.
2. **Defects of other projects.** A defect in the baseline release or in packaged software is reported to that project in the way that the project asks for ([S-OB-REPORT], [S-OB-FAQ-PORTS]). kulea OS does not carry a private correction (NG-1, NG-4). The defect record remains open with the upstream reference, and its effect on kulea OS is stated as a limitation or, for a vulnerability, in an advisory.
3. **Closure.** A defect is closed when its correction is merged, a test that fails without the correction is part of the suites, and the item that found the defect passes. A defect found by a walkthrough or an evaluation is closed when the task is repeated without the finding.
4. **Regressions.** A defect that reappears is recorded as a new defect that names the earlier one, and the review of its correction examines why the earlier test did not detect it.
5. **Published defects.** The list of known defects of a release is public, with the exception stated in section 5.1 for vulnerabilities.

## 6. Performance indicators and measurement procedure

NFR-PRF-002 requires six indicators to be measured for every release on every Tier 1 reference machine. This section defines each indicator and its measurement. It sets no budget. The budgets are approved by the project owner on the basis of the measurements of the development previews (NFR-PRF-004), and the first measurements are those of VT-041.

### 6.1 Conditions

1. **Machine.** A Tier 1 reference machine in the state of [KOS-OPS-03](hardware-qualification.md), section 3.5: installation with disk encryption, Setup Assistant completed, all updates installed, external power connected, and the performance policy of the baseline release unchanged. One account exists, and no removable device is attached.
2. **Network.** The machine is connected to the reference network of KOS-OPS-03, section 3.3. For the update check, the copies of the software sources on the reference host are selected as the software source, so that the indicator does not vary with the public network.
3. **Background work of the base system.** The baseline release links its libraries in a new order during every start and relinks the kernel in the background after every start ([S-SRC-RC], [S-SRC-REORDER-KERNEL]). The first is part of every start and is included in indicator 1. Indicators 3 and 6 are read only after the kernel relinking process has ended, which `pgrep(1)` shows. No measurement overlaps with the maintenance jobs that the system schedule of the baseline release starts at night ([S-SRC-CRONTAB]).
4. **Instruments.** A time between two events on the display is taken from a video recording of the display and the keyboard at 30 frames per second or more, read frame by frame. On the virtual reference machine the frame capture and the clock of the test rig take the place of the recording. Amounts of memory and processor time are read with tools of the base system. No measurement program is added to the product.
5. **Virtual reference machine.** The test rig measures the same indicators on the standard variant of the virtual reference machine for every build of the development line, to show changes between builds. These values are not the values of NFR-PRF-002.

### 6.2 Indicators

| No. | Indicator | Start | End or amount | Unit | Runs |
|---|---|---|---|---|---|
| 1 | Time from boot loader to sign-in screen | The frame in which the boot loader prints the line that begins with "booting", after the disk passphrase was entered | The first frame that shows the complete sign-in screen with the cursor in its first field | Seconds, one decimal | 10 |
| 2 | Time from sign-in to usable desktop | The frame in which the Enter key that submits the password is fully pressed | The first frame that shows the desktop background and the panel with all items of the default configuration, including the status item of the Session Agent | Seconds, one decimal | 10 |
| 3 | Memory in use after sign-in | 120 seconds after the end event of indicator 2, with no program started by the operator | Memory in use, with and without the buffer cache, and swap space in use | MiB | 5 |
| 4 | Duration of installation | The frame in which the confirming control of the erase confirmation is activated | The first frame that shows the completion screen of the Installer | Minutes and seconds | 3 |
| 5 | Duration of an update check | The frame in which the control that starts the check in the Update Manager is activated, with no update available | The first frame that shows the result of the check | Seconds, one decimal | 10 |
| 6 | Processor time used by an idle session over one hour | 10 minutes after sign-in, with no program started by the operator and no input | Processor time that was not idle during the following 3,600 seconds | Seconds, and percent of one processor | 3 |

### 6.3 Procedures

**Indicators 1 and 2.** One run yields both values.

1. Shut the computer down from the session menu.
2. Start the recording, switch the computer on, and enter the disk passphrase.
3. When the sign-in screen is complete, enter the account name and the password, and press Enter.
4. Stop the recording 30 seconds after the panel is complete. Sign in is the first sign-in after the start in every run.
5. In the session, save `sysctl -n kern.boottime` and the start time of the display manager process as `ps(1)` reports it with the keyword `lstart`.

The boot loader prints "booting" with the path of the kernel when it begins to load the kernel ([S-SRC-STAND-BOOT]). The time that the firmware needs before the boot loader and the time that the operator needs for the passphrase are outside indicator 1. The values of step 5 give the interval from the start of the kernel to the start of the display manager in whole seconds ([S-SRC-SYSCTL], [S-SRC-PS]). The interval is recorded with indicator 1. It shows whether a change of the indicator arises before or after the display manager starts.

**Indicator 3.**

1. Start the computer and sign in as in indicators 1 and 2.
2. Wait 120 seconds after the panel is complete and until no kernel relinking process exists.
3. Save the output of `vmstat -s` and of `top -b -d 1`.

Memory in use is the number of managed pages less the number of free pages, multiplied by the page size, all three taken from `vmstat -s` ([S-SRC-VMSTAT]). The buffer cache is the value "Cache" of the memory line of `top`, and swap space in use is the first value of "Swap" in that line ([S-SRC-TOP]). The record states memory in use, the buffer cache, and their difference. The difference is the value that is compared with the budget, because the size of the buffer cache follows the file activity of the start.

**Indicator 4.**

1. Start the installation media of the release from the USB storage device and port that the record names.
2. Perform the default installation with disk encryption and without a network connection, and record from the first screen to the completion screen.

The time that the operator spends on the screens before the confirmation is outside the indicator.

**Indicator 5.**

1. Sign in, open the Update Manager, and wait until it shows its last result.
2. Record the display, start the check, and stop the recording when the result is shown. Wait 60 seconds between runs.
3. After the last run, an administrator measures, with `time(1)` in a terminal, the duration of the check commands that VT-007 established: `syspatch -c`, `pkg_add -u -s`, and `fw_update -n`, and `dbupdate -n` where the tool is present. In the test rig the first three took about 3.1 seconds together with no update available (record of VT-007, row M-3).

The durations of step 3 are recorded with the indicator. They show which part of the indicator the tools of the baseline release use.

**Indicator 6.**

1. Start the computer and sign in. Start no program. On the first text console, sign in as the administrator and start a shell loop that waits 600 seconds, saves `sysctl -n kern.cp_time` and the list of all processes with their accumulated processor time (`ps -A` with the keywords `pid`, `user`, `time`, `command`), waits 3,600 seconds, and saves both again.
2. Return to the graphical session and give no input until the loop has ended. The session locks and the display turns off as the default configuration specifies. This is part of the idle session.
3. Save `sysctl kern.clockrate` and `sysctl -n hw.ncpuonline`.

`kern.cp_time` holds six counters in the order user, nice, system, spin, interrupt, idle. Each is the number of statistics clock ticks in that state, averaged over the online processors ([S-SRC-KERN-SYSCTL]). With d as the sum of the differences of the first five counters, the processor time used is d multiplied by the number of online processors and divided by the frequency `stathz` of `kern.clockrate`. The percentage is d divided by the sum of the differences of all six counters. From the two process lists, the record states the processor time of each kulea OS background component and of the five processes with the largest difference. The trace that NFR-PRF-005 requires is a separate item of [KOS-REQ-05](../requirements/acceptance.md).

### 6.4 Records and evaluation

1. A measurement record states the machine, the kulea OS version, the baseline release with patch level, the date, the operator, every single value, and for each indicator the median, the minimum, and the maximum. The recordings and the saved outputs are kept with the record.
2. The median is the value that is compared with the budget.
3. When the maximum of a set of runs exceeds its median by more than 25 percent, the set is repeated once. When the second set shows the same spread, both sets are recorded and a defect is opened for the variation.
4. A run that was disturbed by an identified event, such as an update notification during indicator 2, is repeated and the disturbed run is recorded as such. Runs are not removed because their values are high.
5. The record is evidence for RRC-30 only when it was produced on the release candidate proposed for approval.

## 7. Usability walkthroughs

NFR-USA-004 requires that each use case is performed on the release candidate by at least three people who did not take part in developing the workflow. The protocol is as follows. VT-042 applies it once to a prototype workflow and revises it before its first use on a candidate.

1. **Participants.** For each use case UC-01 to UC-11 of [KOS-FND-03](../foundation/users.md), at least three participants who did not specify, implement, or test the workflows of that use case. One person may take part in several use cases. The record states for each participant a code and the relation to the project: member of the project who did not develop the workflow, contributor, or person outside the project. It contains no further personal data.
2. **Task.** Each use case has a task card that states the goal in the words of the user, the starting situation, and the materials at hand, for example the installation media and a computer whose disk may be erased. The card does not name the steps, the programs, or the controls.
3. **Environment.** A Tier 1 reference machine with the release candidate proposed for approval, in the state that the starting situation describes. For a release with an additional language, at least one participant of each use case performs the task in that language.
4. **Conduct.** An observer who is a project member is present. The participant works alone and speaks about what they expect and observe. The observer does not help. When the participant cannot continue, the observer notes the point, gives the minimum help, and the task continues as "completed with help".
5. **Observations.** For each task: completed without help, completed with help, or not completed. The time taken. Each point at which the participant hesitated, chose a wrong path, misread a message, or performed an action whose consequence they did not expect.
6. **Findings.** Each observation is assigned one of three classes. A *blocking finding* is one that prevented completion of the main flow: the task was not completed, was completed only with help, or ended with a result that the participant did not intend, for example the wrong disk or the wrong network. A *difficulty* is a completed task with a wrong path or a misunderstanding. An *observation* is a remark without effect on the task.
7. **Resolution.** Every blocking finding becomes a defect record of class S2 or S1. It is resolved when the correction is part of the candidate proposed for approval and the task was completed there without help, or it is waived by the project owner under [KOS-PMG-05](../project/release-readiness.md), section 5. Difficulties become defect records of class S3 unless the architecture role records why not.
8. **Record.** The walkthrough record of a release contains the task cards, the participants with their relation to the project, the observations, the findings with their defect records, and the resolution of each blocking finding. It is part of the release readiness record (RRC-32).

Walkthroughs on development previews and on earlier candidates find problems while they are less costly to correct. They follow the same protocol. They are not the evidence of NFR-USA-004 (KOS-PMG-05, section 3).

**Guidance:** Participants from outside the project are preferred, because a member of a small team has seen the workflows of the other members. The use cases are described by tasks. Participants are not selected or described by their experience.

## 8. Accessibility evaluation

AX-016 requires an accessibility conformance statement for each general release. The statement is the result of the following evaluation, which is performed on the release candidate proposed for approval (RRC-27).

1. **Scope.** Each kulea OS component with a user interface: Installer, Setup Assistant, Update Manager, Settings, Backup, Hardware Report, and the status item and notifications of the Session Agent. The default desktop profile: the sign-in screen, the panel, the session menu, the desktop settings that the accessibility requirements name, and the file manager. Packaged applications are not evaluated by the project, except where a requirement names them, as AX-006 names the default browser.
2. **Criteria.** The requirements AX-001 to AX-021 of [KOS-REQ-04](../requirements/accessibility-localization.md), and each success criterion of Level A and Level AA of WCAG 2.2 as WCAG2ICT applies it to software that is not web content ([S-W3C-WCAG22], [S-W3C-WCAG2ICT]). The list of criteria is derived from the two documents once, is recorded with their versions, and is reviewed when either document changes. A criterion that the note describes as not applicable to such software is listed with that result and the reason given there.
3. **Methods.** By machine, at the level that [KOS-SEC-05](../security/verification-testing.md), section 2.3, assigns to the property and for every combination of text size, language, theme, and window size that the requirement names: the focus test (AX-001), the accessibility tree test and the event trace (AX-002), the layout check at 200 percent text size (AX-003), the contrast measurement (AX-004), and the measurement of pointer targets (AX-012), executed by the acceptance items of [KOS-REQ-05](../requirements/acceptance.md). By a person, on the rendered interface: operation with the keyboard alone, at 200 percent text size on a display of 1366 by 768 pixels, in the high-contrast theme, in a grayscale rendering, and with animations off, and the screen-reader walkthrough of KOS-REQ-05 on each Tier 1 reference machine. The evidence of a machine check is its result. Captures of the screen are taken only for the worst case that KOS-SEC-05, section 2.5, defines, and only where a person has to judge the property.
4. **Evaluator.** A person who did not implement the component under evaluation. The record states the evaluator and the assistive software with its version.
5. **Results.** Each criterion receives, for each component and for the desktop profile, one result: *met*, *partly met* with the exceptions listed, *not met*, *not applicable* with the reason, or *not evaluated* with the reason. A result without a method is not accepted. "Not evaluated" is a gap that the statement shows. It is not counted as met.
6. **Statement.** The accessibility conformance statement contains the product and release identification, the date, the scope, the table of results with the method of each, the stated limitations of KOS-REQ-04, section 6, every requirement with the keyword SHOULD that the release does not meet, and the contact for accessibility problems. Its structure follows the reference named in KOS-REQ-04, section 2. It is referenced from the release notes.
7. **Defects.** A requirement with the keyword MUST that is not met is a defect of class S2. The statement lists it whether or not a waiver is approved.

**Guidance:** An evaluation by people who use a screen reader, magnification, or keyboard assistance every day finds problems that the evaluation by the project does not find. The project invites such evaluations of development previews and records their findings as defects.

## 9. Localization checks

A language is offered in a release only when its translation is complete and reviewed (LN-009). The following checks establish this and the properties of LN-002 and LN-010.

| Check | Procedure | Result required | Requirement |
|---|---|---|---|
| Catalog completeness | The release build compares the message catalog of each language with the catalog of source messages of each component. | No message without a translation. No translation of a source message that changed after the translation was made. A language that fails is excluded from the build. | LN-009 |
| Translation review | Each translated message carries the identity of its translator and of its reviewer. The reviewer is a second person fluent in the language. The release build reads the review state from the catalog repository. | No message without a reviewer other than its translator. A changed translation loses its review state. | LN-009 |
| Terms | For each language a term table gives the translation of each term of the user-interface term list ([KOS-REF-01](../reference/glossary.md)). The reviewer checks the messages against it. | Each term is translated in one way throughout the components. | NFR-USA-002, LN-001 |
| Messages in context | The test reads, through the widget tree or the accessibility interface, the texts of the confirmation of each destructive action ([KOS-ARC-01](../architecture/system.md), section 7), of each authentication prompt, and of each entry of the error catalogs in the language, and records them with the role of each element. The reviewer reads the recorded texts. | The object and the consequence are named as in the English text. | NFR-USA-003, NFR-REL-007 |
| Replaced text | The build produces a pseudo-localization catalog that replaces every message by a marked form. With it, the test reads the texts of every screen through the widget tree or the accessibility interface and compares each text with the marked form by machine. | No screen contains a text without the mark, other than names of software and technical identifiers. | LN-002 |
| Lengthened text | The build produces a pseudo-localization catalog that lengthens every message by 40 percent. With it, the layout check examines every screen at a window size of 1366 by 768 pixels and compares by machine the extent of each text with the extent of its element and the position of each control with the window. A person reviews captures of the worst case of this property, which is the lengthened catalog at this window size (rule 4). | No truncated text, no overlap, no control that is lost. | LN-010 |
| Language functions | The acceptance items for keyboard layouts, input methods, fonts, formats, language selection, and the sign-in screen are executed in each offered language. | The items pass. | LN-003 to LN-008, LN-013 |

Rules:

1. **Text freeze.** From the text freeze, which precedes the first release candidate, a change of a source message requires the approval of the architecture role, because it removes the review state of every translation of that message.
2. **Languages at the candidate.** A language that fails the completeness or the review check when a candidate is built is not part of that candidate. The release notes state the languages that the release offers and the languages in which the user guide is provided (LN-011).
3. **Messages of the base system.** Messages of the tools of the baseline release are in English. The checks apply to the messages of kulea OS components, which present their own translated text and keep the original message in the detailed log ([KOS-REQ-04](../requirements/accessibility-localization.md), section 6).
4. **Machine comparison and captures.** The checks of this section read the texts and the layout from the widget tree or through the accessibility interface and compare them by machine, at the level that [KOS-SEC-05](../security/verification-testing.md), section 2.3, assigns to the property and in every offered language. The result of the comparison is the evidence. Captures of the screen are taken only for the worst case that KOS-SEC-05, section 2.5, defines, which is the largest text size, the language with the longest labels, and the narrowest window, and only where a person has to judge the result. A check through the accessibility interface does not establish that a window is drawn; a run that states that a screen can be used includes the check of its picture (KOS-SEC-05, section 2.4).

## 10. Release candidate cycle

A release candidate is a build that is proposed for publication as a general release. An approved candidate is published unchanged ([KOS-PMG-05](../project/release-readiness.md), section 2). The cycle produces the evidence on which the release readiness review decides.

### 10.1 Entry

The first candidate of a release is built when all of the following hold.

1. The baseline of the development line is the OpenBSD release on which the kulea OS release is to be published, not a development snapshot.
2. Every requirement of priority P1 in the scope of the release is implemented, or a waiver request for it is prepared.
3. The automated suites pass on the development line: unit and property-based tests, the acceptance suite on the virtual reference machine, and the conformance suites.
4. No defect of class S1 is open. Every open defect of class S2 has a planned correction or a prepared waiver request.
5. The text freeze has passed, and the catalog checks pass for each language that the release is to offer.
6. The signing keys of the release series exist under the key procedure ([KOS-SEC-06](../security/supply-chain.md), section 4).

### 10.2 Activities for each candidate

The activities are ordered so that the checks that cost least come first. A candidate that fails a stage is withdrawn before the later stages begin.

| Stage | Activity | Defined in |
|---|---|---|
| 1 | Build, version assignment, signing, and the release inventory | [KOS-OPS-01](build-release.md), section 9; ADR-0026 |
| 2 | Automated suites on the virtual reference machine: acceptance suite, base and package conformance, protection and socket inventory, fault injection, upgrade rehearsal without and with disk encryption | [KOS-REQ-05](../requirements/acceptance.md), sections 4 and 5; [KOS-SEC-05](../security/verification-testing.md) |
| 3 | The network capture over 24 hours | KOS-REQ-05, section 5 |
| 4 | Hardware qualification, acceptance tests, and upgrade rehearsal on every Tier 1 reference machine | [KOS-OPS-03](hardware-qualification.md); KOS-REQ-05 |
| 5 | Measurement of the performance indicators and of the minimum resources | Section 6; NFR-PRF-001 |
| 6 | Accessibility evaluation and localization checks | Sections 8 and 9 |
| 7 | Usability walkthroughs | Section 7 |
| 8 | Reviews of the documentation, of the published statements, and of the license records | Section 4; [KOS-OPS-06](licensing.md) |
| 9 | Release readiness review and decision of the project owner | KOS-PMG-05, section 3 |

### 10.3 Rules

1. **Changes between candidates.** A later candidate differs from the earlier one only by corrections of defects found in the cycle and by changes that the project owner approved for the release. No function is added. Each change passes the reviews of section 4.
2. **Identification.** Each candidate has its own version (ADR-0026). A candidate that is not approved is withdrawn, and its version is not used again.
3. **Evidence.** The evidence for a criterion is produced on the candidate proposed for approval. Results on an earlier candidate guide the work. They are not evidence for the later one (KOS-PMG-05, section 3). The activities of stages 2 to 8 are therefore repeated on each candidate that reaches them.
4. **Defects during the cycle.** Each failure is a defect record with a severity. A defect of class S1 ends the cycle for the candidate. For a defect of class S2 the architecture role proposes a correction in a new candidate or a waiver request.
5. **Patches and updated packages from OpenBSD during the cycle.** Each published patch is tested under NFR-CMP-002 within the period of [KOS-OPS-05](maintenance-support.md), section 3. A patch or an updated package that corrects a defect of the installation media or of the installation itself leads to a new candidate. Other patches and updated packages reach an installed system through the Update Manager and do not change the candidate.
6. **New OpenBSD release during the cycle.** When OpenBSD publishes a release during the cycle, the project owner decides how the cycle continues, under the condition recorded in [KOS-PMG-01](../project/roadmap.md), section 4.5.
7. **No dates in this procedure.** The cycle ends with a decision, not on a date. The release alignment objective of KOS-OPS-01, section 3, is a target for the duration from the OpenBSD release to publication. The time that each stage took is recorded for every candidate, so that the planning of the next release rests on measured durations.
8. **Development previews.** A development preview is published under the rules of KOS-PMG-05 for that release type and does not pass this cycle. The measurements, walkthroughs, and evaluations performed on previews prepare the cycle.

### 10.4 Records

For each candidate the cycle records the version and the checksums of its artifacts, the result of each stage with its date and duration, the defect list at the time of the decision, and the decision. These records are part of the release readiness record (KOS-PMG-05, section 6).

<!-- source-links -->
[S-OB-FAQ-PORTS]: ../reference/sources.md#s-ob-faq-ports
[S-OB-REPORT]: ../reference/sources.md#s-ob-report
[S-SRC-CRONTAB]: ../reference/sources.md#s-src-crontab
[S-SRC-KERN-SYSCTL]: ../reference/sources.md#s-src-kern-sysctl
[S-SRC-PS]: ../reference/sources.md#s-src-ps
[S-SRC-RC]: ../reference/sources.md#s-src-rc
[S-SRC-REORDER-KERNEL]: ../reference/sources.md#s-src-reorder-kernel
[S-SRC-STAND-BOOT]: ../reference/sources.md#s-src-stand-boot
[S-SRC-SYSCTL]: ../reference/sources.md#s-src-sysctl
[S-SRC-TOP]: ../reference/sources.md#s-src-top
[S-SRC-VMSTAT]: ../reference/sources.md#s-src-vmstat
[S-W3C-WCAG22]: ../reference/sources.md#s-w3c-wcag22
[S-W3C-WCAG2ICT]: ../reference/sources.md#s-w3c-wcag2ict
